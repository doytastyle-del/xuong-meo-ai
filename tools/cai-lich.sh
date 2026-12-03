#!/bin/bash
# Cài lịch chạy /chay-ngay tự động mỗi ngày (macOS launchd). Máy phải đang bật và không ngủ vào giờ đó.
# Lịch gọi tools/chay-tu-dong.sh → xếp việc vào app Xưởng Mẹo (AbandonProcessGroup: máy chủ app không bị tắt theo khi lịch chạy xong).
# Dùng: tools/cai-lich.sh 06:30      # cài/đổi giờ
#       tools/cai-lich.sh go         # gỡ lịch
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LABEL="vn.xuongmeo.chayngay"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
if [ "$1" = "go" ]; then
  launchctl unload "$PLIST" 2>/dev/null; rm -f "$PLIST"; echo "Đã gỡ lịch."; exit 0
fi
TIME="${1:-06:30}"; H="${TIME%%:*}"; M="${TIME##*:}"
mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>/bin/bash</string><string>$ROOT/tools/chay-tu-dong.sh</string></array>
  <key>StartCalendarInterval</key><dict><key>Hour</key><integer>$((10#$H))</integer><key>Minute</key><integer>$((10#$M))</integer></dict>
  <key>AbandonProcessGroup</key><true/>
  <key>StandardOutPath</key><string>$ROOT/output/_logs/launchd.out</string>
  <key>StandardErrorPath</key><string>$ROOT/output/_logs/launchd.err</string>
</dict></plist>
EOF
mkdir -p "$ROOT/output/_logs"
launchctl unload "$PLIST" 2>/dev/null; launchctl load "$PLIST"
echo "Đã cài lịch: mỗi ngày lúc $TIME chạy /chay-ngay. Log: $ROOT/output/_logs/"
