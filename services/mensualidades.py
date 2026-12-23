from datetime import datetime, timedelta

import config
from db import obtener_db
from services.tarifas import obtener_tarifa
from services.validaciones import validar_placa, normalizar_placa, ErrorNegocio


def mensualidad_vigente(placa, fecha=None):
    fecha = fecha or datetime.now()
    return obtener_db().mensualidades.find_one({
        "placa": normalizar_placa(placa),
        # vigente: inicio <= fecha <= fin
        "fecha_inicio": {"$lte": fecha},
        "fecha_fin": {"$gte": fecha},
    })


def crear_o_renovar(placa, tipo, propietario=""):
    placa = validar_placa(placa, tipo)
    db = obtener_db()
    tarifa = obtener_tarifa(tipo)
    ahora = datetime.now()

    if db.vehiculos.find_one({"placa": placa}) is None:
        db.vehiculos.insert_one({
            "placa": placa,
            "tipo": tipo,
            "marca": "No registrada",
            "color": "No registrado",
            "propietario": propietario.strip() or "No registrado",
        })

    ultimo = db.mensualidades.find_one({"placa": placa}, sort=[("fecha_fin", -1)])

    # si todavia tiene pase, el nuevo empieza cuando se acabe el actual
    if ultimo is not None and ultimo["fecha_fin"] > ahora:
        inicio = ultimo["fecha_fin"]
        es_renovacion = True
    else:
        inicio = ahora
        es_renovacion = ultimo is not None

    pase = {
        "placa": placa,
        "tipo": tipo,
        "fecha_inicio": inicio,
        "fecha_fin": inicio + timedelta(days=config.DIAS_MENSUALIDAD),
        "valor_pagado": tarifa["valor_mensualidad"],
    }
    db.mensualidades.insert_one(pase)
    return pase, es_renovacion


def _agregar_estado(pase, ahora):
    pase["vigente"] = pase["fecha_inicio"] <= ahora <= pase["fecha_fin"]
    pase["futuro"] = pase["fecha_inicio"] > ahora
    pase["dias_restantes"] = max(0, (pase["fecha_fin"] - ahora).days)
    return pase


def listar_mensualidades(busqueda=""):
    filtro = {}
    busqueda = normalizar_placa(busqueda)
    if busqueda:
        filtro["placa"] = {"$regex": busqueda}
    ahora = datetime.now()
    pases = obtener_db().mensualidades.find(filtro).sort("fecha_fin", -1)
    return [_agregar_estado(p, ahora) for p in pases]


def consultar_placa(placa):
    placa = normalizar_placa(placa)
    if not placa:
        raise ErrorNegocio("Escriba una placa para consultar.")
    pase = mensualidad_vigente(placa)
    if pase is None:
        raise ErrorNegocio(f"La placa {placa} no tiene mensualidad vigente.")
    return _agregar_estado(pase, datetime.now())
