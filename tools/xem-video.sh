#!/bin/bash
# Mở "Phòng xem" (output/XEM-VIDEO.html): mọi video đã làm, bấm vào là phát.
# Trang chạy qua máy chủ nhỏ trên máy (http://localhost:8765, chỉ máy này truy cập được) để video phát được.
# Dùng: tools/xem-video.sh          (dựng lại trang + mở trong trình duyệt mặc định)
#       tools/xem-video.sh --khong-mo   (chỉ dựng trang + bật máy chủ)
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT=8765
python3 "$ROOT/tools/trang_xem.py" >/dev/null || exit 1
if ! lsof -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1; then
  nohup python3 -m http.server $PORT --bind 127.0.0.1 --directory "$ROOT/output" >/dev/null 2>&1 &
  sleep 1
fi
URL="http://localhost:$PORT/XEM-VIDEO.html"
echo "Phòng xem: $URL"
[ "$1" = "--khong-mo" ] || open "$URL"
