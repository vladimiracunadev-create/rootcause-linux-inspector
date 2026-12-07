# Reglas de detección

Las reglas vigentes las publica el propio programa, para que la documentación no
pueda quedar desincronizada con el binario:

```sh
rootcause-linux-inspector rules
rootcause-linux-inspector rules --json | jq -r '.rules[] | .id + " · " + .metric'
```

## Catálogo 0.1.0

| Regla | Superficie | Métrica | Pregunta operativa |
|---|---|---|---|
| `cpu-pressure` | `cpu` | `cpu_percent` | ¿La CPU estaba saturada durante la ventana de muestreo? |
| `memory-pressure` | `memory` | `memory_used_percent` | ¿La memoria disponible quedó por debajo del margen declarado? |
| `storage-pressure` | `storage` | `disk_used_percent` | ¿El sistema de archivos raíz está cerca de llenarse? |

## Cómo se decide la severidad

Una sola comparación, idéntica para las tres reglas:

```text
valor ≥ umbral crítico      → critical
valor ≥ umbral advertencia  → warning
en otro caso                → no hay hallazgo
```

Umbrales por omisión: **advertencia 80 %**, **crítico 95 %**. Se pueden cambiar
por captura (`-w`, `-c`) o de forma persistente en la interfaz gráfica. Se exige
`1 ≤ advertencia < crítico ≤ 100`.

Solo se evalúa una métrica si existe y está en `[0, 100]`. Una métrica ausente
**no** produce un hallazgo ni cuenta como «normal»: deja la superficie fuera de
la evaluación, y eso se refleja en `coverage`.

## Cómo se decide el veredicto

```text
algún hallazgo critical          → critical
algún hallazgo warning           → warning
ninguna regla superó el umbral   → normal
ninguna métrica evaluable        → unknown
```

`unknown` es la salida honesta cuando el sensor no vio lo suficiente para
opinar. Nunca se degrada a `normal`.

## Qué es un hallazgo, y qué no

Cada hallazgo lleva `id`, `severity`, `evidence` (el número que lo disparó) y
`recommendation`. Lo que **no** lleva es una atribución de causa.

Son **heurísticas de presión de recursos**. Un `cpu-pressure` crítico es
compatible con una compilación, un juego, una copia de seguridad, un bucle mal
escrito, un minero de criptomonedas o un proceso de respaldo que nadie recuerda
haber programado. El sensor no distingue entre esos casos y **no finge
distinguirlos**: dice que mires ahí.

## Por qué solo tres reglas

Porque son las tres que esta versión puede sostener con una fuente verificable
(`/proc/stat`, `/proc/meminfo`, `statvfs`), sin privilegios, sin leer argumentos
de procesos y sin ejecutar comandos externos.

Añadir reglas de persistencia, integridad o firma exigiría leer rutas del
sistema, correlacionar con una línea base conocida y sostener falsos positivos.
Eso está en el [roadmap](ROADMAP.md) (0.2), no en el catálogo de hoy. Lo que no
está implementado aparece como `unavailable` en `coverage`, no como «sin
hallazgos».

## Lo que no hay en 0.1.0

- Sin línea base: no se compara con un estado bueno conocido, así que no hay
  alertas de tipo `-change` como en las ediciones de Windows y macOS.
- Sin correlación: los hallazgos no se agrupan en incidentes.
- Sin reglas sostenidas en el tiempo: una regla mira **una** muestra, no varias
  consecutivas.
- Sin MITRE ATT&CK: las reglas de presión de recursos no se mapean a técnicas sin
  forzar la lectura, y preferimos no hacerlo.

## Estabilidad de los identificadores

Un identificador de regla es parte del [contrato de
evidencia](CONTRATO_EVIDENCIA.md): no se renombra, no se reutiliza para otra
cosa y no desaparece sin subir `schema_version`. Si construyes algo que consuma
`findings[].id`, puedes confiar en eso.
