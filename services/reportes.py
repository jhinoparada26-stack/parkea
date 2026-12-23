from datetime import datetime, timedelta

from db import obtener_db
from services.espacios import resumen_espacios


# reportes con aggregate ($match, $group, $sort)
def ingresos_hoy():
    inicio_dia = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    pipeline = [
        {"$match": {"estado": "finalizado", "hora_salida": {"$gte": inicio_dia}}},
        {"$group": {"_id": None, "total": {"$sum": "$valor"}, "cantidad": {"$sum": 1}}},
    ]
    resultado = list(obtener_db().registros.aggregate(pipeline))
    if resultado:
        return resultado[0]["total"], resultado[0]["cantidad"]
    return 0, 0


def ingresos_por_dia(dias=30):
    desde = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=dias - 1)
    pipeline = [
        {"$match": {"estado": "finalizado", "hora_salida": {"$gte": desde}}},
        {"$group": {
            # agrupa por dia
            "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$hora_salida"}},
            "total": {"$sum": "$valor"},
            "cantidad": {"$sum": 1},
        }},
        {"$sort": {"_id": 1}},
    ]
    return list(obtener_db().registros.aggregate(pipeline))


def ingresos_por_mes():
    pipeline = [
        {"$match": {"estado": "finalizado"}},
        {"$group": {
            "_id": {"$dateToString": {"format": "%Y-%m", "date": "$hora_salida"}},
            "total": {"$sum": "$valor"},
            "cantidad": {"$sum": 1},
        }},
        {"$sort": {"_id": 1}},
    ]
    return list(obtener_db().registros.aggregate(pipeline))


def vehiculos_frecuentes(limite=10):
    pipeline = [
        {"$group": {
            "_id": "$placa",
            "visitas": {"$sum": 1},
            "pagado": {"$sum": {"$ifNull": ["$valor", 0]}},
            "tipo": {"$first": "$tipo"},
        }},
        {"$sort": {"visitas": -1, "pagado": -1}},
        {"$limit": limite},
        # trae el propietario desde vehiculos
        {"$lookup": {
            "from": "vehiculos",
            "localField": "_id",
            "foreignField": "placa",
            "as": "vehiculo",
        }},
    ]
    filas = list(obtener_db().registros.aggregate(pipeline))
    for fila in filas:
        fila["propietario"] = fila["vehiculo"][0]["propietario"] if fila["vehiculo"] else ""
    return filas


def tiempo_promedio():
    pipeline = [
        {"$match": {"estado": "finalizado"}},
        {"$group": {
            "_id": "$tipo",
            "promedio": {"$avg": "$minutos"},
            "visitas": {"$sum": 1},
        }},
        {"$sort": {"_id": 1}},
    ]
    filas = list(obtener_db().registros.aggregate(pipeline))
    for fila in filas:
        fila["promedio"] = round(fila["promedio"] or 0)
    return filas


def entradas_por_hora():
    pipeline = [
        {"$group": {"_id": {"$hour": "$hora_entrada"}, "cantidad": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
    ]
    conteo = {f["_id"]: f["cantidad"] for f in obtener_db().registros.aggregate(pipeline)}
    # horas sin entradas quedan en 0
    return [conteo.get(h, 0) for h in range(24)]


def ocupacion():
    resumen = resumen_espacios()
    total = sum(r["total"] for r in resumen.values())
    ocupados = sum(r["ocupados"] for r in resumen.values())
    general = round(ocupados * 100 / total, 1) if total else 0
    return resumen, general
