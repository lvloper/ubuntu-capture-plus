#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# This helper is only called by run.sh in an isolated dbus-run-session.
set -euo pipefail
[ -n "$CAPTURA_TEST_HOME" ] && [ "$CAPTURA_TEST_HOME/run" = "$XDG_RUNTIME_DIR" ] && [ "$CAPTURA_TEST_HOME" = "$HOME" ] || exit 2
if [ "$1" = av ]; then
  # shellcheck source=tests/gnome/isolated-sound
  source ./isolated-sound
  if [ "${CAPTURA_TEST_NO_AUDIO:-0}" = 1 ]; then
    export PULSE_SERVER="unix:$XDG_RUNTIME_DIR/not-running"
  fi
fi
gsettings set org.gnome.desktop.notifications show-banners false
case "$1" in
  activation)
    gsettings set org.gnome.shell enabled-extensions '["another@example.org"]'
    gsettings set org.gnome.shell disabled-extensions '["keep-disabled@example.org"]'
    ;;
  login) ;;
  *) gsettings set org.gnome.shell enabled-extensions '["captura@leveloper.ar", "qa@localhost"]' ;;
esac
gnome-shell --headless --wayland --virtual-monitor "$2" --no-x11 >"$HOME/log" 2>&1 &
pid=$!
if [ "$1" = activation ] || [ "$1" = login ]; then
  gdbus wait --session --timeout 12 org.gnome.Shell
  sleep 2
  if [ "$1" = activation ]; then
    captura-plus --status | grep 'Activá'
    captura-plus --enable | grep 'Integración activa'
  else
    captura-plus --status | grep 'Integración activa'
    captura-plus --disable
    sleep .5
    captura-plus --status | grep 'Activá'
    captura-plus --enable | grep 'Integración activa'
  fi
  gsettings get org.gnome.shell enabled-extensions | grep another@example.org | grep captura@leveloper.ar
  gsettings get org.gnome.shell disabled-extensions | grep keep-disabled@example.org
else
  for ((i=0; i<390; i++)); do
    [ -e "$HOME/finished" ] && break
    kill -0 "$pid" || break
    sleep .17
  done
  grep "qa-test" "$HOME/log" || true
  test -e "$HOME/passed"
fi
kill "$pid" 2>/dev/null || true
wait "$pid" || true
