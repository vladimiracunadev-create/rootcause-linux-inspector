# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y versionado según [SemVer](https://semver.org/lang/es/).

## [No publicado]

Nada todavía. Las prioridades están en [`docs/ROADMAP.md`](docs/ROADMAP.md).

## [0.1.0] — 2026-12-07

Entrega inicial, publicada como **prerelease**. **Alfa:** la validación en
equipos físicos sigue abierta en [`docs/VALIDACION.md`](docs/VALIDACION.md).

Artefactos verificados sobre los archivos ya publicados: checksums de los tres,
ZIP ejecutándose en un directorio limpio con su suite de pruebas dentro, wheel
instalado en un entorno limpio sin arrastrar dependencias, códigos de salida
`0`/`1`/`2` y exportación que rechaza la sobrescritura.

### Añadido

- Captura explícita de cinco superficies locales: CPU (`/proc/stat`), memoria
  (`/proc/meminfo`), sistema de archivos raíz (`statvfs`), recuento de procesos
  visibles (`/proc`) y contadores de red acumulados (`/proc/net/dev`).
- Motor de reglas con tres reglas de presión publicadas por el propio programa
  (`cpu-pressure`, `memory-pressure`, `storage-pressure`) y umbrales
  configurables.
- **Cobertura declarada** por superficie, con estado y motivo, y veredicto
  `unknown` cuando ninguna regla puede evaluarse.
- Detección de alcance del entorno: Crostini y contenedor.
- Interfaz de línea de comandos con los comandos `status`, `export`, `history`,
  `rules`, `coverage` y `gui`, salida de texto legible por omisión y JSON con
  `--json`.
- Convenciones estándar en la CLI: `-h/--help`, `-V/--version`,
  `-f/--format text|json`, `-q/--quiet`, `-o/--output`, `-n/--limit`,
  `-w/--warning`, `-c/--critical`, `--sample-ms`, `--color auto|always|never` y
  respeto de la variable `NO_COLOR`.
- `--exit-code` traduce el veredicto a códigos de salida al estilo de los
  chequeos de monitorización: `0` normal, `1` warning, `2` critical, `3`
  unknown.
- Interfaz gráfica Tk con barra lateral de nueve secciones, semáforo de
  veredicto y atajos `F5`, `Ctrl+E` y `Ctrl+1…9`.
- Historial local en SQLite con retención de 100 capturas, permisos `0700`/`0600`
  y comprobación de propiedad del directorio.
- Exportación JSON con creación exclusiva (`O_EXCL`, `O_NOFOLLOW`): la evidencia
  previa no se sobrescribe nunca.
- Contrato de evidencia versionado (`schema_version: "0.1"`), compartido con la
  familia RootCause.
- Empaquetado con `pyproject.toml` (comando `rootcause-linux-inspector`,
  **cero dependencias**), `Makefile` con `make check`, `make install` y
  `make man`, y página de manual `rootcause-linux-inspector(1)`.
- 37 pruebas unitarias y flujos de CI y release preparados.
- Documentación: manual de usuario, referencia de la CLI, instalación,
  capacidades y límites, reglas de detección, arquitectura, contrato de
  evidencia, comparativa con el open source, política de privacidad local,
  validación, puerta de lanzamiento y roadmap.

### Límites conocidos

- Sin inspección de kernel, persistencia, integridad de archivos, firmas ni
  registros protegidos: toda captura sale con `assessment: partial`.
- Sin línea base ni comparación entre capturas.
- Sin paquetes nativos (`.deb`, `.rpm`, AppImage) ni firma de artefactos.
- Validación en equipos físicos pendiente; los releases se publican como
  **prerelease**.

[No publicado]: https://github.com/vladimiracunadev-create/rootcause-linux-inspector/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/vladimiracunadev-create/rootcause-linux-inspector/releases/tag/v0.1.0
