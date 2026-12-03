#!/bin/bash
# Chạy /chay-ngay không cần người (do lịch launchd gọi, cài bằng tools/cai-lich.sh hoặc trang Cài đặt của app).
# Cách chính: bật app Xưởng Mẹo (nếu chưa chạy) rồi xếp việc "Chạy cả ngày" vào hàng đợi của app, để lần chạy hiện
#   trong trang Lịch sử và không đụng việc anh đang bấm tay (app chạy lần lượt). App tự báo trên máy khi xong.
# Dự phòng (app không bật được): chạy thẳng Claude Code như cũ. Log ở output/_logs/<ngày>.log
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
mkdir -p output/_logs
LOG="output/_logs/$(date +%F).log"
[ -f app/.path ] && export PATH="$(cat app/.path):$PATH"
export PATH="/opt/homebrew/bin:$HOME/.nvm/versions/node/$(ls "$HOME/.nvm/versions/node" 2>/dev/null | tail -1)/bin:$PATH"

if app/khoi-dong.sh --khong-mo >> "$LOG" 2>&1 && [ -s app/.token ]; then
  KQ=$(curl -s -m 10 -X POST -H "X-Token: $(cat app/.token)" -H "Content-Type: application/json" \
       -d '{"loai":"ngay","nguon":"lich"}' "http://127.0.0.1:${XUONG_PORT:-8770}/api/viec")
  if echo "$KQ" | grep -q '"viec"'; then
    echo "=== $(date) ĐÃ XẾP VIỆC vào app Xưởng Mẹo: $KQ" >> "$LOG"
    exit 0
  fi
  echo "=== $(date) App từ chối xếp việc: $KQ → chạy thẳng" >> "$LOG"
fi

# ---- dự phòng: chạy thẳng như cũ
CLAUDE_BIN="$(command -v claude)"
if [ -z "$CLAUDE_BIN" ]; then
  CLAUDE_BIN="$(ls -d "$HOME"/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude 2>/dev/null | sort -V | tail -1)"
fi
[ -x "$CLAUDE_BIN" ] || { echo "$(date) KHONG_TIM_THAY_CLAUDE" >> "$LOG"; exit 1; }
tools/mo-chrome-agent.sh >> "$LOG" 2>&1
echo "=== $(date) BAT_DAU /chay-ngay (chạy thẳng)" >> "$LOG"
"$CLAUDE_BIN" -p "/chay-ngay" --permission-mode bypassPermissions < /dev/null >> "$LOG" 2>&1
echo "=== $(date) KET_THUC (mã $?)" >> "$LOG"
tools/xem-video.sh --khong-mo >> "$LOG" 2>&1
SO=$(ls output/$(date +%F)/*/final.mp4 2>/dev/null | wc -l | tr -d ' ')
osascript -e "display notification \"Hôm nay có $SO video xong. Mở app Xưởng Mẹo để xem.\" with title \"Xưởng Mẹo AI\"" >/dev/null 2>&1 || true
