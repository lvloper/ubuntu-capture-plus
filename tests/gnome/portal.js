// SPDX-License-Identifier: GPL-3.0-or-later
import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import { Extension } from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

const folder = GLib.get_home_dir();
const wait = (ms) =>
  new Promise((resolve) =>
    GLib.timeout_add(0, ms, () => {
      resolve();
      return false;
    }),
  );

async function waitFor(condition, description) {
  for (let attempt = 0; attempt < 120; attempt++) {
    if (condition()) return;
    await wait(100);
  }
  throw new Error(description);
}

export default class QA extends Extension {
  enable() {
    if (GLib.getenv('CAPTURA_TEST_HOME') !== folder) return;
    this.test()
      .then(() => GLib.file_set_contents(`${folder}/passed`, 'yes'))
      .catch(console.error)
      .finally(() => GLib.file_set_contents(`${folder}/finished`, 'done'));
  }
  disable() {}
  async test() {
    await wait(3000);
    Main.overview.hide();
    const ui = Main.screenshotUI;
    const ext = Main.extensionManager.lookup('captura@leveloper.ar').stateObj;
    const seat = (
      global.stage.context?.get_backend() ?? Clutter.get_default_backend()
    ).get_default_seat();
    const keyboard = seat.create_virtual_device(Clutter.InputDeviceType.KEYBOARD_DEVICE);
    const press = async (key) => {
      keyboard.notify_keyval(GLib.get_monotonic_time(), key, Clutter.KeyState.PRESSED);
      await wait(75);
      keyboard.notify_keyval(GLib.get_monotonic_time(), key, Clutter.KeyState.RELEASED);
    };
    const windows = () =>
      global
        .get_window_actors()
        .map((a) => a.meta_window)
        .filter((w) => w.get_title() === 'Captura +');
    const installed = GLib.getenv('CAPTURA_TEST_INSTALLED') === '1';
    const command = installed
      ? ['/usr/bin/captura-plus']
      : ['/usr/bin/python3', '-BEs', GLib.getenv('CAPTURA_TEST_APP')];
    for (const cancel of [true, false]) {
      const proc = Gio.Subprocess.new([...command, '--capture'], Gio.SubprocessFlags.NONE);
      await waitFor(() => ui.visible, 'Portal did not open the GNOME selector');
      await wait(500);
      console.log('qa-test portal', ui._currentMode, ext.edit.visible, cancel);
      if (ext.edit.visible) throw new Error('Duplicate editor toggle in portal mode');
      await press(cancel ? Clutter.KEY_Escape : Clutter.KEY_Return);
      if (!cancel) {
        await waitFor(() => windows().length, 'No editor');
        await wait(800);
        if (windows().length !== 1) throw new Error('Duplicate editor');
        await press(Clutter.KEY_Escape);
      }
      let done = false;
      proc.wait_async(null, (process, result) => {
        process.wait_finish(result);
        done = true;
      });
      await waitFor(() => done, 'The portal command did not exit');
      if (!proc.get_successful()) throw new Error('Unexpected exit status');
      await wait(420);
      if (windows().length) throw new Error('Unexpected window after portal capture');
    }
    console.log('qa-test portal passed');
  }
}
