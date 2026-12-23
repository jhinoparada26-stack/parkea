from pymongo import ReturnDocument

import config
from db import obtener_db
from services.validaciones import ErrorNegocio


def ocupar_espacio_libre(tipo):
    db = obtener_db()
    # busca y ocupa en una sola operacion para que no se repita el espacio
    return db.espacios.find_one_and_update(
        {"tipo": tipo, "estado": "libre"},
        {"$set": {"estado": "ocupado"}},
        sort=[("numero", 1)],
        return_document=ReturnDocument.AFTER,
    )


def ocupar_espacio_elegido(tipo, zona="", numero=None):
    if not numero and not zona:
        espacio = ocupar_espacio_libre(tipo)
        if espacio is None:
            raise ErrorNegocio(f"Sin cupo: no hay espacios libres para {tipo}s en este momento.")
        return espacio

    db = obtener_db()
    filtro = {"tipo": tipo, "estado": "libre"}
    if numero:
        filtro["numero"] = numero
    if zona:
        filtro["zona"] = zona

    espacio = db.espacios.find_one_and_update(
        filtro,
        {"$set": {"estado": "ocupado"}},
        sort=[("numero", 1)],
        return_document=ReturnDocument.AFTER,
    )
    if espacio is not None:
        return espacio

    if numero:
        # si no se pudo, se mira el motivo para dar el mensaje
        pedido = db.espacios.find_one({"numero": numero})
        if pedido is None:
            raise ErrorNegocio(f"El espacio {numero} no existe.")
        if pedido["tipo"] != tipo:
            raise ErrorNegocio(f"El espacio {numero} es para {pedido['tipo']}s, no para {tipo}s.")
        raise ErrorNegocio(f"El espacio {numero} está ocupado. Elija otro o deje que el sistema lo asigne.")
    if not db.espacios.find_one({"tipo": tipo, "zona": zona}):
        raise ErrorNegocio(f"La zona {zona} no es para {tipo}s.")
    raise ErrorNegocio(f"Sin cupo en la zona {zona}. Elija otra zona o deje que el sistema asigne el espacio.")


def liberar_espacio(numero):
    obtener_db().espacios.update_one(
        {"numero": numero}, {"$set": {"estado": "libre"}}
    )


def listar_espacios():
    return list(obtener_db().espacios.find({}, {"_id": 0}).sort("numero", 1))


def zonas_por_espacio():
    return {e["numero"]: e["zona"] for e in obtener_db().espacios.find({}, {"numero": 1, "zona": 1})}


# cuenta libres y ocupados de carros y motos
def resumen_espacios():
    db = obtener_db()
    resumen = {}
    for tipo in config.TIPOS_VEHICULO:
        total = db.espacios.count_documents({"tipo": tipo})
        libres = db.espacios.count_documents({"tipo": tipo, "estado": "libre"})
        ocupados = total - libres
        porcentaje = round(ocupados * 100 / total, 1) if total > 0 else 0
        resumen[tipo] = {
            "total": total,
            "libres": libres,
            "ocupados": ocupados,
            "porcentaje": porcentaje,
        }
    return resumen
