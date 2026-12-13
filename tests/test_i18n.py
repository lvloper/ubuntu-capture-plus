# SPDX-License-Identifier: GPL-3.0-or-later
import os
import subprocess
import sys
import unittest
from pathlib import Path

import i18n


class Languages(unittest.TestCase):
    def test_preferred_supported_message_language(self):
        cases = [
            (["es_AR.UTF-8", "en"], "es"),
            (["en_GB", "es"], "en"),
            (["fr_FR", "es-MX", "en"], "es"),
            (["es@formal"], "es"),
            (["C", "es"], "en"),
            (["ja_JP", "C"], "en"),
            ([], "en"),
        ]
        for names, expected in cases:
            with self.subTest(names=names):
                self.assertEqual(i18n.language(names), expected)

    def test_gtk_language_environment(self):
        # Start a fresh process because GLib caches the user's locale list.
        for preferred, expected in (("es_AR:en", "es"), ("en:es", "en"), ("de_DE", "en")):
            env = dict(os.environ, LANGUAGE=preferred, LC_ALL="C.UTF-8")
            output = subprocess.check_output(
                [sys.executable, "-BEs", "-c", "from i18n import tr; print(tr('en', 'es'))"],
                text=True,
                cwd=Path(i18n.__file__).parent,
                env=env,
            )
            self.assertEqual(output.strip(), expected)
