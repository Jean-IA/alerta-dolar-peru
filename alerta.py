import json
import os
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

UMBRAL = 3.40
TEMA = os.environ["NTFY_TOPIC"]
ARCHIVO = "estado.json"

def consultar_dolar():
    url = "https://open.er-api.com/v6/latest/USD"

    with urllib.request.urlopen(url, timeout=20) as respuesta:
        datos = json.load(respuesta)

    if datos.get("result") != "success":
        raise ValueError("La API no devolvió una respuesta válida")

    precio = float(datos["rates"]["PEN"])

    fecha = datetime.fromtimestamp(
        datos["time_last_update_unix"],
        tz=ZoneInfo("America/Lima")
    ).strftime("%Y-%m-%d %H:%M")

    return precio, fecha

def enviar_alerta(precio, fecha):
    mensaje = (
        f"ALERTA DOLAR\n"
        f"USD/PEN: S/ {precio:.4f}\n"
        f"Umbral: S/ {UMBRAL:.2f}\n"
        f"Fecha del dato: {fecha}\n"
        f"Fuente: Frankfurter (referencial)"
    )

    solicitud = urllib.request.Request(
        f"https://ntfy.sh/{TEMA}",
        data=mensaje.encode("utf-8"),
        method="POST"
    )

    urllib.request.urlopen(solicitud, timeout=20).close()

def ejecutar():
    precio, fecha = consultar_dolar()

    try:
        with open(ARCHIVO, encoding="utf-8") as archivo:
            estado = json.load(archivo)
    except (FileNotFoundError, ValueError):
        estado = {}

    debajo = precio < UMBRAL

    if debajo and not estado.get("debajo", False):
        enviar_alerta(precio, fecha)

    with open(ARCHIVO, "w", encoding="utf-8") as archivo:
        json.dump({"debajo": debajo}, archivo)

    print(f"USD/PEN: {precio:.4f} | Fecha: {fecha}")

if __name__ == "__main__":
    ejecutar()
