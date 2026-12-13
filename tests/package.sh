#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
./build.sh
version=$(cat VERSION)
deb="dist/captura-plus_${version}_all.deb"
(cd dist && sha256sum --check SHA256SUMS)
test "$(dpkg-deb -f "$deb" Version)" = "$version"
test "$(dpkg-deb -f "$deb" Architecture)" = all
test "$(dpkg-deb -f "$deb" License)" = GPL-3.0-or-later
cp "$deb" "$tmp/first.deb"
./build.sh
cmp "$deb" "$tmp/first.deb"
dpkg-deb -x "$deb" "$tmp/tree"
prefix="$tmp/tree/usr"
desktop="$prefix/share/applications/captura-plus.desktop"
desktop-file-validate "$desktop"
appstreamcli validate --no-net "$prefix/share/metainfo/io.github.lvloper.capturaplus.metainfo.xml"
gzip -t "$prefix/share/man/man1/captura-plus.1.gz"
gzip -t "$prefix/share/man/es/man1/captura-plus.1.gz"
test -x "$prefix/bin/captura-plus"
test -s "$prefix/share/icons/hicolor/scalable/apps/captura-plus.svg"
cmp docs/images/PrtSc.png "$prefix/share/captura-plus/ejemplo.png"
test -s "$prefix/share/doc/captura-plus/copyright"
doc="$prefix/share/doc/captura-plus"
for readme in README.md README.es.md; do
    test -s "$doc/$readme"
    if grep -Eq 'docs/demo/[^)]*\.(mp4|gif|srt|jpg)' "$doc/$readme"; then
        echo "Enlace a multimedia ausente en $readme." >&2
        exit 1
    fi
done
for image in selector audio editor pegado; do
    cmp "docs/demo/$image.png" "$doc/docs/demo/$image.png"
    cmp "docs/demo/$image-en.png" "$doc/docs/demo/$image-en.png"
done
lib="$prefix/lib/captura-plus"
uuid=$(/usr/bin/python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["uuid"])' extension/metadata.json)
ext="$prefix/share/gnome-shell/extensions/$uuid"
cmp "$ext/metadata.json" "$lib/metadata.json"
cmp "$ext/extension.js" extension/extension.js
cmp "$lib/VERSION" VERSION
test "$(/usr/bin/python3 -BEs "$lib/app.py" --version)" = "Captura + $version"
LANGUAGE=en /usr/bin/python3 -BEs "$lib/app.py" --help | grep -q 'Edit PNG screenshots'
LANGUAGE=es /usr/bin/python3 -BEs "$lib/app.py" --help | grep -q 'Editá capturas PNG'
if find "$prefix" \( -name '*.pyc' -o -name '*.webm' -o -name '.git*' -o -name '.env*' \) | grep -q .; then
    echo 'El paquete incluye archivos inesperados.' >&2
    exit 1
fi
echo "Paquete reproducible y estructura verificada para $version."
