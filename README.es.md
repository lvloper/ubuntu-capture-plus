[English](README.md) | **Español**

# Captura + para Ubuntu — De Impr Pant al chat con una flecha

Anotá una captura de pantalla desde **Impr Pant** en GNOME. Señalá el error, tocá **Enter** para copiar y pegá la imagen en el chat con **Ctrl+V**. También podés grabar la pantalla con audio del sistema y del micrófono.

> **Vibe-coded con IA:** creada rápidamente para resolver una necesidad concreta. El alcance y las limitaciones están documentados abajo.

**[Descargar .deb](https://github.com/lvloper/ubuntu-capture-plus/releases)** · [Instalar en Ubuntu](#instalar-en-ubuntu) · [Atajos](#atajos-de-teclado) · [Compatibilidad](#compatibilidad-con-ubuntu-y-gnome)

[![Demo de Captura + en Ubuntu. Una flecha señala un cargo de envío en un pedido que promete envío gratis.](docs/demo/portada-es.jpg)](docs/demo/demo.mp4)

[Ver la demo de 40 segundos](docs/demo/demo.mp4) · [Subtítulos en español](docs/demo/demo.es.srt) · [English subtitles](docs/demo/demo.en.srt)

## ¿Envío gratis y un cargo de $4.500?

En el pedido de ejemplo, el total incluye un envío que debería ser gratis. Una captura con una flecha muestra las dos cosas juntas.

- **Capturá desde GNOME.** El lápiz junto al cursor abre el editor después de la captura. Si lo apagás, Captura + recuerda tu elección para la próxima sesión.
- **Mostrá dónde está el problema.** Rodeá el importe, agregá una flecha y copiá la imagen. Si necesitás un archivo, guardá una copia en PNG con **Ctrl+S**.
- **Mostrá cómo ocurre.** Si el precio cambia al avanzar, grabá los pasos con el sonido del sistema, tu voz o ambos.

## Cómo anotar una captura de pantalla

1. Presioná **Impr Pant** (PrtSc), elegí el área y activá el lápiz con **E** si está apagado. Tocá **Enter** para capturar.
2. Elegí **Óvalo** o **Flecha** y arrastrá sobre la imagen. La barra también ofrece lápiz, resaltador, marco, texto y un bloque opaco para tapar datos.
3. Tocá **Enter** para copiar y cerrar. Volvé a tu chat y pegá con **Ctrl+V**.

[![El editor de Captura + rodea el importe de envío y dibuja una flecha roja en la captura.](docs/demo/editor.gif)](docs/demo/editor.png)

[Ver la captura en el editor](docs/demo/editor.png) · [Ver el resultado pegado en el chat de prueba](docs/demo/pegado.png)

## Cómo grabar la pantalla con audio en Ubuntu

En el selector de **Impr Pant**, presioná **V** para pasar a video. Con **A** recorrés *Sin audio*, *Sistema*, *Micrófono* y *Sistema + micrófono*. Cada vez que abrís el selector, el audio empieza apagado.

| Foto · El lápiz junto al cursor | Video · Las dos fuentes activadas |
| --- | --- |
| ![Selector de GNOME con el lápiz de edición encendido](docs/demo/selector.png) | ![Selector de grabación con Audio · Sistema + micrófono](docs/demo/audio.png) |

Tocá **Enter** para empezar y usá el indicador de grabación de GNOME para detenerla. Captura + verifica el archivo antes de avisarte que se guardó. GNOME conserva el original. Si elegiste audio y la mezcla termina bien, se crea otra copia con audio Vorbis cuyo nombre termina en ` - con audio.mkv`.

**¿Dónde quedan los videos?** Revisá la carpeta de grabaciones dentro de Videos. La ubicación cambia según el idioma y la configuración del escritorio. La [guía para encontrar tus videos](docs/INSTALACION.md#encontrar-los-videos) incluye un comando de búsqueda.

La demo es muda. Para probar las dos entradas usamos tonos de 440 y 880 Hz y comprobamos que ambos estuvieran en la copia con audio. El gráfico de ondas es el contenido de prueba que grabamos.

## Instalar en Ubuntu

### Desde el código fuente

Descomprimí el ZIP del proyecto o abrí la carpeta del repositorio. Ejecutá el instalador desde tu usuario habitual.

```sh
./install.sh
```

El script genera el paquete Debian, usa APT para instalar las dependencias y solicita la activación en GNOME. Solo APT necesita sudo. No hace falta compilar ni usar pip.

### Si ya tenés el paquete .deb

Abrí una terminal en la carpeta de descarga y ejecutá

```sh
sudo apt install ./captura-plus_0.2.1_all.deb
```

La app usa el idioma del escritorio. Está disponible en español e inglés y usa inglés si el idioma no tiene traducción. Para integrar el editor en GNOME, abrí **Captura + → Activar Impr Pant** o ejecutá `captura-plus --enable` sin sudo. Si todavía no aparece el lápiz, consultá `captura-plus --status`. GNOME puede necesitar que cierres sesión y vuelvas a entrar una vez.

### Probá el editor sin activar la extensión

```sh
captura-plus /usr/share/captura-plus/ejemplo.png
```

También podés abrir un PNG desde Archivos o ejecutar `captura-plus --capture` para pedir una captura al portal de tu escritorio.

¿Venís de la instalación por usuario de 0.1.x? Seguí la [guía de actualización](docs/INSTALACION.md#actualizar-desde-01x) para que GNOME cargue la copia correcta. Consultá también [instalación y desinstalación](docs/INSTALACION.md).

## Atajos de teclado

| Tecla | En el selector de GNOME | En el editor |
| --- | --- | --- |
| E | Alternar el lápiz | |
| V | Alternar foto y video | |
| A | Cambiar la fuente de audio en video | |
| Enter | Capturar o iniciar la grabación | Copiar y cerrar |
| Ctrl+C | | Copiar sin cerrar |
| Ctrl+S | | Guardar una copia en PNG |
| Ctrl+Z / Ctrl+Shift+Z | | Deshacer / rehacer |
| Esc | Cancelar | Cerrar sin copiar cambios pendientes |

## Compatibilidad con Ubuntu y GNOME

| Ubuntu | Entorno probado en amd64 | Funciones verificadas |
| --- | --- | --- |
| 26.10 | GNOME 51 · Wayland | Impr Pant, editor, portapapeles, portal, video y audio |
| 26.04 LTS | GNOME 50 · Wayland | Impr Pant, editor, portapapeles, portal, video y audio |
| 25.04 | GNOME 48 · Wayland | Mismo recorrido desde el código fuente y grabación de la demo |
| 24.04 LTS | GNOME 46 · Wayland | Impr Pant, editor, portapapeles, portal, video y audio |
| 22.04 LTS | GTK 3 · Python 3.10 | Editor de PNG independiente |

La extensión declara compatibilidad con GNOME Shell 46 a 51. Falta probar sesiones completas en 47 y 49, X11 y otras arquitecturas. El audio requiere PulseAudio o el servicio compatible de PipeWire. En GNOME 42 y otros escritorios podés editar PNG y usar **Capturar y editar** si hay un portal compatible. La integración de Impr Pant y video requiere GNOME compatible. [Detalle de las pruebas](docs/PRUEBAS.md).

### Archivos y privacidad

Captura + procesa los archivos en tu equipo y no incluye telemetría ni funciones de subida. GNOME conserva la captura original. **Ctrl+S** guarda una copia al lado del original o, si la carpeta es de solo lectura, en Imágenes o tu carpeta personal. Si tapás datos sensibles, revisá y compartí solo la copia editada. El historial del portapapeles puede conservar imágenes anteriores.

## Desarrollo y licencia

Para generar el paquete y verificar su suma sin instalarlo, ejecutá

```sh
./build.sh
(cd dist && sha256sum --check SHA256SUMS)
```

[Cómo contribuir](CONTRIBUTING.md) · [Seguridad](SECURITY.md) · [Historial de cambios](CHANGELOG.md)

[Captura +](https://github.com/lvloper/ubuntu-capture-plus) y sus colaboradores · [GNU GPL versión 3 o posterior](LICENSE) · Metadatos AppStream bajo [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
