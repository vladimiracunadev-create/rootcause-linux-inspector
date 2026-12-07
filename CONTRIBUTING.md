# Contribuir

Gracias por el interés. Este proyecto es pequeño y tiene opiniones fuertes sobre
dos o tres cosas; conocerlas de antemano ahorra trabajo a todos.

## Antes de escribir código

1. Abre una **issue** describiendo el problema o la propuesta. Para una
   superficie nueva, di **de qué fuente del sistema** saldría el dato y si
   requiere privilegios.
2. Revisa [`docs/CAPABILITIES.md`](docs/CAPABILITIES.md): algo puede estar
   fuera de alcance a propósito, no por olvido.
3. Revisa [`docs/ROADMAP.md`](docs/ROADMAP.md): puede estar ya priorizado.

## Líneas rojas

No se aceptan cambios que:

- **introduzcan telemetría**, analítica o comprobación de actualizaciones en
  línea — ni opcional, ni anónima, ni «para mejorar el producto»;
- **escalen privilegios** o inviten a ejecutar el programa con `sudo` por
  omisión;
- **desactiven o debiliten protecciones** del sistema operativo;
- **recolecten secretos**: nombres y argumentos de procesos, variables de
  entorno, contenido de archivos o credenciales;
- **añadan dependencias de terceros** en tiempo de ejecución. La biblioteca
  estándar y Tk son el presupuesto completo;
- **renombren o reutilicen identificadores de regla**, o cambien el
  [contrato de evidencia](docs/CONTRATO_EVIDENCIA.md) sin subir
  `schema_version`;
- **declaren `assessment: complete`** mientras existan superficies sin
  inspeccionar;
- **presenten como verificado** algo que no se ejecutó.

## Flujo de trabajo

```sh
git switch -c mi-rama
# ... cambios ...
make check                  # lint + pruebas + captura sin almacenamiento
make test
```

Luego abre el PR. Pide revisión cuando `make check` esté en verde.

## Qué debe traer un PR

- [ ] **Pruebas de regresión** para el comportamiento nuevo o corregido. Si el
      cambio toca el renderizado de la CLI, hay pruebas que no necesitan Linux:
      úsalas como modelo (`tests/test_cli.py`).
- [ ] Documentación actualizada: `docs/CLI.md` y la página de manual si cambia
      la interfaz; `docs/CAPABILITIES.md` si cambian los límites;
      `docs/DETECCION.md` si cambian las reglas.
- [ ] Entrada en [`CHANGELOG.md`](CHANGELOG.md), bajo «No publicado».
- [ ] **Permisos y límites documentados**: qué lee, de dónde, y qué pasa cuando
      la fuente no está disponible.
- [ ] Degradación con elegancia: una fuente ilegible deja la superficie
      `unavailable` con motivo; **nunca** un cero silencioso ni un informe
      abortado.

## Estilo

- Solo biblioteca estándar. Sin formateadores ni linters obligatorios: el CI
  ejecuta `compileall` y las pruebas.
- `core.py` no conoce la interfaz. Si tu cambio hace que un colector sepa cómo
  se pinta, está en el módulo equivocado.
- Un colector nuevo se añade a la lista de `capture()` y **tiene** que registrar
  su entrada en `coverage`.
- Una regla nueva se añade a `core.RULES`, con `id`, `metric`, `label`,
  `surface`, `question` y `recommendation`. El comando `rules` la publica sola.
- Los nombres de métricas llevan la **unidad en el nombre**
  (`*_percent`, `*_bytes`, `*_ms`, `*_count`).
- Mensajes de usuario en español, claros y sin dramatismo.

## Reportar problemas de seguridad

**No** abras una issue pública. Usa los Security Advisories del repositorio; el
procedimiento está en [`SECURITY.md`](SECURITY.md).

## Estabilidad

No etiquetes una entrega como estable hasta haber probado en equipos físicos
instalación, captura, exportación, borrado del historial y desinstalación. La
lista completa está en [`docs/CHECKLIST_RELEASE.md`](docs/CHECKLIST_RELEASE.md).

Al contribuir aceptas que tu aportación se distribuya bajo la licencia
[Apache-2.0](LICENSE) del proyecto, y te comprometes a respetar el
[código de conducta](CODE_OF_CONDUCT.md).
