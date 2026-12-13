# SPDX-License-Identifier: GPL-3.0-or-later
"""Pruebas del editor aisladas del escritorio por tests/run.sh."""

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as Event
from unittest.mock import patch

from app import start_dialog
from editor import Editor, Gdk, GLib, Gtk, cairo


class Launcher(unittest.TestCase):
    def test_setup_actions(self):
        for activate in (True, False):
            dialog = start_dialog("GNOME 46 · Mensaje de prueba", activate)
            self.addCleanup(dialog.destroy)
            buttons = [
                child
                for box in dialog.get_content_area().get_children()
                for child in box.get_children()
                if isinstance(child, Gtk.Button)
            ]
            self.assertEqual(len(buttons), 3 if activate else 2)
            self.assertTrue(buttons[-1].get_style_context().has_class("suggested-action"))
            GLib.idle_add(buttons[-1].clicked)
            self.assertEqual(dialog.run(), 3 if activate else 2)
            dialog.hide()


class Tools(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "prueba.png"
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 640, 360)
        context = cairo.Context(surface)
        context.set_source_rgb(1, 1, 1)
        context.paint()
        surface.write_to_png(str(self.path))
        self.window = Editor(self.path)
        self.bar = self.window.bar
        self.pump()

    def pump(self):
        loop = GLib.MainLoop()
        GLib.timeout_add(80, loop.quit)
        loop.run()

    def tearDown(self):
        self.window.destroy()
        self.tmp.cleanup()

    def stroke(self):
        window = self.window
        window.start(
            window.canvas,
            Event(
                button=1,
                type=Gdk.EventType.BUTTON_PRESS,
                x=window.x + 110 * window.scale,
                y=window.y + 145 * window.scale,
            ),
        )
        window.end(
            window.canvas,
            Event(button=1, x=window.x + 220 * window.scale, y=window.y + 185 * window.scale),
        )

    def test_icons(self):
        coords = set()
        for button in self.bar.row.get_children():
            if isinstance(button, Gtk.Button):
                self.assertIsNone(button.get_label())
                self.assertTrue(button.get_tooltip_text())
                self.assertIsInstance(button.get_image(), Gtk.Image)
                coords.add(button.get_allocation().y)
        self.assertEqual(len(coords), 1)
        self.assertFalse(self.bar.undo.get_sensitive())
        self.assertFalse(self.bar.redo.get_sensitive())

    def test_draw_undo_redo(self):
        window = self.window

        def pixels():
            return bytes(window.result().get_data())

        def enter_text():
            for dialog in Gtk.Window.list_toplevels():
                if isinstance(dialog, Gtk.Dialog) and dialog.get_title() == "Texto":
                    entry = dialog.get_content_area().get_children()[0]
                    entry.set_text("Texto de prueba")
                    dialog.response(Gtk.ResponseType.OK)
                    return False
            return True

        base = pixels()
        for name, button in self.bar.buttons.items():
            with self.subTest(tool=name):
                button.clicked()
                self.assertEqual(self.bar.tool, name)
                if name == "Texto":
                    GLib.timeout_add(70, enter_text)
                self.stroke()
                drawn = pixels()
                self.assertNotEqual(drawn, base)
                self.bar.undo.clicked()
                self.assertEqual(pixels(), base)
                self.bar.redo.clicked()
                self.assertEqual(pixels(), drawn)
                self.bar.undo.clicked()

    def test_save_without_overwriting(self):
        before = self.path.read_bytes()
        self.stroke()
        self.window.save()
        self.window.save()
        self.assertEqual(self.path.read_bytes(), before)
        copy = self.path.with_name("prueba - editada.png")
        self.assertNotEqual(copy.read_bytes(), before)
        self.assertEqual(
            copy.read_bytes(), self.path.with_name("prueba - editada 2.png").read_bytes()
        )

    def test_read_only_example_uses_pictures(self):
        pictures = self.path.parent / "Imágenes"
        pictures.mkdir()
        with (
            patch("editor.os.access", return_value=False),
            patch("editor.GLib.get_user_special_dir", return_value=str(pictures)),
        ):
            self.window.save()
        copy = pictures / "prueba - editada.png"
        self.assertTrue(copy.is_file())
        self.assertIn(str(copy), self.window.toast.get_text())

    def test_palette_and_width(self):
        popovers = []
        method = self.bar._popover

        def track(anchor, box):
            pop = method(anchor, box)
            popovers.append(pop)
            return pop

        self.bar._popover = track
        self.bar.swatch.clicked()
        self.pump()
        popovers[-1].get_child().get_child_at(3, 0).clicked()
        self.assertEqual(self.bar.color, "#32d886")
        self.pump()
        self.bar.stroke.clicked()
        self.pump()
        slider = popovers[-1].get_child().get_children()[0]
        slider.set_value(13)
        self.assertEqual(self.bar.width, 13)
        popovers[-1].popdown()
        self.pump()


if __name__ == "__main__":
    unittest.main(verbosity=2)
