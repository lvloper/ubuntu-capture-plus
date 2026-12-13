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
    const labels =
      GLib.getenv('LANGUAGE') === 'es'
        ? ['Sin audio', 'Sistema', 'Micrófono', 'Sistema + micrófono']
        : ['Off', 'System', 'Microphone', 'System + microphone'];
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
    const stage = new St.Widget({
      x: 0,
      y: 48,
      width: 1920,
      height: 1020,
      style: 'background-color: #131d32;',
    });
    Main.uiGroup.add_child(stage);
    const label = new St.Label({
      x: 365,
      y: 225,
      style: 'font-weight: bold; font-size: 23px; color: #e6edf8;',
    });
    stage.add_child(label);
    const mark = new St.Widget({
      x: 365,
      y: 307,
      width: 18,
      height: 14,
      style: 'background-color: #26d2b7;',
    });
    stage.add_child(mark);
    const t0 = GLib.get_monotonic_time();
    let mode = 0;
    GLib.timeout_add(0, 38, () => {
      const s = (GLib.get_monotonic_time() - t0) / 1000000;
      label.text = `Captura +      ${labels[mode]}     ${s.toFixed(2)} s`;
      mark.width = 10 + (s % 2) * 260;
      return true;
    });
    await wait(500);
    console.log('qa-test startup', ext.state, ext.error, ui._screencastSupported);
    const missingAudio = GLib.getenv('CAPTURA_TEST_NO_AUDIO') === '1';
    for (mode of missingAudio ? [2] : [3, 1, 2, 0]) {
      stage.show();
      await wait(170);
      await press(Clutter.KEY_Print);
      await wait(350);
      console.log('qa-test key', mode, ui.visible, c.edit.mapped);
      if (!ui.visible) throw new Error('No screenshot UI');
      const area = ui._areaSelector;
      area._startX = 320;
      area._startY = 200;
      area._lastX = 959;
      area._lastY = 519;
      area._updateSelectionRect();
      await press(Clutter.KEY_v);
      if (mode === 0) await press(Clutter.KEY_c);
      for (let step = 0; step < mode; step++) await press(Clutter.KEY_a);
      console.log('qa-test selected', c.mode, c.audio.label, ui._castButton.checked);
      if (c.mode !== mode || !ui._castButton.checked) throw new Error('audio choice');
      if (c.audio.label !== `Audio · ${labels[mode]}`) throw new Error('audio label');
      await snap(`before${mode}`);
      await press(Clutter.KEY_Return);
      for (let i = 0; i < 85 && ui._screencastStarting; i++) await wait(140);
      console.log(
        'qa-test started',
        ui._screencastPath,
        ui.screencast_in_progress,
        c.proc?.get_identifier(),
      );
      if (!ui.screencast_in_progress || !ui._screencastPath) throw new Error('record startup');
      await wait(2400);
      if (missingAudio) {
        const warning = global
          .get_window_actors()
          .find((a) => a.meta_window.get_title() === 'Captura +');
        if (!warning) throw new Error('No warning about the failed microphone');
        await snap('failed-source');
        warning.meta_window.delete(global.get_current_time());
        await wait(600);
        console.log('qa-test dismissed the audio warning before stopping');
      }
      await ui.stopScreencast();
      stage.hide();
      await wait(2700);
      console.log(
        'qa-test stopped',
        ui.screencast_in_progress,
        global.display.focus_window?.get_title(),
      );
      if (
        ui.screencast_in_progress ||
        !global.get_window_actors().some((a) => a.meta_window.get_title() === 'Captura +')
      )
        throw new Error('Missing notification');
      await snap(`after${mode}`);
      for (const win of global.get_window_actors().map((a) => a.meta_window))
        if (win.get_title() === 'Captura +') win.delete(global.get_current_time());
      await wait(410);
    }
  }
}
