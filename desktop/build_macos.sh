#!/bin/bash
# Run at the checkout root with the native Python for this Mac.
set -euo pipefail
test "$(uname -s)" = Darwin
arch="$(uname -m)"
case "$arch" in
    arm64|x86_64) ;;
    *) echo 'Expected an Apple silicon or Intel Mac' >&2; exit 1 ;;
esac
test "$(python -c 'import platform;print(platform.machine())')" = "$arch"
bundle=build/frozen/ECNUchat.app
mkdir -p dist build
python -m PyInstaller --noconfirm --clean --workpath build/pyinstaller --distpath build/frozen desktop/ECNUchat.spec
/usr/bin/codesign --verify --deep --strict --verbose=1 "$bundle"
/usr/bin/lipo -verify_arch "$arch" "$bundle/Contents/MacOS/ECNUchat"
python desktop/check_bundle.py "$bundle"

stage="$(mktemp -d "$PWD/build/image.XXXXXX")"
mount="$(mktemp -d "$PWD/build/mount.XXXXXX")"
dmg="dist/ECNUchat-macOS-$arch.dmg"
/usr/bin/ditto "$bundle" "$stage/ECNUchat.app"
ln -s /Applications "$stage/Applications"
/usr/bin/hdiutil create -quiet -ov -format UDZO -volname ECNUchat -srcfolder "$stage" "$dmg"
/usr/bin/hdiutil verify "$dmg"
/usr/bin/hdiutil attach -readonly -nobrowse -noautoopen -mountpoint "$mount" "$dmg"
trap '/usr/bin/hdiutil detach "$mount"' EXIT
test "$(readlink "$mount/Applications")" = /Applications
/usr/bin/codesign --verify --deep --strict --verbose=1 "$mount/ECNUchat.app"
python desktop/check_bundle.py "$mount/ECNUchat.app"
shasum -a 256 "$dmg"
