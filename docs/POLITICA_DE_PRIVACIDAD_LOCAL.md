# Política de privacidad local

Resumen en una línea: **nada sale del equipo, porque el programa no tiene con
qué sacarlo.**

## Qué datos se leen

| Dato | Fuente | Qué se guarda |
|---|---|---|
| Tiempos agregados de CPU | `/proc/stat` | el porcentaje calculado, no los tiempos crudos |
| Memoria total y disponible | `/proc/meminfo` | total, disponible y porcentaje |
| Uso del sistema de archivos raíz | `statvfs` sobre `/` | total, libre y porcentaje |
| Número de procesos | entradas numéricas de `/proc` | **solo el recuento** |
| Contadores de interfaces | `/proc/net/dev` | suma rx/tx, excluyendo `lo` |
| Versión del kernel y arquitectura | `platform` | tal cual |
| Indicio de Crostini o contenedor | existencia de rutas conocidas | una etiqueta de alcance |

## Qué datos **no** se leen

- Nombres de procesos, rutas de ejecutables y **argumentos de línea de
  comandos** — ahí viven contraseñas y tokens pasados por error.
- Nombres de usuario, nombre del equipo, direcciones IP, direcciones MAC.
- Contenido de archivos, documentos, correo o navegación.
- Historial de comandos, variables de entorno, claves ni credenciales.
- Conexiones de red: ni destinos, ni puertos, ni por aplicación.

## Dónde queda

Un único directorio, propiedad del usuario:

```text
${XDG_STATE_HOME:-~/.local/state}/rootcause-linux-inspector/history.sqlite3
```

- Directorio con permisos `0700`, base de datos con `0600`.
- Al abrir se comprueba que el directorio **no sea un enlace simbólico** y que
  pertenezca al usuario actual; si no, el programa aborta.
- La base se abre con `O_NOFOLLOW`.
- Retención: **100 capturas**. La 101 descarta la más antigua en la misma
  transacción.

Las exportaciones quedan donde tú las pongas, con permisos `0600` y creación
exclusiva: si el archivo existe, el comando falla y no pisa nada.

## Qué no ocurre nunca

| | |
|---|---|
| Conexiones de red | **ninguna.** No hay sockets, ni resolución de nombres, ni cliente HTTP |
| Telemetría o analítica | **ninguna** |
| Comprobación de actualizaciones | **ninguna** |
| Cuentas, registro o licencia en línea | **ninguno** |
| Proceso en segundo plano, demonio o servicio | **ninguno** |
| Escritura fuera del directorio de estado y de lo que exportes | **ninguna** |
| Elevación de privilegios | **ninguna.** No se invoca `sudo`, `pkexec` ni similares |
| Ejecución de comandos externos | **ninguna.** Sin `subprocess` |

Se puede comprobar sin confiar en este documento:

```sh
grep -rnE "import (socket|urllib|requests|subprocess|http)|os\.system|popen" rootcause/   # sin resultados
```

## Cómo borrarlo todo

```sh
rootcause-linux-inspector history --clear                                   # vacía el historial
rm -rf "${XDG_STATE_HOME:-$HOME/.local/state}/rootcause-linux-inspector"    # borra el estado
```

**Advertencia honesta:** ambos son borrados lógicos. El sistema de archivos
puede conservar los bloques; para eliminación forense hacen falta herramientas
específicas, y en SSD con TRIM ni eso lo garantiza.

## Antes de compartir un informe

Un JSON exportado contiene la versión del kernel, la arquitectura, el alcance
del entorno y las métricas del equipo. No contiene identidad ni contenido, pero
sí **huella del equipo**. Ábrelo y revísalo antes de adjuntarlo a un ticket
público.

## Alcance de esta política

Cubre el programa de este repositorio, en la versión 0.1.0. No cubre lo que tú
hagas con los informes exportados, ni el servicio donde los subas.
