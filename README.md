# Captura +

Anotá una captura de pantalla y pegala con **Enter**. Captura + agrega un lápiz al selector de **Impr Pant** de GNOME y te deja elegir si querés grabar el sonido del sistema, el micrófono o ambos. También podés abrir un PNG desde Archivos sin activar la extensión.

![Editor de Captura + con la barra de herramientas en una línea y un trazo rojo](docs/images/Editor.png)

## Instalar en Ubuntu

1. Descargá **`captura-plus_0.2.0_all.deb`** desde [Releases](https://github.com/lvloper/captura-plus/releases/latest).
2. Abrí una terminal en la carpeta donde lo descargaste y ejecutá

   ```sh
   sudo apt install ./captura-plus_0.2.0_all.deb
   ```

3. Abrí **Captura +** desde Aplicaciones. En GNOME 46 a 51, si querés integrar la app en el selector de capturas, elegí **Activar Impr Pant**. También podés ejecutar `captura-plus --enable` sin sudo. Si GNOME todavía no detecta la extensión, la activación queda guardada. Cerrá sesión y volvé a entrar una vez cuando te convenga.

**Para probar el editor ahora** abrí la imagen de ejemplo incluida en el paquete.

```sh
captura-plus /usr/share/captura-plus/ejemplo.png
```

Para tomar una captura sin activar la extensión, ejecutá `captura-plus --capture`. El portal de tu escritorio te pide que elijas qué capturar y abre el editor.

¿Venís de la instalación por usuario de 0.1.x? Seguí la [guía de actualización](docs/INSTALACION.md#actualizar-desde-01x) para evitar que GNOME siga cargando la copia anterior.

### Desde el código fuente

En la carpeta del proyecto, `./install.sh` genera el paquete, llama a APT y solicita la activación para tu usuario si estás en GNOME. Ejecutalo sin sudo. Si solo querés generar el paquete, usá

```sh
./build.sh
(cd dist && sha256sum --check SHA256SUMS)
```

No hace falta compilar ni instalar módulos de Python con pip. APT resuelve las dependencias de ejecución. Consultá [instalación, actualización y desinstalación](docs/INSTALACION.md).

## Compatibilidad

| Ubuntu | Entorno probado | Funciones probadas |
| --- | --- | --- |
| 26.10 | GNOME 51 | Impr Pant, editor, portapapeles, portal, video y audio |
| 26.04 LTS | GNOME 50 | Impr Pant, editor, portapapeles, portal, video y audio |
| 24.04 LTS | GNOME 46 | Impr Pant, editor, portapapeles, portal, video y audio |
| 22.04 LTS | GTK 3 y Python 3.10 | Editor de PNG independiente |

La extensión admite GNOME Shell 46 a 51. La integración se prueba con Wayland. En GNOME 42 y otros escritorios podés abrir PNG y usar **Capturar y editar** si hay un portal de capturas compatible. Los controles de Impr Pant y video dependen de GNOME. Consultá [qué se probó](docs/PRUEBAS.md) y el [ciclo de soporte de Ubuntu](https://ubuntu.com/about/release-cycle).

## Usar el lápiz

Presioná **Impr Pant** (PrtSc o Print), elegí el área y activá el lápiz junto al cursor. Marcá la captura con dibujo libre, resaltador, flechas, marcos, óvalos, texto o un bloque opaco. Pasá el puntero sobre un icono para ver su función.

![El lápiz y el cursor activados a la izquierda y desactivados a la derecha](docs/images/Estados.png)

| Tecla | En el selector de GNOME | En el editor |
| --- | --- | --- |
| E | Activar o desactivar la edición posterior | |
| V | Cambiar entre foto y video | |
| A | Cambiar la fuente de audio en video | |
| Enter | Capturar | Copiar y cerrar |
| Ctrl+C | | Copiar sin cerrar |
| Ctrl+S | | Guardar una copia PNG junto al original |
| Ctrl+Z / Ctrl+Shift+Z | | Deshacer / rehacer |
| Esc | Cancelar | Cerrar sin copiar los cambios pendientes |

El lápiz recuerda tu elección entre sesiones. GNOME guarda la captura original. Si la carpeta de origen es de solo lectura, Ctrl+S guarda la copia en Imágenes o en tu carpeta personal y muestra la ruta. Si tapás información sensible, compartí la **copia editada**. Revisá siempre el resultado antes de enviarlo.

## Grabar video

En Impr Pant elegí video. El botón **Audio** recorre *Sin audio*, *Sistema*, *Micrófono* y *Sistema + micrófono*. Cada grabación empieza con la opción sin audio hasta que elijas otra. Para detenerla, usá el indicador de grabación de GNOME.

Captura + comprueba el archivo antes de avisarte que se guardó. GNOME conserva el video original. Si elegiste audio, se genera una copia con audio Vorbis que termina en ` - con audio.mkv`. La carpeta de grabaciones depende del idioma de GNOME y de la ubicación de Videos. La [guía](docs/INSTALACION.md#encontrar-los-videos) explica cómo localizarla.

## Contribuir

Leé [CONTRIBUTING.md](CONTRIBUTING.md) para preparar tu entorno, ejecutar las pruebas y proponer cambios. Para informar una vulnerabilidad de manera privada, seguí [SECURITY.md](SECURITY.md). El [historial de cambios](CHANGELOG.md) resume cada versión.

## Licencia

[GNU General Public License, versión 3 o posterior](LICENSE) (`GPL-3.0-or-later`). La ficha del catálogo AppStream se ofrece bajo [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/).
