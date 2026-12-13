#!/usr/bin/python3
# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk  # ty: ignore[missing-module-member]

w = Gtk.Window(title="QA paste")
w.show_all()
w.present()


def check():
    c = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
    print("qa-test paste target", c.wait_is_image_available(), flush=True)
    pix = c.wait_for_image()
    print("qa-test got paste", bool(pix), flush=True)
    if pix:
        print("qa-test paste", pix.get_width(), pix.get_height(), flush=True)
        pix.savev(str(Path.home() / "clipboard.png"), "png", [], [])
    w.destroy()
    Gtk.main_quit()
    return False


GLib.timeout_add(380, check)
Gtk.main()
