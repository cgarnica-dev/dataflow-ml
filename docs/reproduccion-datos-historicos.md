# Procedimiento de reproducción de datos históricos

## Objetivo

Reproducir el flujo de preparación de datos reales de

ForestGuard sin redistribuir los datasets históricos ni

modificar los archivos originales.

## Requisitos

- Repositorio actualizado desde develop.

- Python y dependencias de requirements.txt.

- Acceso a las fuentes oficiales conforme a sus condiciones

  de uso.

- Directorio independiente para los datos.

- Registro de versiones, fechas, hashes y resultados.

## Procedimiento

1\. Ejecutar BD 01 para obtener individualmente los datos

   de la SNGR.

2\. Verificar el conteo oficial, límite de registros,

   paginación, ordenamiento por Object ID y ausencia

   de identificadores duplicados.

3\. Ejecutar BD 02 para integrar, homologar y limpiar

   los registros descargados.

4\. Normalizar provincia y cantón mediante Unicode NFKC,

   eliminación de espacios redundantes y casefold(),

   conservando las tildes.

5\. Verificar fechas, claves geográficas, coordenadas

   medianas y conteos de eventos por cantón-día.

6\. Obtener los datos meteorológicos desde Open-Meteo

   conforme a sus condiciones de uso, o utilizar una

   copia local disponible cuyo uso esté permitido.

7\. Comprobar esquema, cobertura, claves y coordenadas

   del archivo meteorológico.

8\. Ejecutar BD 04 para generar el dataset de riesgo.

9\. Ejecutar las celdas de carga y separación temporal

   de ML 06.

10\. Registrar dimensiones, duplicados, cobertura,

    distribución de clases, hashes y posibles errores.

## Referencia de validación

La ejecución del Developer del 10/12/2026 obtuvo:

- 12.021 registros de incendios forestales.

- 206 combinaciones provincia-cantón.

- 273.156 observaciones de riesgo.

- 7.283 observaciones positivas.

- Cero duplicados cantón-día.

- Cobertura meteorológica del 100 %.

SHA-256 del dataset de riesgo local:

`f24bf47578709d98e623234a106a503056a905b46de52949793a39122098c786`

Estos valores constituyen una referencia histórica,

no resultados que deban imponerse a futuras extracciones.

## Limitaciones de reproducción

La ejecución del Developer utilizó una nueva extracción

de la SNGR y el clima histórico validado.

La paginación reforzada, adaptación de rutas y

normalización geográfica se ejecutaron mediante

adaptaciones temporales.

Para reproducir exactamente el archivo histórico,

se utilizaron sus nombres geográficos como referencia.

La automatización permanente de estas adaptaciones

y su reproducción sin depender de archivos históricos

constituyen mejoras técnicas pendientes.

La validación no acredita el rendimiento predictivo

del modelo ni una nueva descarga desde ambas APIs.

## Restricciones

No publicar archivos CSV, credenciales, registros

individuales ni información personal.

No se ha recibido respuesta a la solicitud de autorización de redistribución; por tanto, el equipo no cuenta con una autorización expresa confirmada.

## Evidencias

Consultar \[Validación del issue #11](validacion-issue-11.md)

y los resultados registrados en GitHub.
