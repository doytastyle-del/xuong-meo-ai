#!/bin/bash
# Mở app Xưởng Mẹo: bật máy chủ (nếu chưa chạy) rồi mở http://localhost:8770 trong trình duyệt mặc định.
# Dùng: app/khoi-dong.sh            # bật + mở trình duyệt
#       app/khoi-dong.sh --khong-mo # chỉ bật máy chủ (lịch tự động dùng)
#       app/khoi-dong.sh --tat      # tắt máy chủ (đang có việc chạy thì từ chối; thêm --ep để ép tắt)
#       app/khoi-dong.sh --lai      # tắt rồi bật lại (sau khi sửa code app)
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${XUONG_PORT:-8770}"
URL="http://localhost:$PORT/"
[ -f "$ROOT/app/.path" ] && export PATH="$(cat "$ROOT/app/.path"):$PATH"
mkdir -p "$ROOT/output/_app"
dang_chay() { curl -s -m 2 "http://127.0.0.1:$PORT/api/ping" 2>/dev/null | grep -q xuong-meo; }
tat() {
  pkill -f "$ROOT/app/server.py" 2>/dev/null
  for i in $(seq 1 10); do dang_chay || return 0; sleep 0.5; done
}
dang_lam() {  # 26/11: đang có việc chạy (video, quét, Opus…) thì không tắt, trừ khi thêm --ep
  curl -s -m 2 "http://127.0.0.1:$PORT/api/viec?n=30" 2>/dev/null | python3 -c "import json,sys; d=json.load(sys.stdin); v=[x['tieu_de'] for x in d['viec'] if x['trang_thai'] in ('dang_chay',)]; print(v[0] if v else ''); sys.exit(0 if v else 1)" 2>/dev/null
}
case "$1" in
  --tat|--lai)
    if [ "$2" != "--ep" ] && VIEC_DANG="$(dang_lam)"; then
      echo "KHÔNG TẮT: đang chạy \"$VIEC_DANG\". Chờ xong rồi tắt, hoặc thêm --ep để ép tắt (việc đang chạy sẽ bị ngắt)."; exit 3
    fi ;;
esac
case "$1" in
  --tat) tat; echo "Đã tắt app Xưởng Mẹo"; exit 0 ;;
  --lai) tat ;;
esac
if ! dang_chay; then
  if lsof -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1; then
    echo "LỖI: cổng $PORT đang bị chương trình khác dùng"; exit 2
  fi
  nohup python3 "$ROOT/app/server.py" >> "$ROOT/output/_app/server.log" 2>&1 &
  for i in $(seq 1 30); do sleep 0.3; dang_chay && break; done
  dang_chay || { echo "LỖI: không bật được app (xem output/_app/server.log)"; exit 1; }
fi
"$ROOT/tools/mo-chatgpt-app.sh" >/dev/null 2>&1 &   # cửa sổ ChatGPT trong app (ẩn), sẵn sàng cho việc làm video
echo "App Xưởng Mẹo: $URL"
case " $* " in *" --khong-mo "*) ;; *) open "$URL" ;; esac   # --khong-mo ở vị trí nào cũng được (vd --lai --khong-mo)
