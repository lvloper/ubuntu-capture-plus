#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
dest=$(mktemp -d)
trap 'rm -rf "$dest"' EXIT
check_tool() {
  local path=$1 exe=$2 hash=$3
  curl --proto '=https' --fail --silent --show-error --location --retry 2 \
    "https://github.com/$path" -o "$dest/tool.tar.gz"
  printf '%s  %s\n' "$hash" "$dest/tool.tar.gz" | sha256sum --check
  tar -xzf "$dest/tool.tar.gz" -C "$dest" "$exe"
}
check_tool 'rhysd/actionlint/releases/download/v1.7.12/actionlint_1.7.12_linux_amd64.tar.gz' actionlint \
  8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8
check_tool 'gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz' gitleaks \
  551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb
"$dest/actionlint"
"$dest/gitleaks" git --redact --no-banner .
"$dest/gitleaks" dir --redact --no-banner .
