# Contrato de evidencia 0.1

Toda captura —exportada, guardada en el historial o impresa con `--json`— es un
objeto JSON con esta forma. El contrato es **compartido con el resto de la
familia RootCause** en sus campos comunes.

## Campos

| Campo | Tipo | Significado |
|---|---|---|
| `schema_version` | string | Versión del contrato. `"0.1"`. Un cambio incompatible la sube |
| `product` | string | `"rootcause-linux-inspector"` |
| `version` | string | Versión del programa que generó la captura |
| `captured_at` | string | Instante de la captura, ISO 8601 **en UTC** |
| `scope` | string | `linux-visible-environment` · `container-detected` · `crostini-detected` |
| `platform` | objeto | `system`, `kernel`, `architecture` |
| `thresholds` | objeto | `warning` y `critical` efectivos en esta captura |
| `coverage` | objeto | Una entrada por superficie: `status` y `reason` |
| `metrics` | objeto | Métricas presentes. **Una métrica ausente significa no medida** |
| `findings` | array | Hallazgos: `id`, `severity`, `evidence`, `recommendation` |
| `verdict` | string | `normal` · `warning` · `critical` · `unknown` |
| `assessment` | string | `complete` · `partial`. En 0.1.0 siempre `partial` |

### `coverage[*].status`

| Valor | Significado |
|---|---|
| `available` | La superficie se inspeccionó |
| `partial` | Se inspeccionó lo visible; el entorno puede ocultar recursos |
| `unavailable` | No se inspeccionó. `reason` dice por qué |

### `metrics`

Las unidades van **en el nombre del campo**, nunca implícitas.

| Campo | Unidad |
|---|---|
| `cpu_percent`, `memory_used_percent`, `disk_used_percent` | porcentaje `0–100` |
| `cpu_sample_ms` | milisegundos de la ventana de muestreo |
| `logical_cpu`, `visible_process_count` | recuento |
| `memory_total_bytes`, `memory_available_bytes` | bytes |
| `disk_total_bytes`, `disk_free_bytes` | bytes |
| `network_rx_bytes`, `network_tx_bytes` | bytes **acumulados**, excluyendo `lo` |
| `disk_scope` | punto de montaje evaluado, siempre `"/"` en 0.1.0 |

### `findings[*]`

| Campo | Contenido |
|---|---|
| `id` | Identificador **estable** de regla: `cpu-pressure`, `memory-pressure`, `storage-pressure` |
| `severity` | `warning` o `critical` |
| `evidence` | El valor que disparó la regla, legible |
| `recommendation` | Siguiente paso sugerido. Nunca una acción automática |

## Garantías

1. `schema_version` y `product` están siempre presentes.
2. Los identificadores de regla **no se renombran ni se reutilizan** dentro de
   una misma `schema_version`.
3. `verdict` es uno de los cuatro valores declarados; `unknown` nunca se degrada
   a `normal`.
4. `assessment` no dice `complete` mientras haya superficies sin inspeccionar.
5. Pueden aparecer campos nuevos en `metrics` o `coverage` sin subir la versión:
   un consumidor debe **ignorar lo que no conozca**, no fallar.
6. Un campo existente no cambia de tipo ni de unidad sin subir
   `schema_version`.

## Lo que el contrato no garantiza

- **`normal` no certifica seguridad.** Describe las reglas evaluadas y nada más.
- **Una superficie no observable no equivale a ausencia de riesgo.**
- **La compatibilidad con importadores de otras ediciones no está verificada.**
  Los campos comunes coinciden por diseño; no hay prueba de interoperabilidad
  todavía (está en el [roadmap](ROADMAP.md), 0.3).
- **Las exportaciones no van firmadas.** Para cadena de custodia, conserva el
  original y su hash fuera del equipo:

```sh
sha256sum evidencia.json > evidencia.json.sha256
```

## Consumir la evidencia

```sh
# Veredicto y superficies no inspeccionadas
rootcause-linux-inspector status --no-store --json \
  | jq '{verdict, sin_inspeccionar: [.coverage | to_entries[] | select(.value.status != "available") | .key]}'

# Identificadores de los hallazgos
rootcause-linux-inspector status --no-store --json | jq -r '.findings[].id'
```
