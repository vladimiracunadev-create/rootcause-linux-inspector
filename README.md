# RootCause Linux Inspector

```text
╔═══════════════════════════════════════════════════════════════════════════════════╗
║                                                                                   ║
║  ██████╗  ██████╗  ██████╗ ████████╗ ██████╗  █████╗ ██╗   ██╗███████╗███████╗    ║
║  ██╔══██╗██╔═══██╗██╔═══██╗╚══██╔══╝██╔════╝ ██╔══██╗██║   ██║██╔════╝██╔════╝    ║
║  ██████╔╝██║   ██║██║   ██║   ██║   ██║      ███████║██║   ██║███████╗█████╗      ║
║  ██╔══██╗██║   ██║██║   ██║   ██║   ██║      ██╔══██║██║   ██║╚════██║██╔══╝      ║
║  ██║  ██║╚██████╔╝╚██████╔╝   ██║   ╚██████╗ ██║  ██║╚██████╔╝███████║███████╗    ║
║  ╚═╝  ╚═╝ ╚═════╝  ╚═════╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝ ╚═════╝╚══════╝╚══════╝      ║
║                                                                                   ║
║                      L I N U X   I N S P E C T O R                                ║
║        Diagnóstico forense de estación · Python estándar + Tk · v0.1.0            ║
╚═══════════════════════════════════════════════════════════════════════════════════╝
```

[![CI](https://github.com/vladimiracunadev-create/rootcause-linux-inspector/actions/workflows/ci.yml/badge.svg)](https://github.com/vladimiracunadev-create/rootcause-linux-inspector/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-%E2%89%A5%203.10-blue.svg)](pyproject.toml)
[![Dependencias](https://img.shields.io/badge/dependencias-cero-success.svg)](pyproject.toml)
[![Plataforma](https://img.shields.io/badge/plataforma-Linux-lightgrey.svg)](docs/INSTALACION.md)
[![Reglas](https://img.shields.io/badge/reglas-3-informational.svg)](docs/DETECCION.md)
[![Telemetría](https://img.shields.io/badge/telemetr%C3%ADa%20a%20terceros-cero-success.svg)](docs/POLITICA_DE_PRIVACIDAD_LOCAL.md)
[![Version](https://img.shields.io/badge/version-0.1.0-green.svg)](CHANGELOG.md)
[![Estado](https://img.shields.io/badge/estado-alfa%20%C2%B7%20validaci%C3%B3n%20f%C3%ADsica%20pendiente-orange.svg)](docs/VALIDACION.md)
[![Release](https://img.shields.io/badge/release-v0.1.0%20prerelease-blue.svg)](https://github.com/vladimiracunadev-create/rootcause-linux-inspector/releases/tag/v0.1.0)

🌐 **[Página del producto →](https://vladimiracunadev-create.github.io/rootcause-linux-inspector/)**
· ⬇️ **[Descargar v0.1.0 →](https://github.com/vladimiracunadev-create/rootcause-linux-inspector/releases/tag/v0.1.0)** (prerelease · ZIP, wheel y sdist con SHA-256)

📘 **[Manual de usuario →](docs/MANUAL_USUARIO.md)**
· 🖥️ **[Referencia de la CLI →](docs/CLI.md)**
· 🛡️ **[Qué detecta y qué no →](docs/CAPABILITIES.md)**
· 🧭 **[Comparativa con el open source →](docs/COMPARATIVA_OSS.md)**

---

**RootCause Linux Inspector es la edición Linux de la familia
[RootCause](#familia-rootcause):** un sensor de diagnóstico que toma una
muestra puntual de la presión de recursos del equipo, la evalúa contra umbrales
propios y entrega un informe con **veredicto, hallazgos y cobertura declarada**.

> **Diagnóstico primero. Intervención después.**

Hereda la razón de existir de la familia: **cualquier distorsión anómala de los
recursos —CPU, memoria, disco, procesos, red— puede ser el primer indicio de
que algo está ocurriendo.** Esta edición responde la parte observable de esa
pregunta en una estación Linux, **sin pedir privilegios y sin instalar nada en
el sistema**.

Y hereda también la regla que ordena el proyecto: **si una superficie no se pudo
inspeccionar, el informe lo dice.** Un veredicto `normal` describe únicamente
las reglas que se pudieron evaluar; nunca se lee como un certificado de salud.

Es un **sensor de apoyo a la decisión**, no un antivirus, no un EDR y no un
escáner de vulnerabilidades: no elimina nada, no bloquea nada y no modifica el
equipo.

---

## ⚡ Inicio rápido

Sin instalar nada, desde la raíz del repositorio:

```sh
git clone https://github.com/vladimiracunadev-create/rootcause-linux-inspector.git
cd rootcause-linux-inspector
python3 -m rootcause status          # captura legible en el terminal
python3 -m rootcause gui             # interfaz gráfica (requiere Tk)
```

Como comando del sistema, para el usuario actual:

```sh
pipx install .                       # o: make install
rootcause-linux-inspector status
rootcause-linux-inspector --help
```

O desde el release, sin clonar:

```sh
pipx install rootcause_linux_inspector-0.1.0-py3-none-any.whl
sha256sum -c SHA256SUMS.txt          # verifica antes de instalar
```

> Requisitos, Tk por distribución, Crostini y desinstalación →
> [`docs/INSTALACION.md`](docs/INSTALACION.md)

---

## 🔍 Qué problema resuelve

Preguntas concretas que el equipo no responde en una sola vista, y que además
quedan por escrito:

| Pregunta | Cómo ayuda RootCause |
|---|---|
| ¿El equipo está realmente saturado o es una impresión? | Veredicto con umbrales explícitos sobre CPU, RAM y disco raíz |
| ¿Cómo dejo constancia de cómo estaba el equipo a esta hora? | `export` escribe evidencia JSON fechada que **no sobrescribe** la anterior |
| ¿Esto empeoró o siempre estuvo así? | Historial local de hasta 100 capturas, comparables entre sí |
| ¿Qué partes del equipo **no** se revisaron? | Bloque `coverage`: cada superficie con estado y motivo |
| ¿Puedo vigilarlo desde cron sin montar un servidor de métricas? | `status --quiet --exit-code` devuelve el veredicto como código de salida |
| ¿Esto mide mi contenedor o la máquina anfitriona? | `scope` declara Crostini o contenedor cuando los detecta |

---

## 🧪 Qué observa hoy

| Superficie | Qué mide | Fuente |
|---|---|---|
| **CPU** | Uso en una ventana de muestreo de 200 ms (configurable) y CPU lógicas | `/proc/stat` |
| **Memoria** | Porcentaje usado, total y disponible | `/proc/meminfo` |
| **Almacenamiento** | Uso del sistema de archivos **raíz**, total y libre | `statvfs` vía `shutil` |
| **Procesos** | **Recuento** de procesos visibles, sin nombres ni argumentos | `/proc` |
| **Red** | Contadores **acumulados** rx/tx, excluyendo `lo` | `/proc/net/dev` |
| **Alcance del anfitrión** | Indicio de Crostini o contenedor | marcadores en el sistema de archivos |

### Y lo que no observa

Un sensor que no publica sus límites no es honesto. Esta versión **no**
inspecciona kernel ni módulos, persistencia (`systemd`, `cron`, perfiles de
shell), integridad de archivos, registros protegidos, firmas de binarios,
conexiones por proceso, SELinux/AppArmor ni paquetes pendientes de parche. Nada
de eso se evalúa, y por eso el informe sale siempre con `assessment: partial`.

La lista completa, superficie por superficie, está en
[`docs/CAPABILITIES.md`](docs/CAPABILITIES.md).

---

## 📏 Reglas publicadas

Las reglas las publica el propio programa con `rootcause-linux-inspector rules`:

| Regla | Pregunta que responde | Severidad |
|---|---|---|
| `cpu-pressure` | ¿La CPU estaba saturada durante la ventana de muestreo? | `warning` al alcanzar el umbral de advertencia · `critical` al alcanzar el crítico |
| `memory-pressure` | ¿La memoria disponible quedó por debajo del margen declarado? | ídem |
| `storage-pressure` | ¿El sistema de archivos raíz está cerca de llenarse? | ídem |

Son **heurísticas de presión de recursos**, no detección de malware por firma.
Un hallazgo dice *dónde mirar*, no *qué* es. Detalle y umbrales por omisión en
[`docs/DETECCION.md`](docs/DETECCION.md).

---

## 🖥️ Interfaz

### Línea de comandos

```text
rootcause-linux-inspector [comando] [opciones]

  status     Captura el estado actual y lo muestra
  export     Captura y escribe la evidencia JSON en un archivo nuevo
  history    Lista las capturas guardadas en el historial local
  rules      Lista las reglas de detección publicadas por este binario
  coverage   Muestra qué superficies se inspeccionan y cuáles no
  gui        Abre la interfaz gráfica local (comando por omisión)
```

Convenciones del sector, por si ya tienes el músculo: `-h/--help`,
`-V/--version`, `-f/--format text|json`, `--json`, `-q/--quiet`,
`-o/--output ARCHIVO`, `-n/--limit N`, `-w/--warning PCT`, `-c/--critical PCT`,
`--color auto|always|never` y respeto de la variable `NO_COLOR`. Referencia
completa en [`docs/CLI.md`](docs/CLI.md) y en la página de manual
(`man rootcause-linux-inspector` tras `make man`).

### Interfaz gráfica

Barra lateral con nueve secciones —Resumen, Recursos, Procesos, Red, Cobertura,
Historial, Configuración, Manual y Acerca—, semáforo de veredicto y exportación
con diálogo de archivo. Atajos: `F5` captura · `Ctrl+E` exporta ·
`Ctrl+1…9` cambia de sección. Sin servidor HTTP, sin navegador embebido y sin
proceso en segundo plano.

---

## 🗃️ Evidencia

Cada captura es un objeto JSON con contrato versionado
([`docs/CONTRATO_EVIDENCIA.md`](docs/CONTRATO_EVIDENCIA.md)):

```json
{
  "schema_version": "0.1",
  "product": "rootcause-linux-inspector",
  "version": "0.1.0",
  "captured_at": "2026-12-07T14:58:00.011138+00:00",
  "scope": "linux-visible-environment",
  "platform": { "system": "Linux", "kernel": "6.8.0-45-generic", "architecture": "x86_64" },
  "thresholds": { "warning": 80, "critical": 95 },
  "coverage": {
    "cpu": { "status": "available", "reason": "Fuente local accesible" },
    "security": { "status": "unavailable", "reason": "No se inspeccionan kernel, persistencia, integridad ni registros protegidos en 0.1.0." }
  },
  "metrics": { "cpu_percent": 96.0, "memory_used_percent": 50.0, "disk_used_percent": 10.0 },
  "findings": [
    { "id": "cpu-pressure", "severity": "critical", "evidence": "CPU: 96.0%", "recommendation": "…" }
  ],
  "verdict": "critical",
  "assessment": "partial"
}
```

`export` usa creación exclusiva: **si el archivo existe, falla**. La evidencia
previa no se pisa nunca. Las exportaciones no van firmadas: para cadena de
custodia, conserva el original y su hash fuera del equipo.

---

## 🔁 Integración

Códigos de salida al estilo de los chequeos de monitorización, solo con
`--exit-code`: `0` normal · `1` warning · `2` critical · `3` unknown (ninguna
regla pudo evaluarse). Sin esa opción, `0` es ejecución correcta y `1` es error.

```sh
# cron: avisa solo cuando hay algo que mirar
rootcause-linux-inspector status --quiet --exit-code -w 85 -c 95 \
  || rootcause-linux-inspector export -o "/var/tmp/rootcause-$(date -u +%Y%m%dT%H%M%SZ).json"

# puerta en CI o en un runner
rootcause-linux-inspector status --no-store --json | jq -r '.verdict'
```

---

## 🧭 Comparativa con herramientas afines

| Herramienta | Para qué es mejor | Dónde encaja RootCause |
|---|---|---|
| [`glances`](https://github.com/nicolargo/glances), [`btop`](https://github.com/aristocratos/btop), [`htop`](https://htop.dev) | Observación **continua** y en vivo, con muchísimo más detalle por proceso | RootCause toma una muestra puntual y la deja **por escrito**, con veredicto y cobertura |
| [`inxi`](https://smxi.org/docs/inxi.htm) | Inventario de hardware y sistema para pegar en un foro | RootCause no inventaría: evalúa presión y la contrasta con umbrales |
| [`lynis`](https://github.com/CISOfy/lynis) | Auditoría de endurecimiento y cumplimiento | Complementario: RootCause no audita configuración de seguridad |
| [`osquery`](https://osquery.io) | Consultar una flota entera con SQL | RootCause es de un equipo, sin servidor, sin agente y sin esquema que aprender |
| [`netdata`](https://github.com/netdata/netdata), Prometheus + node_exporter | Series temporales, alertas y paneles de flota | RootCause no monta infraestructura: un comando y un JSON |

Si lo que necesitas es mirar el equipo en vivo, usa `btop` o `glances`: son
mejores en eso y no pretendemos competir. RootCause aporta otra cosa — **una
captura reproducible, con cobertura declarada y sin dependencias**, que puedes
adjuntar a un ticket. El análisis largo, con licencias y qué conviene tomar de
cada proyecto, está en [`docs/COMPARATIVA_OSS.md`](docs/COMPARATIVA_OSS.md).

---

## 🔒 Privacidad y seguridad

- **Cero red.** El programa no abre sockets ni resuelve nombres. No hay
  telemetría, ni analítica, ni comprobación de actualizaciones.
- **Cero privilegios.** No usa `sudo`, no escala y no modifica el equipo.
- **Cero dependencias de terceros.** Solo biblioteca estándar y Tk.
- **Discreción por diseño.** No lee los argumentos de los procesos ni sus
  nombres: solo el recuento.
- **Estado local restringido.** Directorio `0700`, base `0600`, sin seguir
  enlaces simbólicos (`O_NOFOLLOW`) y verificando propiedad del directorio.
- **Revísalo antes de compartirlo.** Un informe incluye kernel, arquitectura y
  métricas del equipo.

Detalle en [`docs/POLITICA_DE_PRIVACIDAD_LOCAL.md`](docs/POLITICA_DE_PRIVACIDAD_LOCAL.md)
y reporte de vulnerabilidades en [`SECURITY.md`](SECURITY.md).

---

## 📚 Documentación

| Documento | Para qué |
|---|---|
| [`docs/MANUAL_USUARIO.md`](docs/MANUAL_USUARIO.md) | Qué es cada cosa, en claro, sin jerga |
| [`docs/INSTALACION.md`](docs/INSTALACION.md) | Requisitos, Tk por distribución, instalación y desinstalación |
| [`docs/CLI.md`](docs/CLI.md) | Referencia completa de comandos, opciones y códigos de salida |
| [`docs/DETECCION.md`](docs/DETECCION.md) | Las reglas, sus umbrales y cómo se decide la severidad |
| [`docs/CAPABILITIES.md`](docs/CAPABILITIES.md) | Qué hace y, sobre todo, qué **no** hace esta versión |
| [`docs/CONTRATO_EVIDENCIA.md`](docs/CONTRATO_EVIDENCIA.md) | El esquema del JSON, campo por campo |
| [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) | Módulos, decisiones y por qué Python en esta edición |
| [`docs/COMPARATIVA_OSS.md`](docs/COMPARATIVA_OSS.md) | Frente a glances, btop, inxi, lynis, osquery y netdata |
| [`docs/POLITICA_DE_PRIVACIDAD_LOCAL.md`](docs/POLITICA_DE_PRIVACIDAD_LOCAL.md) | Qué datos se tocan, dónde quedan y cómo borrarlos |
| [`docs/VALIDACION.md`](docs/VALIDACION.md) | Qué se probó de verdad y qué sigue pendiente |
| [`docs/CHECKLIST_RELEASE.md`](docs/CHECKLIST_RELEASE.md) | Puerta de lanzamiento antes de etiquetar |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | Qué viene en 0.1.x, 0.2 y 0.3 |

---

## Familia RootCause

| Edición | Plataforma | Tecnología |
|---|---|---|
| [rootcause-windows-inspector](https://github.com/vladimiracunadev-create/rootcause-windows-inspector) | Windows 10/11 | Rust + egui |
| [rootcause-macos-inspector](https://github.com/vladimiracunadev-create/rootcause-macos-inspector) | macOS | Rust |
| **rootcause-linux-inspector** | **Linux (estación)** | **Python estándar + Tk** |
| [rootcause-server](https://github.com/vladimiracunadev-create/rootcause-server) | Servidores y su red | Rust |
| [rootcause-mobile-inspector](https://github.com/vladimiracunadev-create/rootcause-mobile-inspector) | Android · iOS | Flutter |
| [rootcause-web-inspector](https://github.com/vladimiracunadev-create/rootcause-web-inspector) | Navegador | MV3 + panel local |
| [rootcause-qr-inspector](https://github.com/vladimiracunadev-create/rootcause-qr-inspector) | QR y códigos de barras | Flutter |

Las ediciones **comparten el contrato de evidencia y la organización de la
interfaz, no el código**. Para servidores usa RootCause Server: esta edición
está pensada para una estación de trabajo.

---

## 🧾 Estado del proyecto

**Alfa (0.1.0).** El código está probado —37 pruebas unitarias y captura real en
Linux— pero la **validación en equipos físicos sigue pendiente** y se registra
abierta en [`docs/VALIDACION.md`](docs/VALIDACION.md). No se declara soporte
certificado de distribuciones ni arquitecturas hasta completarla, y no se
entregan `.deb`, AppImage ni binario en esta versión.

```sh
make check      # lint + pruebas + captura sin almacenamiento
make test       # python3 -m unittest discover -s tests -v
```

---

## Contribuir y licencia

Lee [`CONTRIBUTING.md`](CONTRIBUTING.md) y el
[código de conducta](CODE_OF_CONDUCT.md). Hay dos líneas rojas: **no se
introduce telemetría** y **no se tocan los identificadores de reglas ni el
contrato de evidencia** sin subir `schema_version`.

Licencia [Apache-2.0](LICENSE). Sin garantía: los informes son diagnósticos
heurísticos, no pruebas de intrusión.
