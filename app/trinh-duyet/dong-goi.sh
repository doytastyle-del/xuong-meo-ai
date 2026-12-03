#!/bin/bash
# Đóng gói app Xưởng Mẹo: nhân bản Electron.app thành "<gốc dự án>/Xưởng Mẹo.app" (APFS clone, không tốn thêm chỗ),
# đổi tên + biểu tượng, chép mã app vào Contents/Resources/app, ký ad-hoc. Chạy lại sau mỗi lần sửa main.js/thanh.html.
# 27/11: cài luôn bản sao vào /Applications/Xưởng Mẹo.app (Launchpad, Spotlight, Dock); bản này đọc đường dẫn dự án từ du-an.txt.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$DIR/../.." && pwd)"
SRC="$DIR/node_modules/electron/dist/Electron.app"; DEST="$ROOT/Xưởng Mẹo.app"
[ -d "$SRC" ] || { echo "LỖI: chưa có Electron (npm install && node node_modules/electron/install.js)"; exit 1; }
if [ ! -d "$DEST/Contents/Frameworks/Electron Framework.framework" ]; then
  [ -e "$DEST" ] && mv "$DEST" "$DIR/.launcher-cu-$(date +%Y%m%d-%H%M%S).app"   # biểu tượng mở cũ (AppleScript): giữ lại, không xoá
  cp -Rc "$SRC" "$DEST"
fi
P="$DEST/Contents/Info.plist"
plutil -replace CFBundleName -string "Xưởng Mẹo" "$P"
plutil -replace CFBundleDisplayName -string "Xưởng Mẹo" "$P"
plutil -replace CFBundleIdentifier -string "vn.xuongmeo.app" "$P"
cp "$DIR/icon.icns" "$DEST/Contents/Resources/electron.icns"
mkdir -p "$DEST/Contents/Resources/app"
cp "$DIR/main.js" "$DIR/thanh.html" "$DIR/thanh-preload.js" "$DIR/icon.png" "$DIR/package.json" "$DEST/Contents/Resources/app/"
printf '%s\n' "$ROOT" > "$DEST/Contents/Resources/app/du-an.txt"
codesign --force --deep -s - "$DEST" 2>&1 | tail -1
touch "$DEST"
echo "Đã đóng gói: $DEST"
CAI="/Applications/Xưởng Mẹo.app"   # bản cài: lần đầu nhân bản APFS cả gói (không tốn thêm chỗ); lần sau chỉ chép mã app (đang chạy cũng không hỏng)
if [ -w /Applications ]; then
  if [ ! -d "$CAI/Contents/Frameworks/Electron Framework.framework" ]; then
    [ -e "$CAI" ] && mv "$CAI" "$DIR/.cai-cu-$(date +%Y%m%d-%H%M%S).app"
    cp -Rc "$DEST" "$CAI"
  else
    cp "$P" "$CAI/Contents/Info.plist"
    cp "$DIR/icon.icns" "$CAI/Contents/Resources/electron.icns"
    mkdir -p "$CAI/Contents/Resources/app"
    cp "$DEST/Contents/Resources/app/"* "$CAI/Contents/Resources/app/"
    codesign --force --deep -s - "$CAI" 2>&1 | tail -1
  fi
  touch "$CAI"
  /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$CAI" >/dev/null 2>&1 || true
  echo "Đã cài: $CAI"
fi
