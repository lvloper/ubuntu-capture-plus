#!/usr/bin/python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Desktop launcher and CLI for Captura +."""

import argparse
import os
import sys
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk  # ty: ignore[missing-module-member]

from editor import Editor
from i18n import tr
from integration import VERSION, integration, migrate
from portal import capture


def choose():
    chooser = Gtk.FileChooserDialog(
        title=tr("Choose a screenshot", "Elegí una captura"), action=Gtk.FileChooserAction.OPEN
    )
    chooser.add_buttons(
        tr("Cancel", "Cancelar"), Gtk.ResponseType.CANCEL, tr("Open", "Abrir"), Gtk.ResponseType.OK
    )
    png = Gtk.FileFilter()
    png.set_name(tr("PNG images", "Imágenes PNG"))
    png.add_mime_type("image/png")
    chooser.add_filter(png)
    path = chooser.get_filename() if chooser.run() == Gtk.ResponseType.OK else None
    chooser.destroy()
    return path


def show_error(error):
    dialog = Gtk.MessageDialog(
        text=tr("Could not open the screenshot", "No se pudo abrir la captura")
    )
    dialog.add_button(tr("Close", "Cerrar"), Gtk.ResponseType.CLOSE)
    dialog.format_secondary_text(str(error))
    dialog.run()
    dialog.destroy()


def edit(path):
    if path:
        window = Editor(path)
        window.present()
        Gtk.main()


def start_dialog(message, can_enable):
    dialog = Gtk.Dialog(title="Captura +", resizable=False)
    dialog.set_icon_name("captura-plus")
    titlebar = Gtk.HeaderBar(title="Captura +", show_close_button=True)
    dialog.set_titlebar(titlebar)
    content = dialog.get_content_area()
    content.set_spacing(0)
    content.set_border_width(22)

    info = Gtk.Box(spacing=16, margin_bottom=20)
    icon = Gtk.Image.new_from_icon_name("captura-plus", Gtk.IconSize.DIALOG)
    icon.set_pixel_size(56)
    info.pack_start(icon, False, False, 0)
    details = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5, valign=Gtk.Align.CENTER)
    desktop, separator, description = message.partition(" · ")
    heading = Gtk.Label(xalign=0)
    heading_text = desktop if separator else tr("Screenshot", "Captura de pantalla")
    heading.set_markup(f"<b>{GLib.markup_escape_text(heading_text)}</b>")
    details.add(heading)
    details.add(
        Gtk.Label(
            label=description if separator else message,
            xalign=0,
            wrap=True,
            max_width_chars=47,
            selectable=True,
        )
    )
    info.pack_start(details, True, True, 0)
    content.add(info)

    actions = Gtk.Box(spacing=10, homogeneous=True)

    def action(label, icon_name, response, primary=False):
        button = Gtk.Button(label=label, always_show_image=True)
        image = Gtk.Image.new_from_icon_name(icon_name, Gtk.IconSize.BUTTON)
        image.set_margin_end(5)
        button.set_image(image)
        if primary:
            button.get_style_context().add_class("suggested-action")
        button.connect("clicked", lambda _button: dialog.response(response))
        actions.add(button)

    action(tr("Edit a PNG…", "Editar un PNG…"), "document-open-symbolic", 1)
    action(tr("Capture and edit", "Capturar y editar"), "camera-photo-symbolic", 2, not can_enable)
    if can_enable:
        action(tr("Enable Print Screen", "Activar Impr Pant"), "input-keyboard-symbolic", 3, True)
    content.add(actions)
    dialog.show_all()
    return dialog


def launcher():
    message, can_enable, _ = integration()
    while True:
        dialog = start_dialog(message, can_enable)
        response = dialog.run()
        dialog.destroy()
        if response == 3:
            message, can_enable, _ = integration(True)
            continue
        if response not in (1, 2):
            return
        try:
            path = capture() if response == 2 else choose()
            if path:
                edit(path)
                return
        except Exception as exc:
            show_error(exc)


class HelpFormatter(argparse.RawDescriptionHelpFormatter):
    """Ubuntu does not always ship translations for argparse's headings."""

    def add_usage(self, usage, actions, groups, prefix=None):
        super().add_usage(usage, actions, groups, prefix or tr("usage: ", "uso: "))

    def start_section(self, heading):
        if heading == "positional arguments":
            heading = tr("positional arguments", "argumentos posicionales")
        elif heading in ("options", "optional arguments"):
            heading = tr("options", "opciones")
        super().start_section(heading)


class CaptureParser(argparse.ArgumentParser):
    def error(self, message):
        prefix = "unrecognized arguments: "
        if message.startswith(prefix):
            message = tr(
                "unrecognized arguments: {args}", "argumentos desconocidos: {args}"
            ).format(args=message.removeprefix(prefix))
        else:
            message = tr(
                message,
                "Argumentos no válidos. Usá una sola opción o un archivo PNG. Consultá captura-plus --help.",
            )
        super().error(message)


def parse_args():
    parser = CaptureParser(
        formatter_class=HelpFormatter,
        prog="captura-plus",
        description=tr(
            "Edit PNG screenshots and set up Print Screen in GNOME.",
            "Editá capturas PNG y configurá Impr Pant en GNOME.",
        ),
        add_help=False,
    )
    parser.add_argument(
        "-h",
        "--help",
        action="help",
        help=tr("show this help and exit", "mostrar esta ayuda y salir"),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"Captura + {VERSION}",
        help=tr("show the installed version and exit", "mostrar la versión instalada y salir"),
    )
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument(
        "--status",
        action="store_true",
        help=tr("check integration without changing it", "consultar la integración sin cambiarla"),
    )
    actions.add_argument(
        "--enable",
        action="store_true",
        help=tr("enable integration for this user", "activar la integración para este usuario"),
    )
    actions.add_argument(
        "--disable",
        action="store_true",
        help=tr("disable integration", "desactivar la integración"),
    )
    actions.add_argument(
        "--migrate",
        action="store_true",
        help=tr(
            "back up the old per-user installation of 0.1.x",
            "guardar la antigua copia de usuario de 0.1.x en una carpeta de respaldo",
        ),
    )
    actions.add_argument(
        "--capture",
        action="store_true",
        help=tr("capture using the desktop portal", "capturar mediante el portal del escritorio"),
    )
    actions.add_argument(
        "png",
        metavar=tr("file.png", "archivo.png"),
        nargs="?",
        type=Path,
        help=tr("open a PNG", "abrir un PNG"),
    )
    return parser.parse_args()


def main():
    os.umask(0o077)
    args = parse_args()
    if os.geteuid() == 0 and (args.enable or args.disable or args.migrate):
        print(
            tr(
                "Run this command as your own user, without sudo.",
                "Ejecutá este comando desde tu usuario, sin sudo.",
            ),
            file=sys.stderr,
        )
        return 1
    if args.migrate:
        try:
            print(migrate())
        except (OSError, RuntimeError) as exc:
            print(exc, file=sys.stderr)
            return 1
        return 0
    if args.status or args.enable or args.disable:
        message, _, ok = integration(None if args.status else args.enable)
        print(message, file=sys.stdout if ok else sys.stderr)
        return 0 if ok else 1
    if not Gtk.init_check()[0]:
        print(
            tr(
                "Open Captura + in your desktop session, without sudo.",
                "Abrí Captura + en tu sesión gráfica, sin sudo.",
            ),
            file=sys.stderr,
        )
        return 1
    if not args.png and not args.capture:
        launcher()
        return 0
    try:
        edit(args.png or capture())
    except Exception as exc:
        show_error(exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
