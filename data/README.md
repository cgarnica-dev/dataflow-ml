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
El hash del CSV puede variar por versiones de pandas/formato de escritura y los
finales de línea LF/CRLF. La validación de contenido se realiza además con las
pruebas de integridad del snapshot.

## Disponibilidad y procedencia

El snapshot de riesgo está versionado desde el commit
`a000a1b` en la rama del PR #8.

Los dos CSV de entrada permanecen fuera del repositorio.
Su acceso y distribución están sujetos a la confirmación
de las condiciones de uso de las fuentes.

## Fuentes y licencias

Fecha de verificación: 01/12/2026.

### Secretaría Nacional de Gestión de Riesgos (SNGR)

Fuentes oficiales:

- [Eventos históricos](https://sgrportal.gestionderiesgos.gob.ec/server/rest/services/Hosted/eventos_historicos/FeatureServer/0)
- [Incendios forestales 2025](https://sgrportal.gestionderiesgos.gob.ec/server/rest/services/Hosted/incendios_forestales_2025_shp/FeatureServer/0)

Se confirmó el acceso público a ambas capas mediante
ArcGIS REST Services.

El campo Copyright Text se encuentra vacío en ambos
servicios. No se identificó una licencia explícita de
redistribución.

Estado: permisos de redistribución pendientes de
confirmación institucional.

### Open-Meteo

- Fuente: https://open-meteo.com/
- Licencia de los datos: CC BY 4.0.
- Condiciones: https://open-meteo.com/en/license
- Licencia: https://creativecommons.org/licenses/by/4.0/

Los datos meteorológicos fueron procesados e integrados
por el equipo ForestGuard con registros de incendios
forestales.

Se deberá incluir la atribución a los proveedores
meteorológicos correspondientes.

## Consideraciones de publicación

El dataset combinado tiene finalidad académica y
experimental.

La licencia de Open-Meteo no resuelve por sí sola los
permisos correspondientes a los datos de la SNGR.

Pendientes:

- Confirmar las fechas exactas de extracción.
- Confirmar permisos de redistribución de la SNGR.
- Confirmar las atribuciones de los proveedores.
- Facilitar acceso autorizado a los CSV de entrada.
- Verificar la ausencia de información personal.
- Coordinar con el propietario del repositorio las
  condiciones de publicación del snapshot.

No agregar indiscriminadamente datos raw o procesados.
No utilizar `git add -f data/`.

El resultado demuestra integración de datos, no
validación predictiva ni aptitud para uso operativo.
