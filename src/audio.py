# SPDX-License-Identifier: GPL-3.0-or-later
import os
import select
import subprocess as sp
import sys
import tempfile
import time
from pathlib import Path

from i18n import tr
from video import notify, valid


def mux(video, tracks, directory):
    # GNOME emits the stop signal before the screencast service finalizes the file.
    previous = None
    for _ in range(40):
        time.sleep(0.35)
        size = video.stat().st_size
        if size and size == previous:
            try:
                duration = float(
                    sp.check_output(
                        [
                            "ffprobe",
                            "-v",
                            "error",
                            "-show_entries",
                            "format=duration",
                            "-of",
                            "csv=p=0",
                            str(video),
                        ],
                        timeout=5,
                    )
                )
                if duration > 0:
                    break
            except (ValueError, sp.SubprocessError):
                pass
        previous = size
    else:
        raise RuntimeError(tr("Could not read the video", "El video no se pudo leer"))
    command = ["ffmpeg", "-nostdin", "-loglevel", "error", "-xerror", "-i", str(video)]
    for track in tracks:
        length = track.stat().st_size / 192000
        if length < 0.05:
            raise RuntimeError(tr("No audio received", "No llegó audio"))
        command += [
            "-itsoffset",
            str(max(0, duration - length)),
            "-f",
            "s16le",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-ss",
            str(max(0, length - duration)),
            "-i",
            str(track),
        ]
    graph = "".join(f"[{i + 1}:a]aresample=async=1:first_pts=0[a{i}];" for i in range(len(tracks)))
    graph += (
        "".join(f"[a{i}]" for i in range(len(tracks)))
        + f"amix=inputs={len(tracks)}:duration=longest[out]"
    )
    dest = video.with_name(video.stem + tr(" - with audio.mkv", " - con audio.mkv"))
    sp.run(
        [
            *command,
            "-filter_complex",
            graph,
            "-map",
            "0:v:0",
            "-map",
            "[out]",
            "-c:v",
            "copy",
            "-c:a",
            "libvorbis",
            "-q:a",
            "5",
            "-n",
            str(directory / "final.mkv"),
        ],
        check=True,
    )
    if not valid(directory / "final.mkv"):
        raise RuntimeError(tr("The video with audio is invalid", "El video con audio no es válido"))
    os.link(directory / "final.mkv", dest)
    return dest


def record(mode):
    sources = []

    def source(kind):
        try:
            name = sp.check_output(["pactl", "get-default-" + kind], text=True, timeout=3).strip()
        except (OSError, sp.SubprocessError) as error:
            raise RuntimeError(
                tr(
                    "Could not connect to the audio service. Check your sound settings.",
                    "No se pudo conectar al servicio de audio. Revisá la configuración de sonido.",
                )
            ) from error
        if not name:
            raise RuntimeError(
                tr("No default audio source is set.", "No hay una fuente de audio predeterminada.")
            )
        return name

    if mode & 1:
        sources.append(source("sink") + ".monitor")
    if mode & 2:
        mic = source("source")
        if mic.endswith(".monitor"):
            raise RuntimeError(
                tr(
                    "Select a microphone as the default input",
                    "Elegí un micrófono como entrada predeterminada",
                )
            )
        sources.append(mic)
    base = sp.check_output(["xdg-user-dir", "VIDEOS"], text=True).strip()
    with tempfile.TemporaryDirectory(dir=base if os.path.isdir(base) else Path.home()) as temp:
        tracks, processes = [], []
        try:
            for i, device in enumerate(sources):
                track = Path(temp) / str(i)
                tracks.append(track)
                with track.open("wb") as output:
                    processes.append(
                        sp.Popen(
                            [
                                "parec",
                                "--raw",
                                "--device=" + device,
                                "--rate=48000",
                                "--channels=2",
                                "--format=s16le",
                                "--latency-msec=50",
                            ],
                            stdout=output,
                            stdin=sp.DEVNULL,
                        )
                    )
            while not select.select([sys.stdin], [], [], 0.3)[0]:
                if any(p.poll() is not None for p in processes):
                    raise RuntimeError(
                        tr("The audio source disconnected", "Se perdió la fuente de audio")
                    )
            path = sys.stdin.read()
        finally:
            for p in processes:
                p.terminate()
            for p in processes:
                try:
                    p.wait(timeout=1)
                except sp.TimeoutExpired:
                    p.kill()
                    p.wait()
        if not path:
            return
        video = Path(path)
        with tempfile.TemporaryDirectory(dir=video.parent) as folder:
            dest = mux(video, tracks, Path(folder))
    # Release all temporary audio before waiting for a notification to close.
    notify(tr("Video saved with audio", "Video con audio guardado"), str(dest), saved=True)


if __name__ == "__main__":
    os.umask(0o077)
    try:
        record(int(sys.argv[1]))
    except Exception as error:
        notify(tr("Could not add audio", "No se agregó el audio"), str(error)[:160])
        raise
