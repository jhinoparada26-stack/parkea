# ParKea

Sistema de gestión de parqueadero hecho para Base de Datos II en la Universidad de Pamplona.

Aplicación web en Flask con MongoDB para llevar el control de un parqueadero de carros y motos: entradas y salidas, espacios, tarifas por fracción de 15 minutos con tope diario, clientes, mensualidades, historial, recibos y reportes con gráficas.

## Tecnologías

- Python 3, Flask y PyMongo
- MongoDB (local) y MongoDB Compass para ver los datos
- Bootstrap, Bootstrap Icons y Chart.js incluidos en `static/`, así que funciona sin internet

## Estructura

- `app.py`: rutas de la aplicación
- `config.py` y `db.py`: configuración y conexión a MongoDB
- `services/`: lógica de registros, espacios, tarifas, clientes, mensualidades, reportes y validaciones
- `templates/` y `static/`: vistas, estilos y scripts
- `seed.py`: carga datos de prueba
- `mongodb/`: script de la base (`parqueadero.js`) y consultas (`consultas.js`) para mongosh o Compass
- `docs/`: documento de descripción, algoritmo en pseudocódigo, diagramas de flujo, diseño de la base en MongoDB y evidencias del funcionamiento

## Cómo correrlo

1. Tener MongoDB Community Server encendido en `mongodb://localhost:27017`.
2. Crear y activar un entorno virtual:
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
3. Instalar dependencias:
   ```
   pip install -r requirements.txt
   ```
4. Cargar los datos de prueba (borra y vuelve a crear la base `parqueadero`):
   ```
   python seed.py
   ```
5. Iniciar la app y abrir http://127.0.0.1:5000:
   ```
   python app.py
   ```

Opcional: para que la clave de sesión de Flask no cambie cada vez que se reinicia la app, definir la variable de entorno `PARKEA_SECRET_KEY` (en Windows: `set PARKEA_SECRET_KEY=una-clave-larga`). Si no se define, la app genera una al azar al arrancar.

Más detalles en `INSTALACION.txt`.
