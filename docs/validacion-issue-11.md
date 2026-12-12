# Validación técnica y gestión de datos históricos — Issue #11

## 1. Identificación

- Proyecto: ForestGuard.

- Issue: #11.

- Rama: `feature/issue-11-validacion-datos-historicos`.

- Commit base: `a85ec21`.

- Fecha de revisión: 10/12/2026.

- Responsable de coordinación: Scrum Master.

- Apoyo técnico: Developer.

- Responsable de aceptación: Product Owner.

## 2. Estado de los permisos

No se ha recibido respuesta a la solicitud de autorización de redistribución; por tanto, el equipo no cuenta con una autorización expresa confirmada.

El Product Owner aceptó documentar esta limitación y mantener

los datasets históricos fuera de la versión pública actual

del repositorio.

La evidencia de la solicitud institucional se conserva

de manera privada.

Las fuentes, licencias y condiciones de uso se encuentran

documentadas en README.md y data/README.md.

## 3. Integridad de los datasets históricos

Se verificó la igualdad de contenido entre los cuatro

archivos originales y sus respectivos respaldos mediante

el comando `cmp`.

Resultado: cuatro comprobaciones satisfactorias.

### Hashes SHA-256

| Archivo | SHA-256 |
| --- | --- |
| clima_cantones_2022-01-01_2025-08-18.csv | a19b05cc0f67b87ff2ddee68550798bda6238816a2e743f9135e50505822d23c |
| forestguard_dataset_riesgo_2022_2025.csv | f24bf47578709d98e623234a106a503056a905b46de52949793a39122098c786 |
| forestguard_dataset_riesgo_anterior.csv | 6e8e25ac91ccd6bceb753f5f5c798848c7498985d322cbd8fcb80f234f87b993 |
| incendios_forestales_2022_2025_limpio.csv | 055f9899128a1fca8d3117b04b693944f30afe4e4896e9fa4f983325ea7ef01a |

El hash del dataset de riesgo corresponde al archivo local.

El hash de la versión histórica almacenada en Git permanece

documentado en data/README.md.

## 4. Auditoría del historial de Git

### Commits identificados

| Commit | Acción |
| --- | --- |
| `a000a1b` | Incorporación del dataset histórico |
| `fba13b4` | Retirada del CSV del control de versiones |
| `0df52b4` | Integración de develop en la rama del issue #7 |
| `a85ec21` | Integración del PR #8 en develop |

### Referencias con exposición histórica

| Referencia | CSV actual | Historial |
| --- | --- | --- |
| develop | Ausente | Presente |
| feature/issue-11-validacion-datos-historicos | Ausente | Presente |
| feature/issue-7-integracion-datasets | Ausente | Presente |
| origin/develop | Ausente | Presente |
| origin/feature/issue-7-integracion-datasets | Ausente | Presente |

Se comprobaron las referencias locales, remotas disponibles

localmente y etiquetas mediante `git for-each-ref`

y `git cat-file`.

No se identificó el CSV en las versiones actuales

de las referencias consultadas.

### Limitaciones de la auditoría

La retirada del archivo no elimina su contenido de los

commits anteriores.

La auditoría no permite garantizar la ausencia de copias

en forks, clones externos, referencias de pull requests

no descargadas o sistemas de almacenamiento externos.

### Propuesta de tratamiento

- Mantener excluidos los datos históricos mediante `.gitignore`.

- No volver a publicar los datasets.

- Conservar los hashes y la procedencia como evidencia.

- Documentar la exposición histórica.

- Someter al propietario del repositorio cualquier decisión

  relacionada con la reescritura del historial.

- No realizar operaciones destructivas sin autorización.

## 5. Reproducción con datos reales

Se identificaron las fuentes oficiales utilizadas por

el notebook Big Data 01 y los scripts de validación

existentes:

- tests/validate_cached_flow.py

- tests/validate_prepared_dataset.py

El procedimiento contempla la descarga individual

desde las fuentes oficiales, limpieza, integración

meteorológica y preparación temporal en ML 06.

### Comprobación de disponibilidad de fuentes

Fecha de comprobación: 10/12/2026.

| Fuente | Respuesta HTTP |
| --- | --- |
| SNGR - Eventos históricos | 200 |
| SNGR - Incendios forestales 2025 | 200 |

Ambas fuentes respondieron satisfactoriamente a las
solicitudes HTTP de consulta de metadatos.

La disponibilidad técnica no constituye una autorización
de redistribución ni acredita por sí sola la integridad
de una extracción completa.

### Revisión técnica del notebook BD 01

El notebook implementa consultas paginadas mediante
ArcGIS REST, filtros temporales, identificación de
incendios forestales, manejo de errores HTTP y
exportación de archivos CSV.

Se identificaron aspectos de verificación relacionados
con los límites de registros del servidor, el ordenamiento
de la paginación y la comparación con los conteos oficiales.

El notebook utiliza rutas propias de Google Colab.
La ejecución local deberá realizarse en un entorno
aislado para preservar los archivos históricos existentes.

### Nueva extracción de datos reales — BD 01

Fecha: 10/12/2026, 11:03 (UTC-5).

Entorno de ejecución:

- Commit base: `a85ec21`.
- Python: 3.14.5.
- Pandas: 3.1.1.
- Requests: 2.34.2.
- Entorno de datos aislado: `forestguard-data-validation`.

Se ejecutaron las celdas del notebook BD 01 con una adaptación
temporal de rutas y una función de extracción reforzada mediante
ordenamiento por Object ID, paginación y comprobación de conteos.

| Indicador | Histórico 2022-2024 | Incendios 2025 |
| --- | ---: | ---: |
| Registros disponibles en la fuente | 25.324 | 435 |
| Registros descargados antes del filtro | 25.324 | 435 |
| Registros de incendios forestales | 11.592 | 435 |
| Columnas | 80 | 78 |
| Object ID duplicados | 0 | 0 |
| Errores reportados | 0 | 0 |

Total de registros antes de la limpieza: 12.027.

### Hashes de la nueva extracción

| Archivo | SHA-256 |
| --- | --- |
| incendios_2022_2024_raw.csv | f9e598062314ae2f6bb8122fe5e9e80f3cff6ffb7dc9634e835fad7e5e6ddc1e |
| incendios_2025_raw.csv | 7ed4c08d8836fe84e5ab0cd1158c61e7145c104b5997fd6e1ac7424198469155 |

Se verificó la coincidencia entre los conteos oficiales
y los registros descargados.

Los cuatro datasets históricos originales conservaron sus
hashes SHA-256.

No se incorporaron archivos CSV al control de versiones.

Evidencia local: `logs/01_extraccion.log`.

La extracción se realizó desde las fuentes oficiales.
Esto no constituye una autorización de redistribución.

### Limpieza y transformación de datos reales — BD 02

Fecha: 10/12/2026, 11:09 (UTC-5).

- Commit base: `a85ec21`.
- Python: 3.14.5.
- Pandas: 3.1.1.
- NumPy: 2.5.5.

Se ejecutaron las celdas del notebook BD 02 utilizando
un directorio independiente y adaptaciones temporales
de rutas para la ejecución local.

| Indicador | Resultado |
| --- | ---: |
| Registros antes de la limpieza | 12.027 |
| Registros después de la limpieza | 12.021 |
| Duplicados eliminados | 6 |
| Duplicados finales | 0 |
| Valores faltantes reconocidos | 0 |
| Columnas finales | 17 |
| Combinaciones provincia-cantón | 268 |
| Registros sobre el límite superior IQR | 1.490 |

### Distribución anual

| Año | Registros |
| --- | ---: |
| 2022 | 1.865 |
| 2023 | 3.887 |
| 2024 | 5.834 |
| 2025 | 435 |
| Total | 12.021 |

SHA-256 del nuevo dataset limpio:

`711f92dcebc9b8200bfa6e288b047a160619492fa6fd254ef2c2726d22320768`

### Comparación con el dataset histórico

Se comparó el dataset histórico con el generado mediante
la nueva extracción y limpieza.

| Indicador | Histórico | Nueva extracción |
| --- | ---: | ---: |
| Registros | 12.021 | 12.021 |
| Columnas | 19 | 17 |
| Combinaciones provincia-cantón | 206 | 268 |
| Registros de 2022 | 1.865 | 1.865 |
| Registros de 2023 | 3.887 | 3.887 |
| Registros de 2024 | 5.834 | 5.834 |
| Registros de 2025 | 435 | 435 |

Las columnas adicionales del dataset histórico son
`fecha_evento` y `coordenadas_validas`. Ninguna es
obligatoria para el esquema de entrada de BD 04.

Se identificaron diferencias de representación textual
en los nombres de provincias y cantones.

La comparación del contenido de las 17 columnas comunes
no produjo una coincidencia completa.

Se requiere validar la normalización geográfica antes
de reutilizar los datos meteorológicos históricos.

### Equivalencia de alternativas de procesamiento

Se verificaron los conteos obtenidos mediante el ciclo
tradicional, value_counts() y groupby().

Las tres comparaciones mediante diccionarios fueron
satisfactorias, con un total de 12.021 registros en
cada alternativa.

La comparación original mediante Series.equals()
devolvió False, aunque los conteos por provincia
resultaron equivalentes.

Evidencia local: logs/03_comparacion.log.

### Validación de la normalización geográfica

Se aplicó una normalización diagnóstica mediante Unicode
NFKC, eliminación de espacios redundantes y comparación
insensible a mayúsculas y minúsculas.

No se eliminaron tildes ni se modificaron los archivos
históricos originales.

| Indicador | Resultado |
| --- | --- |
| Combinaciones geográficas antes de normalizar | 268 |
| Combinaciones geográficas después de normalizar | 206 |
| Coincidencia de claves geográficas históricas | 100 % |
| Conteos por ubicación | Idénticos |
| Diferencia máxima de latitud mediana | 0,0 |
| Diferencia máxima de longitud mediana | 0,0 |
| Fechas inválidas | 0 |
| Observaciones positivas cantón-día | 7.283 |
| Conteos históricos por cantón-día | Idénticos |

Las diferencias geográficas identificadas corresponden
a variantes de representación textual de provincias
y cantones.

La normalización permitió recuperar las 206 combinaciones
geográficas del dataset histórico y comprobar la equivalencia
de los conteos de eventos por cantón-día.

Estos resultados respaldan la posibilidad de reutilizar
el archivo meteorológico histórico, previa validación
de sus claves, fechas, coordenadas e integridad.

La equivalencia de estas variables no demuestra la
igualdad completa de todas las columnas de los datasets.

Evidencia local: logs/04_normalizacion.log.

### Preparación de entradas para BD 04

Se normalizaron los nombres de provincias y cantones
de la nueva extracción mediante una correspondencia
unívoca con las claves geográficas históricas.

Se conservaron los 12.021 registros y las 206
combinaciones provincia-cantón.

El archivo de la nueva extracción sin normalizar
se conservó como respaldo dentro del entorno aislado.

Se reutilizó el archivo meteorológico histórico,
previa comprobación de su hash SHA-256.

| Archivo | SHA-256 |
| --- | --- |
| CSV limpio sin normalizar | 711f92dcebc9b8200bfa6e288b047a160619492fa6fd254ef2c2726d22320768 |
| CSV limpio normalizado | 5265c1cb88a48e7f958ca7fcfe718d278c2f5d3687c5d26b3cbbed44ad565167 |
| Clima histórico reutilizado | a19b05cc0f67b87ff2ddee68550798bda6238816a2e743f9135e50505822d23c |

Evidencia local: logs/05_preparacion.log.

### Reproducción del flujo BD 04 → ML 06

Fecha: 10/12/2026, 11:23 (UTC-5).

- Commit base: `a85ec21`.
- Python: 3.14.5.
- Pandas: 3.1.1.
- Entorno aislado: `forestguard-data-validation`.
- Modalidad: nueva extracción SNGR y reutilización
  de clima histórico verificado.

Se ejecutaron las celdas correspondientes a la
construcción del calendario cantón-día, integración
meteorológica, generación del dataset de riesgo,
carga en ML 06 y separación temporal.

| Indicador | Histórico | Regenerado |
| --- | ---: | ---: |
| Registros de entrada BD 02 | 12.021 | 12.021 |
| Cantones | 206 | 206 |
| Registros de riesgo | 273.156 | 273.156 |
| Columnas | 13 | 13 |
| Observaciones positivas | 7.283 | 7.283 |
| Duplicados cantón-día | 0 | 0 |
| Cobertura meteorológica | 100 % | 100 % |
| Registros de entrenamiento | 225.776 | 225.776 |
| Registros de prueba | 47.380 | 47.380 |
| Positivos de entrenamiento | 6.956 | 6.956 |
| Positivos de prueba | 327 | 327 |

Periodo reproducido: 01/01/2022–18/08/2025.

SHA-256 del dataset de riesgo regenerado:

`f24bf47578709d98e623234a106a503056a905b46de52949793a39122098c786`

El hash coincide exactamente con el archivo histórico
local de referencia.

El comando `cmp` confirmó la igualdad byte a byte entre el dataset histórico local y el regenerado.

La integración meteorológica superó las comprobaciones
de esquema, claves, cobertura y coordenadas.

Los cuatro datasets históricos originales conservaron
sus hashes SHA-256.

Evidencia local: logs/06_integracion.log.

### Conclusión de la validación del Developer

Se reprodujo satisfactoriamente el flujo de preparación
de datos reales desde una nueva extracción de la SNGR,
utilizando el archivo meteorológico histórico validado.

El dataset de riesgo generado coincide con la referencia
histórica local en dimensiones, distribución temporal,
observaciones positivas y hash SHA-256.

### Limitaciones y mejoras identificadas

- No se realizó una nueva descarga meteorológica
  desde Open-Meteo.
- La paginación reforzada de BD 01 se ejecutó
  mediante una adaptación temporal.
- La normalización geográfica utilizó las claves
  históricas como referencia.
- Las adaptaciones todavía no forman parte permanente
  de los notebooks versionados.
- No se entrenó ni evaluó el rendimiento del modelo.
- La autorización expresa de redistribución de la SNGR
  continúa sin confirmarse.
- La reproducción independiente del Scrum Master
  permanece pendiente.

No se publicaron datasets históricos ni archivos
de la nueva extracción en GitHub.

### Estado de las comprobaciones

| Actividad | Estado |
| --- | --- |
| Identificación de fuentes | Realizada |
| Integridad de archivos locales | Verificada |
| Nueva extracción desde la SNGR | Realizada |
| Limpieza y transformación BD 02 | Realizada |
| Normalización geográfica | Verificada |
| Integración meteorológica con clima histórico | Realizada |
| Regeneración local del dataset de riesgo | Realizada |
| Validación de entrada ML 06 | Realizada |
| Comparación con resultados históricos | Satisfactoria |
| Nueva descarga desde Open-Meteo | No realizada |
| Incorporación permanente de mejoras | Pendiente |
| Reproducción independiente del Scrum Master | Pendiente |
| Aceptación del Product Owner | Pendiente |

## 6. Limitaciones

La validación de integración no acredita por sí sola

el rendimiento predictivo, la calibración del modelo

ni su aptitud para decisiones operativas.

Los datos sintéticos no sustituyen los registros reales

utilizados para el desarrollo predictivo de ForestGuard.

## 7. Revisión y aceptación

Pendiente de revisión por el Scrum Master y aceptación

del Product Owner.

Seguimiento:

https://github.com/cgarnica-dev/dataflow-ml/issues/11

## 8. Incorporacion permanente de mejoras tecnicas

Fecha: 10/12/2026.
Rama: `fix/issue-11-paginacion-normalizacion`.
Commit base: `263ae07`.
Developer: Raul Sebastian Haro Briceno (@RauwSebHa).

### Cambios implementados

- BD 01: consulta de metadatos, limites del servidor,
  ordenamiento por Object ID, paginacion y verificacion
  de conteos antes y despues de la extraccion.
- BD 01 y BD 02: rutas configurables mediante
  FORESTGUARD_ROOT y ejecucion local.
- BD 02: normalizacion geografica mediante Unicode NFKC,
  eliminacion de espacios redundantes, casefold() y title(),
  conservando las tildes.
- BD 04: validacion de cobertura meteorologica,
  cardinalidad, duplicados y valores no finitos.
- Script de reproduccion: uso obligatorio de un directorio
  independiente del repositorio.

### Resultados de la validacion

| Indicador | Resultado |
| --- | ---: |
| Registros historicos antes del filtro | 25.324 |
| Incendios 2022-2024 | 11.592 |
| Incendios 2025 | 435 |
| Registros integrados | 12.027 |
| Registros limpios | 12.021 |
| Duplicados finales en BD 02 | 0 |
| Pares geograficos antes de normalizar | 268 |
| Pares geograficos normalizados | 206 |
| Observaciones de riesgo | 273.156 |
| Observaciones positivas | 7.283 |
| Duplicados canton-dia | 0 |
| Cobertura meteorologica | 100 % |
| Pruebas automatizadas aprobadas | 27/27 |
| Datasets originales preservados | 4/4 |

Periodo reproducido: 01/01/2022 al 18/08/2025.

SHA-256 del dataset de riesgo regenerado:

`f24bf47578709d98e623234a106a503056a905b46de52949793a39122098c786`

Se confirmo la igualdad byte a byte con el dataset
historico local mediante cmp.

La normalizacion reprodujo exactamente las categorias
geograficas historicas sin utilizar el dataset anterior
como catalogo de nombres.

### Pruebas automatizadas

- Cinco pruebas originales.
- Ocho pruebas de extraccion y paginacion.
- Ocho pruebas de normalizacion geografica.
- Seis pruebas de integridad meteorologica.

Las 27 pruebas fueron aprobadas sin errores.
Los notebooks no contienen salidas de ejecucion.

### Limitaciones vigentes

- Se reutilizo el clima historico previamente validado.
- La coincidencia exacta corresponde al dataset de riesgo,
  no a todas las columnas del dataset limpio de incendios.
- Las 206 categorias son combinaciones textuales de
  provincia y canton, no una certificacion territorial.
- No se incorporaron datos de 2026.
- No se entrenaron nuevamente los modelos.
- No se ha recibido respuesta a la solicitud de autorización de redistribución; por tanto, el equipo no cuenta con una autorización expresa confirmada.
- La exposicion historica en Git permanece documentada.
- La reproduccion independiente de Jose y la aceptacion
  del Product Owner permanecen pendientes.

Las mejoras tecnicas han sido implementadas y validadas
localmente por el Developer, pendientes de revision e
integracion a develop.
