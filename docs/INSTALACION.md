# Instalación

## Requisitos

| Elemento | Requisito |
|---|---|
| Sistema | Linux con `/proc` montado |
| Python | 3.10 o superior (biblioteca estándar; **cero dependencias de terceros**) |
| Interfaz gráfica | Tk 8.6 — opcional, solo para `gui` |
| Privilegios | ninguno; se ejecuta como usuario normal |
| Red | ninguna; funciona sin conexión |

Arquitecturas: `x86_64` y `arm64` funcionan por portabilidad de Python, **no
son equipos certificados**. Consulta [`VALIDACION.md`](VALIDACION.md).

## Tk por distribución

Solo si vas a usar la interfaz gráfica.

| Distribución | Paquete |
|---|---|
| Debian · Ubuntu · Mint | `sudo apt install python3-tk` |
| Fedora · RHEL · Rocky | `sudo dnf install python3-tkinter` |
| Arch · Manjaro | `sudo pacman -S tk` |
| openSUSE | `sudo zypper install python3-tk` |
| Alpine | `sudo apk add python3-tkinter` |

La CLI (`status`, `export`, `history`, `rules`, `coverage`) **no necesita Tk**.

## Uso sin instalar

La forma más directa, y la que no deja nada en el sistema:

```sh
git clone https://github.com/vladimiracunadev-create/rootcause-linux-inspector.git
cd rootcause-linux-inspector
python3 -m rootcause status
```

También funciona descomprimiendo el ZIP de un release y ejecutando desde la raíz
del directorio descomprimido.

### Verificar el ZIP de un release

```sh
sha256sum -c SHA256SUMS.txt
```

Los artefactos se publican como **prerelease** hasta que termine la validación
física.

## Instalar como comando

Para el usuario actual, sin tocar los paquetes del sistema:

```sh
pipx install .                 # recomendado: entorno aislado
# o bien
make install                   # python3 -m pip install --user .
```

Queda disponible `rootcause-linux-inspector` en `~/.local/bin`. Si el comando no
aparece, añade ese directorio al `PATH`:

```sh
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.profile && . ~/.profile
```

### Página de manual

```sh
make man                       # instala en ~/.local/share/man/man1
man rootcause-linux-inspector
```

Si `man` no la encuentra, exporta `MANPATH="$HOME/.local/share/man:$MANPATH"`.

## Desinstalar

```sh
make uninstall                 # o: pipx uninstall rootcause-linux-inspector
rm -f ~/.local/share/man/man1/rootcause-linux-inspector.1
rm -rf "${XDG_STATE_HOME:-$HOME/.local/state}/rootcause-linux-inspector"
```

La última orden borra el historial y los umbrales. Es un borrado lógico del
archivo: no garantiza la eliminación forense de los bloques en disco.

## ChromeOS (Crostini)

Funciona dentro del contenedor Linux de ChromeOS. Dos advertencias:

1. La interfaz gráfica requiere que la integración de aplicaciones Linux esté
   activa en ChromeOS.
2. **Inspeccionar Crostini no equivale a inspeccionar ChromeOS.** El informe
   declara `scope: crostini-detected` precisamente para que no se confunda.

## Contenedores y máquinas virtuales

Dentro de un contenedor, `/proc` puede reflejar el anfitrión y no las cuotas
efectivas del cgroup. El informe lo declara en `scope` y en
`coverage.host_scope`, y nunca presenta esas cifras como límites del
contenedor.

## Comprobación tras instalar

```sh
rootcause-linux-inspector --version
rootcause-linux-inspector rules
rootcause-linux-inspector status --no-store
```

Si las tres responden, la instalación está correcta.
