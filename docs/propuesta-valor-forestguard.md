# ForestGuard — Propuesta de valor actualizada

**Materia:** Tendencias en Tecnologías Emergentes y Modelos de Negocios Disruptivos  
**Responsable:** Sebastián Haro (Developer)  
**Estado:** propuesta para revisión del Product Owner — [issue #5](https://github.com/cgarnica-dev/dataflow-ml/issues/5).

## 1. Ficha de valor

La propuesta inicial buscaba convertir datos de incendios forestales en información organizada y comprensible. Con el avance actual, se acota al análisis histórico y exploratorio, sin ofrecer predicciones confiables ni alertas operativas.

| Elemento | Propuesta |
| --- | --- |
| Usuario prioritario (hipótesis) | Técnico de gestión de riesgos de un GAD municipal de Ecuador. |
| Problema | La información histórica sobre incendios y condiciones meteorológicas proviene de fuentes separadas, lo que dificulta su comparación territorial y temporal. |
| Propuesta de valor | Integrar y organizar registros históricos de incendios y datos meteorológicos para facilitar su consulta, comparación y análisis exploratorio. |
| Beneficio esperado | Reducir el esfuerzo de preparación manual y facilitar la elaboración de informes técnicos retrospectivos. El ahorro de tiempo todavía no ha sido medido. |
| Tecnologías | Python, pandas, NumPy, Matplotlib, scikit-learn, Google Colab, Git/GitHub y APIs de la SNGR y Open-Meteo. |
| Canal actual | Notebooks, CSV procesados y visualizaciones para demostraciones académicas. |
| Canales futuros | Reportes periódicos, dashboard web y eventual API institucional, sujetos a desarrollo, validación y financiación. |

## 2. Evidencia del avance y alcance

- [Big Data #1](https://github.com/cgarnica-dev/dataflow-ml/issues/1), commit [2b36e2f](https://github.com/cgarnica-dev/dataflow-ml/commit/2b36e2f): integración de registros históricos 2022–2025; tras eliminar seis duplicados quedaron 12.021 registros y 17 variables. El EDA permite revisar distribuciones territoriales y temporales.
- [Machine Learning #2](https://github.com/cgarnica-dev/dataflow-ml/issues/2), commit [629155c](https://github.com/cgarnica-dev/dataflow-ml/commit/629155c): notebooks de regresión de hectáreas, clasificación de afectación y comparación experimental de modelos de ocurrencia de incendios.
- [Ciberseguridad #3](https://github.com/cgarnica-dev/dataflow-ml/issues/3), informe de Fase 2 corregido en [c3f345d](https://github.com/cgarnica-dev/dataflow-ml/commit/c3f345d): se documentaron riesgos de integridad del repositorio, publicación accidental de información, dependencias, almacenamiento temporal y disponibilidad de APIs. La revisión de seguridad no equivale a certificar los controles; deben verificarse protecciones y permisos antes de uso institucional.
- [Integración #7](https://github.com/cgarnica-dev/dataflow-ml/issues/7), [PR #8](https://github.com/cgarnica-dev/dataflow-ml/pull/8), versión [173da2a](https://github.com/cgarnica-dev/dataflow-ml/commit/173da2a): la rama de trabajo contiene un dataset de 273.156 filas, 13 columnas y 206 categorías de cantón reportadas, con 7.283 observaciones positivas, sin duplicados cantón-día según la clave utilizada y cuatro pruebas aprobadas. Se comprobó BD 04 → ML 06 sin reentrenamiento. El PR está pendiente de revisión e integración; también falta confirmar disponibilidad y permisos de las fuentes originales.

## 3. Demostración académica

**Caso:** comparar los días con incendios registrados en Quito y Rumiñahui durante 2024 para preparar un informe retrospectivo.

**Entrada:** snapshot del PR #8, `data/processed/forestguard_dataset_riesgo_2022_2025.csv`, versión `173da2a`. El flujo de referencia es BD 04 (`04_dataset_riesgo.ipynb`) → ML 06 (`06_modelo_riesgo_incendio.ipynb`).

Desde la raíz de la rama que contiene el snapshot, ejecutar en Python/Colab:

```python
import pandas as pd

df = pd.read_csv("data/processed/forestguard_dataset_riesgo_2022_2025.csv")
muestra = df[
    (df["provincia"] == "Pichincha")
    & (df["año"] == 2024)
    & df["canton"].isin(["Quito", "Rumiñahui"])
]
resumen = muestra.groupby("canton")["incendio"].agg(
    dias_observados="count", dias_con_incendio_registrado="sum"
)
print(resumen)
resumen["dias_con_incendio_registrado"].plot.bar(
    title="Días con incendio registrado — 2024", ylabel="Días"
)
```

Resultado comprobado al consultar el CSV de la versión indicada:

| Cantón | Días observados | Días con incendio registrado |
| --- | ---: | ---: |
| Quito | 366 | 179 |
| Rumiñahui | 366 | 33 |

La comparación muestra registros, no número de incendios individuales, causalidad ni riesgo futuro. El valor 0 indica ausencia de registro, no necesariamente ausencia de incendio. Debe revisarse también la normalización de nombres geográficos (por ejemplo, Mejia/Mejía) antes de ampliar comparaciones. El año 2025 solo llega al 18 de agosto en este snapshot.

**Pregunta para futura validación:** ¿La comparación por cantón y periodo le permitiría elaborar un informe histórico con menos trabajo manual? Se propone solicitar a un técnico municipal que reproduzca una consulta y compare tiempo, claridad y utilidad frente a su proceso habitual. No se han realizado entrevistas ni pruebas con usuarios.

## 4. Límites del modelo y siguientes capacidades

El issue #2 evaluó regresión logística, árbol de decisión y Random Forest con entrenamiento 2022–2024 y prueba 2025. El árbol obtuvo el mejor F1 entre los tres, pero detectó únicamente 16 de 327 positivos (311 falsos negativos; recall aproximado de 4,9 %) y produjo 6.551 falsos positivos. ROC-AUC ≈ 0,36. El fuerte desbalance y el bajo F1/recall impiden recomendarlo como predictor operativo. Las probabilidades y niveles de riesgo mostrados en ML 06 no están calibrados.

Estas métricas corresponden a la evaluación anterior del #2, no a un entrenamiento sobre el snapshot actualizado del #7. No se demuestra prevención de incendios, precisión operativa, monitoreo en tiempo real, dashboard desplegado ni validación con usuarios. Son propuestas futuras mejorar el modelo, validar los datos, evaluar disponibilidad de variables al predecir y desarrollar una interfaz solo tras comprobar la utilidad.

## 5. Hipótesis del modelo de negocio

| Tema | Hipótesis por validar |
| --- | --- |
| Uso | El técnico municipal consultaría análisis y reportes históricos. |
| Financiación | El GAD podría financiar una prueba piloto o servicio institucional B2G; no existe compromiso de pago. La hipótesis SaaS inicial se mantiene como opción futura, no como producto comercial actual. |
| Ingresos futuros | Licencia o suscripción institucional, o servicio de análisis personalizado, sujeto a comprobar demanda y presupuesto. |
| Recursos y costos | Tiempo de desarrollo, limpieza y actualización de datos, infraestructura cloud y almacenamiento si se despliega, mantenimiento, seguridad, soporte y capacitación. No hay costos cuantificados ni ingresos comprobados. |
| Validación | Confirmar necesidad, frecuencia de consulta y disposición de financiación con usuarios y responsables de presupuesto, antes de elegir el esquema comercial. |

**Decisión pendiente:** revisión del Product Owner sobre el segmento priorizado, la propuesta de valor y la demostración. Esta ficha cubre el alcance del issue #5 y no sustituye una rúbrica académica posterior.
