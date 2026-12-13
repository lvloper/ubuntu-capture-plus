# Instalación y uso

## Elegir el paquete

El archivo `_all.deb` contiene Python, JavaScript para GNOME Shell y recursos gráficos. APT instala las bibliotecas de Ubuntu para tu arquitectura. Las pruebas publicadas corresponden a amd64. Se necesita acceso a los repositorios de Ubuntu, incluidos los paquetes de Universe, si faltan dependencias.

Descargá el paquete y, si querés comprobar su integridad, también `SHA256SUMS` de la misma [versión](https://github.com/lvloper/captura-plus/releases). En la carpeta de descarga ejecutá

```sh
sha256sum --check SHA256SUMS
sudo apt install ./captura-plus_0.2.0_all.deb
```

La suma detecta descargas incompletas o alteradas con respecto al archivo de referencia. Obtené ambos del proyecto. El paquete no agrega repositorios ni descarga actualizaciones en segundo plano.

### Activar Impr Pant

En una terminal de tu sesión gráfica de GNOME ejecutá

```sh
captura-plus --enable
captura-plus --status
```

La aplicación modifica solo la entrada `captura@leveloper.ar` de tu usuario. Respeta el interruptor general de Extensiones y las restricciones de administración del escritorio. Si se instaló con GNOME ya abierto, el Shell puede necesitar un nuevo inicio de sesión para descubrir la extensión. No es necesario reiniciar la computadora.

Mientras tanto, abrí **Captura +** desde Aplicaciones, elegí **Editar un PNG** o ejecutá `captura-plus --capture`. La captura interactiva depende del portal de tu escritorio.

### Instalar desde el repositorio

```sh
git clone https://github.com/lvloper/captura-plus.git
cd captura-plus
./install.sh
```

Si descargaste el ZIP, descomprimilo, abrí una terminal en la carpeta resultante y ejecutá `./install.sh`. El instalador usa el mismo paquete que genera `./build.sh`. Si preferís no habilitar la extensión, generá el paquete e instalalo con APT sin llamar a `--enable`.

## Actualizar desde 0.1.x

Instalá el nuevo paquete con APT. Si usaste el antiguo `install-user.sh`, la extensión local y el acceso del menú pueden tener prioridad sobre el paquete del sistema. Terminá cualquier grabación y cerrá las ventanas del editor. Desde tu usuario ejecutá

```sh
captura-plus --status
captura-plus --migrate
captura-plus --enable
```

La migración es opcional y mueve únicamente las siguientes rutas, si existen, a una carpeta nueva en `~/.local/share/captura-plus/backups/`.

- `~/.local/share/gnome-shell/extensions/captura@leveloper.ar/`
- `~/.local/share/applications/captura-plus.desktop`
- `~/.local/lib/captura-plus/`

Si aplicaste parches propios, guardá esa copia para comparar los cambios. Tus capturas, videos y la preferencia del lápiz permanecen en su lugar. Después de migrar, cerrá sesión y volvé a ingresar para que GNOME cargue el código nuevo.

## Comandos

| Comando | Resultado |
| --- | --- |
| `captura-plus` | Abrir el menú de la aplicación |
| `captura-plus "Mi imagen.png"` | Editar un PNG local |
| `captura-plus --capture` | Pedir una captura interactiva al portal |
| `captura-plus --status` | Consultar GNOME sin cambiar preferencias |
| `captura-plus --enable` | Solicitar la activación para este usuario |
| `captura-plus --disable` | Desactivar la extensión |
| `captura-plus --migrate` | Respaldar la instalación local de 0.1.x |
| `captura-plus --version` | Mostrar la versión del programa |

## Encontrar los videos

GNOME usa la carpeta de videos configurada por XDG. Puede ser `~/Videos/Grabaciones de la pantalla/`, `~/Grabaciones de la pantalla/` u otra ruta traducida. El aviso de guardado identifica el archivo. Para listar los videos originales y las mezclas de los últimos dos días en esa ubicación, ejecutá

```sh
find "$(xdg-user-dir VIDEOS)" -maxdepth 2 -type f \( -iname '*.webm' -o -iname '*.mkv' \) -mtime -2
```

El audio del sistema usa el monitor de la salida predeterminada. El micrófono usa la entrada predeterminada. Podés verlas con `pactl get-default-sink` y `pactl get-default-source`. Si la entrada termina en `.monitor`, elegí un micrófono en Configuración de sonido. Se necesita PulseAudio o el servicio de compatibilidad de PipeWire.

## Si algo falla

- **El lápiz no aparece.** Consultá `captura-plus --status`. Si el interruptor general de extensiones está apagado, activalo en Extensiones de GNOME. Verificá que Impr Pant siga asignado al selector de capturas de GNOME.
- **El portal no abre.** Probá `captura-plus /usr/share/captura-plus/ejemplo.png`. Si el editor abre, revisá el portal de tu escritorio. En Ubuntu con GNOME el proveedor es `xdg-desktop-portal-gnome`.
- **No hay video o audio.** Verificá que GNOME pueda iniciar una grabación y que el servidor de audio esté disponible con `pactl info`. Una mezcla fallida conserva el video original.
- **El video tarda en aparecer.** Dejá que termine el procesamiento antes de cerrar la sesión. La mezcla requiere espacio temporal. Un minuto de audio estéreo sin comprimir ocupa alrededor de 11 MiB por fuente, además de la copia final.

## Desinstalar

Si usás la extensión, desactivala antes de quitar el paquete.

```sh
captura-plus --disable
sudo apt remove captura-plus
```

Las imágenes, videos y copias de respaldo pertenecen a tu usuario. APT no los elimina. La preferencia del lápiz se guarda como `captura-plus-no-edit` en la carpeta de configuración XDG cuando está apagado.
