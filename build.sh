#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
cd "$(dirname "$0")"
umask 022
version=$(cat VERSION)
dpkg --validate-version "$version"
if ! printf '%s\n' "$version" | grep -Eq '^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$'; then
    echo "VERSION must use X.Y.Z / VERSION debe contener X.Y.Z" >&2
    exit 1
fi
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
mkdir -p dist
lib=$root/usr/lib/captura-plus
ext=$root/usr/share/gnome-shell/extensions/captura@leveloper.ar
doc=$root/usr/share/doc/captura-plus
install -d -m 755 "$root/DEBIAN" "$lib" "$ext" "$doc"
chmod 755 "$root"
sed "s/@VERSION@/$version/g" packaging/control >"$root/DEBIAN/control"
install -m 644 src/i18n.py src/app.py src/integration.py src/portal.py src/editor.py src/toolbar.py src/audio.py src/video.py VERSION "$lib/"
install -m 644 extension/metadata.json extension/extension.js "$ext/"
install -m 644 extension/metadata.json "$lib/"
install -Dm 755 packaging/captura-plus "$root/usr/bin/captura-plus"
install -Dm 644 packaging/captura-plus.desktop "$root/usr/share/applications/captura-plus.desktop"
install -Dm 644 packaging/captura-plus.svg "$root/usr/share/icons/hicolor/scalable/apps/captura-plus.svg"
# Minimal Ubuntu images may omit all files from /usr/share/doc.
install -Dm 644 docs/images/PrtSc.png "$root/usr/share/captura-plus/ejemplo.png"
{ cat packaging/copyright; printf "\n"; cat LICENSE; } >"$doc/copyright"
ln -s copyright "$doc/LICENSE"
install -m 644 CHANGELOG.md CONTRIBUTING.md SECURITY.md CODE_OF_CONDUCT.md "$doc/"
# Keep stills and both languages offline without shipping the full video and GIF.
for readme in README.md README.es.md; do
    sed -e '/docs\/demo\/demo\.mp4/d' -e '/docs\/demo\/editor\(-en\)\?\.gif/d' "$readme" >"$doc/$readme"
done
install -d "$root/usr/share/metainfo" "$root/usr/share/man/man1" "$root/usr/share/man/es/man1"
metadata=io.github.lvloper.capturaplus.metainfo.xml
sed "s/@VERSION@/$version/g" "packaging/$metadata" >"$root/usr/share/metainfo/$metadata"
sed "s/@VERSION@/$version/g" packaging/captura-plus.1 | gzip -n -9 >"$root/usr/share/man/man1/captura-plus.1.gz"
sed "s/@VERSION@/$version/g" packaging/captura-plus.es.1 | gzip -n -9 >"$root/usr/share/man/es/man1/captura-plus.1.gz"
install -d "$doc/docs/images"
install -d "$doc/docs/demo"
for image in selector audio editor pegado; do
    install -m 644 "docs/demo/$image.png" "docs/demo/$image-en.png" "$doc/docs/demo/"
done
install -m 644 docs/INSTALACION.md docs/PRUEBAS.md docs/PUBLICACION.md "$doc/docs/"
install -m 644 docs/images/Editor.png docs/images/Estados.png docs/images/PrtSc.png "$doc/docs/images/"
# Calculate KiB from file lengths, independently of the build filesystem.
size=$(find "$root/usr" -printf '%y %s\n' | awk '{sum += ($1 == "f" ? int(($2+1023)/1024) : 1)} END {print sum}')
printf "Installed-Size: %s\n" "$size" >>"$root/DEBIAN/control"
# A fixed timestamp gives the same output when unpacking a source tarball.
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-0}"
find "$root" -exec touch -d "@$SOURCE_DATE_EPOCH" {} +
out="dist/captura-plus_${version}_all.deb"
dpkg-deb --root-owner-group -Zxz -z6 --build "$root" "$out"
(cd dist && sha256sum "${out##*/}" > SHA256SUMS)
