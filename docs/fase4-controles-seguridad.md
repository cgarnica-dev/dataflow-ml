# ForestGuard · Operación de controles de Fase 4

Rastreo: [HU-07](https://trello.com/c/9va4A5Tu), [issue #3](https://github.com/cgarnica-dev/dataflow-ml/issues/3) (antecedente documental) y [issue #11](https://github.com/cgarnica-dev/dataflow-ml/issues/11) (antecedente de datos). El código histórico de [HU-06](https://github.com/cgarnica-dev/dataflow-ml/pull/20) tiene alcance separado.

## C01 · Regla de integración

Con permiso de administración, crear un ruleset activo para main en Settings → Rules → Rulesets. Exigir PR con una aprobación independiente, bloquear force push y borrado, y dejar vacía la lista de bypass. Acordar una política equivalente para develop. Tras la primera ejecución de Actions, seleccionar Publication policy y ambos trabajos Dependency audit como comprobaciones obligatorias. Validar mediante un PR pequeño hacia la rama protegida, observando el bloqueo sin revisión y luego la habilitación tras la aprobación y los checks. No realizar intentos destructivos en ramas compartidas.

## C02 y C03 · Revisión previa a publicación

Después de preparar el índice, desde la raíz del checkout:

```text
python scripts/check_publication.py
python -m unittest discover -s tests -v
python -m pip list --format=json
python -m pip check
python -m pip_audit --strict -r requirements.txt
python -m pip_audit --strict -r deploy/hu06/requirements.txt
```

El verificador inspecciona el índice, incluidas inclusiones forzadas; sus patrones cubren casos conocidos y no son exhaustivos. Borrar salidas de notebooks y comprobar manualmente texto, adjuntos, formatos publicados, autorización y atribución. BD 01 solicita y conserva únicamente los campos analíticos declarados y el identificador de ArcGIS. Esta minimización no autoriza redistribución. Conservar el dataset histórico fuera de Git y de evidencias compartidas. Si un archivo fue versionado anteriormente, tratarlo por separado con el propietario, a partir de referencias y metadatos.

La inspección rechaza archivos ilegibles, JSON inválido, notebooks con campos ambiguos y checkpoints del proyecto aunque se muevan de carpeta. También reconoce un checkpoint renombrado cuando conserva su estructura y hash. Se permite el PDF histórico versionado como documento binario. Revisar manualmente los documentos binarios antes de publicarlos.

La resolución de manifiestos no representa las versiones históricas de AWS o Colab. Auditar también el entorno efectivamente usado y comparar los paquetes directos declarados con la salida. El workflow semanal se ejecutará desde la rama predeterminada después de integrar el archivo; los trabajos por PR se verifican en GitHub antes de exigirlos. César debe comprobar Dependency graph, Dependabot alerts y Dependabot security updates.

El job de dependencias instala pip 26.2 antes del auditor y usa esa versión para resolver cada manifiesto con ruedas, sin instalar las dependencias del proyecto. Entrega a pip-audit 2.10.1 todas las versiones resueltas y desactiva su resolución por pip, de modo que el auditor no crea otro entorno con un instalador distinto.

## C04 y C05 · Restauración y continuidad

```text
python -m src.secure_backup backup RUTA_PRIVADA/NUEVA_COPIA README.md ARCHIVO_AUTORIZADO
python -m src.secure_backup restore RUTA_PRIVADA/NUEVA_COPIA RUTA_TRABAJO/NUEVA_RESTAURACION
```

El directorio padre debe existir y los destinos deben ser nuevos. Mantener el manifiesto y los archivos bajo las mismas restricciones de acceso, guardar otra copia autorizada y comprobar los permisos. SHA-256 detecta inconsistencias respecto al manifiesto. Conservar una referencia de confianza por separado si debe resistir alteración conjunta. Hacer una restauración desde una sesión nueva y registrar fecha, alcance y hashes sin publicar rutas privadas.

Para reanudar las consultas, definir FORESTGUARD_CHECKPOINT_DIR en un directorio persistente autorizado, preferiblemente dentro de una carpeta excluida de Git o fuera del checkout. Usar un solo proceso por directorio. ArcGIS revalida conteo, orden y última página guardada. La comprobación no demuestra estabilidad de todas las filas de una capa mutable. Ante un cambio de origen o si se necesita un corte nuevo, comenzar con un directorio diferente. Open-Meteo reutiliza series completas para las mismas fechas, variables y coordenadas. Usar otro directorio para refrescar los datos. Los reintentos totales se limitan a tres por solicitud. Para esperas solicitadas superiores a dos minutos, detener la ejecución y respetar Retry-After antes de iniciar otra. Las pruebas usan proveedores simulados.

## Arranque en Colab

BD 01, BD 02 y BD 04 siguen usando una raíz de datos compartida. BD 01 y BD 04 importan los módulos comunes desde una copia del código. Para preparar el ZIP desde el checkout existente en PowerShell, inspeccionar primero el índice y exportar únicamente los directorios y archivos de código indicados.

```powershell
python scripts/check_publication.py
if ($LASTEXITCODE -ne 0) { throw "Índice rechazado por la política de publicación." }
$tree = git write-tree
if ($LASTEXITCODE -ne 0) { throw "No se pudo leer el índice." }
git archive --format=zip --prefix=forestguard/ --output=../ForestGuard-Colab.zip $tree requirements.txt src notebooks tests frontend scripts data/README.md
```

En una sesión nueva de Colab, usar un cuaderno de arranque y ejecutar estas celdas. Si se abre otro notebook en una sesión independiente, repetir el arranque allí antes de ejecutar sus celdas. Para datos reales, usar solo una raíz autorizada disponible en cada sesión y mantener los checkpoints en una ubicación privada. El procedimiento de validación de abajo usa un directorio temporal y casos sintéticos.

```python
import os
import sys
from pathlib import Path
from zipfile import ZipFile
from google.colab import files

files.upload()
with ZipFile("ForestGuard-Colab.zip") as package:
    package.extractall("/content")

code_root = Path("/content/forestguard")
data_root = Path("/content/forestguard-datos")
data_root.mkdir(exist_ok=True)
os.environ["FORESTGUARD_CODE_ROOT"] = str(code_root)
os.environ["FORESTGUARD_ROOT"] = str(data_root)
sys.path.insert(0, str(code_root))
```

```python
%pip install -r /content/forestguard/requirements.txt
```

Si Colab solicita reiniciar el kernel, repetir la configuración de rutas con el ZIP ya extraído. Comprobar la procedencia de ambos módulos y ejecutar la suite sintética desde la raíz del código.

```python
import subprocess
from src import api_recovery, secure_backup

for module in (api_recovery, secure_backup):
    assert Path(module.__file__).resolve().is_relative_to(code_root)

subprocess.run(
    [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
    cwd=code_root,
    check=True,
)
```

Para la verificación de José, registrar la versión del runtime y el resumen de pruebas. La prueba de arranque ejecuta la configuración de BD 01, BD 02 y BD 04 desde un proceso limpio con raíces separadas, archivos sintéticos e importaciones verificadas. La suite comprueba también el flujo sintético, los reintentos y la recuperación. La ejecución real en Colab se registra aparte de la prueba local equivalente.
