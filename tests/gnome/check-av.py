# SPDX-License-Identifier: GPL-3.0-or-later
import json
import os
import subprocess
from array import array
from math import cos, sin, tau
from pathlib import Path


def level(samples, hz):
    # Project one second of decoded mono audio onto a known reference tone.
    wave = samples[24000:72000]
    assert len(wave) == 48000
    omega = tau * hz / 48000
    c = sum(x * cos(omega * i) for i, x in enumerate(wave))
    s = sum(x * sin(omega * i) for i, x in enumerate(wave))
    return abs(complex(c, s)) / len(wave)


folder = Path.home() / "Videos"
sources = sorted(folder.glob("*/*.webm"))
mixed = sorted(folder.glob("*/*.mkv"))
suffix = " - con audio.mkv" if os.getenv("LANGUAGE") == "es" else " - with audio.mkv"
assert all(path.name.endswith(suffix) for path in mixed)
missing_audio = os.getenv("CAPTURA_TEST_NO_AUDIO") == "1"
assert (len(sources), len(mixed)) == ((1, 0) if missing_audio else (4, 3))
frequencies = [()] if missing_audio else [(440, 880), (440,), (880,), ()]
for path, expected in zip([*mixed, sources[-1]], frequencies, strict=True):
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]
        )
    )
    if not expected and not missing_audio:
        video = info["streams"][0]
        assert (video["width"], video["height"]) == (1920, 1080)
    decode = ["ffmpeg", "-v", "error", "-xerror", "-i", path]
    report = subprocess.check_output([*decode, "-map", "0:v", "-f", "framemd5", "-"]).decode()
    frames = [line.rsplit(",", 1)[1] for line in report.splitlines() if not line.startswith("#")]
    assert len(set(frames)) > 10
    tones = ()
    if len(info["streams"]) > 1:
        samples = array(
            "h", subprocess.check_output([*decode, "-ac", "1", "-ar", "48000", "-f", "s16le", "-"])
        )
        tones = tuple(hz for hz in (440, 880) if level(samples, hz) > 100)
    print(path.name, info["format"]["duration"], "s", len(set(frames)), "cuadros distintos", tones)
    assert tones == expected
