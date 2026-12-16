#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Only inside the disposable, unprivileged Docker containers used by CI.
set -euo pipefail
test -f /.dockerenv
export DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
. /etc/os-release
desktop=()
if [[ "$VERSION_ID" != 22.04 ]]; then
  desktop=(gnome-shell gjs xdg-desktop-portal-gnome dbus-daemon pipewire
    pipewire-pulse wireplumber gstreamer1.0-pipewire gstreamer1.0-plugins-good
    libgl1-mesa-dri gnome-session-bin)
fi
# Minimal Ubuntu images lack a CA bundle. Use the runner's trust store for APT.
if [[ -r /runner-ca.crt ]]; then
  echo 'Acquire::https::CaInfo "/runner-ca.crt";' > /etc/apt/apt.conf.d/90runner-ca
  for source in /etc/apt/sources.list /etc/apt/sources.list.d/ubuntu.sources; do
    if [[ -f "$source" ]]; then
      sed -Ei 's#http://(archive|security)\.ubuntu\.com/#https://\1.ubuntu.com/#g' "$source"
    fi
  done
fi
# Refresh signed indexes before retrying a package that disappeared during mirror sync.
for attempt in 1 2 3; do
  if apt-get -o Acquire::Retries=2 update --error-on=any -qq &&
    apt-get -o Acquire::Retries=2 install -y --no-install-recommends ./dist/captura-plus_*_all.deb \
      xvfb xauth python3-pil fonts-dejavu-core "${desktop[@]}"; then
    break
  fi
  if (( attempt == 3 )); then exit 1; fi
  sleep "$((attempt * 15))"
done
test "$(captura-plus --version)" = "Captura + $(cat VERSION)"
test -r /usr/share/captura-plus/ejemplo.png
useradd --create-home --shell /bin/bash tester
export CAPTURA_TEST_INSTALLED=1 LIBGL_ALWAYS_SOFTWARE=1
for lang in en es; do
  runuser -u tester -- env LANGUAGE="$lang" ./tests/run.sh
done
if [[ "$VERSION_ID" != 22.04 ]]; then
  # Package installation can create the empty seats directory even though
  # Docker runs no logind. GNOME uses its presence to select the login manager.
  if [[ -d /run/systemd/seats && $(cat /proc/1/comm) != systemd ]]; then
    rmdir /run/systemd/seats
  fi
  mkdir -p /run/dbus
  dbus-uuidgen --ensure=/etc/machine-id
  dbus-daemon --system --fork --nopidfile
  language=en
  if [[ "$VERSION_ID" == 26.04 ]]; then language=es; fi
  for test in activation photo portal av av-failure; do
    runuser -u tester -- env CAPTURA_TEST_LANGUAGE="$language" ./tests/gnome/run.sh "$test"
  done
fi
apt-get purge -y captura-plus
test ! -e /usr/bin/captura-plus
test ! -e /usr/share/gnome-shell/extensions/captura@leveloper.ar/extension.js
