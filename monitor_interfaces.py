"""Monitoreo automatizado de interfaces de red de TelcoData Global.

Captura el estado de cada interfaz (simulada), registra marcas de tiempo
estandarizadas, controla excepciones y exporta un resultado estructurado
(JSON y CSV) que sirve como evidencia de auditoría.
"""
import csv
import json
import logging
import os
import time
from datetime import datetime
from zoneinfo import ZoneInfo

ZONA = ZoneInfo("America/Santiago")
UMBRAL_LATENCIA_MS = 50.0  # supuesto de referencia; depende del SLA pactado
TOKEN_API = os.getenv("NET_API_TOKEN")  # nunca hardcodear credenciales

logging.Formatter.converter = lambda *args: datetime.now(ZONA).timetuple()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True,  # en Colab el logging ya viene configurado; force lo reemplaza
)
log = logging.getLogger("monitor")

# Infraestructura simulada (no se conecta a equipos reales)
INTERFACES = [
    {"equipo": "Router-Core-01", "interfaz": "Gi0/1", "estado": "up", "latencia_ms": 12.4},
    {"equipo": "Router-Core-01", "interfaz": "Gi0/2", "estado": "down", "latencia_ms": None},
    {"equipo": "Switch-Acceso-05", "interfaz": "Gi0/3", "estado": "up", "latencia_ms": 85.0},
    {"equipo": "Firewall-Border", "interfaz": "Gi0/4", "estado": "timeout", "latencia_ms": None},
    {"equipo": "Router-Edge-02", "interfaz": "Gi0/5", "estado": "up", "latencia_ms": 18.2},
]


def consultar_interfaz(datos: dict) -> dict:
    """Consulta el estado de una interfaz y devuelve un registro estructurado.

    Args:
        datos: diccionario con equipo, interfaz, estado y latencia simulados.

    Returns:
        Diccionario con marca de tiempo, estado, latencia y diagnóstico.

    Raises:
        TimeoutError: si el equipo no responde (estado simulado "timeout").
    """
    if datos["estado"] == "timeout":
        raise TimeoutError(f"Sin respuesta de {datos['equipo']}")
    estado = datos["estado"].lower()
    latencia = datos["latencia_ms"]
    if estado != "up":
        diagnostico = "CRITICO: interfaz fuera de servicio"
    elif latencia > UMBRAL_LATENCIA_MS:
        diagnostico = "ALERTA: latencia sobre el umbral"
    else:
        diagnostico = "OK"
    return {
        "timestamp": datetime.now(ZONA).isoformat(timespec="seconds"),
        "equipo": datos["equipo"],
        "interfaz": datos["interfaz"],
        "estado": estado.upper(),
        "latencia_ms": latencia,
        "diagnostico": diagnostico,
    }


def ejecutar_monitoreo(interfaces: list) -> list:
    """Recorre las interfaces, controla errores y registra la auditoría."""
    resultados = []
    inicio = time.perf_counter()
    log.info("Inicio de ciclo de monitoreo (%d interfaces)", len(interfaces))
    for item in interfaces:
        try:
            registro = consultar_interfaz(item)
            nivel = logging.INFO if registro["diagnostico"] == "OK" else logging.WARNING
            log.log(nivel, "%s %s -> %s", item["equipo"], item["interfaz"], registro["diagnostico"])
        except TimeoutError as error:
            log.error("Excepción controlada: %s", error)
            registro = {
                "timestamp": datetime.now(ZONA).isoformat(timespec="seconds"),
                "equipo": item["equipo"],
                "interfaz": item["interfaz"],
                "estado": "SIN RESPUESTA",
                "latencia_ms": None,
                "diagnostico": "ERROR: timeout controlado",
            }
        resultados.append(registro)
    duracion = time.perf_counter() - inicio
    log.info("Fin de ciclo: %d registros en %.4f s", len(resultados), duracion)
    return resultados


def exportar(resultados: list, base: str = "evidencia_monitoreo") -> None:
    """Exporta los resultados a JSON y CSV."""
    with open(f"{base}.json", "w", encoding="utf-8") as f:
        json.dump(resultados, f, ensure_ascii=False, indent=2)
    with open(f"{base}.csv", "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=resultados[0].keys())
        escritor.writeheader()
        escritor.writerows(resultados)


if __name__ == "__main__":
    datos = ejecutar_monitoreo(INTERFACES)
    exportar(datos)
    print(json.dumps(datos, ensure_ascii=False, indent=2))
