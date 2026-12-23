from datetime import datetime

from db import obtener_db
from services import espacios
from services.mensualidades import mensualidad_vigente
from services.tarifas import obtener_tarifa, calcular_minutos, calcular_valor
from services.validaciones import (
    ErrorNegocio, validar_placa, validar_tipo, normalizar_placa,
)


def registrar_entrada(placa, tipo, marca="", color="", propietario="", zona="", espacio=""):
    tipo = validar_tipo(tipo)
    placa = validar_placa(placa, tipo)
    db = obtener_db()

    # no puede entrar si ya esta adentro
    if db.registros.find_one({"placa": placa, "estado": "activo"}):
        raise ErrorNegocio(f"Placa repetida: el vehículo {placa} ya está dentro del parqueadero.")

    zona = (zona or "").strip().upper()
    # el espacio llega como texto del formulario
    numero = int(espacio) if str(espacio or "").strip().isdigit() else None
    espacio = espacios.ocupar_espacio_elegido(tipo, zona, numero)

    # si es la primera vez se guarda el vehiculo
    vehiculo = db.vehiculos.find_one({"placa": placa})
    if vehiculo is None:
        vehiculo = {
            "placa": placa,
            "tipo": tipo,
            "marca": marca.strip() or "No registrada",
            "color": color.strip() or "No registrado",
            "propietario": propietario.strip() or "No registrado",
        }
        db.vehiculos.insert_one(vehiculo)

    registro = {
        "placa": placa,
        "tipo": tipo,
        "espacio": espacio["numero"],
        "hora_entrada": datetime.now().replace(microsecond=0),
        "hora_salida": None,
        "minutos": None,
        "valor": None,
        "con_mensualidad": False,
        "estado": "activo",
    }
    db.registros.insert_one(registro)

    return {
        "placa": placa,
        "tipo": tipo,
        "espacio": espacio["numero"],
        "zona": espacio["zona"],
        "hora_entrada": registro["hora_entrada"],
        "propietario": vehiculo.get("propietario", ""),
        "tiene_mensualidad": mensualidad_vigente(placa) is not None,
        "codigo": str(registro["_id"])[-6:].upper(),
    }


def registrar_salida(placa):
    placa = normalizar_placa(placa)
    if not placa:
        raise ErrorNegocio("Debe escribir la placa.")
    db = obtener_db()

    # registro activo de la placa
    registro = db.registros.find_one({"placa": placa, "estado": "activo"})
    if registro is None:
        raise ErrorNegocio(f"Vehículo no encontrado: la placa {placa} no está dentro del parqueadero.")

    hora_salida = datetime.now().replace(microsecond=0)
    minutos = calcular_minutos(registro["hora_entrada"], hora_salida)
    tarifa = obtener_tarifa(registro["tipo"])
    pase = mensualidad_vigente(placa, hora_salida)

    # con mensualidad no paga
    if pase is not None:
        detalle = {"minutos": minutos, "dias": 0, "resto": minutos, "fracciones": 0,
                   "valor_resto": 0, "aplico_tope": False, "valor": 0}
    else:
        detalle = calcular_valor(minutos, tarifa)

    db.registros.update_one(
        {"_id": registro["_id"]},
        {"$set": {
            "hora_salida": hora_salida,
            "minutos": minutos,
            "valor": detalle["valor"],
            "con_mensualidad": pase is not None,
            "estado": "finalizado",
        }},
    )

    # se libera el espacio
    espacios.liberar_espacio(registro["espacio"])

    return {
        "placa": placa,
        "tipo": registro["tipo"],
        "espacio": registro["espacio"],
        "hora_entrada": registro["hora_entrada"],
        "hora_salida": hora_salida,
        "tarifa": tarifa,
        "con_mensualidad": pase is not None,
        "pase_hasta": pase["fecha_fin"] if pase else None,
        **detalle,
    }


def vehiculos_dentro(busqueda="", tipo="", zona=""):
    db = obtener_db()
    filtro = {"estado": "activo"}

    busqueda = normalizar_placa(busqueda)
    if busqueda:
        filtro["placa"] = {"$regex": busqueda}
    if tipo:
        filtro["tipo"] = tipo
    if zona:
        numeros = [e["numero"] for e in db.espacios.find({"zona": zona}, {"numero": 1})]
        filtro["espacio"] = {"$in": numeros}

    zonas = espacios.zonas_por_espacio()
    ahora = datetime.now()
    resultado = []
    for reg in db.registros.find(filtro).sort("hora_entrada", 1):
        vehiculo = db.vehiculos.find_one({"placa": reg["placa"]}) or {}
        reg["zona"] = zonas.get(reg["espacio"], "-")
        reg["marca"] = vehiculo.get("marca", "")
        reg["color"] = vehiculo.get("color", "")
        reg["propietario"] = vehiculo.get("propietario", "")
        reg["minutos_dentro"] = calcular_minutos(reg["hora_entrada"], ahora)
        reg["mensualidad"] = mensualidad_vigente(reg["placa"], ahora) is not None
        resultado.append(reg)
    return resultado


def historial_placa(placa):
    placa = normalizar_placa(placa)
    if not placa:
        raise ErrorNegocio("Escriba una placa para consultar el historial.")
    db = obtener_db()

    vehiculo = db.vehiculos.find_one({"placa": placa})
    if vehiculo is None:
        raise ErrorNegocio(f"Vehículo no encontrado: la placa {placa} nunca ha ingresado.")

    zonas = espacios.zonas_por_espacio()
    visitas = list(db.registros.find({"placa": placa}).sort("hora_entrada", -1))
    for v in visitas:
        v["zona"] = zonas.get(v["espacio"], "-")

    finalizadas = [v for v in visitas if v["estado"] == "finalizado"]
    total_pagado = sum(v["valor"] for v in finalizadas)
    minutos_totales = sum(v["minutos"] for v in finalizadas)
    resumen = {
        "visitas": len(visitas),
        "total_pagado": total_pagado,
        "promedio_minutos": round(minutos_totales / len(finalizadas)) if finalizadas else 0,
        "dentro_ahora": any(v["estado"] == "activo" for v in visitas),
        "mensualidad": mensualidad_vigente(placa),
    }
    return vehiculo, visitas, resumen
