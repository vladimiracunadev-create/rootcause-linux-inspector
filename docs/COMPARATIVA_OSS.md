# Comparativa con el open source de diagnóstico Linux

El ecosistema Linux de diagnóstico está muy bien resuelto. Este documento sitúa
RootCause Linux Inspector **dentro** de ese ecosistema: qué hacen mejor los
demás, dónde aporta algo distinto y qué conviene tomar de cada proyecto
respetando su licencia.

> Regla del proyecto: **si otra herramienta lo hace mejor, lo decimos.** Un
> cuadro comparativo que sale favorable en todas las filas es publicidad, no
> documentación.

## Panorama

| Herramienta | Licencia | Qué es | Dónde es imbatible |
|---|---|---|---|
| [`htop`](https://htop.dev) | GPL-2.0 | Monitor interactivo de procesos | Matar, renice y ordenar procesos a mano, en cualquier equipo |
| [`btop`](https://github.com/aristocratos/btop) | Apache-2.0 | Monitor de recursos en C++ | La vista en vivo más legible, con árbol de procesos y gráficas |
| [`glances`](https://github.com/nicolargo/glances) | LGPL-3.0 | Monitor en Python con API y exportadores | Un único programa para terminal, web y exportación a 20+ destinos |
| [`bottom`](https://github.com/ClementTsang/bottom) | MIT | Monitor en Rust | Gráficas de series en el terminal, muy configurable |
| [`inxi`](https://smxi.org/docs/inxi.htm) | GPL-3.0 | Inventario de sistema | Un volcado completo de hardware para pegar en un foro de soporte |
| [`lynis`](https://github.com/CISOfy/lynis) | GPL-3.0 | Auditoría de endurecimiento | Cientos de controles de configuración con referencias de cumplimiento |
| [`osquery`](https://osquery.io) | Apache-2.0 / GPL-2.0 | El sistema expuesto como SQL | Consultar una flota entera con una sola consulta |
| [`netdata`](https://github.com/netdata/netdata) | GPL-3.0 | Métricas en tiempo real por segundo | Paneles, alertas y retención con cero configuración |
| Prometheus + `node_exporter` | Apache-2.0 | Series temporales de flota | El estándar de hecho para alertar sobre tendencias |
| [`chkrootkit`](https://www.chkrootkit.org) · `rkhunter` | GPL-2.0 | Búsqueda de rootkits conocidos | Firmas concretas de ocultamiento |

## Dónde encaja RootCause Linux Inspector

No es un monitor en vivo, ni un auditor de endurecimiento, ni un recolector de
flota. Es un **sensor de captura puntual con cobertura declarada**. Cinco rasgos
que no suelen venir juntos:

| Rasgo | Qué implica |
|---|---|
| **Cobertura declarada** | El informe lista las superficies que **no** pudo mirar, con el motivo. La mayoría de las herramientas publica lo que midió, no lo que dejó de medir |
| **Veredicto `unknown` explícito** | Cuando nada se pudo evaluar, no se degrada a «normal» |
| **Evidencia con contrato versionado** | JSON con `schema_version`, compartido con el resto de la familia RootCause |
| **Cero dependencias y cero red** | Biblioteca estándar y Tk. Se puede ejecutar descomprimiendo un ZIP en un equipo sin conexión y sin `pip` |
| **Cero privilegios** | Nunca pide `sudo`. Lo que no se ve sin privilegios se declara como no visto |

Y la contrapartida, igual de clara:

| Limitación frente al ecosistema | Herramienta a la que deberías ir |
|---|---|
| No observa en vivo ni por proceso | `btop`, `glances`, `htop` |
| No audita configuración de seguridad | `lynis` |
| No inventaría hardware | `inxi` |
| No guarda series temporales ni alerta por tendencia | netdata, Prometheus |
| No consulta una flota | osquery |
| No busca firmas de rootkits | `chkrootkit`, `rkhunter` |
| Solo tres reglas, todas de presión de recursos | cualquiera de las anteriores tiene más cobertura |

**En resumen:** si solo vas a instalar una herramienta de diagnóstico en una
estación Linux, instala `btop` o `glances`. RootCause es útil al lado de ellas,
cuando necesitas **dejar constancia** del estado del equipo con sus límites por
escrito.

## Qué tomar de cada proyecto, y cómo

Semáforo de licencias para un proyecto Apache-2.0 como este:

| Licencia de origen | Código | Idea / diseño |
|---|---|---|
| MIT, Apache-2.0, BSD, ISC | ✅ con atribución y aviso de licencia | ✅ |
| LGPL | ⚠️ solo enlazado dinámico; no copiar fuente en este repositorio | ✅ |
| GPL-2.0, GPL-3.0, AGPL | ❌ incompatible con la distribución Apache-2.0 de este repositorio | ✅ la idea no se licencia |

Sobre esa base:

| Proyecto | Qué conviene tomar | Cómo |
|---|---|---|
| `glances` (LGPL-3.0) | La **idea** de separar colectores de presentación y de ofrecer varios exportadores con el mismo modelo de datos | Ya adoptada: `core.py` no conoce la interfaz. Nada de código copiado |
| `btop` (Apache-2.0) | La legibilidad del semáforo y la jerarquía visual | Inspiración de diseño; código no reutilizable en Python |
| `osquery` (Apache-2.0) | Publicar el **esquema** como parte del producto | Adoptado: `rules` y `coverage` como comandos de primera clase |
| `lynis` (GPL-3.0) | La disciplina de que cada control tenga identificador estable y texto de remediación | Solo la **idea**: `findings[].id` + `recommendation` |
| `inxi` (GPL-3.0) | La costumbre de no exigir privilegios y degradar con elegancia | Solo la idea |
| Nagios / chequeos de monitorización | La convención de códigos de salida `0/1/2/3` | Adoptada en `--exit-code` |
| `no-color.org` | Respetar `NO_COLOR` | Adoptado en `--color auto` |

**Nada de este repositorio deriva de código GPL.** Las coincidencias de
convención (nombres de opciones, códigos de salida) son estándares de interfaz,
no obra protegida.

## Oportunidades priorizadas

Lo que el ecosistema demuestra que vale la pena, en orden:

1. **Línea base y comparación A/B** — lo que hace valiosa una captura es la
   anterior. Es el mayor salto de valor pendiente (0.1.x–0.2).
2. **Reglas sostenidas en el tiempo** — «CPU al límite en tres muestras
   seguidas» es una señal; un pico aislado, ruido. Ya existe en RootCause
   Server.
3. **Delta de red entre capturas** — con dos contadores acumulados ya se puede
   calcular; falta exponerlo.
4. **Superficies adicionales sin privilegios** — swap, carga media, otros puntos
   de montaje, `/proc/pressure` (PSI) cuando el kernel lo ofrece.
5. **Exportadores** — Prometheus textfile y formato de chequeo de
   monitorización, para no competir con esas herramientas sino alimentarlas.

Ninguna de estas requiere `sudo`, lo que las mantiene dentro del diseño.

## Lo que este proyecto no hará

- No se convertirá en un monitor en vivo: ese hueco ya está bien cubierto.
- No pedirá privilegios para ampliar cobertura sin que el usuario lo decida.
- No desactivará protecciones del sistema operativo para ver más.
- No añadirá telemetría, ni para «mejorar el producto».
