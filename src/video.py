# SPDX-License-Identifier: GPL-3.0-or-later
import json
import subprocess
import sys
import time
from pathlib import Path

from gi.repository import Gio, GLib  # ty: ignore[missing-module-member]

from i18n import tr


def notify(title, body, *, saved=False):
    source = Gio.SettingsSchemaSource.get_default()
    schema = source.lookup("org.gnome.desktop.notifications", True) if source else None
    if not schema or Gio.Settings.new_full(schema, None, None).get_boolean("show-banners"):
        try:
            result = subprocess.run(
                ["notify-send", "-a", "Captura +", "--", title, GLib.markup_escape_text(body)],
                timeout=5,
            )
            if result.returncode == 0:
                return
        except (OSError, subprocess.TimeoutExpired):
            pass
    import gi

    gi.require_version("Gtk", "3.0")
    from gi.repository import Gtk  # ty: ignore[missing-module-member]

    dialog = Gtk.MessageDialog(text=title, title="Captura +")
    dialog.add_button(tr("Close", "Cerrar"), Gtk.ResponseType.CLOSE)
    saved = saved and Path(body).is_file()
    if saved:
        dialog.add_button(tr("Open folder", "Abrir carpeta"), 1)
        dialog.add_button(tr("Play", "Reproducir"), 2)
        dialog.format_secondary_text(Path(body).name)
    else:
        dialog.format_secondary_text(body)
    dialog.set_focus_on_map(False)
    timer = GLib.timeout_add_seconds(10, lambda: dialog.response(Gtk.ResponseType.CLOSE) or True)
    response = dialog.run()
    GLib.source_remove(timer)
    dialog.destroy()
    if saved and response in (1, 2):
        target = Path(body).parent if response == 1 else Path(body)
        try:
            Gio.AppInfo.launch_default_for_uri(target.absolute().as_uri(), None)
        except GLib.Error as error:
            notify(tr("Could not open the file", "No se pudo abrir el archivo"), str(error))


def valid(path):
    try:
        probe = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-read_intervals",
                "%+#8",
                "-show_entries",
                "frame=width:format=duration",
                "-of",
                "json",
                str(path),
            ],
            capture_output=True,
            timeout=5,
            check=True,
        )
        result = json.loads(probe.stdout)
        return bool(result.get("frames")) and float(result["format"]["duration"]) > 0
    except (OSError, subprocess.SubprocessError, KeyError, ValueError):
        return False


def check(path):
    if path:
        video = Path(path)
        for _ in range(30):
            try:
                size = video.stat().st_size
                time.sleep(0.4)
                if size and size == video.stat().st_size and valid(video):
                    notify(tr("Video saved", "Video guardado"), str(video), saved=True)
                    return
            except OSError:
                break
    notify(
        tr(
            "Could not confirm that the video was saved",
            "No se pudo confirmar el guardado del video",
        ),
        path
        or tr(
            "GNOME did not return a recording file.", "GNOME no devolvió un archivo de grabación."
        ),
    )


if __name__ == "__main__":
    check(sys.argv[1])
