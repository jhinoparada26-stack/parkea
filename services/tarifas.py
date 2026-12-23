import math

import config
from db import obtener_db
from services.validaciones import ErrorNegocio


def obtener_tarifa(tipo):
    tarifa = obtener_db().tarifas.find_one({"tipo": tipo}, {"_id": 0})
    if tarifa is None:
        raise ErrorNegocio(f"No hay tarifa registrada para {tipo}. Ejecute seed.py.")
    return tarifa


def listar_tarifas():
    return list(obtener_db().tarifas.find({}, {"_id": 0}).sort("tipo", 1))


def calcular_minutos(hora_entrada, hora_salida):
    segundos = (hora_salida - hora_entrada).total_seconds()
    return max(0, int(segundos // 60))


# dias completos al tope diario y lo que sobra por fracciones de 15 min
def calcular_valor(minutos, tarifa):
    dias = minutos // config.MINUTOS_DIA
    resto = minutos % config.MINUTOS_DIA

    # fraccion empezada se cobra completa
    fracciones = math.ceil(resto / config.MINUTOS_FRACCION)

    # minimo se cobra una fraccion
    if dias == 0 and fracciones == 0:
        fracciones = 1

    valor_resto = fracciones * tarifa["valor_fraccion"]
    aplico_tope = False
    # lo que sobra no puede pasar del tope del dia
    if valor_resto > tarifa["tope_diario"]:
        valor_resto = tarifa["tope_diario"]
        aplico_tope = True

    valor = dias * tarifa["tope_diario"] + valor_resto

    return {
        "minutos": minutos,
        "dias": dias,
        "resto": resto,
        "fracciones": fracciones,
        "valor_resto": valor_resto,
        "aplico_tope": aplico_tope,
        "valor": valor,
    }
