# Capacidades y límites

Un sensor que no publica sus límites no es honesto. Esta es la lista completa de
lo que esta versión hace y de lo que no hace.

## Lo que hace

| Capacidad | Estado |
|---|---|
| Muestra puntual de uso de CPU, con CPU lógicas y ventana configurable | ✅ |
| Memoria total, disponible y porcentaje usado | ✅ |
| Uso del sistema de archivos raíz, total y libre | ✅ |
| Recuento de procesos visibles | ✅ |
| Contadores de red acumulados rx/tx, excluyendo `lo` | ✅ |
| Indicio de entorno Crostini o contenedor | ✅ |
| Tres reglas de presión con umbrales configurables | ✅ |
| Veredicto `normal`/`warning`/`critical`/`unknown` | ✅ |
| Cobertura declarada por superficie, con motivo | ✅ |
| Historial local de 100 capturas en SQLite | ✅ |
| Exportación JSON con creación exclusiva | ✅ |
| Interfaz gráfica local con nueve secciones | ✅ |
| CLI con formato texto y JSON, y códigos de salida | ✅ |
| Operación sin red, sin privilegios y sin dependencias | ✅ |

## Lo que no hace

### Seguridad profunda

| Superficie | Por qué queda fuera |
|---|---|
| Kernel y módulos cargados | Requiere leer e interpretar `/proc/modules` y contrastar con una línea base; sin eso, el dato no es accionable |
| Persistencia (`systemd`, `cron`, perfiles de shell, `.desktop` de autoarranque) | Necesita línea base y detección de cambios, planificado para 0.2 |
| Integridad de archivos críticos | Necesita hashes de referencia y un modelo de confianza |
| Firma y procedencia de binarios | Sin infraestructura de verificación en esta edición |
| SELinux, AppArmor, firewall del host | No se consulta el estado de los controles |
| Paquetes pendientes de parche o CVE | No es un escáner de vulnerabilidades |
| Registros del sistema (`journald`, `auth.log`) | No se leen registros protegidos; requeriría pertenencia a grupos adicionales |
| Rootkits y ocultamiento en el kernel | Un proceso oculto al kernel también lo está para este sensor |

### Observación

| Límite | Detalle |
|---|---|
| Sin vigilancia continua | No hay demonio, servicio ni autocaptura. Cada captura es explícita |
| Sin detalle por proceso | Solo el recuento. No se leen nombres ni argumentos, por discreción |
| Sin conexiones por proceso | Los contadores de red son agregados y acumulativos |
| Sin otros puntos de montaje | El disco se refiere exclusivamente a `/` |
| Sin swap, GPU, temperaturas, batería ni E/S por disco | Fuera de alcance en 0.1.0 |
| Sin series temporales | El historial guarda capturas, no métricas muestreadas |
| Sin línea base ni comparación A/B | Planificado para 0.1.x y 0.2 |

### Producto

| Límite | Detalle |
|---|---|
| Sin paquetes nativos | No hay `.deb`, `.rpm`, AppImage ni Flatpak en esta versión |
| Sin firma de artefactos | Los ZIP de release llevan SHA-256, no firma del autor |
| Sin internacionalización | Interfaz y documentación solo en español |
| Sin accesibilidad verificada | Lector de pantalla y contraste no auditados |
| Sin validación en equipos físicos | Registro abierto en [`VALIDACION.md`](VALIDACION.md) |

## Precisión: lo que las cifras no significan

- **CPU**: una muestra de 200 ms. Un pico la dispara; no es un promedio
  sostenido. Para una lectura más estable, `--sample-ms 1000`.
- **RAM**: basada en `MemAvailable`. No contabiliza swap ni distingue la caché
  recuperable del uso real de las aplicaciones.
- **Disco**: `/` solamente. Si `/home`, `/var` o `/tmp` están en otra partición,
  no aparecen.
- **Procesos**: solo los visibles para tu usuario. Con `hidepid` montado, el
  recuento es menor que el real y el programa no puede saberlo.
- **Red**: acumulado desde el arranque de la interfaz. Dos capturas seguidas
  permiten una diferencia, pero el programa no la calcula por ti en 0.1.0.
- **Contenedores y máquinas virtuales**: `/proc` puede reflejar el anfitrión y
  no las cuotas efectivas del cgroup. El informe lo declara en `scope` y en
  `coverage.host_scope`; no se presentan esas cifras como límites del
  contenedor.
- **Crostini**: se inspecciona el contenedor Linux, **no ChromeOS**.

## Qué significa `assessment: partial`

Todas las capturas de 0.1.0 salen con `assessment: partial`, y seguirá siendo
así mientras existan superficies sin inspeccionar. El campo no es un adorno: es
la forma de impedir que un veredicto `normal` se lea como un certificado de
salud.

**Una superficie no observable no equivale a ausencia de riesgo.**
