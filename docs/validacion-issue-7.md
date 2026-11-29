# Validación técnica — issue #7

- Base: `c3f345d691f6fa325a917351474b20990b77f37c` (develop).
- Rama: `feature/issue-7-integracion-datasets`.
- Tarjeta: pendiente de enlazar con la tarjeta concreta del issue #6.
- PR y revisión: pendientes de publicación y revisión por otro integrante.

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
2. Publicar los cambios desde la cuenta del Developer y enlazar tarjeta y PR.
3. Registrar revisión de otro integrante y evidencias reales de ramas, commits
   y máximo dos capturas de demostración, con hash de versión.
4. Obtener aprobación del Product Owner antes del cierre.

El modelo de riesgo no está validado para uso operativo. Esta prueba no
entrena el modelo ni ejecuta nuevamente la API.
