# Referencia de la línea de comandos

```text
rootcause-linux-inspector [comando] [opciones]
python3 -m rootcause [comando] [opciones]        # equivalente, sin instalar
```

Sin comando se abre la interfaz gráfica. La salida por omisión es **texto
legible**; JSON es explícito, para que nada se rompa al cambiar de versión de
terminal.

## Comandos

| Comando | Qué hace | Guarda en el historial |
|---|---|---|
| `status` | Captura el estado actual y lo muestra | sí, salvo `--no-store` |
| `export` | Captura y escribe la evidencia JSON en un archivo nuevo | sí, salvo `--no-store` |
| `history` | Lista las capturas guardadas (hasta 100) | — |
| `rules` | Lista las reglas publicadas por este binario | no captura |
| `coverage` | Muestra qué superficies se inspeccionan y cuáles no | sí, salvo `--no-store` |
| `gui` | Abre la interfaz gráfica local (requiere Tk) | sí, en cada captura |

## Opciones comunes de salida

| Opción | Efecto |
|---|---|
| `-h`, `--help` | Ayuda del programa o del comando |
| `-V`, `--version` | `rootcause-linux-inspector 0.1.0` |
| `-f`, `--format text\|json` | Formato de salida. Por omisión `text` |
| `--json` | Atajo de `--format json` |
| `--color auto\|always\|never` | Color en texto. `auto` solo colorea un terminal; respeta `NO_COLOR` |
| `-q`, `--quiet` | No escribe en la salida estándar; solo el código de salida |

## Opciones por comando

### `status`

| Opción | Efecto |
|---|---|
| `-o`, `--output ARCHIVO` | Escribe además la evidencia JSON en `ARCHIVO`. No sobrescribe |
| `--no-store` | No guarda la captura en el historial local |
| `--sample-ms MS` | Ventana de muestreo de CPU, 50–5000 ms. Por omisión 200 |
| `-w`, `--warning PCT` | Umbral de advertencia solo para esta captura |
| `-c`, `--critical PCT` | Umbral crítico solo para esta captura |
| `--exit-code` | Devuelve el veredicto como código de salida |

Los umbrales deben cumplir `1 ≤ advertencia < crítico ≤ 100`. Si no se indican,
se usan los guardados en la configuración y, si no hay, `80` y `95`.

### `export`

| Opción | Efecto |
|---|---|
| `-o`, `--output ARCHIVO` | **Obligatoria.** Destino de la evidencia |
| `--no-store` | No guarda la captura en el historial local |
| `--sample-ms MS` | Ventana de muestreo de CPU |

El archivo se crea en modo exclusivo (`O_EXCL`, `O_NOFOLLOW`, permisos `0600`):
**si ya existe, el comando falla** y la evidencia previa queda intacta. Es
deliberado; no hay opción para forzar la sobrescritura.

### `history`

| Opción | Efecto |
|---|---|
| `-n`, `--limit N` | Muestra solo las `N` capturas más recientes |
| `--clear` | Borra el historial local |

El historial retiene las **100 capturas más recientes** y descarta las
anteriores en la misma transacción en que inserta.

### `coverage`

| Opción | Efecto |
|---|---|
| `--no-store` | No guarda la captura en el historial local |
| `--sample-ms MS` | Ventana de muestreo de CPU |

## Códigos de salida

Sin `--exit-code`:

| Código | Significado |
|---|---|
| `0` | Ejecución correcta |
| `1` | Error de ejecución (entorno no Linux, umbrales inválidos, archivo existente, estado local inseguro…) |
| `2` | Error de uso de argparse (opción desconocida, falta `--output`) |

Con `--exit-code`, el veredicto se traduce al estilo de los chequeos de
monitorización:

| Código | Veredicto | Lectura |
|---|---|---|
| `0` | `normal` | ninguna regla evaluada superó el umbral de advertencia |
| `1` | `warning` | al menos una regla en advertencia |
| `2` | `critical` | al menos una regla en crítico |
| `3` | `unknown` | **ninguna regla pudo evaluarse** — no es «todo bien» |

El `3` es el caso que más importa: significa que el sensor no vio lo suficiente
para opinar. Trátalo como un fallo de recolección, no como un equipo sano.

## Variables de entorno

| Variable | Efecto |
|---|---|
| `XDG_STATE_HOME` | Raíz del estado local. Por omisión `~/.local/state` |
| `NO_COLOR` | Si está definida, desactiva el color |
| `TERM=dumb` | Desactiva el color |

## Archivos

```text
${XDG_STATE_HOME:-~/.local/state}/rootcause-linux-inspector/
└── history.sqlite3      historial (máx. 100) y umbrales persistentes
```

Directorio `0700`, base `0600`. Al abrir se comprueba que el directorio no sea
un enlace simbólico y que pertenezca al usuario actual; si no, el programa
aborta con `Directorio inseguro`.

## Ejemplos

```sh
# Captura legible
rootcause-linux-inspector status

# JSON para una herramienta, sin tocar el historial
rootcause-linux-inspector status --no-store --json | jq '.verdict, .coverage'

# Umbrales más estrictos solo para esta captura
rootcause-linux-inspector status -w 70 -c 90

# Muestra de CPU más larga, para una medición menos nerviosa
rootcause-linux-inspector status --sample-ms 1000

# Evidencia fechada que no pisa la anterior
rootcause-linux-inspector export -o "evidencia-$(date -u +%Y%m%dT%H%M%SZ).json"

# Chequeo silencioso para cron
rootcause-linux-inspector status --quiet --exit-code -w 85 -c 95

# Las cinco capturas más recientes
rootcause-linux-inspector history -n 5

# Qué no se inspeccionó
rootcause-linux-inspector coverage --no-store

# Las reglas, como datos
rootcause-linux-inspector rules --json | jq -r '.rules[].id'
```

## Compatibilidad de la interfaz

Dentro de la serie `0.1.x` se mantienen los nombres de comandos, las opciones
largas y los códigos de salida. Los identificadores de regla y los campos del
JSON están cubiertos por el [contrato de evidencia](CONTRATO_EVIDENCIA.md): un
cambio incompatible sube `schema_version`.
