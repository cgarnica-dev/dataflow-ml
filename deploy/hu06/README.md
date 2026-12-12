# ForestGuard en AWS — HU-06

Esta carpeta versiona el formulario de riesgo del **Avance III**. El formulario consulta una regresión logística y corresponde a la demostración de HU-06. El dashboard de los tres modelos pertenece a [HU-05 y al PR #18](https://github.com/cgarnica-dev/dataflow-ml/pull/18).

## Código identificado y alcance de la evidencia

Los cinco archivos de aplicación se extrajeron del *User Data* recuperado por Sebastián desde la consola de la instancia original, con saltos de línea LF. El contenido completo del script recuperado coincide con el bloque de la guía anterior al convertir CRLF a LF y agregar el salto final. Los archivos de aplicación conservan su contenido. En la [plantilla del servicio](forestguard.service.example) se sustituyó el identificador del bucket por `REEMPLAZAR_BUCKET`.

| Evidencia | SHA-256 |
| --- | --- |
| Archivo de *User Data* aportado, en su formato original | `3c1598d89a48f198033a57391e6d5669c57f3205c9b0eec7c6faa0bb5a4e835b` |
| *User Data* normalizado en UTF-8 con LF y salto final | `5943ab6d4660d20238d9e3f019ed5291dca89752846bb799f76b7a6f4cbb39c6` |
| `requirements.txt` | `d51caa6e7e93b25d1822943471ccb1954c49ac1b1a077da903ab626058ae2fd2` |
| `main.py` | `ec8ed37c91d82afc5592b3031e11c61a10da6f4c7147c32f59670408e90d2efb` |
| `static/index.html` | `f542cc26a2b8e7c5b763a8d451ae8f133feb43919d048333f46357804e7a897f` |
| `static/style.css` | `5505036a3332142e0b6c231f976bff18babfd8505535af492546f130c4b09da8` |
| `static/app.js` | `7140700fc1da8639e473aa16bd0778f1d12d0338a6dbfe7a78e24adffa305909` |
| `Video ForestGuard.mp4` | `e1279ddb274c0c9a3d9cf460996508febb259b348cc0b810a4a4fa86702a7cde` |

La captura del repositorio en **01:31** muestra [el commit `47dc059`](https://github.com/cgarnica-dev/dataflow-ml/tree/47dc059). Su árbol no contiene esta aplicación. El ZIP previo `ForestGuard_Avance_III.zip` contiene otra implementación, con `/meta` y `/predict`. La versión recuperada usa `/api/info` y `/api/predict`, y añade `origen` a `/health`, tal como se ve en el video.

El *User Data* documenta el contenido almacenado en el atributo de la instancia. La grabación acredita una respuesta del servicio durante la demostración. Los logs históricos y los archivos instalados en el disco siguen sin cotejo independiente, por lo que el éxito de cada comando y eventuales cambios posteriores al arranque quedan sin verificar. [Documentación de *User Data* de EC2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/user-data.html).

## Entorno y procedimiento de reproducción

**EC2.** Los datos de consola aportados por Sebastián identifican una `t3.micro` en `us-east-2c` (Ohio), actualmente detenida. El script instala Python 3.11 mediante `dnf`, usa `/opt/forestguard` y configura un servicio `systemd` que escucha HTTP en el puerto 80. Amazon Linux 2023 es el entorno documentado para reproducir el procedimiento. La AMI, el volumen y las reglas de red históricas requieren evidencia de consola adicional. Para una reproducción autorizada, definir quién debe alcanzar el puerto 80. [Python en Amazon Linux 2023](https://docs.aws.amazon.com/linux/al2023/ug/python.html).

**Modelo y S3.** Usar una copia autorizada de `forestguard_model.joblib`, exportada del notebook del Avance II. El artefacto reúne el pipeline, las variables, las ubicaciones, las métricas y el ejemplo. El SHA-256 de la copia local revisada es `f9201d2692fa63fcd86525e328c8dfc264fb8c00c5c9a133a1ee74524a3bdc3e`. Su MD5 coincide con el ETag visible a **01:57**. AWS documenta que esa correspondencia identifica el contenido cuando la carga es de una sola parte y emplea SSE-S3 o texto plano. Conservar el artefacto en el almacenamiento autorizado del equipo y cargar únicamente modelos de procedencia comprobada. [Semántica del ETag en S3](https://docs.aws.amazon.com/AmazonS3/latest/API/API_Object.html).

Para rastrear la exportación, la celda correspondiente de `Avance_II_corregido_exportacion.ipynb`, dentro de la copia de `ForestGuard_Avance_III.zip` del equipo, genera tanto `forestguard_model.joblib` como `requirements-model.txt`. Se revisó ese código sin ejecutarlo. Para repetir la demostración con la misma versión, utilizar la copia autorizada con el hash indicado. Un reentrenamiento constituiría otra versión y requeriría cotejar de nuevo su hash y sus resultados.

**IAM.** El código usa `boto3.client("s3")` y descarga el objeto configurado por `MODEL_BUCKET` y `MODEL_KEY`. Para reproducir el mecanismo documentado, asociar a EC2 un perfil con un rol que permita leer ese objeto. Para un objeto no versionado con SSE-S3, el permiso de lectura se puede acotar a `s3:GetObject` sobre el ARN del objeto. El nombre del rol y la política efectiva de la demostración no constan en el script ni se distinguen en el video. [Permisos de GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html).

**Instalación y arranque.** En un entorno autorizado compatible con Amazon Linux 2023, colocar `main.py`, `requirements.txt` y `static/` en `/opt/forestguard`. El script original configuraba los pasos equivalentes a los siguientes. La plantilla conserva el arranque histórico en HTTP y el equipo debe sustituir el marcador del bucket antes de instalarla.

```bash
# Desde /opt/forestguard, con Python 3.11 instalado
python3.11 -m venv venv
./venv/bin/python -m pip install -r requirements.txt
./venv/bin/python -m pip check
# Con el bucket autorizado configurado en la plantilla
sudo install -m 0644 forestguard.service.example /etc/systemd/system/forestguard.service
sudo systemctl daemon-reload
sudo systemctl enable --now forestguard
```

La orden registrada es `/opt/forestguard/venv/bin/uvicorn main:app --host 0.0.0.0 --port 80`. El *User Data* dirige la salida a `/var/log/forestguard-setup.log` y activa el trazado con `set -x`. El script carece de `set -e`, de modo que un error intermedio puede dejar que se intenten los pasos posteriores. El servicio conserva el uso de HTTP sin TLS de la demostración.

La aplicación necesita Pydantic 2 para `model_dump()`. Las seis versiones del modelo coinciden con `requirements-model.txt` conservado por el equipo. El script dejó sin fijar FastAPI, Uvicorn y boto3. La imagen exacta de la instancia, las versiones transitivas y el inventario instalado en 2026 no están disponibles. El entorno histórico completo queda sin reproducción byte a byte. En una ejecución autorizada se deben conservar las versiones resueltas y comprobar el arranque y las respuestas.

**Comprobación y ejemplo.** Consultar `GET /health` para comprobar `status`, `modelo` y `origen`. `GET /api/info` devuelve los territorios y el ejemplo. En el formulario, elegir **Cargar ejemplo**, fijar la fecha `2026-11-24` y verificar el territorio **Camilo Ponce Enríquez, Azuay** antes de seleccionar **Predecir**. La fecha importa porque el código deriva `mes_sin`, `mes_cos` y `dia_semana` de ella. La salida histórica observada fue **«Sin riesgo de incendio»** con **12,2 % de probabilidad estimada por el modelo**. Para comprobar el contrato, consultar `POST /api/predict` desde `/docs`. La grabación muestra el resultado del formulario, no el JSON íntegro de esa petición.

| Video | Evidencia visible |
| --- | --- |
| **01:57** | Objeto del modelo en S3, región `us-east-2`. |
| **02:19** | `status: ok`, regresión logística y origen en S3. |
| **04:27** | Formulario del Avance III en el navegador. |
| **05:03** | Consulta de ejemplo y resultado visible de 12,2 %. |

El video original se comparte en la [tarjeta HU-06](https://trello.com/c/pjEGX9Wb) por un canal con acceso para el equipo. La grabación documenta una prueba histórica. La instancia está detenida según los datos aportados y el resultado del modelo corresponde a una demostración experimental.

## Validación de esta revisión

- Los cinco archivos de la aplicación se cotejaron con el *User Data*. `bash -n` validó el texto del script con el bucket sustituido. Python analizó `main.py` y `node --check` validó `static/app.js`.
- Un ensayo de contrato con FastAPI en proceso verificó el formulario y sus recursos, `/health`, `/api/info`, `/api/predict`, el cálculo de calendario y el rechazo HTTP 422 de una humedad inválida. S3 y el modelo se sustituyeron por componentes de prueba. La prueba no reproduce el 12,2 % del video.
- `pip install --dry-run` resolvió los requisitos para CPython 3.11, Linux x86-64 y ruedas manylinux. La resolución actual incluyó FastAPI 0.168.0, Uvicorn 0.56.0, boto3 1.44.23 y Pydantic 2.14.4. Es una comprobación de compatibilidad de paquetes, sin instalación en EC2 y con versiones históricas desconocidas para las dependencias sin fijar.

- En el clon limpio de `develop` con estos cambios, la suite ejecutó 24 casos (23 correctos y 1 omitido por requerir el dataset histórico no distribuido). También se repitió la prueba de contrato local de HU-06 y pasó `pip check`.

## Criterios de aceptación

| Criterio de Trello | Evidencia y estado |
| --- | --- |
| El modelo desplegado es accesible en AWS | Respaldado para la demostración por S3, `/health` y la apertura del formulario. La disponibilidad actual queda fuera de esa comprobación. |
| Las pruebas de funcionamiento se realizan correctamente | Respaldado para la consulta mostrada en el video. El material no incluye un conjunto de pruebas ejecutadas en EC2 ni el log de arranque. |
| El proceso de despliegue queda documentado | La guía y el código extraído están preparados con hashes, configuración, pasos, ejemplo y límites. Falta enlazar el PR y la grabación en Trello y obtener la revisión de César. |

HU-06 figuraba en **Code Review**, con **7/9 elementos marcados**, al consultar la tarjeta. Los dos elementos pendientes corresponden a la documentación. [Revisión de César en Trello](https://trello.com/c/pjEGX9Wb/19-hu-06-despliegue-en-aws#comment-6b1c6699460c06c2fd42a890).
