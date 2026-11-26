# Verificación del proyecto

Fecha: 26 de noviembre de 2026.

- Python: 3.12.14.
- Flask: 3.1.3.
- pytest: 9.2.0.
- Ruff: 0.17.6.
- Sistema de comprobación: Linux.

## Comprobaciones completadas

`python -m pytest`: 44 pruebas superadas.

`python -m ruff check .`: sin incidencias.

`python run.py`: servidor de desarrollo iniciado en 127.0.0.1:5000 con debug desactivado.

El cliente de pruebas de Flask comprueba cifrado, descifrado, límites, errores, escape HTML y aislamiento de configuración. El núcleo se prueba con ambos alfabetos, claves positivas y negativas, ejemplos conocidos y cadenas Unicode.

## Alcance

No se completó la inspección visual en navegador. La instalación local de Chromium no estaba disponible y el navegador remoto no pudo conectarse al servidor local. No se ejecutó PyCharm dentro del entorno de preparación. Se incluyen una configuración de ejecución y pasos manuales para abrir y depurar el proyecto en ese IDE.

Las pruebas verifican el comportamiento definido; no certifican seguridad criptográfica ni compatibilidad con todos los equipos o versiones futuras.
