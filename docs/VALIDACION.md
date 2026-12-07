# Validación

Este documento se mantiene **abierto a propósito**. Lo que no se probó aparece
como pendiente, no como aprobado.

## Entorno de construcción

| Prueba | Resultado |
|---|---|
| Python 3.12 y 3.14 · suite completa | ✅ 37 pruebas, 7 omitidas por plataforma (persistencia POSIX y casos de Linux) |
| Linux · suite completa | ✅ 37 pruebas, 1 omitida (caso específico de no-Linux) |
| Captura real en Linux (`/proc`, kernel 6.18 · x86_64) | ✅ cinco superficies `available` |
| CLI: `status`, `history`, `rules`, `coverage`, `--json`, `--quiet` | ✅ |
| Códigos de salida de `--exit-code` | ✅ `normal`, `warning` y `critical` verificados |
| `export` con creación exclusiva (segunda escritura falla) | ✅ |
| Retención de 100 capturas y borrado del historial | ✅ |
| Umbrales inválidos rechazados | ✅ |
| Tk bajo Xvfb: apertura, captura y nueve secciones | ⏳ Pendiente — Tk no estaba disponible en el entorno de verificación de esta versión |
| Ausencia de red y de procesos hijos (inspección del código) | ✅ |
| `pip install .` y comando `rootcause-linux-inspector` en el `PATH` | ✅ |
| `python -m build`: sdist y wheel generados | ✅ |
| Página de manual sin avisos (`man --warnings`) | ✅ |

## Equipos físicos

| Equipo | Distribución | Arquitectura | Resultado |
|---|---|---|---|
| Equipo objetivo real | — | — | ⏳ Pendiente |
| Pantalla pequeña y navegación por teclado | — | — | ⏳ Pendiente |
| Instalación, exportación y desinstalación completas | — | — | ⏳ Pendiente |
| Consumo en reposo y durante la captura | — | — | ⏳ Pendiente |
| Debian / Ubuntu | — | `x86_64` | ⏳ Pendiente |
| Fedora | — | `x86_64` | ⏳ Pendiente |
| Arch | — | `x86_64` | ⏳ Pendiente |
| Cualquiera | — | `arm64` | ⏳ Pendiente |
| ChromeOS / Crostini | — | — | ⏳ Pendiente |

## Lo que todavía no se puede afirmar

- **No hay soporte certificado** de ninguna distribución ni arquitectura.
  `x86_64` y `arm64` funcionan por portabilidad de Python, no por ensayo.
- **No se ha medido** el consumo real en reposo ni durante la captura en un
  equipo físico.
- **No se ha auditado** la accesibilidad: contraste y lector de pantalla siguen
  sin revisar.
- **No se ha verificado** la interoperabilidad de los informes con las ediciones
  de Windows, macOS y móvil.
- **No hay firma** de los artefactos de release: solo sumas SHA-256.

Mientras esta tabla tenga filas pendientes, los releases se publican como
**prerelease** y el proyecto se declara **alfa**.

## Cómo reproducir la validación automática

```sh
make check                     # lint + pruebas + captura sin almacenamiento
python3 -m unittest discover -s tests -v
xvfb-run -a python3 -m rootcause gui     # interfaz, sin pantalla física
```
