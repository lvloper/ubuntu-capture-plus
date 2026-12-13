#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/run"
chmod 700 "$tmp/run"
export HOME="$tmp" XDG_CONFIG_HOME="$tmp/.config" XDG_RUNTIME_DIR="$tmp/run"
export XDG_CACHE_HOME="$tmp/.cache" XDG_DATA_HOME="$tmp/.local/share"
export GSETTINGS_BACKEND=memory GDK_BACKEND=x11 NO_AT_BRIDGE=1
unset DBUS_SESSION_BUS_ADDRESS WAYLAND_DISPLAY
if [ "${CAPTURA_TEST_INSTALLED:-0}" = 1 ]; then
    export PYTHONPATH=/usr/lib/captura-plus
else
    export PYTHONPATH="$PWD/src"
fi
xvfb-run -a /usr/bin/python3 -B -m unittest discover -v -s tests
