# ForestGuard

## Pipeline de datos para entrenamiento de modelos de aprendizaje automático

Proyecto integrador de sexto semestre orientado a diseñar, implementar y validar un pipeline que obtenga datos ambientales desde APIs, realice procesos ETL en Google Colab, compare alternativas de procesamiento y entrene modelos de Machine Learning para estimar el nivel de riesgo de incendios forestales. Los resultados se presentarán mediante visualizaciones y un dashboard, junto con una evaluación de seguridad y una propuesta de valor de negocio.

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

### Reproducir el avance

Requisitos: Python 3 y las dependencias directas de [requirements.txt](requirements.txt).
Usar un entorno virtual separado y registrar las versiones instaladas al validar una entrega.
La integración se comprobó con Python 3.12 y 3.14; esto no implica que todos los notebooks completos se hayan ejecutado en ambas versiones.
Para reproducir los notebooks completos, se recomienda Google Colab; BD 01 requiere acceso a la API; BD 04 utiliza el archivo de clima local si está disponible y, en caso contrario, consulta Open-Meteo. BD 01/02/03 y ML 04/05 mantienen sus rutas
de Colab existentes (`/content/data/`).

1. Clonar el repositorio y seleccionar la rama o commit de trabajo. Desde la raíz, instalar las dependencias:
2. En Colab, ejecutar BD 01 y 02 en orden, o recuperar el CSV limpio original.
3. Ejecutar BD 04. Guarda el CSV de riesgo en la carpeta `data/processed/` del
   mismo directorio raíz que usa ML 06. Si se usan sesiones independientes,
   subir el CSV con su nombre exacto. Ambos notebooks aceptan
   `FORESTGUARD_ROOT` para especificar una raíz común; en Colab, la raíz predeterminada es `/content` para conectarlos con BD 02.
   Localmente, abrir los notebooks desde el repositorio.
4. Para reproducir el recorrido completo desde BD 02 sin nuevas consultas a la API,
   colocar estos archivos en `data/processed/`:
   - `incendios_forestales_2022_2025_limpio.csv`
   - `clima_cantones_2022-01-01_2025-08-18.csv` (archivo meteorológico previamente descargado).

```bash
# En Windows (Git Bash):
python -m venv .venv
source .venv/Scripts/activate
# En Linux/macOS, usar source .venv/bin/activate en su lugar.
python -m pip install -r requirements.txt
python -m pip check
python -m unittest discover -s tests -v
python tests/validate_cached_flow.py
```

Las pruebas unitarias incluyen controles sobre el snapshot publicado y pueden ejecutarse
con un clon del repositorio sin descargar los otros CSV. Para el recorrido completo
se requieren ambas entradas indicadas arriba; solicitar al equipo acceso autorizado
(ver [data/README.md](data/README.md)).

El último comando ejecuta las celdas existentes de BD 04 con clima local validado,
genera o reemplaza el CSV de riesgo, carga ese mismo resultado mediante ML 06 y
verifica su separación temporal. Conservar una copia del CSV anterior antes de
ejecutarlo. Si falta el archivo meteorológico, el script termina con error y no
intenta consultar la API. Las pruebas unitarias usan datos sintéticos únicamente
para comprobar las rutas. El flujo completo utiliza los CSV reales.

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

Los datos procesados no se versionan por defecto. Consultar [data/README.md](data/README.md)
antes de publicar un snapshot.
