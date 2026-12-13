# SPDX-License-Identifier: GPL-3.0-or-later
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import cairo

import integration
import portal


class Setup(unittest.TestCase):
    def test_updates_only_our_extension_and_is_idempotent(self):
        settings = Mock()
        enabled, disabled = "enabled-extensions", "disabled-extensions"
        data = {enabled: ["another"], disabled: ["unchanged", integration.UUID]}
        settings.get_strv.side_effect = data.get

        def update(key, value):
            data[key] = value
            return True

        settings.set_strv.side_effect = update
        integration.set_preference(settings, True)
        integration.set_preference(settings, True)
        self.assertEqual(data[enabled], ["another", integration.UUID])
        self.assertEqual(data[disabled], ["unchanged"])
        self.assertEqual(settings.set_strv.call_count, 2)
        integration.set_preference(settings, False)
        self.assertEqual(data[enabled], ["another"])
        self.assertEqual(data[disabled], ["unchanged", integration.UUID])

    def test_admin_lock_does_not_change_settings(self):
        settings = Mock()
        settings.is_writable.return_value = False
        with self.assertRaises(RuntimeError):
            integration.set_preference(settings, True)
        settings.set_strv.assert_not_called()

    def test_unsupported_shell_keeps_the_editor_available(self):
        proxy = Mock()
        proxy.get_cached_property.return_value.unpack.return_value = "42.9"
        with patch("integration.shell_proxy", return_value=proxy):
            message, show_button, ok = integration.integration()
            self.assertTrue(ok)
            self.assertFalse(show_button)
            self.assertIn("PNG", message)
            self.assertFalse(integration.integration(True)[2])

    def test_no_display(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertTrue(integration.integration()[2])
            self.assertFalse(integration.integration(True)[2])

    def test_migration_keeps_backup_and_preference(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"HOME": tmp}):
            home = Path(tmp)
            old = home / ".local/lib/captura-plus"
            old.mkdir(parents=True)
            (old / "editor.py").write_text("personal")
            pref = home / ".config/captura-plus-no-edit"
            pref.parent.mkdir()
            pref.write_text("off")
            with patch.object(integration, "SYSTEM", home / "system"):
                with self.assertRaises(RuntimeError):
                    integration.migrate()
                integration.SYSTEM.mkdir()
                for name in ("metadata.json", "extension.js"):
                    (integration.SYSTEM / name).touch()
                integration.migrate()
                self.assertFalse(old.exists())
                self.assertEqual(pref.read_text(), "off")
                backups = home / ".local/share/captura-plus/backups"
                self.assertEqual(
                    next(backups.glob("*/captura-plus/editor.py")).read_text(), "personal"
                )
                self.assertIn("No hay", integration.migrate())


class Portal(unittest.TestCase):
    def test_uri(self):
        self.assertEqual(
            portal.portal_result(0, {"uri": "file:///tmp/screen%201.png"}), "/tmp/screen 1.png"
        )
        with self.assertRaisesRegex(RuntimeError, "archivo local"):
            portal.portal_result(0, {"uri": "https://example.org/remote.png"})

    def test_cancel_and_error(self):
        self.assertIsNone(portal.portal_result(1, {}))
        with patch.dict(os.environ, {"XDG_CURRENT_DESKTOP": "ubuntu:GNOME"}):
            self.assertIsNone(portal.portal_result(2, {}))
        with (
            patch.dict(os.environ, {"XDG_CURRENT_DESKTOP": "KDE"}),
            self.assertRaises(RuntimeError),
        ):
            portal.portal_result(2, {})
        with self.assertRaises(RuntimeError):
            portal.portal_result(0, {})

    def test_portal_exit_releases_its_watch_and_subscription(self):
        bus = Mock()
        bus.get_unique_name.return_value = ":1.42"
        bus.signal_subscribe.return_value = 41
        bus.call_sync.return_value.unpack.return_value = (
            "/org/freedesktop/portal/desktop/request/1_42/capturatest",
        )

        def disappear(_bus, _portal, _flags, _appeared, vanished):
            portal.GLib.idle_add(vanished)
            return 42

        with (
            patch.object(portal.secrets, "token_hex", return_value="test"),
            patch.object(portal.Gio, "bus_get_sync", return_value=bus),
            patch.object(portal.Gio, "bus_watch_name_on_connection", side_effect=disappear),
            patch.object(portal.Gio, "bus_unwatch_name") as unwatch,
            self.assertRaisesRegex(RuntimeError, "Se cerró el portal"),
        ):
            portal.capture()
        unwatch.assert_called_once_with(42)
        bus.signal_unsubscribe.assert_called_once_with(41)

    def test_legacy_shell_returns_only_a_new_complete_screenshot(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("portal.gettext.dgettext", side_effect=lambda _domain, text: text),
        ):
            start = time.time()
            folder = Path(tmp) / "Screenshots"
            folder.mkdir()
            screenshot = folder / time.strftime("Screenshot from %Y-%m-%d %H-%M-%S.png")
            screenshot.write_bytes(b"partial png")
            with patch("portal.time.sleep"):
                self.assertIsNone(portal.gnome_image(start, time.time(), Path(tmp)))
            # Shell adds a counter when the first name is already in use.
            screenshot = screenshot.with_name(f"{screenshot.stem}-1.png")
            cairo.ImageSurface(cairo.FORMAT_ARGB32, 10, 10).write_to_png(str(screenshot))
            self.assertEqual(
                portal.gnome_image(start - 0.02, time.time(), Path(tmp)), str(screenshot)
            )
            with patch("portal.time.sleep"):
                self.assertIsNone(portal.gnome_image(time.time() + 1, time.time() + 1, Path(tmp)))
