# Monitoreo automatizado de interfaces - TelcoData Global

Script en Python que captura el estado de interfaces de red (infraestructura simulada),
registra marcas de tiempo, controla excepciones y exporta evidencias en JSON y CSV.

- `monitor_interfaces.py`: script principal.
- `monitoreo_interfaces.ipynb`: cuaderno para ejecutar la prueba controlada en Google Colab.

Las credenciales se leen desde variables de entorno (`NET_API_TOKEN`); no se guardan en el código.
