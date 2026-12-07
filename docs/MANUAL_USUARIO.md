# Manual de usuario

Este manual explica **qué es cada cosa** que muestra RootCause, en claro. Si
buscas la lista seca de opciones, está en [`CLI.md`](CLI.md).

## 1. Qué hace, en una frase

Mira cómo está el equipo **en este instante**, lo compara con los límites que tú
decides y te entrega un informe que dice: el veredicto, qué encontró, y **qué
partes no pudo mirar**.

No vigila en segundo plano. No hay servicio, ni demonio, ni arranque
automático: cada captura la pides tú.

## 2. La primera captura

```sh
rootcause-linux-inspector status
```

Verás algo así:

```text
ROOTCAUSE · Linux Inspector 0.1.0
Captura 2026-12-07T14:58:00+00:00 · alcance linux-visible-environment
Linux 6.8.0-45-generic · x86_64

VEREDICTO NORMAL  evaluación partial · umbrales 80/95 %

RECURSOS
  CPU                         7.0 %   8 CPU lógicas · muestra 200 ms
  RAM                        61.3 %   3.0 GiB disponibles de 7.7 GiB
  Disco /                    42.0 %   180.2 GiB libres de 467.9 GiB
  Procesos visibles             312   recuento, sin nombres ni argumentos
  Red                    rx 4.2 GiB   tx 812.4 MiB · contadores acumulados, no conexiones

HALLAZGOS (0)
  ninguno en las reglas evaluadas; no certifica seguridad
...
```

## 3. Cómo se lee el informe

### Veredicto

| Veredicto | Qué significa |
|---|---|
| `normal` | Ninguna regla evaluada alcanzó el umbral de advertencia |
| `warning` | Al menos una regla pasó el umbral de advertencia |
| `critical` | Al menos una regla pasó el umbral crítico |
| `unknown` | **Ninguna regla pudo evaluarse.** No es «todo bien»: es «no vi nada» |

### Evaluación (`assessment`)

Siempre dice `partial` en esta versión, y es a propósito: hay superficies —el
kernel, la persistencia, la integridad de archivos— que este sensor **no mira**.
Mientras eso siga así, nunca dirá `complete`.

### Cobertura

La lista de superficies con su estado:

- `available` — se inspeccionó.
- `partial` — se inspeccionó lo visible, pero el entorno puede ocultar cosas
  (típico en contenedores y máquinas virtuales).
- `unavailable` — no se inspeccionó, y dice por qué.

**Esta es la sección más importante del informe.** Una puntuación buena sobre un
equipo medio inspeccionado no es una buena noticia; es una noticia incompleta.

### Hallazgos

Cada hallazgo trae cuatro cosas: el identificador de la regla, la severidad, la
evidencia (el número que la disparó) y una acción recomendada.

Un hallazgo **no dice que tengas malware**. Dice que un recurso está bajo
presión y **dónde mirar** a continuación.

## 4. Qué significa cada métrica, con su letra pequeña

| Métrica | Lectura correcta | Letra pequeña |
|---|---|---|
| **CPU** | Porcentaje de uso durante la ventana de muestreo | Es una **muestra de 200 ms**, no un promedio del día. Un pico momentáneo la sube; repite la captura antes de concluir |
| **RAM** | Porcentaje usado según `MemAvailable` | No cuenta swap. Linux usa memoria libre como caché: un número alto no siempre es un problema |
| **Disco** | Uso del sistema de archivos **raíz** (`/`) | No mira `/home` si está en otra partición, ni otros puntos de montaje |
| **Procesos visibles** | Cuántos procesos ve tu usuario | Es un **recuento**. No se leen nombres ni argumentos, a propósito |
| **Red** | Bytes rx/tx **acumulados** desde el arranque, sin `lo` | No son conexiones, ni tráfico por aplicación, ni velocidad actual |

## 5. Umbrales

Por omisión: advertencia `80 %`, crítico `95 %`. Dos formas de cambiarlos:

```sh
# Solo para esta captura
rootcause-linux-inspector status -w 70 -c 90
```

O de forma persistente, en la sección **Configuración** de la interfaz gráfica.
Debe cumplirse `1 ≤ advertencia < crítico ≤ 100`; cualquier otra combinación se
rechaza con un error claro.

El umbral de disco merece criterio propio: en un equipo con disco grande, `80 %`
puede ser muchísimo espacio libre todavía.

## 6. Guardar evidencia

```sh
rootcause-linux-inspector export -o "evidencia-$(date -u +%Y%m%dT%H%M%SZ).json"
```

Dos cosas que conviene saber:

1. **Si el archivo existe, el comando falla.** No se pisa evidencia previa. Si
   quieres varios informes, fecha el nombre como en el ejemplo.
2. **El archivo no va firmado.** Si lo vas a usar como respaldo de algo, guarda
   el original y su hash (`sha256sum`) fuera del equipo.

Antes de adjuntarlo a un ticket, ábrelo: contiene la versión del kernel, la
arquitectura y las métricas del equipo.

## 7. Historial

Las capturas se guardan en una base SQLite local, con un tope de **100**: al
insertar la 101 se descarta la más antigua.

```sh
rootcause-linux-inspector history -n 10
rootcause-linux-inspector history --clear
```

`--clear` borra los registros de la base. Es un borrado lógico: **no garantiza**
que los bloques desaparezcan del disco.

## 8. La interfaz gráfica

```sh
rootcause-linux-inspector gui
```

Nueve secciones en la barra lateral:

| Sección | Qué muestra |
|---|---|
| **Resumen** | Semáforo del veredicto, hallazgos y las tres métricas principales |
| **Recursos** | CPU, RAM y disco en detalle |
| **Procesos** | El recuento de procesos visibles |
| **Red** | Contadores acumulados rx/tx |
| **Cobertura** | Qué se inspeccionó y qué no, con el motivo |
| **Historial** | Capturas guardadas; se puede abrir una y borrar todo |
| **Configuración** | Umbrales persistentes |
| **Manual** | Resumen de esto mismo, dentro de la aplicación |
| **Acerca** | Versión, licencia y estado del proyecto |

Atajos: `F5` captura · `Ctrl+E` exporta · `Ctrl+1…9` cambia de sección.

La ventana abre **sin captura**: pulsa Capturar o `F5` para la primera. Es
deliberado — nada se mide sin que lo pidas.

## 9. Cuándo usar esto y cuándo usar otra cosa

**Úsalo cuando** quieras una foto reproducible, con sus límites por escrito,
para adjuntar a un ticket o comparar con la de ayer.

**Usa otra herramienta cuando** necesites:

- mirar el equipo **en vivo** y por proceso → `btop`, `glances`, `htop`;
- auditar el **endurecimiento** del sistema → `lynis`;
- inventariar **hardware** → `inxi`;
- **series temporales** y alertas → netdata, Prometheus;
- consultar una **flota** → osquery.

Comparativa razonada en [`COMPARATIVA_OSS.md`](COMPARATIVA_OSS.md).

## 10. Problemas frecuentes

| Síntoma | Causa y salida |
|---|---|
| `Esta edición requiere Linux.` | Se ejecutó en otro sistema. Usa la edición de Windows o macOS |
| `No module named 'tkinter'` al abrir `gui` | Falta Tk. Instálalo según tu distribución ([`INSTALACION.md`](INSTALACION.md)); la CLI no lo necesita |
| `Se requiere 1 <= advertencia < crítico <= 100` | Umbrales inválidos |
| `Directorio inseguro` | El directorio de estado es un enlace simbólico o no es tuyo. Bórralo y vuelve a ejecutar |
| `FileExistsError` al exportar | El archivo de destino ya existe. Por diseño no se sobrescribe |
| Veredicto `unknown` | Ninguna métrica se pudo leer. Revisa `coverage` y que `/proc` esté montado |
| Métricas raras dentro de un contenedor | `/proc` refleja el anfitrión. El informe lo declara en `scope` |

## 11. Lo que este programa no es

- No es un **antivirus** ni un **EDR**: no detecta malware por firma ni elimina
  nada.
- No es un **escáner de vulnerabilidades**: no mira versiones ni CVE.
- No es **monitorización continua**: no hay demonio ni alertas push.
- No es una **prueba de intrusión**: un veredicto `normal` no es un certificado
  de que el equipo esté limpio.

> **Diagnóstico primero. Intervención después.**
