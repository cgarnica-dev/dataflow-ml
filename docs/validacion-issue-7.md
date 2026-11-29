# Validación técnica — issue #7

- Base: `c3f345d691f6fa325a917351474b20990b77f37c` (develop).
- Rama: `feature/issue-7-integracion-datasets`.
- Seguimiento: [issue #6](https://github.com/cgarnica-dev/dataflow-ml/issues/6) y [tarjeta de integración](https://trello.com/c/ngYvnOqP/21-integraci%C3%B3n-de-m%C3%B3dulos-big-data-y-machine-learning).
- Issue: [#7](https://github.com/cgarnica-dev/dataflow-ml/issues/7).
- PR: [#8](https://github.com/cgarnica-dev/dataflow-ml/pull/8), dirigido a develop.
- Commits iniciales: `2081b68` (integración), `2ac58c4` (documentación), `a000a1b` (snapshot).
- Revisión e integración: consultar el estado real en el PR; no se da por aprobado en este documento.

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

## Pendientes para completar el issue

1. Confirmar permisos de redistribución y procedencia de los datos con el equipo.
2. Facilitar el acceso autorizado a los dos CSV de entrada para la repetición independiente del flujo.
3. Registrar revisión de otro integrante y evidencias reales de ramas, commits
   y máximo dos capturas de demostración, con hash de versión.
4. Obtener aprobación del Product Owner antes del cierre.

El modelo de riesgo no está validado para uso operativo. Esta prueba no
entrena el modelo ni ejecuta nuevamente la API.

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
