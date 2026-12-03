#!/bin/bash
# Mở cửa sổ ChatGPT riêng của app Xưởng Mẹo (app/trinh-duyet, Electron). ChatGPT chạy ở đây, KHÔNG dùng Chrome của anh,
# tách khỏi Chrome agent của Flow (không lẫn tài khoản Google). Điều khiển bằng script qua cổng CDP 9223.
# Dùng:
#   tools/mo-chatgpt-app.sh            # mở ẩn (nếu chưa chạy): cửa sổ trong suốt, không lấy bàn phím, không hiện trên Dock
#   tools/mo-chatgpt-app.sh --hien     # mở màn đăng nhập ChatGPT ngay trong cửa sổ app (đăng nhập xong app tự đóng)
#   tools/mo-chatgpt-app.sh --an       # ẩn lại
#   tools/mo-chatgpt-app.sh trang-thai # đang chạy không, đang hiện hay ẩn, trang đang mở
#   tools/mo-chatgpt-app.sh tat        # tắt
# Dữ liệu đăng nhập: ~/.xuong-meo-chatgpt
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APP_DIR="$ROOT/app/trinh-duyet"
ELECTRON="$ROOT/Xưởng Mẹo.app"   # gói app (app/trinh-duyet/dong-goi.sh); mở bằng script luôn kèm --an = chạy ngầm, không cửa sổ
[ -d "/Applications/Xưởng Mẹo.app/Contents/Frameworks" ] && ELECTRON="/Applications/Xưởng Mẹo.app"   # 27/11: ưu tiên bản đã cài (1 biểu tượng trên Dock)
DK="${XUONG_CHATGPT_DK:-9224}"; CDP="${XUONG_CHATGPT_CDP:-9223}"
dang_chay() { curl -s -m 2 "http://127.0.0.1:$DK/trang-thai" 2>/dev/null | grep -q xuong-meo-chatgpt; }
[ -d "$ELECTRON/Contents/Frameworks" ] || { echo "LỖI: chưa đóng gói app (app/trinh-duyet/dong-goi.sh)"; exit 1; }

case "$1" in
  trang-thai)
    if dang_chay; then echo "Cửa sổ ChatGPT trong app: đang chạy · $(curl -s -m 2 "http://127.0.0.1:$DK/trang-thai")"; else echo "Cửa sổ ChatGPT trong app: đang TẮT"; fi
    exit 0 ;;
  tat)
    PID=$(lsof -tiTCP:"$DK" -sTCP:LISTEN 2>/dev/null | head -1)
    [ -n "$PID" ] && kill "$PID" 2>/dev/null; sleep 1.5; dang_chay && [ -n "$PID" ] && kill -9 "$PID" 2>/dev/null
    echo "Đã tắt cửa sổ ChatGPT trong app"; exit 0 ;;
  --hien|--an|"") ;;
  *) sed -n 2,11p "$0"; exit 1 ;;
esac

if ! dang_chay; then
  # Mở ở nền (open -g -n): không nhảy lên giành quyền máy anh lúc khởi động
  if [ "$1" = "--hien" ]; then open -n -a "$ELECTRON" --args --hien; else open -g -n -a "$ELECTRON" --args --an; fi
  for i in $(seq 1 30); do sleep 0.5; dang_chay && curl -s -m 1 "http://127.0.0.1:$CDP/json/version" >/dev/null 2>&1 && break; done
  dang_chay || { echo "LỖI: không mở được cửa sổ ChatGPT trong app"; exit 1; }
  echo "Đã mở cửa sổ ChatGPT trong app (${1:---an}), cổng điều khiển $CDP"
else
  [ "$1" = "--hien" ] && curl -s -m 3 "http://127.0.0.1:$DK/dang-nhap" >/dev/null && echo "Đã mở màn đăng nhập ChatGPT trong cửa sổ app (đăng nhập xong app tự đóng)"
  [ "$1" = "--an" ] && curl -s -m 3 "http://127.0.0.1:$DK/an" >/dev/null && echo "Đã đóng màn đăng nhập ChatGPT (ChatGPT chạy ngầm)"
  [ -z "$1" ] && echo "Cửa sổ ChatGPT trong app đã chạy, cổng điều khiển $CDP"
fi
exit 0
