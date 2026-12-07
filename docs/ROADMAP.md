# Roadmap

Ordenado por lo que más aporta, no por lo que más luce. Nada de esto requiere
privilegios: una ampliación de cobertura que exija `sudo` se decide con el
usuario, no por omisión.

## 0.1.x — cerrar la entrega inicial

| Tema | Detalle |
|---|---|
| **Validación física** | Completar [`VALIDACION.md`](VALIDACION.md) en equipos reales: Debian/Ubuntu, Fedora, Arch, x86_64 y arm64 |
| **Delta de red entre capturas** | Los contadores ya son acumulados; falta exponer la diferencia respecto de la captura anterior |
| **Comparación A vs B** | Dos capturas del historial, lado a lado, en la GUI y en la CLI |
| **Accesibilidad** | Contraste, navegación completa por teclado y revisión con lector de pantalla |
| **Internacionalización** | Español e inglés, con selector persistente, como en la edición de Windows |
| **Temas** | Claro, oscuro y seguir el del sistema |
| **Superficies sin privilegios** | Swap, carga media, otros puntos de montaje y `/proc/pressure` (PSI) cuando el kernel lo ofrece |

## 0.2 — de la foto a la serie

| Tema | Detalle |
|---|---|
| **Línea base** | Un estado bueno conocido con el que comparar cada captura. Es el salto de valor más grande pendiente |
| **Reglas sostenidas** | «CPU al límite en varias muestras seguidas» en vez de un pico aislado |
| **Evaluación por superficie** | Puntuación por superficie, no solo un veredicto global |
| **Persistencia observable** | Unidades `systemd` de usuario, `cron` del usuario y perfiles de shell, contra línea base |
| **Empaquetado firmado** | `.deb` y AppImage con firma, y checksums publicados |
| **Exportadores** | Formato textfile de Prometheus y formato de chequeo de monitorización, para alimentar las herramientas del ecosistema en vez de competir con ellas |

## 0.3 — la familia, conectada

| Tema | Detalle |
|---|---|
| **Interoperabilidad verificada** | Pruebas de que un informe de esta edición se lee en las demás, y viceversa |
| **Integración opt-in entre ediciones** | Sin backend obligatorio y sin telemetría; el usuario decide cada envío |
| **Firma de evidencia** | Para cadena de custodia real, no solo hashes externos |

## Compromisos que no cambian

- **Nunca** telemetría, analítica ni comprobación de actualizaciones en línea.
- **Nunca** escalada de privilegios silenciosa.
- **Nunca** desactivar protecciones del sistema operativo para ver más.
- **Nunca** prometer acceso a APIs restringidas que no existen.
- **Nunca** declarar `assessment: complete` mientras haya superficies sin
  inspeccionar.
- **Nunca** convertir esto en un monitor en vivo: ese hueco ya está bien
  cubierto por `btop` y `glances`.
