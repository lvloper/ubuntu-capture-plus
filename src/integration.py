# SPDX-License-Identifier: GPL-3.0-or-later
"""Manage only Captura +'s extension in the current GNOME session."""

import json
import os
import shutil
import tempfile
import time
from pathlib import Path

from gi.repository import Gio, GLib  # ty: ignore[missing-module-member]

from i18n import tr

HERE = Path(__file__).resolve().parent
# The Debian package places metadata next to the helpers. A checkout keeps a
# single copy in extension/ to avoid diverging lists of supported versions.
METADATA = json.loads(
    (
        HERE / "metadata.json"
        if (HERE / "metadata.json").exists()
        else HERE.parent / "extension/metadata.json"
    ).read_text(encoding="utf-8")
)
UUID = METADATA["uuid"]
VERSION = (
    (HERE / "VERSION" if (HERE / "VERSION").exists() else HERE.parent / "VERSION")
    .read_text()
    .strip()
)
SYSTEM = Path("/usr/share/gnome-shell/extensions") / UUID
SERVICE = "org.gnome.Shell.Extensions"
OBJECT = "/org/gnome/Shell/Extensions"
ACTIVE = 1
ERROR = 3
OUT_OF_DATE = 4


def local_files():
    """Paths written by install-user.sh in 0.1.x, never pictures or settings."""
    local = Path.home() / ".local"
    data = local / "share"
    return [
        path
        for path in (
            data / "gnome-shell/extensions" / UUID,
            data / "applications/captura-plus.desktop",
            local / "lib/captura-plus",
        )
        if path.exists() or path.is_symlink()
    ]


def migrate():
    if not (SYSTEM / "metadata.json").is_file() or not (SYSTEM / "extension.js").is_file():
        raise RuntimeError(
            tr("Install the .deb before migrating.", "Instalá el .deb antes de migrar.")
        )
    files = local_files()
    if not files:
        return tr("No per-user installations to migrate.", "No hay copias de usuario para migrar.")
    parent = Path.home() / ".local/share/captura-plus/backups"
    parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix="0.1-", dir=parent))
    for file in files:
        try:
            shutil.move(str(file), str(backup / file.name))
        except OSError as error:
            raise RuntimeError(
                tr(
                    "Could not move {file}. Check the files already backed up in {backup}. {error}",
                    "No se pudo mover {file}. Revisá las copias ya guardadas en {backup}. {error}",
                ).format(file=file, backup=backup, error=error)
            ) from error
    return tr(
        "Previous installation backed up in {backup}. Log out and back in to load the package.",
        "Copia anterior guardada en {backup}. Cerrá sesión y volvé a entrar para cargar el paquete.",
    ).format(backup=backup)


def shell_proxy():
    """Avoid launching desktop services on another desktop or in a terminal."""
    if not (
        os.environ.get("DBUS_SESSION_BUS_ADDRESS")
        or os.environ.get("DISPLAY")
        or os.environ.get("WAYLAND_DISPLAY")
    ):
        return None
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    (owner,) = bus.call_sync(
        "org.freedesktop.DBus",
        "/org/freedesktop/DBus",
        "org.freedesktop.DBus",
        "NameHasOwner",
        GLib.Variant("(s)", ("org.gnome.Shell",)),
        GLib.VariantType.new("(b)"),
        Gio.DBusCallFlags.NONE,
        2500,
        None,
    ).unpack()
    if not owner:
        return None
    return Gio.DBusProxy.new_sync(
        bus, Gio.DBusProxyFlags.DO_NOT_CONNECT_SIGNALS, None, SERVICE, OBJECT, SERVICE, None
    )


def set_preference(settings, enabled):
    """Queue activation also when the running shell has not scanned a new .deb."""
    keys = ("enabled-extensions", "disabled-extensions")
    if not all(settings.is_writable(key) for key in keys):
        raise RuntimeError(
            tr(
                "Your system administrator has blocked extension changes.",
                "La administración del sistema bloqueó los cambios de extensiones.",
            )
        )
    settings.delay()
    for key, include in zip(keys, (enabled, not enabled), strict=True):
        current = settings.get_strv(key)
        if (UUID in current) == include:
            continue
        values = [*current, UUID] if include else [item for item in current if item != UUID]
        if not settings.set_strv(key, values):
            settings.revert()
            raise RuntimeError(
                tr(
                    "Could not change GNOME settings.",
                    "No se pudo cambiar la configuración de GNOME.",
                )
            )
    settings.apply()
    Gio.Settings.sync()


def extension_info(proxy):
    return proxy.call_sync(
        "GetExtensionInfo", GLib.Variant("(s)", (UUID,)), Gio.DBusCallFlags.NONE, 3500, None
    ).unpack()[0]


def integration(enable=None):
    """Return (message, may_enable, success). Querying never changes settings."""
    try:
        proxy = shell_proxy()
        if not proxy:
            return (
                tr(
                    "No GNOME session is available. You can edit a PNG or use your desktop's screenshot portal.",
                    "No hay una sesión de GNOME disponible. Podés editar un PNG o usar el portal de capturas de tu escritorio.",
                ),
                False,
                enable is None,
            )
        version = proxy.get_cached_property("ShellVersion")
        major = version.unpack().split(".", 1)[0] if version else "?"
        prefix = f"GNOME {major} · "
        if major not in METADATA["shell-version"] and enable is not False:
            return (
                prefix
                + tr(
                    "This version does not support Print Screen integration. You can edit a PNG or use the screenshot portal.",
                    "Esta versión no admite la integración con Impr Pant. Podés editar un PNG o usar el portal de capturas.",
                ),
                False,
                enable is None,
            )
        schema = Gio.SettingsSchemaSource.get_default().lookup("org.gnome.shell", True)
        if not schema:
            return (
                prefix
                + tr(
                    "GNOME Shell settings were not found.",
                    "No se encontró la configuración de GNOME Shell.",
                ),
                False,
                False,
            )
        settings = Gio.Settings.new_full(schema, None, None)
        info = extension_info(proxy)
        if enable is False:
            set_preference(settings, False)
            return (
                prefix
                + tr(
                    "Integration disabled for your account.",
                    "Integración desactivada para tu usuario.",
                ),
                False,
                True,
            )
        if (SYSTEM / "metadata.json").is_file() and local_files():
            return (
                prefix
                + tr(
                    "An older per-user installation exists. Run captura-plus --migrate to back it up and use the .deb.",
                    "Hay una copia de usuario anterior. Ejecutá captura-plus --migrate para guardarla y usar el .deb.",
                ),
                False,
                enable is None,
            )
        if not info and not (SYSTEM / "metadata.json").is_file():
            return (
                prefix
                + tr(
                    "Install the package to use the pencil and audio controls in Print Screen.",
                    "Instalá el paquete para usar el lápiz y el audio en Impr Pant.",
                ),
                False,
                enable is None,
            )
        if settings.get_boolean("disable-user-extensions"):
            return (
                prefix
                + tr(
                    "Extensions are turned off. Turn on the main switch in GNOME Extensions and try again.",
                    "El interruptor general está apagado. Habilitalo en Extensiones de GNOME y volvé a intentarlo.",
                ),
                False,
                enable is None,
            )
        if enable:
            set_preference(settings, True)
            if info:
                for _ in range(10):
                    info = extension_info(proxy)
                    if info.get("state") in (ACTIVE, ERROR, OUT_OF_DATE):
                        break
                    time.sleep(0.1)
        selected = UUID in settings.get_strv(
            "enabled-extensions"
        ) and UUID not in settings.get_strv("disabled-extensions")
        if selected and (
            not info
            or info.get("version") != METADATA["version"]
            or info.get("state") == OUT_OF_DATE
        ):
            return (
                prefix
                + tr(
                    "Activation saved. Log out and back in once so GNOME can load the new extension.",
                    "Activación guardada. Cerrá sesión y volvé a entrar una vez para que GNOME cargue la extensión nueva.",
                ),
                False,
                True,
            )
        if info.get("state") == ACTIVE:
            return (
                prefix
                + tr(
                    "Integration active. Press Print Screen. Use E to toggle the pencil and A to choose audio in video mode.",
                    "Integración activa. Presioná Impr Pant. Usá E para el lápiz y, en video, A para elegir el audio.",
                ),
                False,
                True,
            )
        if info.get("state") == ERROR:
            return (
                prefix
                + tr(
                    "Could not load the extension. {error}", "Error al cargar la extensión. {error}"
                ).format(error=info.get("error", "")),
                False,
                False,
            )
        if selected:
            return (
                prefix
                + tr(
                    "GNOME has not enabled the extension yet. Check Extensions or log out and back in.",
                    "GNOME todavía no activó la extensión. Revisá Extensiones o volvé a iniciar sesión.",
                ),
                False,
                enable is None,
            )
        return (
            prefix
            + tr(
                "Enable the pencil to edit screenshots and the audio selector to record videos with Print Screen.",
                "Activá el lápiz para editar capturas y el selector de audio para grabar videos con Impr Pant.",
            ),
            True,
            enable is None,
        )
    except (GLib.Error, OSError, RuntimeError) as exc:
        return (
            tr("Could not query GNOME. {error}", "No se pudo consultar GNOME. {error}").format(
                error=exc
            ),
            False,
            False,
        )
