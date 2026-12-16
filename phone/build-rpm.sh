#!/bin/sh
# Builds ../build/toh-chonk-<version>-<release>.aarch64.rpm (Go binary cross-compiled, app is pure QML).
# Needs go, python3 + Pillow (icon), rpmbuild (Arch: pacman -S rpm-tools).
# Sailfish has rpm 4.16, so the package is written in rpm v4 format with a gzip payload.
set -eu
cd "$(dirname "$0")"
VERSION=0.1.0

OUT=$(cd .. && pwd)/build
TOP=$OUT/rpm
rm -rf "$TOP" && mkdir -p "$TOP/SOURCES"
CGO_ENABLED=0 GOOS=linux GOARCH=arm64 go build -trimpath -ldflags="-s -w" -o "$TOP/SOURCES/toh-chonkd" ./cmd/toh-chonkd
python3 app/make_icon.py "$TOP/SOURCES/icons" >/dev/null
cp toh-chonk.yaml systemd/toh-chonkd.service app/toh-chonk.qml app/toh-chonk.desktop "$TOP/SOURCES/"

# status bar patch: the StatusArea.qml hunk + ChonkStatusIndicator.qml as a new file
P=usr/share/lipstick-jolla-home-qt5/statusarea
{
  cat statusbar/StatusArea.qml.diff
  diff -u --label /dev/null --label b/$P/ChonkStatusIndicator.qml /dev/null statusbar/ChonkStatusIndicator.qml || :
} > "$TOP/SOURCES/unified_diff.patch"
sed "s/@VERSION@/$VERSION/" statusbar/patch.json > "$TOP/SOURCES/patch.json"

rpmbuild -bb --quiet --target aarch64-unknown-linux \
    --define "_topdir $TOP" \
    --define "tc_version $VERSION" \
    --define "_binary_payload w9.gzdio" \
    --define "_rpmformat 4" \
    rpm/toh-chonk.spec
mkdir -p "$OUT"
rm -f "$OUT"/toh-chonk-*.rpm
mv "$TOP"/RPMS/aarch64/*.rpm "$OUT/"
rm -rf "$TOP"
echo "built: $(ls "$OUT"/toh-chonk-*.rpm)"
