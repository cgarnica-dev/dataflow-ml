# ForestGuard

## Pipeline de datos para entrenamiento de modelos de aprendizaje automático

Proyecto integrador de sexto semestre orientado a diseñar, implementar y validar un pipeline que obtenga datos ambientales desde APIs, realice procesos ETL en Google Colab, compare alternativas de procesamiento y entrene modelos de Machine Learning para estimar el nivel de riesgo de incendios forestales. Los resultados se presentarán mediante visualizaciones y un dashboard, junto con una evaluación de seguridad y una propuesta de valor de negocio.

**Entregables del curso:** [forestguard-entregables](https://github.com/JoseVillasol/forestguard-entregables) (repositorio privado, acceso solo por invitación).

## Autores y roles Scrum

| Integrante | Rol | Responsabilidad |
| --- | --- | --- |
| Jose Villavicencio | Scrum Master | Facilitar Scrum, organizar seguimiento y resolver impedimentos. |
| Cesar Garnica | Product Owner | Definir visión, priorizar backlog y revisar criterios de aceptación. |
| Sebastian Haro | Equipo de Desarrollo | Diseñar, implementar, probar y documentar el pipeline. |

## Problema y objetivo

La preparación manual y fragmentada de datos dificulta reproducir análisis, comparar modelos y controlar riesgos en servicios externos. El objetivo es integrar adquisición, preparación, modelamiento y evaluación de seguridad en un flujo reproducible que apoye decisiones basadas en datos.

## Alcance del producto

- Consumo de al menos una API abierta y ETL en Google Colab.
- Limpieza, transformación, almacenamiento y validación de calidad.
- Implementación y comparación de al menos tres alternativas de procesamiento.
- Preparación de datos y comparación de al menos tres modelos de ML.
- Predicciones, métricas, visualizaciones y dashboard.
- Evaluación de APIs e infraestructura, matriz de riesgos y mitigaciones.
- Gestión Scrum, seguimiento de sprints y análisis de tecnologías y modelo de negocio.

Fuera del alcance: clústeres físicos, plataformas Big Data en producción, despliegue productivo de modelos, MLOps y pruebas avanzadas de penetración sobre sistemas reales.

## Estado actual: integración de módulos (issue #7)

El repositorio contiene notebooks de extracción, limpieza, análisis exploratorio,
construcción del dataset de riesgo y tres experimentos de ML. Los notebooks 04
(regresión de hectáreas) y 05 (clasificación de afectación) son complementarios;
ML 06 trabaja con la variable binaria `incendio` a nivel cantón-día.

### Flujo de archivos

| Módulo | Entrada | Salida |
| --- | --- | --- |
| Big Data 01 | APIs de eventos de la SNGR | `data/raw/incendios_2022_2024_raw.csv`, `data/raw/incendios_2025_raw.csv` |
| Big Data 02 | CSV anteriores | `data/processed/incendios_forestales_2022_2025_limpio.csv` |
| Big Data 03 | CSV limpio | Análisis exploratorio |
| Big Data 04 | CSV limpio y archivo meteorológico local o API histórica Open-Meteo | `data/processed/forestguard_dataset_riesgo_2022_2025.csv` |
| ML 06 | CSV de riesgo | Preparación temporal y evaluación experimental |


### Fuentes de datos y condiciones de uso

#### Secretaría Nacional de Gestión de Riesgos (SNGR)

Los registros históricos de incendios forestales se obtienen
mediante los servicios oficiales ArcGIS REST de la SNGR:

- [Eventos históricos](https://sgrportal.gestionderiesgos.gob.ec/server/rest/services/Hosted/eventos_historicos/FeatureServer/0).
- [Incendios forestales 2025](https://sgrportal.gestionderiesgos.gob.ec/server/rest/services/Hosted/incendios_forestales_2025_shp/FeatureServer/0).

En la revisión de fuentes del 01/12/2026 no se identificó
una licencia explícita de redistribución en las capas consultadas.
El acceso público no implica automáticamente autorización
para redistribuir los datos.

No se ha recibido respuesta a la solicitud de autorización de redistribución; por tanto, el equipo no cuenta con una autorización expresa confirmada.

Por decisión del Product Owner, los datasets históricos
no se redistribuyen mediante el repositorio público.

#### Open-Meteo

Los datos meteorológicos se obtienen mediante Open-Meteo.

- Fuente: https://open-meteo.com/
- Licencia de los datos: CC BY 4.0.
- Condiciones del servicio: https://open-meteo.com/en/terms
- Información de licencia y atribución: https://open-meteo.com/en/license
- Licencia CC BY 4.0: https://creativecommons.org/licenses/by/4.0/

La licencia permite reutilizar los datos con la atribución
correspondiente e identificación de las modificaciones realizadas.

El servicio gratuito de la API está destinado a usos no
comerciales y está sujeto a sus límites de consulta.
Un eventual uso comercial deberá cumplir las condiciones
del servicio correspondiente.

La licencia de Open-Meteo no resuelve los permisos de
redistribución de los registros procedentes de la SNGR.

#### Descarga individual y reproducibilidad

Cada integrante debe obtener los registros históricos directamente
desde las fuentes oficiales, conforme a sus condiciones de acceso
y uso, mediante el notebook:

[`01_extraccion_datos.ipynb`](notebooks/Big%20Data/01_extraccion_datos.ipynb).

El flujo de reproducción comprende:

1. BD 01: extracción de registros desde las fuentes oficiales.
2. BD 02: limpieza y transformación de los registros.
3. BD 03: análisis exploratorio.
4. BD 04: integración meteorológica y generación del dataset de riesgo.
5. ML 06: preparación temporal y desarrollo del modelo de riesgo.

Los archivos descargados y procesados se mantienen localmente
en `data/raw/` y `data/processed/`, excluidos mediante `.gitignore`.

Cada ejecución debe registrar la fecha de extracción, versión
del código, fuentes, hashes, dimensiones, resultados y errores.

Las diferencias respecto a los resultados históricos de referencia
deben documentarse, considerando posibles actualizaciones de las fuentes.

Consultar [data/README.md](data/README.md) y el
[issue #11](https://github.com/cgarnica-dev/dataflow-ml/issues/11)
para el seguimiento de permisos y reproducción independiente.


### Reproducir el avance

Requisitos: Python 3 y las dependencias directas de
[requirements.txt](requirements.txt). Utilizar un entorno virtual
separado y registrar las versiones instaladas al validar una entrega.

La integración se comprobó con Python 3.12 y 3.14; esto no implica que todos los notebooks completos se hayan ejecutado en ambas versiones.

#### Preparación del entorno

```bash
# Windows (Git Bash)
python -m venv .venv
source .venv/Scripts/activate

# Linux/macOS: source .venv/bin/activate

python -m pip install -r requirements.txt
python -m pip check
```

#### Modalidad 1: validación técnica con datos sintéticos

Disponible desde un clon limpio del repositorio, sin descargar
datasets históricos ni consultar APIs externas.

```bash
python -m unittest discover -s tests -v
python tests/test_synthetic_flow.py -v
```

La suite incluye pruebas automatizadas de extracción,
normalización geográfica, integridad meteorológica y
conexión entre los módulos de ForestGuard.
La validación del snapshot histórico es opcional cuando
no se dispone del archivo correspondiente.

Los datos sintéticos se generan temporalmente y se utilizan
exclusivamente para comprobar la integración técnica, sin sustituir
los datos reales destinados al desarrollo predictivo.

#### Modalidad 2: reproducción con datos históricos

Utilizar copias locales autorizadas de los datasets originales.

1. Ejecutar BD 01 y BD 02 en Colab, conforme a las condiciones
   de acceso de las fuentes, o recuperar el CSV limpio original.
2. Colocar los siguientes archivos en `data/processed/`:
   - `incendios_forestales_2022_2025_limpio.csv`
   - `clima_cantones_2022-01-01_2025-08-18.csv`
3. Ejecutar la validación integral:

```bash
python tests/validate_cached_flow.py
```

Este comando ejecuta las celdas de BD 04 con clima local validado,
genera o reemplaza el CSV de riesgo, carga el resultado mediante
ML 06 y verifica su separación temporal.

Conservar una copia del CSV anterior antes de ejecutarlo.
Si falta el archivo meteorológico, el script termina con error
y no intenta consultar la API.

BD 04 y ML 06 aceptan `FORESTGUARD_ROOT` para especificar una
raíz común. En Colab, la raíz predeterminada es `/content`.
Localmente, abrir los notebooks desde el repositorio.

Para ejecutar los notebooks completos se recomienda Google Colab.
BD 01 requiere acceso a la API y BD 04 puede consultar Open-Meteo
si no dispone de clima local.

BD 01 y BD 02 también admiten ejecución local mediante
FORESTGUARD_ROOT. BD 03 y ML 04/05 mantienen las rutas
de Colab de esta versión.

Si se utilizan sesiones independientes, transferir el CSV de
riesgo autorizado conservando su nombre exacto.

Cuando se dispone del dataset histórico de referencia en la
ruta esperada, la suite también verifica su integridad.

Por decisión del Product Owner del 08/12/2026, el CSV histórico
se retira de la versión pública actual del repositorio mientras
se documentan las condiciones de redistribución.

El seguimiento de permisos y reproducción independiente con
datos reales se gestiona en el
[issue #11](https://github.com/cgarnica-dev/dataflow-ml/issues/11).

Consultar [data/README.md](data/README.md).

### Validación y limitaciones

El dataset anterior abarcaba 60 cantones y 79.560 registros, con 2.306
observaciones positivas. Con el archivo limpio de BD 02 recuperado (12.021
eventos) y el clima previamente descargado (273.156 filas), se reprodujo el
calendario completo de 206 cantones: 273.156 registros, 13 columnas,
7.283 observaciones positivas, 0 duplicados cantón-día y 100% de cobertura
meteorológica dentro del calendario analizado.

ML 06 cargó el archivo generado y separó 225.776 filas de 2022–2024 para
entrenamiento y 47.380 filas de 2025 para prueba. El modelo no se entrenó
en esta validación de integración. El alcance no cubre una consulta nueva
a Open-Meteo ni prueba el desempeño predictivo. Persisten limitaciones de
subregistro, representación geográfica, balance de clases y disponibilidad
de variables meteorológicas al momento de una predicción. El modelo no está
validado para decisiones operativas.

### Validación reproducible con datos sintéticos

Para comprobar la integración BD 04 → ML 06 sin depender
de los datasets históricos ni consultar APIs externas:

```bash
python tests/test_synthetic_flow.py -v
```

La prueba genera datos ficticios en un directorio temporal,
ejecuta la integración meteorológica, guarda el dataset
resultante y verifica su carga y separación temporal en
Machine Learning.

No modifica los datasets originales ni realiza entrenamiento
o evaluación del rendimiento predictivo.

### Definition of Ready

Historia con usuario y beneficio claros, criterios verificables, prioridad y dependencias definidas, fuente de datos evaluada y tarea suficientemente pequeña para el sprint.

### Definition of Done

Criterios satisfechos, ejecución reproducible validada, revisión de otro integrante, documentación actualizada, ausencia de secretos y cambios publicados en GitHub mediante commit y push. Para Sprint 0 también se exige un commit y un push local real de cada integrante.

## Organización

```text
docs/          alcance, backlog y acuerdos
notebooks/     notebooks Big Data y Machine Learning
src/           espacio para componentes reutilizables
tests/         pruebas de conexión y validación de entrada
data/          instrucciones de manejo de datos
evidencias/    registro de aportes y capturas
```

## Colaboración

La rama `main` se conserva como referencia y `develop` como rama de integración.
Crear features desde `develop`, abrir PR hacia `develop`, vincular el issue
y su tarjeta correspondiente, y solicitar revisión de otro integrante
antes de integrar. Consultar [CONTRIBUTING.md](CONTRIBUTING.md).
La integración BD 04 → ML 06 se sigue en [issue #7](https://github.com/cgarnica-dev/dataflow-ml/issues/7),
[PR #8](https://github.com/cgarnica-dev/dataflow-ml/pull/8) y [validación técnica](docs/validacion-issue-7.md). La integración posterior a `main` se coordina con el equipo.
Cada integrante registra sus propios aportes reales.

Los datos históricos y procesados no se distribuyen en la versión pública actual del repositorio. Se mantienen localmente bajo las condiciones de acceso y uso correspondientes.

Consultar [data/README.md](data/README.md) y el [issue #11](https://github.com/cgarnica-dev/dataflow-ml/issues/11) antes de compartir o publicar datasets.

La retirada del archivo histórico no modifica el objetivo predictivo de ForestGuard ni sustituye los datos reales por datos sintéticos para el entrenamiento del modelo.


## Validación y reproducción de datos históricos — Issue #11

- [Resultados de validación técnica](docs/validacion-issue-11.md).
- [Procedimiento de reproducción](docs/reproduccion-datos-historicos.md).
- [Seguimiento del issue #11](https://github.com/cgarnica-dev/dataflow-ml/issues/11).

### Mejoras permanentes del procedimiento histórico

Se incorporaron directamente en los notebooks BD 01,
BD 02 y BD 04 las mejoras de paginación, normalización
geográfica, ejecución local e integridad meteorológica.

La validación del Developer obtuvo 27 pruebas aprobadas
y reprodujo las 273.156 observaciones del dataset
histórico de riesgo con igualdad byte a byte.

El procedimiento requiere un directorio independiente
para preservar los archivos originales.

La reproducción independiente del Scrum Master y la
aceptación del Product Owner permanecen pendientes.
