# SPDX-License-Identifier: GPL-3.0-or-later
"""Use the same ordered message locales as GTK and the Shell extension."""

from collections.abc import Iterable

from gi.repository import GLib  # ty: ignore[missing-module-member]


def language(names: Iterable[str]) -> str:
    for name in names:
        code = name.lower().replace("-", "_").split("_", 1)[0].split(".", 1)[0].split("@", 1)[0]
        if code in {"en", "es"}:
            return code
        if code in {"c", "posix"}:
            break
    return "en"


LANGUAGE = language(GLib.get_language_names())


def tr(english: str, spanish: str) -> str:
    return spanish if LANGUAGE == "es" else english
