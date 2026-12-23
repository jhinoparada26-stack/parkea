import os
import secrets

# conexion a mongo local (puerto por defecto)
MONGO_URI = "mongodb://localhost:27017"

DB_NAME = "parqueadero"

# 3 segundos para no quedarse esperando si mongo no responde
MONGO_TIMEOUT_MS = 3000

# clave de la sesion: se toma de la variable de entorno PARKEA_SECRET_KEY;
# si no existe se genera una al azar cada vez que arranca la app
SECRET_KEY = os.environ.get("PARKEA_SECRET_KEY") or secrets.token_hex(32)

NOMBRE_APP = "Parkea"
LEMA_APP = "parquea sin vueltas"

TIPOS_VEHICULO = ["carro", "moto"]

# se cobra por fracciones de 15 min
MINUTOS_FRACCION = 15
MINUTOS_DIA = 1440

DIAS_MENSUALIDAD = 30
