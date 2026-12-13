# SPDX-License-Identifier: GPL-3.0-or-later
"""Compact GTK 3 toolbar. SVG paths stay sharp at fractional and HiDPI scales."""

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, Gtk  # ty: ignore[missing-module-member]

from i18n import tr

# Icons share a 24-unit view box and round caps.
ICONS = {
    "Lápiz": '<path d="M4 15.5 15.9 3.6a2.5 2.5 0 0 1 3.6 0l.9.9a2.5 2.5 0 0 1 0 3.6L8.5 20 3 21zM14 5.5l4.5 4.5M4 15.5l4.5 4.5"/>',
    "Resaltar": '<path d="m9 16-1.5-1.5 2-3-1-1L17 2l5 5-8.5 8.5-1-1-3 2zM10 9l5 5M7.5 14.5l-4 4h4l2-2M3 21h16"/>',
    "Flecha": '<path d="M4 20 20 4M7 4h13v13"/>',
    "Marco": '<rect x="2.8" y="4.5" width="18.4" height="15" rx="2"/>',
    "Óvalo": '<ellipse cx="12" cy="12" rx="9.5" ry="8"/>',
    "Texto": '<path d="M4 7V4h16v3M12 4v16M8 20h8"/>',
    "Tapar": '<rect x="2.5" y="5" width="19" height="14" rx="2.2"/><path d="M3 12h18" stroke-width="6"/>',
    "Grosor": '<path d="M4 5h16" stroke-width="1.4"/><path d="M4 11h16" stroke-width="2.8"/><path d="M4.5 18h15" stroke-width="4.4"/>',
    "Deshacer": '<path d="m8 4-5 5 5 5M3 9h11.5a5.5 5.5 0 0 1 0 11H10"/>',
    "Rehacer": '<path d="m16 4 5 5-5 5M21 9H9.5a5.5 5.5 0 0 0 0 11H14"/>',
    "Copiar": '<rect x="8.5" y="8.5" width="12.5" height="13" rx="2.4"/><path d="M5 15H4.5a2 2 0 0 1-2-2V4.5a2 2 0 0 1 2-2H13a2 2 0 0 1 2 2V5"/>',
    "Guardar": '<path d="M12 2.8v12M6.8 10l5.2 5.2 5.2-5.2M3 15v4a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-4"/>',
    "Listo": '<path d="m4 12 5.5 5.5L20 6.5" stroke-width="2.6"/>',
    "Cerrar": '<path d="M6.5 6.5l11 11m0-11-11 11"/>',
    "Otro": '<path d="M5 12h14M12 5v14"/>',
}
CSS = b"""
#captura-editor { background: #15171c; }
#captura-bar {
  background: #262930;
  box-shadow: none; border: 0; border-bottom: 1px solid #393c44;
  padding: 0 10px; min-height: 54px;
}
#captura-bar button, #captura-options button {
  background: transparent; border: 0; border-radius: 9px;
  padding: 0; margin: 0; min-height: 34px; min-width: 35px;
  box-shadow: none; color: #e5e8ef;
  transition: background-color 100ms ease-in-out;
}
#captura-bar button:hover, #captura-options button:hover { background: #3a3e46; }
#captura-bar button:active, #captura-options button:active { background: #444a55; }
#captura-bar button:checked { background: #214572; box-shadow: inset 0 0 0 1px #346092; }
#captura-bar button:disabled { opacity: 0.32; }
#captura-bar separator { min-width: 1px; background: #444850; margin: 7px 6px; }
#captura-bar button.finish { background: #236acc; min-width: 42px; }
#captura-bar button.finish:hover { background: #3580ed; }
#captura-bar button.cancel { min-width: 30px; min-height: 30px; border-radius: 16px; }
#captura-bar button.cancel:hover { background: #ae353e; }
#captura-options { background: #292d35; color: #f1f3f6; }
#captura-toast { padding: 9px 16px; background: rgba(36,40,48,0.97);
  color: #ffffff; border-radius: 12px; border: 1px solid #505864; }
"""


def icon(name, color="#e1e6ef", size=20):
    shape = ICONS.get(name)
    if name == "Color":
        shape = f'<circle cx="12" cy="12" r="9.4" stroke="#ffffff" stroke-opacity=".65" stroke-width="1.4" fill="{color}"/>'
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size * 2}" height="{size * 2}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.95" '
        f'stroke-linejoin="round" stroke-linecap="round">{shape}</svg>'
    )
    loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
    loader.write(svg.encode())
    loader.close()
    surface = Gdk.cairo_surface_create_from_pixbuf(loader.get_pixbuf(), 2, None)
    return Gtk.Image.new_from_surface(surface)


def describe(button, tip):
    button.set_tooltip_text(tip)
    button.get_accessible().set_name(tip)
    button.set_focus_on_click(False)


def make_button(name, tip, callback):
    b = Gtk.Button()
    b.set_image(icon(name, "#ffffff" if name == "Listo" else "#e1e6ef"))
    b.set_always_show_image(True)
    describe(b, tip)
    b.connect("clicked", lambda _: callback())
    return b


class Toolbar(Gtk.HeaderBar):
    def __init__(self, editor):
        super().__init__(name="captura-bar", show_close_button=False, title="Captura +")
        self.editor = editor
        self.color = "#ff545b"
        self.width = 5
        self.tool = "Lápiz"
        self.row = Gtk.Box(spacing=3, valign=Gtk.Align.CENTER)
        self.set_custom_title(self.row)
        self.buttons = {}
        group = None
        # Drawing commands and SVG keys keep the same names in every locale.
        tools = {
            "Lápiz": tr("Pen", "Lápiz"),
            "Resaltar": tr("Highlighter", "Resaltar"),
            "Flecha": tr("Arrow", "Flecha"),
            "Marco": tr("Rectangle", "Marco"),
            "Óvalo": tr("Ellipse", "Óvalo"),
            "Texto": tr("Text", "Texto"),
            "Tapar": tr("Cover", "Tapar"),
        }
        for name, label in tools.items():
            tool = Gtk.RadioButton.new_from_widget(group)
            tool.set_mode(False)
            tool.set_always_show_image(True)
            tool.set_image(icon(name, "#9acbff" if group is None else "#e1e6ef"))
            describe(tool, label)
            tool.connect("toggled", self._choose, name)
            self.row.add(tool)
            self.buttons[name] = tool
            group = tool
        self._separator()
        self.swatch = make_button("Color", "Color", self._colors)
        self.swatch.set_image(icon("Color", self.color, 22))
        self.row.add(self.swatch)
        self.stroke = make_button("Grosor", self._width_tip(), self._width)
        self.row.add(self.stroke)
        self._separator()
        self.undo = make_button("Deshacer", tr("Undo (Ctrl+Z)", "Deshacer (Ctrl+Z)"), editor.undo)
        self.redo = make_button(
            "Rehacer", tr("Redo (Ctrl+Shift+Z)", "Rehacer (Ctrl+Shift+Z)"), editor.again
        )
        self.row.add(self.undo)
        self.row.add(self.redo)
        self._separator()
        self.row.add(make_button("Copiar", tr("Copy (Ctrl+C)", "Copiar (Ctrl+C)"), editor.copy))
        save = tr("Save a copy (Ctrl+S)", "Guardar una copia (Ctrl+S)")
        self.row.add(make_button("Guardar", save, editor.save))
        done = make_button(
            "Listo", tr("Copy and close (Enter)", "Copiar y cerrar (Enter)"), editor.finish
        )
        done.get_style_context().add_class("finish")
        self.row.add(done)
        close = make_button(
            "Cerrar", tr("Close without copying (Esc)", "Cerrar sin copiar (Esc)"), editor.close
        )
        close.get_style_context().add_class("cancel")
        close.set_valign(Gtk.Align.CENTER)
        self.pack_end(close)
        self.sync()

    def _separator(self):
        self.row.add(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))

    def _choose(self, button, name):
        if button.get_active():
            self.tool = name
        button.set_image(icon(name, "#9acbff" if button.get_active() else "#e1e6ef"))

    def sync(self):
        self.undo.set_sensitive(bool(self.editor.marks))
        self.redo.set_sensitive(bool(self.editor.redo))

    def _popover(self, anchor, box):
        pop = Gtk.Popover.new(anchor)
        pop.set_name("captura-options")
        pop.add(box)
        pop.connect("closed", lambda widget: widget.destroy())
        pop.show_all()
        pop.popup()
        return pop

    def _colors(self):
        grid = Gtk.Grid(margin=7, row_spacing=2, column_spacing=2)

        def choose(color):
            pop.popdown()
            if color is None:
                chooser = Gtk.ColorChooserDialog(
                    title=tr("Choose a color", "Elegir color"), transient_for=self.editor
                )
                chooser.set_use_alpha(False)
                chooser.set_rgba(self.rgba())
                ok = chooser.run() == Gtk.ResponseType.OK
                selected = chooser.get_rgba()
                chooser.destroy()
                if not ok:
                    return
                color = "#{:02x}{:02x}{:02x}".format(
                    *(round(ch * 255) for ch in (selected.red, selected.green, selected.blue))
                )
            self.color = color
            self.swatch.set_image(icon("Color", color, 22))

        colors = [
            (tr("Red", "Rojo"), "#ff545b"),
            (tr("Orange", "Naranja"), "#ff973d"),
            (tr("Yellow", "Amarillo"), "#ffda43"),
            (tr("Green", "Verde"), "#32d886"),
            (tr("Light blue", "Celeste"), "#34c9ef"),
            (tr("Blue", "Azul"), "#4185ff"),
            (tr("Violet", "Violeta"), "#ad80fe"),
            (tr("Pink", "Rosa"), "#ff70be"),
            (tr("White", "Blanco"), "#ffffff"),
            (tr("Gray", "Gris"), "#939cae"),
            (tr("Black", "Negro"), "#000000"),
            (tr("Custom color…", "Otro color…"), None),
        ]
        for i, (name, color) in enumerate(colors):
            b = make_button("Otro", name, lambda c=color: choose(c))
            if color:
                b.set_image(icon("Color", color, 23))
            grid.attach(b, i % 6, i // 6, 1, 1)
        pop = self._popover(self.swatch, grid)

    def _width_tip(self):
        return f"{tr('Stroke width', 'Grosor')} · {self.width} px"

    def _width(self):
        box = Gtk.Box(spacing=9, margin=12)
        slider = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 1, 40, 1)
        slider.set_value(self.width)
        slider.set_size_request(170, 36)
        slider.set_draw_value(False)
        slider.get_accessible().set_name(tr("Stroke width in pixels", "Grosor en píxeles"))
        value = Gtk.Label(label=f"{self.width} px", width_chars=5)

        def change(scale):
            self.width = round(scale.get_value())
            value.set_text(f"{self.width} px")
            describe(self.stroke, self._width_tip())

        slider.connect("value-changed", change)
        box.add(slider)
        box.add(value)
        self._popover(self.stroke, box)

    def rgba(self):
        color = Gdk.RGBA()
        color.parse(self.color)
        return color
