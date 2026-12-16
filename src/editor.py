# SPDX-License-Identifier: GPL-3.0-or-later
import math
import os
import sys
from pathlib import Path

import cairo
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Gio, GLib, Gtk  # ty: ignore[missing-module-member]

from i18n import tr
from toolbar import CSS, Toolbar


def render(c, image, marks):
    c.set_source_surface(image, 0, 0)
    c.paint()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for tool, color, width, points, text in marks:
        x, y = points[0]
        a, b = points[-1]
        c.set_source_rgba(*color, 0.38 if tool == "Resaltar" else 1)
        c.set_line_width(width)
        if tool == "Tapar":
            c.set_source_rgb(0, 0, 0)
            c.rectangle(x, y, a - x, b - y)
            c.fill()
        elif tool == "Texto":
            c.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            c.set_font_size(14 + width * 3)
            c.move_to(x, y)
            c.show_text(text)
            c.new_path()
        elif tool == "Marco":
            c.rectangle(x, y, a - x, b - y)
        elif tool == "Óvalo":
            c.save()
            c.translate((x + a) / 2, (y + b) / 2)
            c.scale(max(0.1, abs(a - x) / 2), max(0.1, abs(b - y) / 2))
            c.arc(0, 0, 1, 0, 2 * math.pi)
            c.restore()
        elif tool == "Flecha":
            angle = math.atan2(b - y, a - x)
            c.move_to(x, y)
            c.line_to(a, b)
            for delta in (-0.52, 0.52):
                c.move_to(a, b)
                c.rel_line_to(
                    -(10 + 3 * width) * math.cos(angle + delta),
                    -(10 + 3 * width) * math.sin(angle + delta),
                )
        else:
            if tool == "Resaltar":
                c.set_line_width(width * 5)
            c.move_to(x, y)
            for p in points:
                c.line_to(*p)
        c.stroke()


class Editor(Gtk.Window):
    def __init__(self, path):
        # Match the desktop entry on Wayland and X11 even when launched via Python.
        GLib.set_prgname("captura-plus")
        Gdk.set_program_class("captura-plus")
        super().__init__(title="Captura +", name="captura-editor")
        self.path = Path(path)
        self.image = cairo.ImageSurface.create_from_png(str(path))
        self.w, self.h = self.image.get_width(), self.image.get_height()
        self.marks, self.redo, self.drag = [], [], False
        self.message_timer = None
        self.connect("destroy", self.destroy_editor)
        self.connect("key-press-event", self.key)
        self.set_icon_name("captura-plus")
        Gtk.Settings.get_default().set_property("gtk-application-prefer-dark-theme", True)
        self.css = Gtk.CssProvider()
        self.css.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            self.get_screen(), self.css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self.bar = Toolbar(self)
        self.set_titlebar(self.bar)
        self.set_title("Captura +")
        monitor = self.get_display().get_primary_monitor() or self.get_display().get_monitor(0)
        bounds = monitor.get_workarea()
        width = min(round(bounds.width * 0.88), max(810, min(1340, self.w + 56)))
        height = min(round(bounds.height * 0.82), max(420, self.h + 56))
        self.set_default_size(width, height)

        overlay = Gtk.Overlay()
        self.add(overlay)
        self.canvas = Gtk.DrawingArea(can_focus=True)
        self.canvas.get_accessible().set_name(tr("Screenshot", "Captura de pantalla"))
        self.canvas.add_events(
            Gdk.EventMask.BUTTON_PRESS_MASK
            | Gdk.EventMask.BUTTON_RELEASE_MASK
            | Gdk.EventMask.BUTTON1_MOTION_MASK
        )
        for event, callback in [
            ("draw", self.draw),
            ("button-press-event", self.start),
            ("motion-notify-event", self.move),
            ("button-release-event", self.end),
        ]:
            self.canvas.connect(event, callback)
        overlay.add(self.canvas)
        self.toast = Gtk.Label(
            name="captura-toast",
            halign=Gtk.Align.CENTER,
            valign=Gtk.Align.END,
            margin_bottom=18,
            max_width_chars=65,
            wrap=True,
        )
        overlay.add_overlay(self.toast)
        overlay.set_overlay_pass_through(self.toast, True)
        self.toast.set_no_show_all(True)
        self.show_all()
        self.canvas.get_window().set_cursor(
            Gdk.Cursor.new_from_name(self.get_display(), "crosshair")
        )
        self.canvas.grab_focus()
        self.present()

    def destroy_editor(self, *_):
        if self.message_timer:
            GLib.source_remove(self.message_timer)
        Gtk.StyleContext.remove_provider_for_screen(self.get_screen(), self.css)
        if self.get_application() is None and Gtk.main_level():
            Gtk.main_quit()

    def show_message(self, message):
        if self.message_timer:
            GLib.source_remove(self.message_timer)
        self.toast.set_text(message)
        self.toast.show()

        def hide():
            self.message_timer = None
            self.toast.hide()
            return False

        self.message_timer = GLib.timeout_add(2400, hide)

    def draw(self, widget, c):
        width, height = widget.get_allocated_width(), widget.get_allocated_height()
        self.scale = min(max(1, width - 40) / self.w, max(1, height - 40) / self.h, 2)
        if 1 <= self.scale < 1.18:
            self.scale = 1.0
        w, h = self.w * self.scale, self.h * self.scale
        self.x, self.y = round((width - w) / 2), round((height - h) / 2)
        c.set_source_rgb(0.083, 0.09, 0.11)
        c.paint()
        c.translate(self.x, self.y)
        for pad in range(1, 10):
            c.set_source_rgba(0, 0, 0, 0.035)
            c.rectangle(-pad, 3 - pad, w + pad * 2, h + pad * 2)
            c.fill()
        c.set_source_rgba(1, 1, 1, 0.25)
        c.rectangle(-0.5, -0.5, w + 1, h + 1)
        c.set_line_width(1)
        c.stroke()
        c.scale(self.scale, self.scale)
        c.rectangle(0, 0, self.w, self.h)
        c.clip()
        render(c, self.image, self.marks)

    def point(self, event):
        return ((event.x - self.x) / self.scale, (event.y - self.y) / self.scale)

    def start(self, widget, event):
        if event.button != 1 or event.type != Gdk.EventType.BUTTON_PRESS:
            return
        widget.grab_focus()
        x, y = self.point(event)
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        tool = self.bar.tool
        text = ""
        if tool == "Texto":
            dialog = Gtk.Dialog(title=tr("Text", "Texto"), transient_for=self, modal=True)
            dialog.set_destroy_with_parent(True)
            dialog.add_buttons(
                tr("Cancel", "Cancelar"),
                Gtk.ResponseType.CANCEL,
                tr("Add", "Agregar"),
                Gtk.ResponseType.OK,
            )
            entry = Gtk.Entry(
                activates_default=True,
                margin=12,
                placeholder_text=tr("Enter your text", "Escribí tu texto"),
            )
            entry.get_accessible().set_name(tr("Text", "Texto"))
            dialog.get_content_area().add(entry)
            dialog.set_default_response(Gtk.ResponseType.OK)
            dialog.show_all()
            if dialog.run() == Gtk.ResponseType.OK:
                text = entry.get_text()
            dialog.destroy()
            if not text:
                return
        color = self.bar.rgba()
        self.marks.append(
            (tool, (color.red, color.green, color.blue), self.bar.width, [(x, y)], text)
        )
        self.redo.clear()
        self.drag = tool != "Texto"
        self.refresh()

    def move(self, _, event):
        if self.drag:
            mark = self.marks[-1]
            if mark[0] in ("Lápiz", "Resaltar"):
                mark[3].append(self.point(event))
            else:
                mark[3][1:] = [self.point(event)]
            self.canvas.queue_draw()

    def end(self, widget, event):
        if event.button == 1:
            self.move(widget, event)
            self.drag = False

    def refresh(self):
        self.bar.sync()
        self.canvas.queue_draw()

    def undo(self):
        self.drag = False
        if self.marks:
            self.redo.append(self.marks.pop())
        self.refresh()

    def again(self):
        if self.redo:
            self.marks.append(self.redo.pop())
        self.refresh()

    def result(self):
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.w, self.h)
        render(cairo.Context(surface), self.image, self.marks)
        return surface

    def copy(self):
        clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        clipboard.set_image(Gdk.pixbuf_get_from_surface(self.result(), 0, 0, self.w, self.h))
        clipboard.store()
        self.show_message(tr("Image copied", "Imagen copiada"))

    def finish(self):
        self.copy()
        self.hide()
        # The Wayland compositor fetches the PNG asynchronously after set_image.
        GLib.timeout_add(850, self.destroy)

    def save(self):
        try:
            folder = self.path.parent
            # The example installed under /usr/share is read-only.
            if not os.access(folder, os.W_OK | os.X_OK):
                pictures = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_PICTURES)
                folder = Path(pictures) if pictures and Path(pictures).is_dir() else Path.home()
            stem = f"{self.path.stem} - {tr('edited', 'editada')}"
            for i in range(1, 10000):
                suffix = "" if i == 1 else f" {i}"
                dest = folder / f"{stem}{suffix}.png"
                try:
                    with dest.open("xb") as file:
                        self.result().write_to_png(file)
                except FileExistsError:
                    continue
                name = dest.name if folder == self.path.parent else str(dest)
                self.show_message(f"{tr('Saved', 'Guardada')} · {name}")
                return
            self.show_message(
                tr(
                    "No file names left for a new copy",
                    "No quedan nombres libres para guardar una copia",
                )
            )
        except Exception as error:
            message = tr("Could not save a copy", "No se pudo guardar una copia")
            self.show_message(f"{message} · {error}")

    def key(self, _, event):
        if event.keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            self.finish()
            return True
        if event.keyval == Gdk.KEY_Escape:
            self.close()
            return True
        if event.state & Gdk.ModifierType.CONTROL_MASK:
            key = (Gdk.keyval_name(event.keyval) or "").lower()
            if key == "z" and event.state & Gdk.ModifierType.SHIFT_MASK:
                key = "y"
            fn = {"z": self.undo, "y": self.again, "c": self.copy, "s": self.save}.get(key)
            if fn:
                fn()
                return True
        return False


class CaptureApplication(Gtk.Application):
    """Route pencil captures to one process, independently of manually opened PNGs."""

    def __init__(self):
        super().__init__(
            application_id="io.github.lvloper.capturaplus.Editor",
            flags=Gio.ApplicationFlags.HANDLES_OPEN,
        )

    def do_open(self, files, _count, _hint):
        # Load first so an unreadable capture leaves the previous editor intact.
        previous = self.get_windows()
        window = Editor(files[-1].get_path())
        self.add_window(window)
        for old in previous:
            # Hidden windows finish transferring clipboard data on their own timer.
            if old.get_visible():
                old.destroy()


if __name__ == "__main__":
    os.umask(0o077)
    sys.exit(CaptureApplication().run(sys.argv))
