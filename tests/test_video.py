# SPDX-License-Identifier: GPL-3.0-or-later
"""Run FFmpeg against synthetic media only, without accessing any audio device."""

import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import audio
import i18n
import video


class Video(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.original = self.folder / "Prueba de grabación.webm"

    def create_video(self):
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-f",
                "lavfi",
                "-i",
                "testsrc2=size=96x64:rate=12:duration=1",
                "-c:v",
                "libvpx",
                "-threads",
                "1",
                "-deadline",
                "realtime",
                "-an",
                self.original,
            ],
            check=True,
        )

    @patch("video.notify")
    def test_confirm_only_a_playable_file(self, notify):
        video.check(None)
        self.assertIn(
            "No se pudo" if i18n.LANGUAGE == "es" else "Could not", notify.call_args.args[0]
        )
        self.assertFalse(notify.call_args.kwargs.get("saved"))
        self.original.write_bytes(b"broken")
        self.assertFalse(video.valid(self.original))
        self.original.unlink()
        self.create_video()
        video.check(str(self.original))
        notify.assert_called_with(
            "Video guardado" if i18n.LANGUAGE == "es" else "Video saved",
            str(self.original),
            saved=True,
        )

    def test_invalid_audio_mix_is_localized_and_never_published(self):
        self.create_video()
        track = self.folder / "track"
        track.write_bytes(bytes(192000))
        expected = (
            "El video con audio no es válido"
            if i18n.LANGUAGE == "es"
            else "The video with audio is invalid"
        )
        with (
            tempfile.TemporaryDirectory(dir=self.folder) as tmp,
            patch("audio.valid", return_value=False),
            self.assertRaisesRegex(RuntimeError, expected),
        ):
            audio.mux(self.original, [track], Path(tmp))
        self.assertFalse(list(self.folder.glob("*.mkv")))
        self.assertTrue(video.valid(self.original))

    def test_audio_keeps_original_and_never_overwrites_a_copy(self):
        self.create_video()
        original = self.original.read_bytes()
        track = self.folder / "pista"
        track.write_bytes(bytes(192000))
        with tempfile.TemporaryDirectory(dir=self.folder) as tmp:
            dest = audio.mux(self.original, [track], Path(tmp))
        self.assertTrue(video.valid(dest))
        suffix = "con audio" if i18n.LANGUAGE == "es" else "with audio"
        self.assertEqual(dest.name, f"Prueba de grabación - {suffix}.mkv")
        stream = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "a:0",
                "-show_entries",
                "stream=codec_name",
                "-of",
                "csv=p=0",
                dest,
            ],
            text=True,
        )
        self.assertEqual(stream.strip(), "vorbis")
        dest.write_bytes(b"another-file")
        with (
            tempfile.TemporaryDirectory(dir=self.folder) as tmp,
            self.assertRaises(FileExistsError),
        ):
            audio.mux(self.original, [track], Path(tmp))
        self.assertEqual(dest.read_bytes(), b"another-file")
        self.assertEqual(original, self.original.read_bytes())

    @patch("audio.sp.check_output", return_value="output.monitor\n")
    def test_monitor_is_not_a_microphone(self, _command):
        with self.assertRaisesRegex(
            RuntimeError, "micrófono" if i18n.LANGUAGE == "es" else "microphone"
        ):
            audio.record(2)
