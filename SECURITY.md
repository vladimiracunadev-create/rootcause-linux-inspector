# Política de seguridad

## Versiones mantenidas

| Versión | Estado |
|---|---|
| `0.1.x` | ✅ mantenida |
| anteriores | — no existen |

## Cómo reportar

**No abras una issue pública para una vulnerabilidad.**

Usa los **Security Advisories** del repositorio:
[Report a vulnerability](https://github.com/vladimiracunadev-create/rootcause-linux-inspector/security/advisories/new).

Incluye:

- versión afectada (`rootcause-linux-inspector --version`), distribución y
  arquitectura;
- pasos para reproducir;
- impacto esperado.

**No adjuntes** datos reales, informes privados, credenciales ni secretos. Si
necesitas enviar una captura, redáctala antes.

Respuesta estimada: dentro de **7 días naturales**. Este es un proyecto
mantenido por una persona, sin acuerdo de nivel de servicio.

## Superficie de ataque

Lo que el programa hace, y que conviene tener presente al evaluar un reporte:

- **No abre conexiones de red** ni resuelve nombres: no hay superficie remota.
- **No ejecuta procesos hijos** ni comandos externos.
- **No solicita privilegios**: se ejecuta como el usuario que lo invoca.
- **Lee** `/proc/stat`, `/proc/meminfo`, `/proc/net/dev`, las entradas de
  `/proc` y `statvfs` sobre `/`.
- **Escribe** únicamente en
  `${XDG_STATE_HOME:-~/.local/state}/rootcause-linux-inspector/` y en las rutas
  que el usuario indique con `--output`.
- Directorio de estado `0700`, base de datos `0600`, exportaciones `0600`.
- La base y las exportaciones se abren con `O_NOFOLLOW`; las exportaciones
  además con `O_EXCL`. Al iniciar se comprueba que el directorio de estado no
  sea un enlace simbólico y pertenezca al usuario actual.

Nos interesan especialmente reportes sobre: condiciones de carrera en la
creación del estado local, seguimiento de enlaces simbólicos, fuga de datos en
los informes exportados y validación insuficiente de la entrada leída de
`/proc`.

## Lo que no es una vulnerabilidad

- Que un informe no detecte una amenaza: **no es un antivirus ni un EDR**, y sus
  límites están publicados en
  [`docs/CAPABILITIES.md`](docs/CAPABILITIES.md).
- Que un veredicto `normal` no certifique seguridad: es el comportamiento
  documentado.
- Que las métricas dentro de un contenedor reflejen el anfitrión: se declara en
  `scope` y en `coverage.host_scope`.
- Que `history --clear` no borre los bloques del disco: es un borrado lógico y
  está documentado como tal.
- Que las exportaciones no vayan firmadas: declarado en el
  [contrato de evidencia](docs/CONTRATO_EVIDENCIA.md).

## Lo que esta versión no ofrece

No hay firma digital del autor en los artefactos —solo sumas SHA-256—, no hay
supervisión continua del propio programa y los informes son **diagnósticos
heurísticos**, no pruebas de intrusión.
