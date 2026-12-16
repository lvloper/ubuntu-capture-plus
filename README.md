**English** | [Español](README.es.md)

# Captura + for Ubuntu — Take and edit screenshots like you do on Mac and Windows

[![Turn on the pencil in GNOME, capture a forest at sunrise, draw a line and add the word “Sunrise” in Captura +.](docs/demo/forest.webp)](docs/demo/forest.mp4)

**I couldn’t believe Ubuntu didn’t already have this.** I had to open another app just to draw an arrow on a screenshot. All I wanted was to press **Print Screen**, mark something up and paste the result.

So with help from **Astra 6.3**, I built **Captura +**, an extension for GNOME’s built-in screenshot tool. You can edit screenshots as soon as you take them and record your screen with system audio, your microphone or both.

> **Vibe-coded with AI** · Built quickly to solve a specific problem. Scope and limitations are documented below.

**[Download for Ubuntu (.deb)](https://github.com/lvloper/ubuntu-capture-plus/releases/download/v0.2.1/captura-plus_0.2.1_all.deb)** · [Install](#install-on-ubuntu) · [Shortcuts](#keyboard-shortcuts) · [Compatibility](#ubuntu-and-gnome-compatibility)

[Watch the 40-second demo](docs/demo/demo.mp4) · [English subtitles](docs/demo/demo.en.srt) · [Subtítulos en español](docs/demo/demo.es.srt)

## What changes when you press Print Screen?

| Feature | Standard Ubuntu | With Captura + |
| --- | --- | --- |
| Capture an area, a window or the whole screen | Yes | Yes |
| Edit right after capture | No | Toggle the pencil with **E** |
| Draw arrows, highlight, add text or cover details | No | In the editor toolbar |
| Copy to the clipboard | Original screenshot | **Enter** copies the edited image and closes the editor |
| Record the screen | Yes | Yes |
| Audio for screen recordings | No audio | System audio, microphone, both or neither |

Compared with the built-in screenshot tool on Ubuntu 25.04 with GNOME 48 and no other extensions.

## Install on Ubuntu

[Download the .deb package](https://github.com/lvloper/ubuntu-capture-plus/releases/download/v0.2.1/captura-plus_0.2.1_all.deb) and open a terminal in the folder where you saved it.

```sh
sudo apt install ./captura-plus_0.2.1_all.deb
```

Open **Captura + → Enable Print Screen** from Applications or run `captura-plus --enable` as your regular user. If the pencil doesn’t appear, check `captura-plus --status`. GNOME may need you to sign out and back in once.

Upgrading from a per-user install of 0.1.x? See the [migration guide](docs/INSTALACION.md#actualizar-desde-01x) to keep GNOME from loading the old copy.

<details>
<summary>Install from source or try the editor on its own</summary>

Run the installer from the project folder as your regular user.

```sh
./install.sh
```

The script builds a Debian package, installs dependencies with APT and requests activation on GNOME. Only APT needs sudo. No compiler or pip packages are required.

After installation you can open a PNG from Files, run `captura-plus --capture` or try the sample image without enabling the extension.

```sh
captura-plus /usr/share/captura-plus/ejemplo.png
```

[Installation and removal guide in Spanish](docs/INSTALACION.md)

</details>

## How to edit screenshots and record your screen with audio

| Screenshot | Screen recording |
| --- | --- |
| ![The Captura + pencil next to the pointer button in GNOME](docs/demo/selector-en.png) | ![The audio selector with System and microphone selected](docs/demo/audio-en.png) |
| Press **Print Screen**, turn on the pencil with **E** and take a screenshot. Captura + remembers your choice. | Press **Print Screen**, then **V**. Press **A** to cycle through audio sources. Audio starts off each time. |

**To edit**, choose a tool and drag over the screenshot. Press **Ctrl+S** if you want a PNG copy. Press **Enter** to copy and close, then **Ctrl+V** to paste. [View the editor](docs/demo/editor-en.png) · [See the pasted image](docs/demo/pegado-en.png)

**To record**, press **Enter** and use GNOME’s recording indicator to stop. Captura + checks the file before confirming that it was saved. GNOME keeps the original. When the audio mix succeeds, look for the copy ending in ` - with audio.mkv` in the screencast folder under Videos. [Find your recordings](docs/INSTALACION.md#encontrar-los-videos)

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

Captura + follows your desktop language. It supports English and Spanish and falls back to English.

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
