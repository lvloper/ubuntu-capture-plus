[English](README.md) | **Español**

# Captura + para Ubuntu — Capturá y editá como en Mac y Windows

[![Activá el lápiz en GNOME, capturá el bosque al amanecer, trazá una línea y agregá el texto «Sunrise» en Captura +.](docs/demo/forest.webp)](docs/demo/forest.mp4)

**Nunca entendí cómo Ubuntu todavía no tenía esto.** Para dibujar una simple flecha en una captura tenía que abrir otro programa. Yo quería apretar **Impr Pant**, marcar algo y pegar la imagen.

Así que, con la ayuda de **Astra 6.3**, creé **Captura +**, una extensión para el capturador de pantalla de GNOME. Ahora podés editar la captura apenas la sacás y grabar la pantalla con el sonido del sistema, tu micrófono o ambos.

> **Vibe-coded con IA** · Creada rápidamente para resolver una necesidad concreta. El alcance y las limitaciones están documentados abajo.

**[Descargar para Ubuntu (.deb)](https://github.com/lvloper/ubuntu-capture-plus/releases/download/v0.2.1/captura-plus_0.2.1_all.deb)** · [Instalación](#instalar-en-ubuntu) · [Atajos](#atajos-de-teclado) · [Compatibilidad](#compatibilidad-con-ubuntu-y-gnome)

[Ver la demo de 40 segundos](docs/demo/demo.mp4) · [Subtítulos en español](docs/demo/demo.es.srt) · [English subtitles](docs/demo/demo.en.srt)

## Qué cambia al apretar Impr Pant

| Función | Ubuntu sin extensiones | Con Captura + |
| --- | --- | --- |
| Capturar un área, una ventana o la pantalla | Sí | Sí |
| Editar apenas sacás la captura | No | Activá el lápiz con **E** |
| Dibujar flechas, resaltar, escribir o tapar datos | No | En la barra del editor |
| Copiar al portapapeles | Captura original | **Enter** copia la imagen editada y cierra el editor |
| Grabar la pantalla | Sí | Sí |
| Elegir el audio de la grabación | Sin audio | Sistema, micrófono, ambos o sin audio |

Comparación con el capturador de Ubuntu 25.04 en GNOME 48.

## Instalar en Ubuntu

[Descargá el paquete .deb](https://github.com/lvloper/ubuntu-capture-plus/releases/download/v0.2.1/captura-plus_0.2.1_all.deb) y abrí una terminal en la carpeta donde lo guardaste.

```sh
sudo apt install ./captura-plus_0.2.1_all.deb
```

Abrí **Captura + → Activar Impr Pant** desde Aplicaciones o ejecutá `captura-plus --enable` con tu usuario. Si el lápiz todavía no aparece, revisá `captura-plus --status`. GNOME puede necesitar que cierres sesión y vuelvas a entrar una vez.

¿Ya usabas la versión 0.1.x? Revisá la [guía de actualización](docs/INSTALACION.md#actualizar-desde-01x) para evitar que GNOME cargue la copia anterior.

<details>
<summary>Instalar desde el código fuente o probar el editor por separado</summary>

Desde la carpeta del proyecto, ejecutá el instalador con tu usuario habitual.

```sh
./install.sh
```

El script genera el paquete, instala las dependencias con APT y solicita la activación en GNOME. Solo APT necesita sudo. No hace falta compilar ni usar pip.

Una vez instalado, podés abrir un PNG desde Archivos, usar `captura-plus --capture` o probar el editor con la imagen de ejemplo sin activar la extensión.

```sh
captura-plus /usr/share/captura-plus/ejemplo.png
```

[Guía de instalación y desinstalación](docs/INSTALACION.md)

</details>

## Cómo editar una captura o grabar la pantalla con audio

| Captura de pantalla | Grabación de pantalla |
| --- | --- |
| ![El lápiz de Captura + a la izquierda del botón del cursor en GNOME](docs/demo/selector.png) | ![El selector de audio de Captura + con el sistema y el micrófono activados](docs/demo/audio.png) |
| Apretá **Impr Pant**, activá el lápiz con **E** y sacá la captura. Captura + recuerda tu elección. | Apretá **Impr Pant** y después **V**. Con **A** elegís qué grabar. El audio empieza apagado cada vez. |

**Para editar**, elegí una herramienta y arrastrá sobre la captura. Si querés guardar una copia en PNG, tocá **Ctrl+S**. Con **Enter** copiás y cerrás el editor. Pegá con **Ctrl+V**. [Ver el editor](docs/demo/editor.png) · [Ver la imagen pegada](docs/demo/pegado.png)

**Para grabar**, tocá **Enter** y usá el indicador de GNOME para detener la grabación. Captura + verifica el archivo antes de avisarte que se guardó. GNOME conserva el original. Si elegiste audio y la mezcla se completa, vas a encontrar otra copia terminada en ` - con audio.mkv` en la carpeta de grabaciones dentro de Videos. [Encontrar tus videos](docs/INSTALACION.md#encontrar-los-videos)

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

La interfaz usa el idioma del escritorio. Admite inglés y español, con inglés como alternativa.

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
