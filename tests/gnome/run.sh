#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Always use a private home, session bus, compositor and (for video) audio server.
set -eu
cd "$(dirname "$0")"
unset CAPTURA_TEST_NO_AUDIO
if [ "${1:-}" = av-failure ]; then
  export CAPTURA_TEST_NO_AUDIO=1
  set -- av
fi
case "${1:-}" in
  photo|portal) size=1280x720 ;;
  av) size=1920x1080 ;;
  activation)
    if [ "${CAPTURA_TEST_INSTALLED:-0}" != 1 ]; then
      echo "La prueba de activación requiere el paquete y CAPTURA_TEST_INSTALLED=1." >&2
      exit 2
    fi
    size=1280x720 ;;
  *) echo "Uso: $0 photo | av | av-failure | portal | activation" >&2; exit 2 ;;
esac
tmp=$(mktemp -d)
ext="$tmp/.local/share/gnome-shell/extensions"
mkdir -p "$ext" "$tmp/run" "$tmp/Desktop" "$tmp/.config"
chmod 700 "$tmp/run"
if [ "${CAPTURA_TEST_INSTALLED:-0}" != 1 ]; then
  mkdir -p "$tmp/.local/lib/captura-plus"
  cp -a ../../extension "$ext/captura@leveloper.ar"
  cp ../../src/*.py "$tmp/.local/lib/captura-plus/"
fi
if [ "$1" != activation ]; then
  cp readclip.py "$tmp/"
  mkdir -p "$ext/qa@localhost"
  echo '{"uuid":"qa@localhost","name":"Captura + QA","description":"Isolated test","shell-version":["46","47","48","49","50","51"],"version":1}' > "$ext/qa@localhost/metadata.json"
  cp "$1.js" "$ext/qa@localhost/extension.js"
fi
CAPTURA_TEST_APP=$(realpath ../../src/app.py)
export CAPTURA_TEST_APP
export CAPTURA_TEST_HOME="$tmp" HOME="$tmp" XDG_RUNTIME_DIR="$tmp/run"
export XDG_CONFIG_HOME="$tmp/.config" XDG_DATA_HOME="$tmp/.local/share"
export XDG_CACHE_HOME="$tmp/.cache" XDG_STATE_HOME="$tmp/.local/state"
export GSETTINGS_BACKEND=dconf LC_ALL=C.UTF-8 LANG=C.UTF-8 LANGUAGE="${CAPTURA_TEST_LANGUAGE:-en}"
export XDG_CURRENT_DESKTOP=GNOME XDG_SESSION_TYPE=wayland
unset DISPLAY WAYLAND_DISPLAY SESSION_MANAGER DBUS_SESSION_BUS_ADDRESS DCONF_PROFILE
echo "Resultados en $tmp"
session() {
  timeout -k 5s 90s dbus-run-session -- bash session.sh "$1" "$2" 2>"$tmp/dblog" || {
    for log in log dblog pwlog wplog pulselog; do
      if [ -e "$tmp/$log" ]; then
        # Shell shutdown messages can obscure the error that aborted startup.
        if [ "$log" = log ]; then head -n 55 "$tmp/$log" >&2; fi
        tail -n 30 "$tmp/$log" >&2
      fi
    done
    exit 1
  }
}
session "$1" "$size"
if [ "$1" = activation ]; then
  session login "$size"
elif [ "$1" != portal ]; then
  /usr/bin/python3 -B "check-$1.py"
fi
