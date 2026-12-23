from pymongo import MongoClient
from pymongo.errors import PyMongoError

import config

# el cliente se crea una sola vez y se reutiliza
_cliente = None


def obtener_cliente():
    global _cliente
    if _cliente is None:
        _cliente = MongoClient(
            config.MONGO_URI,
            serverSelectionTimeoutMS=config.MONGO_TIMEOUT_MS,
        )
    return _cliente


def obtener_db():
    return obtener_cliente()[config.DB_NAME]


# ping para saber si mongo esta prendido
def verificar_conexion():
    try:
        obtener_cliente().admin.command("ping")
        return True
    except PyMongoError:
        return False
