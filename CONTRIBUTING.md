# Cómo colaborar

Podés proponer mejoras en español o inglés. Para un error, indicá qué hiciste, qué esperabas y qué pasó. Incluí versiones de Ubuntu, GNOME y Captura + y el tipo de sesión (Wayland o X11). Revisá los archivos antes de adjuntarlos. Usá ejemplos inventados sin nombres, rutas privadas, diálogos, clientes ni grabaciones personales.

Leé el [código de conducta](CODE_OF_CONDUCT.md) y usá el [canal privado de seguridad](SECURITY.md) para vulnerabilidades.

## Preparar el entorno en Ubuntu

```sh
sudo apt install git python3-gi python3-gi-cairo python3-cairo gir1.2-gtk-3.0 \
  librsvg2-common fonts-dejavu-core xvfb xauth desktop-file-utils appstream ffmpeg \
  xdg-user-dirs pulseaudio-utils libnotify-bin xdg-desktop-portal
./tests/run.sh
./tests/package.sh
```

Para ver el editor sin instalar la extensión, usá `/usr/bin/python3 -BEs src/app.py docs/images/PrtSc.png`. GTK, Cairo y los módulos GI se usan con el Python de Ubuntu. No se necesita un entorno virtual para ejecutar la aplicación.

## Estructura

| Ruta | Función |
| --- | --- |
| `extension/` | Agrega los controles a GNOME Shell y escucha los avisos de foto y grabación |
| `src/app.py` | Menú y comandos de usuario |
| `src/integration.py` | Estado de la extensión, activación y migración |
| `src/portal.py` | Captura interactiva mediante el portal XDG |
| `src/editor.py` y `src/toolbar.py` | Lienzo Cairo, herramientas, guardado y portapapeles |
| `src/video.py` y `src/audio.py` | Validación, notificaciones, captura y mezcla de audio |
| `packaging/` | Metadatos Debian, lanzador e icono |
| `tests/gnome/` | Sesiones de prueba con monitor y audio virtuales |

La interfaz pública son los [comandos de usuario](docs/INSTALACION.md#comandos). El código interno de GNOME Shell puede cambiar de una versión a la siguiente. Antes de agregar una versión a `extension/metadata.json`, comprobá las señales, los controles, la apertura y el cierre de la extensión en ese Shell.

## Antes de enviar un cambio

1. Creá una rama a partir de `main` y mantené cada cambio enfocado.
2. Si corregís un error, agregá una prueba que lo reproduzca. Ejecutá las [pruebas correspondientes](docs/PRUEBAS.md).
3. Si agregás una función visible, actualizá la guía y el historial de cambios.
4. Indicá qué versiones probaste y si queda alguna limitación. Evitá incluir paquetes compilados, credenciales, configuraciones personales o medios grabados en tu escritorio.

Los cambios se distribuyen bajo [GPL-3.0-or-later](LICENSE). Enviá únicamente contribuciones que tengas derecho a compartir bajo esa licencia.

## Herramientas de desarrollo

CI valida Python con Ruff y ty, JavaScript con Biome y los scripts con ShellCheck. Para repetir esos controles en Ubuntu con npm, ShellCheck y python3-venv instalados, usá

```sh
/usr/bin/python3 -m venv .venv
.venv/bin/pip install --only-binary=:all: -r .github/ci/requirements.txt
.venv/bin/ruff check src tests
.venv/bin/ruff format --check src tests
.venv/bin/ty check --python /usr/bin/python3
npm exec --yes --ignore-scripts --package=@biomejs/biome@2.6.11 -- biome check extension tests/gnome/*.js biome.json
shellcheck -x build.sh install.sh packaging/captura-plus tests/*.sh tests/gnome/*.sh tests/gnome/isolated-sound .github/ci/*.sh
.venv/bin/zizmor --offline .github/workflows
```

Las importaciones dinámicas de GI se validan al ejecutar el programa. Las excepciones del verificador de tipos se limitan a esas líneas de importación. El proceso para mantenedores está en la [guía de publicación](docs/PUBLICACION.md).
