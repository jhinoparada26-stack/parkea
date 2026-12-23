import re

import config

# carro ABC123, moto ABC12D
PATRONES_PLACA = {
    "carro": re.compile(r"^[A-Z]{3}[0-9]{3}$"),
    "moto": re.compile(r"^[A-Z]{3}[0-9]{2}[A-Z]$"),
}

EJEMPLOS_PLACA = {"carro": "ABC123", "moto": "ABC12D"}


# errores que se le muestran al usuario (placa mala, sin cupo, etc)
class ErrorNegocio(Exception):
    pass


# mayusculas y sin espacios ni guiones
def normalizar_placa(placa):
    if placa is None:
        return ""
    return placa.strip().upper().replace(" ", "").replace("-", "")


def validar_tipo(tipo):
    tipo = (tipo or "").strip().lower()
    if tipo not in config.TIPOS_VEHICULO:
        raise ErrorNegocio("Tipo de vehículo no válido. Elija carro o moto.")
    return tipo


def validar_placa(placa, tipo):
    tipo = validar_tipo(tipo)
    placa = normalizar_placa(placa)

    if not placa:
        raise ErrorNegocio("Debe escribir la placa.")

    if not PATRONES_PLACA[tipo].match(placa):
        raise ErrorNegocio(
            f"Placa inválida: '{placa}' no tiene formato de {tipo}. "
            f"Ejemplo correcto: {EJEMPLOS_PLACA[tipo]}."
        )
    return placa
