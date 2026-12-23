import re

from db import obtener_db
from services.validaciones import ErrorNegocio, validar_placa, normalizar_placa


def registrar_cliente(placa, tipo, marca="", modelo="", color="", propietario="", telefono=""):
    placa = validar_placa(placa, tipo)
    tipo = tipo.strip().lower()
    telefono = (telefono or "").strip()
    # telefono opcional, solo numeros
    if telefono and not (telefono.isdigit() and 7 <= len(telefono) <= 10):
        raise ErrorNegocio("Teléfono inválido: escriba solo números, entre 7 y 10 dígitos.")

    escritos = {}
    for campo, valor in [("marca", marca), ("modelo", modelo), ("color", color),
                         ("propietario", propietario), ("telefono", telefono)]:
        valor = (valor or "").strip()
        if valor:
            escritos[campo] = valor

    db = obtener_db()
    existente = db.vehiculos.find_one({"placa": placa})

    # si ya existe se actualiza solo lo que se escribio
    if existente is not None:
        if existente["tipo"] != tipo:
            raise ErrorNegocio(
                f"La placa {placa} ya está registrada como {existente['tipo']}; no se puede cambiar a {tipo}."
            )
        if escritos:
            db.vehiculos.update_one({"placa": placa}, {"$set": escritos})
        return {**existente, **escritos}, False

    vehiculo = {
        "placa": placa, "tipo": tipo,
        "marca": "No registrada", "modelo": "No registrado", "color": "No registrado",
        "propietario": "No registrado", "telefono": "",
        **escritos,
    }
    db.vehiculos.insert_one(vehiculo)
    return vehiculo, True


def buscar_cliente(placa):
    placa = normalizar_placa(placa)
    if not placa:
        return None
    return obtener_db().vehiculos.find_one({"placa": placa}, {"_id": 0})


def listar_clientes(busqueda=""):
    db = obtener_db()
    filtro = {}
    texto = (busqueda or "").strip()
    if texto:
        filtro = {"$or": [
            {"placa": {"$regex": re.escape(normalizar_placa(texto))}},
            {"propietario": {"$regex": re.escape(texto), "$options": "i"}},
        ]}

    clientes = list(db.vehiculos.find(filtro, {"_id": 0}).sort("placa", 1))
    for c in clientes:
        c["visitas"] = db.registros.count_documents({"placa": c["placa"]})
    return clientes
