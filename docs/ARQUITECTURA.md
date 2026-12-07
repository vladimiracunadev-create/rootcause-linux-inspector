# Arquitectura

## Módulos

```text
rootcause/
├── __init__.py     versión única del producto (fuente de verdad: VERSION + __version__)
├── __main__.py     punto de entrada de `python3 -m rootcause`
├── cli.py          argparse, formateadores de texto, códigos de salida
├── core.py         colectores por superficie, catálogo de reglas y evaluación
├── store.py        persistencia SQLite con permisos restrictivos y exportación exclusiva
└── gui.py          interfaz Tk: barra lateral y panel de detalle
```

```mermaid
flowchart LR
    subgraph fuentes["Fuentes locales de solo lectura"]
        A["/proc/stat"]
        B["/proc/meminfo"]
        C["statvfs(/)"]
        D["/proc"]
        E["/proc/net/dev"]
    end
    subgraph nucleo["core.py"]
        F["Colectores por superficie<br/>cada uno falla por separado"]
        G["Motor de reglas<br/>3 reglas · umbrales"]
        H["Captura<br/>metrics + coverage + findings + verdict"]
    end
    subgraph salidas["Interfaces"]
        I["cli.py<br/>texto · JSON · códigos de salida"]
        J["gui.py<br/>Tk · 9 secciones"]
        K["store.py<br/>SQLite 0600 · export O_EXCL"]
    end

    A & B & C & D & E --> F --> G --> H
    H --> I
    H --> J
    H --> K
```

## Reglas de diseño

1. **`core.py` no conoce la interfaz.** Devuelve un diccionario; quien lo pinte
   es problema de `cli.py` o de `gui.py`. Añadir un exportador no toca los
   colectores.
2. **Cada colector falla por separado.** Un `collect(key, fn)` envuelve cada
   superficie: si una lanza, la captura continúa y esa superficie queda
   `unavailable` con el motivo. Una fuente ilegible nunca aborta el informe ni
   se convierte en un cero silencioso.
3. **El estado parcial es obligatorio.** `assessment` sale `partial` mientras
   existan superficies sin inspeccionar, y en 0.1.0 existen. Es un invariante,
   no un valor calculado al vuelo.
4. **El catálogo de reglas es dato, no código disperso.** `core.RULES` es la
   fuente única: la evaluación la recorre y el comando `rules` la publica. La
   documentación no puede desincronizarse del binario.
5. **Solo lectura, sin privilegios, sin red, sin procesos hijos.** No hay
   `subprocess`, no hay sockets y no se escribe fuera del directorio de estado
   y de lo que el usuario exporte.
6. **La evidencia no se pisa.** La exportación usa `O_CREAT|O_EXCL|O_NOFOLLOW`
   con permisos `0600`. No hay opción de forzar.

## Decisiones y por qué

### Python y Tk, no Rust

Las ediciones de Windows, macOS y Server están en Rust con egui. Esta edición
usa Python de la biblioteca estándar más Tk. El motivo es la **facilidad de
ejecución en el escenario real de una estación Linux**: descomprimir un ZIP y
ejecutar, sin toolchain, sin `cargo`, sin `pip install` y sin conexión. Python 3
está presente en prácticamente cualquier distribución moderna.

El costo asumido: no hay binario único ni rendimiento comparable. Para el
trabajo que hace esta edición —una muestra de 200 ms cada vez que el usuario la
pide— el costo es irrelevante.

**La interfaz replica la organización de la familia, no comparte código
gráfico.** Lo que se comparte de verdad es el
[contrato de evidencia](CONTRATO_EVIDENCIA.md).

### SQLite, no archivos JSON sueltos

La retención («quédate con las 100 últimas») y la escritura concurrente desde
la GUI y la CLI se resuelven con una transacción, no con lógica de directorio.
`INSERT` y `DELETE` de la retención van en el mismo `with self.db`.

### Texto legible por omisión, JSON explícito

Las herramientas del ecosistema (`btop`, `glances`, `inxi`) son legibles por
omisión. El JSON se pide con `--json` o `-f json`, para que un cambio de
formato de texto nunca rompa un script que pidió JSON a propósito.

### Códigos de salida al estilo de los chequeos de monitorización

`--exit-code` traduce el veredicto a `0/1/2/3`. Es opcional a propósito: sin esa
opción, `0` significa «el programa funcionó», que es lo que espera cualquier
script. Y `3` (`unknown`) existe para que «no pude medir» no se confunda nunca
con «está todo bien».

## Lo que no hay todavía

Autocaptura, línea base, comparación A/B entre capturas, internacionalización,
temas, firma de artefactos, exportadores a Prometheus o a formato de chequeo, y
reglas sostenidas sobre varias muestras. Prioridades en [`ROADMAP.md`](ROADMAP.md).
