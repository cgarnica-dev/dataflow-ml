# Validación técnica — issue #7

- Base: `c3f345d691f6fa325a917351474b20990b77f37c` (develop).
- Rama: `feature/issue-7-integracion-datasets`.
- Seguimiento: [issue #6](https://github.com/cgarnica-dev/dataflow-ml/issues/6) y [tarjeta de integración](https://trello.com/c/ngYvnOqP/21-integraci%C3%B3n-de-m%C3%B3dulos-big-data-y-machine-learning).
- Issue: [#7](https://github.com/cgarnica-dev/dataflow-ml/issues/7).
- PR: [#8](https://github.com/cgarnica-dev/dataflow-ml/pull/8), dirigido a develop.
- Commits iniciales: `2081b68` (integración), `2ac58c4` (documentación), `a000a1b` (snapshot).
- Revisión e integración: aprobación técnica condicionada del Scrum Master y del Product Owner. Integración y aceptación final pendientes.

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

### Pendientes para completar el issue

1. Confirmar los permisos de redistribución de la SNGR.
2. Confirmar las condiciones de publicación del dataset
   combinado y las atribuciones correspondientes.
3. Facilitar acceso autorizado a los CSV de entrada.
4. Completar la regeneración independiente del recorrido
   BD 04 -> ML 06.
5. Obtener la aceptación final del Product Owner.
6. Confirmar fecha de extracción de los datos.

El issue #7 permanece abierto hasta resolver los
impedimentos registrados.

El modelo de riesgo no está validado para uso operativo.
Esta prueba no entrena el modelo ni ejecuta nuevamente
la API.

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

Pendiente: reproducción independiente, aceptación
del alcance alternativo por el Product Owner y
resolución de las condiciones de publicación
del snapshot histórico.
