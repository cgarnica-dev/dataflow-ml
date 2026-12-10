# Validación técnica — issue #7

- Base: `c3f345d691f6fa325a917351474b20990b77f37c` (develop).
- Rama: `feature/issue-7-integracion-datasets`.
- Seguimiento: [issue #6](https://github.com/cgarnica-dev/dataflow-ml/issues/6) y [tarjeta de integración](https://trello.com/c/ngYvnOqP/21-integraci%C3%B3n-de-m%C3%B3dulos-big-data-y-machine-learning).
- Issue: [#7](https://github.com/cgarnica-dev/dataflow-ml/issues/7).
- PR: [#8](https://github.com/cgarnica-dev/dataflow-ml/pull/8), dirigido a develop.
- Commits iniciales: `2081b68` (integración), `2ac58c4` (documentación), `a000a1b` (snapshot).
- Revisión e integración: alcance alternativo aprobado por el Product Owner el 08/12/2026. Integración y aceptación final condicionadas a los ajustes de publicación, documentación, revisión independiente y evidencias sintéticas definitivas.
- Seguimiento de permisos y reproducción histórica: [issue #11](https://github.com/cgarnica-dev/dataflow-ml/issues/11).

## Resultados de referencia

| Validación | Resultado |
| --- | --- |
| Pruebas de rutas, archivo faltante y esquema | 3/3 correctas |
| Entrada BD 02 | 12.021 filas, 19 columnas |
| Entrada meteorológica local | 273.156 filas, 206 cantones |
| Salida anterior de riesgo | 79.560 filas, 60 cantones, 2.306 positivos |
| Salida regenerada BD 04 | 273.156 filas, 13 columnas, 206 cantones |
| Cobertura de clima en el calendario | 100% |
| Duplicados cantón-día | 0 |
| Positivos conservados | 7.283 |
| ML 06, entrenamiento 2022–2024 | 225.776 filas, 6.956 positivos |
| ML 06, prueba 2025 | 47.380 filas, 327 positivos |
| Periodo | 2022-01-01 a 2025-08-18 |
| Guardado BD 04 y carga del mismo archivo en ML 06 | OK |
| Consulta nueva a API / ajuste de modelos | No ejecutados |

Se resolvió el bloqueo de entrada recuperando la salida original de BD 02.
Se comprobó que el clima descargado coincide por provincia, cantón, fecha y
coordenadas de consulta con el calendario. Reutilizarlo permite reproducir
el flujo sin repetir las peticiones externas, sin perder observaciones del
calendario ni positivos. Los 7.283 positivos representan cantón-día con
incendio registrado; un negativo indica que no hay un registro de incendio,
no necesariamente ausencia de incendio.

Ejecutar `python tests/validate_cached_flow.py` desde la raíz (ver README).
Conservar los hashes de entradas y salida y contrastar los resultados al
repetir la ejecución en la versión publicada.

## Revisión e integración

Fecha de actualización: 01/12/2026.

### Revisiones realizadas

- Scrum Master: aprobación técnica condicionada.
- Product Owner (@cgarnica-dev): aprobación del avance técnico sobre
  la versión `173da2a6614c5a4a6d11670ba412458bea12921c`.
- Validación independiente del snapshot: aprobada.
- Pruebas automatizadas independientes: 4/4 aprobadas.
- Verificación de las fuentes oficiales SNGR: realizada.
- Licencia de los datos Open-Meteo: CC BY 4.0 verificada.

### Actualización de criterios de cierre — 08/12/2026

El Product Owner aprobó la validación alternativa mediante datos sintéticos para demostrar la conexión técnica BD 04 → ML 06.

Los pendientes relacionados con permisos, redistribución, acceso autorizado y reproducción independiente con datos históricos se trasladan al issue #11.

Para completar el issue #7 se establecen las siguientes condiciones:

1. Retirar el CSV histórico de la versión pública actual.
2. Conservar su identificación, procedencia y hashes.
3. Convertir la prueba histórica en una comprobación opcional con motivo de omisión explícito.
4. Mantener obligatorias las pruebas de integración sintética, rutas y esquema.
5. Actualizar la documentación técnica.
6. Obtener una nueva revisión independiente del Scrum Master desde un clon limpio.
7. Presentar evidencias de demostración identificadas como sintéticas.
8. Obtener la aceptación final del Product Owner.

El issue #7 y el PR #8 permanecen abiertos hasta completar estas condiciones.

La aceptación del alcance alternativo no acredita reproducción histórica independiente, entrenamiento, rendimiento predictivo ni aptitud para uso operativo.

## Validación en entorno Windows

- Fecha: 29/11/2026.
- Python: 3.14.5.
- Pandas: 3.1.1.
- NumPy: 2.5.5.
- Matplotlib: 3.11.2.
- Scikit-learn: 1.9.1.
- Requests: 2.34.2.
- Dependencias: sin conflictos.
- Pruebas automatizadas: 4/4 aprobadas.
- Integración BD 04 -> ML 06: exitosa.
- Dataset: 273156 registros, 206 cantones y 0 duplicados.
- Cobertura meteorológica: 100% para el calendario analizado.
- Sin entrenamiento del modelo ni nuevas consultas a la API.

## Validación alternativa con datos sintéticos

Fecha: 07/12/2026.

Ante la falta de respuesta institucional de la SNGR,
se implementó una prueba integral reproducible que
no requiere datos históricos ni consultas externas.

Script: `tests/test_synthetic_flow.py`.

| Parámetro | Resultado |
| --- | --- |
| Eventos sintéticos de entrada | 5 |
| Registros generados | 12 |
| Columnas | 13 |
| Cantones ficticios | 2 |
| Positivos únicos | 4 |
| Duplicados | 0 |
| Cobertura meteorológica | 100 % |
| Entrenamiento (filas, variables) | (6, 10) |
| Prueba (filas, variables) | (6, 10) |
| Integración BD 04 → ML 06 | Exitosa |
| Pruebas automatizadas totales | 5/5 aprobadas |

Los archivos se generan en un directorio temporal,
sin modificar los datasets históricos del repositorio.

La prueba valida la integración de los módulos,
no el rendimiento predictivo del modelo.

## Revisión independiente de la alternativa sintética

Fecha: 08/12/2026.

- Versión evaluada: `b65aa24`.
- Revisor: Scrum Master.
- Pruebas automatizadas: cinco aprobadas.
- Demostración sintética: 12 registros, dos cantones ficticios y cuatro positivos.
- Integración BD 04 → ML 06: exitosa.
- Aceptación del alcance alternativo: aprobada por el Product Owner.

La aceptación se basa en los resultados registrados por el Scrum Master y no implica una ejecución adicional por parte del Product Owner.

## Ajustes posteriores a la decisión del Product Owner

Fecha: 08/12/2026.

### Cambios implementados

- Respaldo de los cuatro datasets históricos y comprobación de igualdad de contenido mediante `cmp`.
- Retirada del CSV histórico del control de versiones, conservando el archivo local.
- Verificación de las reglas existentes de `.gitignore`.
- Conversión de `test_prepared_snapshot.py` en una validación histórica opcional.
- Conservación de las comprobaciones originales de esquema, dimensiones, integridad, positivos y separación temporal.
- Mantenimiento de la prueba sintética obligatoria.
- Mejora de compatibilidad con Pandas mediante la sustitución de `Series.dt.dayofweek` por `Series.dt.day_of_week` en BD 04.

### Resultados locales del Developer

| Escenario | Aprobadas | Omitidas | Errores | Tiempo |
| --- | ---: | ---: | ---: | ---: |
| Con dataset histórico, antes de la mejora de Pandas | 5 | 0 | 0 | 1,322 s |
| Sin dataset histórico, antes de la mejora de Pandas | 4 | 1 | 0 | 0,402 s |
| Con dataset histórico, después de la mejora de Pandas | 5 | 0 | 0 | 1,514 s |
| Sin dataset histórico, después de la mejora de Pandas | 4 | 1 | 0 | 0,321 s |

La omisión de la prueba histórica informa explícitamente que el dataset no se distribuye y que los permisos y la validación independiente se gestionan en el issue #11.

Después de la corrección de compatibilidad, la ejecución local no presentó la advertencia de deprecación relacionada con `dayofweek`.

### Resultados de la demostración sintética

| Indicador | Resultado |
| --- | --- |
| Eventos ficticios de entrada | 5 |
| Registros generados | 12 |
| Columnas | 13 |
| Cantones ficticios | 2 |
| Positivos únicos | 4 |
| Fechas inválidas | 0 |
| Duplicados cantón-día | 0 |
| Cobertura meteorológica | 100 % |
| Conjunto de entrenamiento | 6 filas, 10 variables |
| Conjunto de prueba | 6 filas, 10 variables |
| Integración BD 04 → ML 06 | Exitosa |
| Consultas nuevas a APIs | 0 |
| Entrenamiento del modelo | No ejecutado |

Los archivos sintéticos se generan en un directorio temporal y no reemplazan los datasets históricos locales.

### Revisión final pendiente

- Comprobar la integración con la versión actual de develop.
- Publicar el commit con los ajustes.
- Registrar las evidencias sintéticas definitivas.
- Obtener la revisión independiente del nuevo commit desde un clon limpio.
- Obtener la aceptación final del Product Owner.

Los resultados anteriores corresponden a ejecuciones locales reales. La revisión independiente del nuevo commit todavía está pendiente.

El objetivo de ForestGuard se mantiene orientado a la estimación predictiva del riesgo de incendios forestales mediante datos ambientales e históricos. La validación sintética constituye una comprobación de integración y no una evaluación del rendimiento predictivo.
