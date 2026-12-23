import random
from datetime import datetime, timedelta

from pymongo import ASCENDING

import config
from db import obtener_db
from services.tarifas import calcular_valor

# misma semilla para que siempre salgan los mismos datos
random.seed(2026)

TARIFAS = [
    {"tipo": "carro", "valor_hora": 4000, "valor_fraccion": 1000,
     "tope_diario": 30000, "valor_mensualidad": 180000},
    {"tipo": "moto", "valor_hora": 1600, "valor_fraccion": 400,
     "tope_diario": 10000, "valor_mensualidad": 45000},
]

VEHICULOS = [
    ("KLM482", "carro", "Chevrolet Spark", "Gris", "Laura Méndez"),
    ("HTR915", "carro", "Renault Logan", "Blanco", "Carlos Ríos"),
    ("NBC307", "carro", "Mazda 3", "Rojo", "Andrea Pabón"),
    ("JPQ628", "carro", "Kia Picanto", "Azul", "Jorge Contreras"),
    ("UVW154", "carro", "Toyota Corolla", "Negro", "Diana Villamizar"),
    ("RST771", "carro", "Nissan Versa", "Plateado", "Miguel Ángel Suárez"),
    ("CDE240", "carro", "Hyundai Accent", "Blanco", "Paola Jaimes"),
    ("GHJ863", "carro", "Volkswagen Gol", "Gris", "Luis Fernando Peña"),
    ("WXY519", "carro", "Renault Duster", "Verde", "Sandra Ortega"),
    ("EFG392", "carro", "Chevrolet Onix", "Rojo", "Ricardo Gélvez"),
    ("FGH23K", "moto", "Yamaha FZ", "Negro", "Kevin Rolón"),
    ("BKT45E", "moto", "Honda CB 125", "Rojo", "Yuliana Duarte"),
    ("MPL78A", "moto", "AKT NKD 125", "Azul", "Brayan Carrillo"),
    ("QRS12C", "moto", "Bajaj Pulsar NS", "Blanco", "Natalia Quintero"),
    ("ZXC90F", "moto", "Suzuki GN 125", "Negro", "Óscar Mora"),
    ("LMN56B", "moto", "Yamaha XTZ", "Gris", "Camila Rangel"),
    ("TUV34D", "moto", "Honda XR 150", "Rojo", "Fabián Torres"),
    ("PQR67G", "moto", "AKT TT 200", "Verde", "Valentina Silva"),
    ("DFG81H", "moto", "Bajaj Boxer", "Azul", "Héctor Parada"),
    ("JKL29M", "moto", "Victory Bomber", "Negro", "Marcela Ibáñez"),
]


def crear_espacios():
    lista = []
    for numero in range(1, 51):
        if numero <= 15:
            tipo, zona = "carro", "A"
        elif numero <= 30:
            tipo, zona = "carro", "B"
        else:
            tipo, zona = "moto", "M"
        lista.append({"numero": numero, "tipo": tipo, "estado": "libre", "zona": zona})
    return lista


def duracion_aleatoria():
    r = random.random()
    if r < 0.65:
        return random.randint(10, 120)
    if r < 0.95:
        return random.randint(121, 480)
    return random.randint(481, 1600)


def main():
    db = obtener_db()
    ahora = datetime.now().replace(second=0, microsecond=0)

    # borra todo y lo vuelve a crear
    for nombre in ["vehiculos", "espacios", "registros", "tarifas", "mensualidades"]:
        db[nombre].drop()

    # indices
    db.vehiculos.create_index([("placa", ASCENDING)], unique=True)
    db.espacios.create_index([("numero", ASCENDING)], unique=True)
    db.registros.create_index([("placa", ASCENDING), ("estado", ASCENDING)])
    db.mensualidades.create_index([("placa", ASCENDING)])

    db.tarifas.insert_many(TARIFAS)
    db.espacios.insert_many(crear_espacios())
    tarifa = {t["tipo"]: t for t in TARIFAS}

    db.vehiculos.insert_many([
        {"placa": p, "tipo": t, "marca": m, "color": c, "propietario": dueño}
        for p, t, m, c, dueño in VEHICULOS
    ])

    # 2 mensualidades vigentes y 1 vencida
    hoy = ahora.replace(hour=0, minute=0)
    mensualidades = [
        ("KLM482", "carro", hoy - timedelta(days=10)),
        ("FGH23K", "moto", hoy - timedelta(days=5)),
        ("HTR915", "carro", hoy - timedelta(days=50)),
    ]
    for placa, tipo, inicio in mensualidades:
        db.mensualidades.insert_one({
            "placa": placa, "tipo": tipo, "fecha_inicio": inicio,
            "fecha_fin": inicio + timedelta(days=config.DIAS_MENSUALIDAD),
            "valor_pagado": tarifa[tipo]["valor_mensualidad"],
        })
    pases = list(db.mensualidades.find())

    def tenia_pase(placa, fecha):
        return any(p["placa"] == placa and p["fecha_inicio"] <= fecha <= p["fecha_fin"] for p in pases)

    # registros de los ultimos 45 dias
    pesos = [9, 6, 3, 4, 2, 2, 3, 2, 1, 2, 8, 5, 4, 3, 2, 2, 1, 2, 1, 1]
    horas_llegada = list(range(6, 21))
    pesos_hora = [2, 6, 8, 6, 4, 4, 6, 5, 4, 3, 4, 5, 4, 2, 1]
    historicos = []
    for dias_atras in range(45, -1, -1):
        dia = hoy - timedelta(days=dias_atras)
        for _ in range(random.randint(8, 16)):
            placa, tipo, *_ = random.choices(VEHICULOS, weights=pesos)[0]
            hora = random.choices(horas_llegada, weights=pesos_hora)[0]
            entrada = dia.replace(hour=hora, minute=random.randint(0, 59))
            minutos = duracion_aleatoria()
            salida = entrada + timedelta(minutes=minutos)
            if salida >= ahora:
                continue
            mensual = tenia_pase(placa, salida)
            valor = 0 if mensual else calcular_valor(minutos, tarifa[tipo])["valor"]
            historicos.append({
                "placa": placa, "tipo": tipo,
                "espacio": 0,
                "hora_entrada": entrada, "hora_salida": salida,
                "minutos": minutos, "valor": valor,
                "con_mensualidad": mensual, "estado": "finalizado",
            })
    for r in historicos:
        r["espacio"] = random.randint(1, 30) if r["tipo"] == "carro" else random.randint(31, 50)
    db.registros.insert_many(historicos)

    # vehiculos que quedan adentro
    dentro = ["KLM482", "NBC307", "JPQ628", "RST771", "GHJ863", "WXY519",
              "FGH23K", "BKT45E", "MPL78A", "LMN56B", "TUV34D"]
    siguiente = {"carro": 1, "moto": 31}
    for placa in dentro:
        tipo = next(v[1] for v in VEHICULOS if v[0] == placa)
        numero = siguiente[tipo]
        siguiente[tipo] += 1
        db.espacios.update_one({"numero": numero}, {"$set": {"estado": "ocupado"}})
        db.registros.insert_one({
            "placa": placa, "tipo": tipo, "espacio": numero,
            "hora_entrada": ahora - timedelta(minutes=random.randint(15, 300)),
            "hora_salida": None, "minutos": None, "valor": None,
            "con_mensualidad": False, "estado": "activo",
        })

    print("Base de datos 'parqueadero' cargada:")
    for nombre in ["espacios", "tarifas", "vehiculos", "mensualidades", "registros"]:
        print(f"  {nombre:<14} {db[nombre].count_documents({}):>5} documentos")
    print("Abra Compass, refresque y verá la base 'parqueadero'.")


if __name__ == "__main__":
    main()
