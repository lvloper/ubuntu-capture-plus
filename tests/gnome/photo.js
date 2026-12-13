// SPDX-License-Identifier: GPL-3.0-or-later
import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import Shell from 'gi://Shell';
import St from 'gi://St';
import { Extension } from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

const folder = `${GLib.get_home_dir()}/`;
const wait = (ms) =>
  new Promise((r) =>
    GLib.timeout_add(0, ms, () => {
      r();
      return false;
    }),
  );
async function snap(name) {
  const stream = Gio.File.new_for_path(`${folder + name}.png`).create(0, null);
  await new Shell.Screenshot().screenshot(false, stream);
  stream.close(null);
}
export default class QA extends Extension {
  enable() {
    if (GLib.getenv('CAPTURA_TEST_HOME') !== GLib.get_home_dir()) return;
    this.test()
      .then(() => GLib.file_set_contents(`${folder}passed`, 'yes'))
      .catch(console.error)
      .finally(() => GLib.file_set_contents(`${folder}finished`, 'done'));
  }
  disable() {}
  async test() {
    await wait(2600);
    Main.overview.hide();
    const id = 'captura@leveloper.ar';
    const ext = Main.extensionManager.lookup(id);
    const ui = Main.screenshotUI;
    const c = ext.stateObj;
    const pencilName =
      GLib.getenv('LANGUAGE') === 'es'
        ? 'Editar después de capturar (E)'
        : 'Edit after capture (E)';
    if (c.edit.accessible_name !== pencilName) throw new Error('pencil label');
    const seat = (
      global.stage.context?.get_backend() ?? Clutter.get_default_backend()
    ).get_default_seat();
    const k = seat.create_virtual_device(Clutter.InputDeviceType.KEYBOARD_DEVICE);
    const press = async (key) => {
      k.notify_keyval(GLib.get_monotonic_time(), key, Clutter.KeyState.PRESSED);
      await wait(55);
      k.notify_keyval(GLib.get_monotonic_time(), key, Clutter.KeyState.RELEASED);
      await wait(145);
    };
    const now = () => GLib.get_monotonic_time();
    const p = seat.create_virtual_device(Clutter.InputDeviceType.POINTER_DEVICE);
    const move = async (x, y, ms = 100) => {
      p.notify_absolute_motion(now(), x, y);
      await wait(ms);
    };
    const button = async (state) => {
      p.notify_button(now(), Clutter.BUTTON_PRIMARY, state);
      await wait(85);
    };
    const click = async (x, y) => {
      await move(x, y, 200);
      console.log(
        'qa-test pointer',
        x,
        y,
        JSON.stringify(global.get_pointer()),
        c.edit.hover,
        ui._showPointerButton.hover,
      );
      await button(Clutter.ButtonState.PRESSED);
      await button(Clutter.ButtonState.RELEASED);
    };
    const add = (x, y, w, h, style, text) => {
      const args = { x, y, width: w, height: h, style };
      const item = text ? new St.Label({ ...args, text }) : new St.Widget(args);
      Main.uiGroup.add_child(item);
      return item;
    };
    const items = [
      add(220, 112, 840, 450, 'background-color: #11283c;'),
      add(310, 187, 450, 34, 'color:#64e4ce;font-weight:bold;font-size:16px;', 'CAPTURA  +'),
      add(310, 224, 690, 65, 'color:#ffffff;font-weight:bold;font-size:37px;', 'Prueba de edición'),
      add(
        310,
        294,
        660,
        42,
        'color:#a1c9da;font-size:22px;',
        'PrtSc para capturar. Enter para copiar.',
      ),
      add(310, 382, 650, 12, 'background-color:#254863;border-radius:6px;'),
      add(310, 382, 463, 12, 'background-color:#64e4ce;border-radius:6px;'),
    ];
    await wait(480);
    const wins = () =>
      global
        .get_window_actors()
        .map((a) => a.meta_window)
        .filter((w) => w.get_title() === 'Captura +');
    async function open() {
      await press(Clutter.KEY_Print);
      await wait(360);
      if (!ui.visible) throw new Error('Print');
      const a = ui._areaSelector;
      a._startX = 240;
      a._startY = 135;
      a._lastX = 1039;
      a._lastY = 544;
      a._updateSelectionRect();
      await wait(120);
    }
    await move(440, 330);
    await move(490, 360);
    await move(500, 390);
    await open();
    const [px, py] = c.edit.get_transformed_position();
    const cursor = ui._showPointerButton;
    const [cx, cy] = cursor.get_transformed_position();
    const gap = cx - px - c.edit.width;
    console.log('qa-test spacing', gap, 'size', c.edit.width, c.edit.height);
    if (gap !== 8 || py !== cy || cursor.width !== c.edit.width || cursor.height !== c.edit.height)
      throw new Error('Separación o tamaño incorrectos');
    async function checkStyle(checked) {
      await move(36, 64);
      await wait(300);
      for (const item of [c.edit, cursor])
        console.log(
          'qa-test style',
          item.checked,
          item.style_class,
          item.style,
          item.get_style_pseudo_class(),
          item.get_theme_node().get_background_color().to_string(),
          item.get_theme_node().get_foreground_color().to_string(),
        );
      if (
        c.edit.checked !== checked ||
        cursor.checked !== checked ||
        c.edit.style_class !== cursor.style_class ||
        c.edit.style !== cursor.style ||
        c.edit.get_theme_node().get_background_color().to_string() !==
          cursor.get_theme_node().get_background_color().to_string() ||
        c.edit.get_theme_node().get_foreground_color().to_string() !==
          cursor.get_theme_node().get_foreground_color().to_string()
      )
        throw new Error('Los estados del lápiz y del cursor difieren');
      await snap(checked ? 'active' : 'inactive');
    }
    console.log('qa-test initial', cursor.checked, c.edit.checked, cx, cy, px, py);
    if (!cursor.checked) await click(cx + cursor.width / 2, cy + cursor.height / 2);
    await checkStyle(true);
    await click(cx + cursor.width / 2, cy + cursor.height / 2);
    await click(px + c.edit.width / 2, py + c.edit.height / 2);
    await checkStyle(false);
    console.log(
      'qa-test clicked',
      c.edit.checked,
      px,
      py,
      JSON.stringify(global.get_pointer()),
      c.edit.hover,
    );
    if (c.edit.checked) throw new Error('click');
    await press(Clutter.KEY_Return);
    await wait(810);
    console.log('qa-test off', wins().length);
    if (wins().length) throw new Error('Unexpected editor');
    await move(440, 330);
    await move(490, 360);
    await move(500, 390);
    await open();
    if (c.edit.checked) throw new Error('preference');
    await click(px + 20, py + 20);
    await move(36, 64);
    await wait(200);
    await snap('before');
    await press(Clutter.KEY_Return);
    for (const item of items) item.destroy();
    await wait(1200);
    console.log('qa-test on', wins().length, global.display.focus_window?.get_title());
    await snap('editor');
    if (wins().length !== 1) throw new Error('Editor window');
    const frame = wins()[0].get_frame_rect();
    console.log('qa-test frame', frame.x, frame.y, frame.width, frame.height);
    await move(frame.x + 155, frame.y + frame.height - 100);
    await button(Clutter.ButtonState.PRESSED);
    for (let i = 0; i < 30; i++)
      await move(frame.x + 155 + i * 7, frame.y + frame.height - 100 + 15 * Math.sin(i * 0.37), 15);
    await button(Clutter.ButtonState.RELEASED);
    await move(38, 54);
    await wait(300);
    console.log(
      'qa-test draw',
      JSON.stringify(global.get_pointer()),
      global.display.focus_window?.get_title(),
      JSON.stringify(global.get_window_actors().map((a) => a.meta_window.get_title())),
    );
    await snap('ink');
    await press(Clutter.KEY_Return);
    await wait(1750);
    console.log('qa-test after enter', wins().length);
    if (wins().length) throw new Error('Editor still open after Enter');
    Gio.Subprocess.new(['/usr/bin/python3', `${folder}readclip.py`], Gio.SubprocessFlags.NONE);
    await wait(2260);
    console.log(
      'qa-test clipboard',
      GLib.file_test(`${folder}clipboard.png`, GLib.FileTest.EXISTS),
    );
  }
}
