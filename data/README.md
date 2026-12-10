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
7.283 positivos, 13 columnas. SHA-256 de la versión histórica almacenada en Git:
`f585afec53ee8d781febb361a706d72e3c35b90ab4fb39a69ade0ae3e1597b8d`.
El hash del CSV puede variar por versiones de pandas/formato de escritura y los
finales de línea LF/CRLF. La validación de contenido se realiza además con las
pruebas de integridad del snapshot.

## Disponibilidad y procedencia

Fecha de decisión: 08/12/2026.

El dataset histórico de riesgo fue incorporado originalmente mediante el commit `a000a1b` en la rama del PR #8.

Por decisión del Product Owner, el archivo `forestguard_dataset_riesgo_2022_2025.csv` se retira de la versión pública actual del repositorio mientras se documentan condiciones suficientes para su redistribución.

Se conserva su identificación, procedencia, esquema, dimensiones y hashes como evidencia de las validaciones realizadas.

Los cuatro datasets procesados fueron respaldados localmente por el Developer el 08/12/2026. Se verificó la igualdad de contenido entre cada archivo original y su copia de respaldo.

Los datos históricos permanecen disponibles para el desarrollo local, sujetos a las condiciones de uso correspondientes. Los datos sintéticos se utilizan exclusivamente para la validación técnica y no sustituyen los históricos destinados al entrenamiento y evaluación predictiva.

La carpeta `data/processed/` permanece excluida mediante `.gitignore`. No se deben forzar incorporaciones de archivos históricos al repositorio.

La retirada de la versión actual no elimina las copias presentes en commits anteriores. La exposición histórica, los permisos y la reproducción independiente con datos reales se gestionan mediante el [issue #11](https://github.com/cgarnica-dev/dataflow-ml/issues/11).

Esta decisión de publicación no constituye una determinación de ilegalidad de los datos utilizados.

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


**Estado de la solicitud: sin respuesta institucional.**

No se ha recibido respuesta a la solicitud de autorización de redistribución; por tanto, el equipo no cuenta con una autorización expresa confirmada.

El Product Owner aceptó mantener esta limitación documentada
y no redistribuir los datasets históricos mediante el repositorio.

Cada integrante deberá obtener los registros directamente
desde las fuentes oficiales mediante BD 01, conforme a las
condiciones de acceso y uso aplicables.

El seguimiento de la solicitud y de la reproducción independiente
se mantiene en el issue #11.


### Open-Meteo

- Fuente: https://open-meteo.com/
- Licencia de los datos: CC BY 4.0.
- Condiciones: https://open-meteo.com/en/license
- Licencia: https://creativecommons.org/licenses/by/4.0/

El servicio gratuito de la API está destinado a usos no
comerciales y está sujeto a sus límites de consulta.

Condiciones del servicio: https://open-meteo.com/en/terms

La reutilización de los datos requiere atribución conforme
a CC BY 4.0 e identificación de las modificaciones realizadas.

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

### Pendientes de seguimiento — issue #11

- Confirmar las fechas exactas de extracción.
- Documentar los permisos de redistribución de los datos de la SNGR.
- Conservar la evidencia de la solicitud institucional enviada.
- Confirmar las atribuciones de los proveedores meteorológicos.
- Definir mecanismos de acceso autorizado a los CSV históricos.
- Verificar la ausencia de información personal.
- Coordinar el tratamiento de la exposición histórica del CSV en commits anteriores.
- Completar la reproducción independiente de BD 04 → ML 06 con datos reales.

Responsable de coordinación: Scrum Master, con apoyo técnico del Developer.

Estos pendientes se gestionan en el [issue #11](https://github.com/cgarnica-dev/dataflow-ml/issues/11), sin bloquear el alcance alternativo aprobado para el issue #7.

No agregar indiscriminadamente datos raw o procesados.
No utilizar `git add -f data/`.

El resultado demuestra integración de datos, no
validación predictiva ni aptitud para uso operativo.
