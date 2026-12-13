# SPDX-License-Identifier: GPL-3.0-or-later
"""Interactive screen capture using the desktop's XDG portal."""

import gettext
import os
import secrets
import stat
import sys
import time
from pathlib import Path

from gi.repository import Gio, GLib  # ty: ignore[missing-module-member]

from i18n import tr


def gnome_image(start, response_time, pictures):
    """Find only a *new* GNOME screenshot matching the time of this request.

    Older Shell versions can report a closed selector before the asynchronous
    PNG write finishes, particularly when animations are off. Do not fall back
    to a previous capture, to unrelated PNGs, or to the clipboard.
    """
    directory = pictures / gettext.dgettext("gnome-shell", "Screenshots")
    earliest = max(start, response_time - 0.25)
    for _ in range(12):
        now = time.time()
        for second in range(int(earliest), int(now) + 1):
            stamp = time.strftime("%Y-%m-%d %H-%M-%S", time.localtime(second))
            for label in ("Screenshot from %s", "Screenshot From %s"):
                name = gettext.dgettext("gnome-shell", label) % stamp
                for index in range(100):
                    suffix = f"-{index}" if index else ""
                    path = directory / f"{name}{suffix}.png"
                    try:
                        info = path.lstat()
                    except OSError:
                        break
                    if not (
                        stat.S_ISREG(info.st_mode)
                        and info.st_uid == os.getuid()
                        and earliest <= info.st_ctime <= now
                        and info.st_size > 12
                    ):
                        continue
                    # Wait for the IEND chunk, not just creation of the file.
                    try:
                        with path.open("rb") as image:
                            image.seek(-8, os.SEEK_END)
                            if image.read(8) == b"IEND\xaeB\x60\x82":
                                return str(path)
                    except OSError:
                        continue
        time.sleep(0.05)
    return None


def capture():
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    portal = "org.freedesktop.portal.Desktop"
    base = "/org/freedesktop/portal/desktop"
    token = "captura" + secrets.token_hex(12)
    sender = bus.get_unique_name()[1:].replace(".", "_")
    request = f"{base}/request/{sender}/{token}"
    started = time.time()
    loop = GLib.MainLoop()
    result = []

    def response(connection, name, path, interface, signal, params):
        result.extend(params.unpack())
        loop.quit()

    sub = bus.signal_subscribe(
        portal,
        "org.freedesktop.portal.Request",
        "Response",
        request,
        None,
        Gio.DBusSignalFlags.NONE,
        response,
    )
    try:
        options = {"interactive": GLib.Variant("b", True), "handle_token": GLib.Variant("s", token)}
        (handle,) = bus.call_sync(
            portal,
            base,
            "org.freedesktop.portal.Screenshot",
            "Screenshot",
            GLib.Variant("(sa{sv})", ("", options)),
            GLib.VariantType.new("(o)"),
            Gio.DBusCallFlags.NONE,
            10000,
            None,
        ).unpack()
        if handle != request:
            raise RuntimeError(
                tr(
                    "The portal returned an unexpected request.",
                    "El portal devolvió una solicitud inesperada.",
                )
            )
        # Give the user as much time as needed, but stop if the portal disappears.
        watcher = Gio.bus_watch_name_on_connection(
            bus, portal, Gio.BusNameWatcherFlags.NONE, None, lambda *_: loop.quit()
        )
        try:
            loop.run()
        finally:
            Gio.bus_unwatch_name(watcher)
        if not result:
            raise RuntimeError(
                tr(
                    "The screenshot portal closed. Please try again.",
                    "Se cerró el portal de capturas. Volvé a intentarlo.",
                )
            )
    finally:
        bus.signal_unsubscribe(sub)
    return portal_result(*result, started=started)


def portal_result(code, data, started=None):
    if code == 1:
        return None
    # GNOME's interactive portal can also return an empty "other" response on Esc.
    if code == 2 and not data and "GNOME" in os.getenv("XDG_CURRENT_DESKTOP", "").split(":"):
        if started is not None:
            pictures = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_PICTURES)
            saved = gnome_image(started, time.time(), Path(pictures) if pictures else Path.home())
            if saved:
                return saved
        print(
            tr("Capture canceled or no image returned.", "Captura cancelada o sin imagen."),
            file=sys.stderr,
        )
        return None
    if code or not data.get("uri"):
        raise RuntimeError(
            tr(
                "The portal did not return a screenshot. Check your screen capture permissions.",
                "El portal no entregó la captura. Revisá los permisos de captura de pantalla.",
            )
        )
    path = Gio.File.new_for_uri(data["uri"]).get_path()
    if not path:
        raise RuntimeError(
            tr("The portal did not return a local file.", "El portal no entregó un archivo local.")
        )
    return path
