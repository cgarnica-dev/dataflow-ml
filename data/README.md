# Manejo de datos

Documentar fuente, permisos de uso, esquema y fecha de extracción. Los datos descargados y procesados no se subirán por defecto a Git. No almacenar información personal ni credenciales en el repositorio.

## Contrato de archivos para issue #7

Ubicación local: `data/processed/` (excluida de Git por defecto).

- `incendios_forestales_2022_2025_limpio.csv`: salida original de BD 02;
  debe contener al menos año, mes, dia, provincia, canton, latitud, longitud.
- `forestguard_dataset_riesgo_2022_2025.csv`: entrada de ML 06;
  contiene las 13 columnas del dataset cantón-día, incluyendo clima e incendio.

- `clima_cantones_2022-01-01_2025-08-18.csv`: archivo meteorológico previamente
  descargado; contiene claves provincia, canton, time, cuatro variables de clima
  y coordenadas de consulta. BD 04 verifica esquema, claves, cobertura y
  coordenadas frente al calendario antes de reutilizarlo.

Entradas verificadas (SHA-256):
- CSV limpio BD 02: `055f9899128a1fca8d3117b04b693944f30afe4e4896e9fa4f983325ea7ef01a`.
- CSV meteorológico: `a19b05cc0f67b87ff2ddee68550798bda6238816a2e743f9135e50505822d23c`.

Salida regenerada: 273.156 filas, 206 cantones, 2022-01-01 a 2025-08-18,
7.283 positivos, 13 columnas. SHA-256 de la ejecución de referencia:
`f585afec53ee8d781febb361a706d72e3c35b90ab4fb39a69ade0ae3e1597b8d`.
El hash del CSV puede variar por versiones de pandas/formato de escritura.

Fuentes previstas por los notebooks: SNGR y archivo histórico Open-Meteo.
La fecha exacta de extracción y los permisos de redistribución deben
confirmarse con el equipo. El resultado demuestra integración de los datos
disponibles, no validación predictiva ni consulta nueva a las APIs.

Una vez confirmados procedencia, permisos y ausencia de información personal,
el equipo puede autorizar agregar **solo** el snapshot preparado; no agregar
todos los datos raw o procesados. No usar `git add -f data/`.
