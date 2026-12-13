#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
cd "$(dirname "$0")"
# Before APT runs, the GTK and Python dependencies may not be installed yet.
message() {
    case "${LANGUAGE:-${LC_ALL:-${LC_MESSAGES:-${LANG:-C}}}}" in
        es|es_*|es-*|es.*|es:*) printf '%s\n' "$2" ;;
        *) printf '%s\n' "$1" ;;
    esac
}
if [ "$(id -u)" -eq 0 ]; then
    message 'Run ./install.sh as your regular user. Only APT needs sudo.' \
        'Ejecutá ./install.sh desde tu usuario. Solo APT necesita sudo.' >&2
    exit 1
fi
./build.sh
sudo apt install "$PWD/dist/captura-plus_$(cat VERSION)_all.deb"
case ":${XDG_CURRENT_DESKTOP:-}:" in
    *:GNOME:*)
        # The editor also runs on systems without compatible Shell integration.
        /usr/bin/captura-plus --enable || {
            message 'Package installed. Check the GNOME message or open Captura + from Applications.' \
                'El paquete está instalado. Revisá el aviso de GNOME o abrí Captura + desde Aplicaciones.' >&2
        }
        ;;
    *) message 'Open Captura + from Applications to edit a PNG or take a screenshot.' \
        'Abrí Captura + desde Aplicaciones para editar un PNG o capturar con tu escritorio.' ;;
esac
