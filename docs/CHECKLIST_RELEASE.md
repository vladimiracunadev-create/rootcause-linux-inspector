# Puerta de lanzamiento

Ninguna casilla se marca por inspección de código: se marca ejecutando. Un CI en
verde **no** es un ensayo físico ni una firma del autor.

## 1 · Coherencia

- [ ] `VERSION`, `rootcause/__init__.py` y las insignias del README dicen la
      misma versión.
- [ ] `CHANGELOG.md` tiene una entrada para la versión, con fecha.
- [ ] La cifra de pruebas del README coincide con la real:
      `python3 -m unittest discover -s tests 2>&1 | tail -3`.
- [ ] La cifra de reglas de las insignias coincide con
      `rootcause-linux-inspector rules --json | jq '.rules | length'`.
- [ ] Ningún enlace del README apunta a un archivo que no existe.

## 2 · Puerta automática

- [ ] `make check` en verde (lint + pruebas + captura sin almacenamiento).
- [ ] Pruebas en las versiones de Python soportadas (3.10 a 3.13).
- [ ] `python3 -m rootcause status --no-store --json | jq .` produce JSON válido.

## 3 · Instalación como usuario normal

- [ ] `pipx install .` y `make install` dejan el comando en el `PATH`.
- [ ] **No se solicita ningún permiso adicional** en ningún momento.
- [ ] `make man` instala la página y `man rootcause-linux-inspector` la abre.
- [ ] `make uninstall` la retira y el estado local se puede borrar por completo.

## 4 · Comportamiento

- [ ] Captura correcta en Debian/Ubuntu, Fedora y Arch.
- [ ] Captura correcta en `x86_64` y en `arm64`.
- [ ] Degradación con elegancia: una superficie ilegible queda `unavailable` con
      motivo y **no** aborta el informe.
- [ ] Veredicto `unknown` cuando ninguna métrica es evaluable.
- [ ] Umbrales inválidos rechazados con mensaje claro.
- [ ] `export` **falla** si el archivo existe, y la evidencia previa queda
      intacta.
- [ ] Retención de 100 capturas verificada, y `--clear` vacía el historial.
- [ ] Códigos de salida de `--exit-code` verificados en los cuatro veredictos.

## 5 · Interfaz gráfica

- [ ] Abre sin captura previa y sin errores en consola.
- [ ] Las nueve secciones responden, también sin captura.
- [ ] Pantalla pequeña: usable a `700×440`, el mínimo declarado.
- [ ] `F5`, `Ctrl+E` y `Ctrl+1…9` funcionan.
- [ ] Umbrales persisten entre ejecuciones.
- [ ] Exportar desde el diálogo de archivo funciona y no sobrescribe.

## 6 · Privacidad y recursos

- [ ] **Sin tráfico externo** durante una sesión completa, verificado con
      `ss -tunp` o `tcpdump`.
- [ ] `grep -rnE "import (socket|urllib|requests|subprocess|http)" rootcause/`
      sin resultados.
- [ ] Consumo de CPU y RAM registrado en reposo y durante la captura.
- [ ] Permisos verificados: directorio `0700`, base `0600`, export `0600`.
- [ ] Un informe exportado no contiene datos privados innecesarios.

## 7 · Publicación

- [ ] Resultados registrados en [`VALIDACION.md`](VALIDACION.md), con equipo,
      distribución y arquitectura. **No se declara soporte certificado hasta
      completarlo.**
- [ ] Etiqueta `v<VERSION>` creada solo tras revisión humana.
- [ ] El ZIP del release verifica con `sha256sum -c SHA256SUMS.txt`.
- [ ] El ZIP, descomprimido en un equipo limpio, **ejecuta**: el artefacto se
      abre y se cuenta lo que lleva dentro, no se asume.
- [ ] Se publica como **prerelease** mientras la validación física siga abierta.
