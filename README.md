**English** | [Español](README.es.md)

# Captura + for Ubuntu — Screenshot, annotate, paste

Open the Captura + screenshot editor straight from GNOME’s **Print Screen** menu. Point out the bug, press **Enter** to copy, then paste into chat with **Ctrl+V**. You can also record your screen with system audio and microphone input.

> **Vibe-coded with AI:** built quickly to solve a specific problem. Scope and limitations are documented below.

**[Download .deb](https://github.com/lvloper/ubuntu-capture-plus/releases)** · [Install on Ubuntu](#install-on-ubuntu) · [Shortcuts](#keyboard-shortcuts) · [Compatibility](#ubuntu-and-gnome-compatibility)

[![Watch Captura + on Ubuntu. A red arrow points to a shipping charge on an order marked free shipping.](docs/demo/portada-en.jpg)](docs/demo/demo.mp4)

[Watch the 40-second demo](docs/demo/demo.mp4) · [English subtitles](docs/demo/demo.en.srt) · [Subtítulos en español](docs/demo/demo.es.srt)

## Free shipping and a $4,500 delivery fee?

The sample order promises free shipping, but the total includes a delivery fee. One arrow on a screenshot shows both details together.

- **Start with Print Screen.** The pencil next to the pointer button opens the editor after capture. Switch it off for regular screenshots. Your choice persists across sessions.
- **Show where it went wrong.** Circle the charge, add an arrow and copy the result. Press **Ctrl+S** to keep a separate PNG.
- **Show how it happened.** If the price changes at checkout, record the steps with the computer’s sound, your voice or both.

## How to annotate a screenshot on Ubuntu

1. Press **PrtSc**, choose an area and press **E** if the pencil is off. Press **Enter** to capture.
2. Select the ellipse or arrow and drag over the image. The toolbar also has a pen, highlighter, rectangle, text tool and an opaque block for covering details.
3. Press **Enter** to copy and close. Switch to your chat and press **Ctrl+V** to paste.

[![Captura + screenshot editor circling a shipping fee and drawing a red arrow toward it.](docs/demo/editor.gif)](docs/demo/editor.png)

[View the annotated screenshot](docs/demo/editor.png) · [See the image pasted into a test chat](docs/demo/pegado.png)

## How to record your screen with audio on Ubuntu

Press **PrtSc**, then **V** for video. Press **A** to cycle through *Off*, *System*, *Microphone* and *System + microphone*. Audio starts off each time you open the picker.

| Screenshot · Pencil next to the pointer | Video · Both audio sources selected |
| --- | --- |
| ![GNOME screenshot picker with the pencil enabled](docs/demo/selector.png) | ![GNOME screen recorder with system sound and microphone enabled](docs/demo/audio.png) |

Press **Enter** to start and use the GNOME recording indicator to stop. Captura + checks the file before confirming that it was saved. GNOME keeps the original. When the audio mix succeeds, you also get a copy with Vorbis audio and a filename ending in ` - with audio.mkv`.

**Where are screen recordings saved?** Look for the screencast folder under Videos. The path depends on your desktop language and settings. The [recording guide in Spanish](docs/INSTALACION.md#encontrar-los-videos) includes a command to locate recent files.

The demo is silent. We used test tones at 440 and 880 Hz and verified both in the saved mix. The animated waveforms are the test content we recorded.

## Install on Ubuntu

### From source

Extract the project ZIP or open the repository folder. Run the installer as your regular user.

```sh
./install.sh
```

The script builds a Debian package, uses APT to install dependencies and requests activation on GNOME. Only APT needs sudo. No compiler or pip packages are required.

### If you already have the .deb package

Open a terminal in the download folder and run

```sh
sudo apt install ./captura-plus_0.2.1_all.deb
```

The app follows your desktop language, with English and Spanish available. Other languages default to English. For GNOME integration, open **Captura + → Enable Print Screen** or run `captura-plus --enable` without sudo. If you don’t see the pencil, check `captura-plus --status`. GNOME may need you to sign out and back in once.

### Try the editor without enabling the extension

```sh
captura-plus /usr/share/captura-plus/ejemplo.png
```

You can also open a PNG from Files or run `captura-plus --capture` to take a screenshot through your desktop portal.

Upgrading from a per-user 0.1.x install? Follow the [migration guide](docs/INSTALACION.md#actualizar-desde-01x) so GNOME loads the right copy. The [installation and removal guide](docs/INSTALACION.md) is in Spanish.

## Keyboard shortcuts

| Key | GNOME screenshot picker | Editor |
| --- | --- | --- |
| E | Toggle the pencil | |
| V | Switch between image and video | |
| A | Cycle through audio sources in video mode | |
| Enter | Capture or start recording | Copy and close |
| Ctrl+C | | Copy and keep editing |
| Ctrl+S | | Save a new PNG |
| Ctrl+Z / Ctrl+Shift+Z | | Undo / redo |
| Esc | Cancel | Close without copying pending edits |

## Ubuntu and GNOME compatibility

| Ubuntu | Tested on amd64 | Verified features |
| --- | --- | --- |
| 26.10 | GNOME 51 · Wayland | PrtSc, editor, clipboard, portal, video and audio |
| 26.04 LTS | GNOME 50 · Wayland | PrtSc, editor, clipboard, portal, video and audio |
| 25.04 | GNOME 48 · Wayland | Same workflow from source, including this demo |
| 24.04 LTS | GNOME 46 · Wayland | PrtSc, editor, clipboard, portal, video and audio |
| 22.04 LTS | GTK 3 · Python 3.10 | Standalone PNG editor |

The extension targets GNOME Shell 46–51. Full sessions on 47 and 49, X11 and other architectures remain unverified. Audio requires PulseAudio or PipeWire’s PulseAudio service. On GNOME 42 or other desktops, you can edit PNGs and use **Capture and edit** with a compatible portal. The PrtSc and video controls require a supported GNOME Shell. [Test details in Spanish](docs/PRUEBAS.md).

### Files and privacy

Captura + processes files on your computer and includes no telemetry or upload feature. GNOME keeps the original screenshot. **Ctrl+S** saves a copy beside it, falling back to Pictures or your home folder if the source directory is read-only. If you cover sensitive details, review and share only the edited copy. Clipboard history may retain earlier images.

## Development and license

To build the package and verify its checksum without installing, run

```sh
./build.sh
(cd dist && sha256sum --check SHA256SUMS)
```

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md) · Project guides are in Spanish.

[Captura +](https://github.com/lvloper/ubuntu-capture-plus) contributors · [GNU GPL version 3 or later](LICENSE) · AppStream metadata under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
