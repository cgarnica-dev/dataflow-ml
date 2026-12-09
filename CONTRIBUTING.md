# Guía de contribución — ForestGuard

Repositorio oficial: https://github.com/cgarnica-dev/dataflow-ml

## Flujo de trabajo

- `main`: referencia estable del proyecto.
- `develop`: integración de cambios revisados.
- `feature/*`: funcionalidades acordadas.
- `fix/*`: correcciones puntuales.

No publicar cambios directamente en main. Cada integrante debe utilizar su propia
cuenta de GitHub y registrar aportes reales en código, documentación o revisión.

1. Acordar alcance y criterios con el equipo, y enlazar la tarjeta a su issue.
2. Actualizar develop y crear una rama con propósito concreto:

   ```bash
   git switch develop
   git pull --ff-only origin develop
   git switch -c feature/descripcion-del-cambio
   ```

3. Implementar el cambio y comprobarlo. Consultar el README para preparar el entorno.

   ```bash
   python -m unittest discover -s tests -v
   git diff --check
   git status
   ```

4. Revisar los archivos que se incorporarán, crear un commit descriptivo y publicar
   la rama. Ejemplo de mensaje: `feat: integrar módulos (refs #7)`.
   Usar `docs:`, `test:`, `fix:` o `chore:` cuando corresponda.
5. Abrir un PR hacia develop, enlazar issue y tarjeta, documentar validaciones y
   limitaciones, y solicitar revisión de otro integrante.
6. Resolver observaciones en la misma rama y actualizar el PR. Integrar solo tras
   revisión y de acuerdo con la decisión del equipo. Coordinar la integración a main.

No usar `git push --force` ni incluir credenciales. Los datos se gestionan según
[data/README.md](data/README.md); no agregar directorios de datos a la fuerza.

## Evidencias y autoría

Registrar en `evidencias/registro.md` los enlaces a aportes y commits reales, con
fecha, autor y propósito. En las capturas no mostrar tokens ni contraseñas.
El autor mostrado en GitHub no demuestra por sí solo quién ejecutó el push.
Mantener el estado y la revisión del PR como evidencia de colaboración.

Las instrucciones de creación del repositorio y los aportes iniciales del Sprint 0
corresponden a una etapa anterior; su historial permanece disponible en Git.
