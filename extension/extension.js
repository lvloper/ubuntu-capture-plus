// SPDX-License-Identifier: GPL-3.0-or-later
import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import St from 'gi://St';
import { Extension } from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

// Follow GNOME's ordered language preferences, including regional variants.
const language = GLib.get_language_names()
  .map((name) => name.toLowerCase().split(/[-_.@]/)[0])
  .find((code) => ['en', 'es', 'c', 'posix'].includes(code));
const tr = (english, spanish) => (language === 'es' ? spanish : english);
const modes = [
  tr('Off', 'Sin audio'),
  tr('System', 'Sistema'),
  tr('Microphone', 'Micrófono'),
  tr('System + microphone', 'Sistema + micrófono'),
];
// GNOME uses SCREENSHOT_ONLY for portal requests, whose caller handles the result.
const SCREENSHOT_ONLY = 2;

export default class Captura extends Extension {
  run(name, arg, pipe = false) {
    // An old copy in ~/.local must never override a system package silently.
    const userExtension = this.path.startsWith(
      `${GLib.get_user_data_dir()}/gnome-shell/extensions/`,
    );
    const base = userExtension
      ? `${GLib.get_home_dir()}/.local/lib/captura-plus`
      : '/usr/lib/captura-plus';
    try {
      return Gio.Subprocess.new(
        ['/usr/bin/python3', '-BEs', `${base}/${name}`, arg],
        pipe ? Gio.SubprocessFlags.STDIN_PIPE : Gio.SubprocessFlags.NONE,
      );
    } catch (error) {
      console.error(error);
      Main.notifyError(
        'Captura +',
        tr('Could not start the capture helper.', 'No se pudo iniciar el asistente de captura.'),
      );
      return null;
    }
  }

  enable() {
    const ui = Main.screenshotUI;
    if (!ui?._panel || !ui._castButton || !ui._showPointerButtonContainer || !ui._showPointerButton)
      throw new Error(
        tr(
          'This screenshot tool is incompatible with Captura +.',
          'Capturador incompatible con Captura +',
        ),
      );
    const preference = Gio.File.new_for_path(`${GLib.get_user_config_dir()}/captura-plus-no-edit`);
    this.ui = ui;
    this.mode = 0;
    this.recording = false;
    this.edit = new St.Button({
      style_class: ui._showPointerButton.style_class,
      icon_name: 'document-edit-symbolic',
      accessible_name: tr('Edit after capture (E)', 'Editar después de capturar (E)'),
      toggle_mode: true,
      checked: !preference.query_exists(null),
    });
    this.edit.connect('notify::checked', () => {
      try {
        if (!this.edit.checked) GLib.file_set_contents(preference.get_path(), 'off');
        else if (preference.query_exists(null)) preference.delete(null);
      } catch (e) {
        console.error(e);
        Main.notifyError(
          'Captura +',
          tr('Could not save the pencil setting.', 'No se pudo recordar el estado del lápiz.'),
        );
      }
    });
    const controls = ui._showPointerButtonContainer;
    this.originalStyle = controls.style;
    controls.style = [this.originalStyle, 'spacing: 8px;'].filter(Boolean).join('; ');
    controls.insert_child_at_index(this.edit, 0);
    this.audio = new St.Button({
      style_class: 'button',
      can_focus: true,
      style: 'margin-top: 8px; padding: 6px 10px; font-size: 10pt;',
    });
    ui._panel.add_child(this.audio);
    const refresh = () => {
      this.audio.visible = ui._castButton.checked;
      this.edit.visible = !this.audio.visible && ui._currentMode !== SCREENSHOT_ONLY;
      this.audio.label = `Audio · ${modes[this.mode]}`;
    };
    const nextMode = () => {
      this.mode = (this.mode + 1) % modes.length;
      refresh();
    };
    this.audio.connect('clicked', nextMode);
    this.visibilityId = ui.connect('notify::visible', () => {
      if (ui.visible) {
        this.mode = 0;
        refresh();
      }
    });
    this.castId = ui._castButton.connect('notify::checked', refresh);
    this.keyId = ui.connect('key-press-event', (_, event) => {
      if (
        event.get_state() &
        (Clutter.ModifierType.CONTROL_MASK |
          Clutter.ModifierType.ALT_MASK |
          Clutter.ModifierType.SUPER_MASK)
      )
        return Clutter.EVENT_PROPAGATE;
      const key = event.get_key_symbol();
      if (this.edit.visible && (key === Clutter.KEY_e || key === Clutter.KEY_E))
        this.edit.checked = !this.edit.checked;
      else if (this.audio.visible && (key === Clutter.KEY_a || key === Clutter.KEY_A)) nextMode();
      else return Clutter.EVENT_PROPAGATE;
      return Clutter.EVENT_STOP;
    });
    this.shotId = ui.connect('screenshot-taken', (_, file) => {
      if (ui._currentMode === SCREENSHOT_ONLY || !this.edit.checked || !file?.get_path()) return;
      // Opening Print from the overview must still give the editor keyboard focus.
      if (Main.overview.visible) Main.overview.hide();
      this.run('editor.py', file.get_path());
    });
    this.recordId = ui.connect('notify::screencast-in-progress', () => {
      if (ui.screencast_in_progress) {
        this.recording = true;
        this.previous = ui._screencastPath;
        if (this.mode) this.proc = this.run('audio.py', String(this.mode), true);
      } else if (this.recording) {
        this.recording = false;
        const path = ui._screencastPath !== this.previous ? ui._screencastPath : '';
        if (!this.proc || !path) this.run('video.py', path || '');
        this.finish(path);
      }
    });
    refresh();
  }

  finish(path) {
    const proc = this.proc;
    this.proc = null;
    if (proc) {
      proc.communicate_utf8_async(path || '', null, (p, result) => {
        try {
          p.communicate_utf8_finish(result);
          if (p.get_successful()) return;
        } catch (e) {
          console.error(e);
        }
        // A missing audio source must not hide the original GNOME video.
        if (path) this.run('video.py', path);
      });
    }
  }

  disable() {
    for (const signal of [this.visibilityId, this.recordId, this.shotId, this.keyId])
      this.ui.disconnect(signal);
    this.ui._castButton.disconnect(this.castId);
    this.edit.destroy();
    this.ui._showPointerButtonContainer.style = this.originalStyle;
    this.audio.destroy();
    this.finish(null);
    this.ui = null;
    this.edit = null;
    this.audio = null;
  }
}
