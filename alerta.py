import json
import os
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

UMBRAL = 3.40
TEMA = os.environ["NTFY_TOPIC"]
ARCHIVO = "estado.json"

def consultar_dolar():
    url = "https://app.rextie.com/api/v1/fxrates/rate/?origin=home"

    solicitud = urllib.request.Request(url, data=b"{}", headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json", "Content-Type": "application/json"}, method="POST")

    with urllib.request.urlopen(solicitud, timeout=20) as respuesta:

        datos = json.load(respuesta)

    precio = float(datos["fx_rate_sell_without_promo"])

    fecha = datos["valid_until"]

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


def enviar_reporte_diario(precio, fecha):
    tema = os.environ["NTFY_TOPIC"]
    mensaje = f"REPORTE DIARIO REXTIE\nVenta USD/PEN: S/ {precio:.4f}\nUmbral: S/ {UMBRAL:.2f}\nVigencia: {fecha}"
    url = f"https://ntfy.sh/{tema}"
    solicitud = urllib.request.Request(url, data=mensaje.encode("utf-8"), method="POST")
    with urllib.request.urlopen(solicitud, timeout=20) as respuesta:
        print("Reporte diario enviado:", respuesta.status)


def ejecutar():
    precio, fecha = consultar_dolar()

    from zoneinfo import ZoneInfo
    ahora = datetime.now(ZoneInfo("America/Lima"))
    if os.environ.get("REPORTE_DIARIO") == "1":
        enviar_reporte_diario(precio, fecha)   
        return
    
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
