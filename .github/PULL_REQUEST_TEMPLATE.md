## Qué cambia

<!-- Una o dos frases. Si cierra una issue: Closes #N -->

## Por qué

<!-- El problema que resuelve, o la pregunta operativa que permite responder -->

## Cómo se probó

<!-- Comandos ejecutados y su resultado. Si no se ejecutó, dilo. -->

```sh
make check
```

## Lista de verificación

- [ ] `make check` en verde (lint + pruebas + captura sin almacenamiento).
- [ ] Pruebas de regresión para el comportamiento nuevo o corregido.
- [ ] Entrada en `CHANGELOG.md`, bajo «No publicado».
- [ ] Documentación actualizada: `docs/CLI.md` y la página de manual si cambia la
      interfaz; `docs/CAPABILITIES.md` si cambian los límites; `docs/DETECCION.md`
      si cambian las reglas.
- [ ] Si añade un colector: registra su entrada en `coverage` y degrada con
      elegancia cuando la fuente no está disponible.
- [ ] Si añade una regla: va en `core.RULES` con `id` estable.

## Líneas rojas

- [ ] **No** introduce telemetría, red ni comprobación de actualizaciones.
- [ ] **No** escala privilegios ni invita a ejecutar con `sudo`.
- [ ] **No** añade dependencias de terceros en tiempo de ejecución.
- [ ] **No** lee nombres ni argumentos de procesos.
- [ ] **No** renombra identificadores de regla ni rompe el contrato de evidencia
      sin subir `schema_version`.
- [ ] **No** declara como verificado nada que no se haya ejecutado.
