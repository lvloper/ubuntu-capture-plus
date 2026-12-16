# SPDX-License-Identifier: GPL-3.0-or-later
"""Pruebas del editor aisladas del escritorio por tests/run.sh."""

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as Event
from unittest.mock import patch

from app import start_dialog
from editor import CaptureApplication, Editor, Gdk, Gio, GLib, Gtk, cairo
from i18n import tr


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
            expected = [
                tr("Edit a PNG…", "Editar un PNG…"),
                tr("Capture and edit", "Capturar y editar"),
            ]
            if activate:
                expected.append(tr("Enable Print Screen", "Activar Impr Pant"))
            self.assertEqual([button.get_label() for button in buttons], expected)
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

    def test_capture_replaces_only_the_previous_pencil_editor(self):
        app = CaptureApplication()
        app.set_flags(app.get_flags() | Gio.ApplicationFlags.NON_UNIQUE)
        app.register(None)
        app.open([Gio.File.new_for_path(str(self.path))], "")
        first = app.get_windows()[0]
        second = self.path.with_name("segunda.png")
        first.image.write_to_png(str(second))
        app.open([Gio.File.new_for_path(str(second))], "")
        current = app.get_windows()[0]
        self.addCleanup(current.destroy)
        self.assertEqual(app.get_windows(), [current])
        self.assertEqual(current.path, second)
        self.assertFalse(first.get_visible())
        self.assertTrue(self.window.get_visible())
        self.assertTrue(self.path.exists())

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
                self.assertEqual(button.get_accessible().get_name(), button.get_tooltip_text())
                self.assertIsInstance(button.get_image(), Gtk.Image)
                coords.add(button.get_allocation().y)
        self.assertEqual(len(coords), 1)
        self.assertEqual(self.bar.buttons["Flecha"].get_tooltip_text(), tr("Arrow", "Flecha"))
        self.assertEqual(
            self.bar.stroke.get_tooltip_text(), tr("Stroke width · 5 px", "Grosor · 5 px")
        )
        self.assertFalse(self.bar.undo.get_sensitive())
        self.assertFalse(self.bar.redo.get_sensitive())

    def test_draw_undo_redo(self):
        window = self.window

        def pixels():
            return bytes(window.result().get_data())

        labels = []

        def enter_text():
            for dialog in Gtk.Window.list_toplevels():
                if isinstance(dialog, Gtk.Dialog) and dialog.get_transient_for() == window:
                    entry = dialog.get_content_area().get_children()[0]
                    labels.extend(
                        [
                            dialog.get_title(),
                            entry.get_placeholder_text(),
                            dialog.get_widget_for_response(Gtk.ResponseType.CANCEL).get_label(),
                            dialog.get_widget_for_response(Gtk.ResponseType.OK).get_label(),
                        ]
                    )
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
                if name == "Texto":
                    self.assertEqual(
                        labels,
                        [
                            tr("Text", "Texto"),
                            tr("Enter your text", "Escribí tu texto"),
                            tr("Cancel", "Cancelar"),
                            tr("Add", "Agregar"),
                        ],
                    )
                drawn = pixels()
                self.assertNotEqual(drawn, base)
                self.bar.undo.clicked()
                self.assertEqual(pixels(), base)
                self.bar.redo.clicked()
                self.assertEqual(pixels(), drawn)
                self.bar.undo.clicked()

    def test_copy_message(self):
        self.window.copy()
        self.assertEqual(self.window.toast.get_text(), tr("Image copied", "Imagen copiada"))

    def test_save_error(self):
        with patch("editor.Path.open", side_effect=OSError("EIO")):
            self.window.save()
        self.assertEqual(
            self.window.toast.get_text(),
            tr("Could not save a copy · EIO", "No se pudo guardar una copia · EIO"),
        )

    def test_save_without_overwriting(self):
        before = self.path.read_bytes()
        self.stroke()
        for lang, suffix, saved in (("en", "edited", "Saved"), ("es", "editada", "Guardada")):
            with self.subTest(language=lang), patch("i18n.LANGUAGE", lang):
                self.window.save()
                self.window.save()
                self.assertEqual(self.path.read_bytes(), before)
                copy = self.path.with_name(f"prueba - {suffix}.png")
                second = self.path.with_name(f"prueba - {suffix} 2.png")
                self.assertNotEqual(copy.read_bytes(), before)
                self.assertEqual(copy.read_bytes(), second.read_bytes())
                self.assertEqual(self.window.toast.get_text(), f"{saved} · {second.name}")

    def test_read_only_example_uses_pictures(self):
        pictures = self.path.parent / "Imágenes"
        pictures.mkdir()
        with (
            patch("editor.os.access", return_value=False),
            patch("editor.GLib.get_user_special_dir", return_value=str(pictures)),
        ):
            self.window.save()
        copy = pictures / tr("prueba - edited.png", "prueba - editada.png")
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
        green = popovers[-1].get_child().get_child_at(3, 0)
        self.assertEqual(green.get_accessible().get_name(), tr("Green", "Verde"))
        green.clicked()
        self.assertEqual(self.bar.color, "#32d886")
        self.pump()
        self.bar.stroke.clicked()
        self.pump()
        slider = popovers[-1].get_child().get_children()[0]
        self.assertEqual(
            slider.get_accessible().get_name(), tr("Stroke width in pixels", "Grosor en píxeles")
        )
        slider.set_value(13)
        self.assertEqual(self.bar.width, 13)
        self.assertEqual(
            self.bar.stroke.get_accessible().get_name(),
            tr("Stroke width · 13 px", "Grosor · 13 px"),
        )
        popovers[-1].popdown()
        self.pump()


if __name__ == "__main__":
    unittest.main(verbosity=2)
