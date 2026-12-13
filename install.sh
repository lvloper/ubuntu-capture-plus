#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
cd "$(dirname "$0")"
if [ "$(id -u)" -eq 0 ]; then
    echo 'Ejecutá ./install.sh desde tu usuario. Solo APT necesita sudo.' >&2
    exit 1
fi
./build.sh
sudo apt install "$PWD/dist/captura-plus_$(cat VERSION)_all.deb"
case ":${XDG_CURRENT_DESKTOP:-}:" in
    *:GNOME:*)
        # The editor also runs on systems without compatible Shell integration.
        /usr/bin/captura-plus --enable || {
            echo 'El paquete está instalado. Revisá el aviso de GNOME o abrí Captura + desde Aplicaciones.' >&2
        }
        ;;
    *) echo 'Abrí Captura + desde Aplicaciones para editar un PNG o capturar con tu escritorio.' ;;
esac
