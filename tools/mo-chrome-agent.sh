#!/bin/bash
# Mở Chrome của agent: hồ sơ Chrome tên "LÀM VIDEO FLOW" (thư mục ~/.flow-agent-chrome, hồ sơ Default), cổng điều khiển 9222.
# Hồ sơ này đã đăng nhập ChatGPT, Google Flow, Facebook. Agent chỉ dùng hồ sơ này, không đụng các hồ sơ Chrome khác của anh.
#
# Dùng:
#   tools/mo-chrome-agent.sh               # mở theo config/kenh.json → chrome_ho_so.che_do (mặc định "hien").
#                                          #   Chrome agent ĐANG chạy thì giữ nguyên chế độ đang chạy, chỉ mở lại tab thiếu.
#   tools/mo-chrome-agent.sh --hien        # có cửa sổ (để anh đăng nhập, hoặc soi bằng Claude in Chrome)
#   tools/mo-chrome-agent.sh --an          # CHẠY ẨN hoàn toàn (headless): không cửa sổ, không biểu tượng trên Dock
#   tools/mo-chrome-agent.sh --ngoai       # có cửa sổ nhưng đẩy ra ngoài màn hình (tools/an-chrome.mjs an); dự phòng khi --an bị chặn
#   tools/mo-chrome-agent.sh trang-thai    # đang chạy hay không, chế độ nào
#   tools/mo-chrome-agent.sh tat           # tắt êm Chrome agent (CDP Browser.close)
#   tools/mo-chrome-agent.sh sao-luu       # nhân bản hồ sơ (APFS clone, gần như tức thì) → ~/.flow-agent-chrome-saoluu-<ngày-giờ>
#   tools/mo-chrome-agent.sh khoi-phuc     # đổi tên hồ sơ hiện tại thành ~/.flow-agent-chrome-hong-<giờ>, chép bản sao lưu mới nhất về
#                                          #   (không xoá gì; dùng khi chạy ẩn làm mất đăng nhập)
# Đổi chế độ khi Chrome agent đang chạy (vd đang --hien, gọi --an): script tắt êm rồi mở lại.
#   Lần đầu chuyển sang --an, script tự sao lưu hồ sơ trước (khi Chrome đã tắt, dữ liệu nhất quán).
# KHÔNG nguỵ trang chế độ ẩn (đổi user-agent, tắt cờ webdriver…) để lách lớp chống bot: trang nào chặn chế độ ẩn thì dùng --hien hoặc --ngoai.
PORT="${FLOW_CDP:-9222}"
PROFILE="$HOME/.flow-agent-chrome"
TEN_HO_SO="LÀM VIDEO FLOW"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DL="$ROOT/output/_downloads"
URLS=("https://flow.google.com" "https://www.facebook.com/")   # 25/11: ChatGPT chuyển sang cửa sổ riêng trong app (tools/mo-chatgpt-app.sh)
mkdir -p "$PROFILE" "$DL"

ten_that() {  # tên hồ sơ đang ghi trong Chrome (Local State)
  python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(d['profile']['info_cache']['Default']['name'])" \
    "$PROFILE/Local State" 2>/dev/null || echo "?"
}
che_do_config() {
  python3 -c "import json; print((json.load(open('$ROOT/config/kenh.json')).get('chrome_ho_so') or {}).get('che_do') or 'hien')" 2>/dev/null || echo hien
}
cong_mo() { curl -s -m 3 "localhost:$PORT/json/version" >/dev/null 2>&1; }
dong_lenh_agent() {  # dòng lệnh của tiến trình Chrome chính đang giữ cổng PORT với hồ sơ agent (rỗng nếu không có)
  ps -axo pid=,command= | grep -- "--remote-debugging-port=$PORT" | grep -- "--user-data-dir=$PROFILE" | grep -v grep | head -1
}
dang_chay_agent() { [ -n "$(dong_lenh_agent)" ]; }
che_do_dang_chay() {  # an | ngoai | hien | tat
  local L; L="$(dong_lenh_agent)"
  [ -z "$L" ] && { echo tat; return; }
  echo "$L" | grep -q -- "--headless" && { echo an; return; }
  [ -f "$PROFILE/.che_do_ngoai" ] && { echo ngoai; return; }
  echo hien
}
cho_cong() {
  for i in $(seq 1 20); do sleep 1; cong_mo && return 0; done; return 1
}
tat_em() {
  dang_chay_agent || return 0
  local PID; PID="$(dong_lenh_agent | awk '{print $1}')"
  node --input-type=module -e "
    const v = await (await fetch('http://127.0.0.1:$PORT/json/version')).json();
    const ws = new WebSocket(v.webSocketDebuggerUrl);
    await new Promise(r => ws.onopen = r);
    ws.send(JSON.stringify({ id: 1, method: 'Browser.close' }));
    setTimeout(() => process.exit(0), 800);
  " >/dev/null 2>&1
  for i in $(seq 1 15); do sleep 1; kill -0 "$PID" 2>/dev/null || { rm -f "$PROFILE/.che_do_ngoai"; return 0; }; done
  kill -TERM "$PID" 2>/dev/null
  for i in $(seq 1 10); do sleep 1; kill -0 "$PID" 2>/dev/null || { rm -f "$PROFILE/.che_do_ngoai"; return 0; }; done
  echo "LỖI: Chrome agent (pid $PID) không tắt được. Anh tắt cửa sổ đó bằng tay (Cmd+Q) rồi chạy lại."; return 1
}
sao_luu() {
  dang_chay_agent && { echo "LỖI: Chrome agent đang chạy, tắt trước (tools/mo-chrome-agent.sh tat) rồi mới sao lưu."; return 1; }
  local DEST="$HOME/.flow-agent-chrome-saoluu-$(date +%Y%m%d-%H%M%S)"
  cp -Rc "$PROFILE" "$DEST" 2>/dev/null || { rm -rf "$DEST"; echo "LỖI: không nhân bản được hồ sơ (ổ đĩa không phải APFS?)"; return 1; }
  echo "Đã sao lưu hồ sơ: $DEST"
}
ban_sao_luu_moi_nhat() { ls -d "$HOME"/.flow-agent-chrome-saoluu-* 2>/dev/null | sort | tail -1; }

mo_lai_tab_thieu() {
  local LIST HOST U; LIST=$(curl -s -m 5 "localhost:$PORT/json/list")
  for U in "${URLS[@]}"; do
    HOST=$(echo "$U" | sed -E 's#https?://([^/]+).*#\1#')
    echo "$LIST" | grep -q "$HOST" || curl -s -m 5 -X PUT "localhost:$PORT/json/new?$U" >/dev/null
  done
}

khoi_dong() {  # khoi_dong hien|an|ngoai
  local MODE="$1" EXTRA=() MO=("${URLS[@]}")
  rm -f "$PROFILE/.che_do_ngoai"
  # Chế độ ẩn không nhận nhiều trang lúc khởi động ("Multiple targets are not supported in headless mode", 25/11):
  # mở 1 trang trước, các tab còn lại mở qua cổng điều khiển sau khi Chrome lên.
  [ "$MODE" = "an" ] && { EXTRA=(--headless=new); MO=("${URLS[0]}"); }
  local CHAY=("$CHROME")
  # Có cửa sổ: mở qua LaunchServices ở nền (open -g -n) để Chrome agent KHÔNG nhảy lên giành quyền máy anh lúc khởi động (25/11)
  [ "$MODE" != "an" ] && CHAY=(open -g -n -a "Google Chrome" --args)
  "${CHAY[@]}" \
    "${EXTRA[@]}" \
    --remote-debugging-port="$PORT" \
    --user-data-dir="$PROFILE" \
    --profile-directory=Default \
    --no-first-run --no-default-browser-check \
    --disable-backgrounding-occluded-windows --disable-renderer-backgrounding --disable-background-timer-throttling \
    --window-size=1400,1000 \
    "${MO[@]}" \
    >/dev/null 2>&1 &
  if ! cho_cong; then echo "LỖI: không mở được Chrome agent (hồ sơ \"$TEN_HO_SO\", chế độ $MODE)"; return 1; fi
  [ "$MODE" = "an" ] && { sleep 1; mo_lai_tab_thieu; }
  if [ "$MODE" = "ngoai" ]; then
    sleep 2; node "$ROOT/tools/an-chrome.mjs" an >/dev/null 2>&1 && touch "$PROFILE/.che_do_ngoai"
  fi
  echo "Đã mở Chrome agent: hồ sơ \"$(ten_that)\" ($PROFILE), cổng $PORT, chế độ $MODE"
  echo "Thư mục tải về: $DL"
}

# ---------- lệnh ----------
case "$1" in
  trang-thai)
    M="$(che_do_dang_chay)"
    if [ "$M" = tat ]; then
      cong_mo && echo "Cổng $PORT đang là một Chrome KHÁC (không phải hồ sơ \"$TEN_HO_SO\")" || echo "Chrome agent đang TẮT"
    else
      echo "Chrome agent đang chạy: chế độ $M · hồ sơ \"$(ten_that)\" · cổng $PORT"
    fi
    echo "Config chrome_ho_so.che_do = $(che_do_config) · bản sao lưu mới nhất: $(ban_sao_luu_moi_nhat || true)"
    exit 0 ;;
  tat) tat_em && echo "Đã tắt Chrome agent"; exit $? ;;
  sao-luu) sao_luu; exit $? ;;
  khoi-phuc)
    B="$(ban_sao_luu_moi_nhat)"; [ -n "$B" ] || { echo "LỖI: chưa có bản sao lưu nào (~/.flow-agent-chrome-saoluu-*)"; exit 1; }
    tat_em || exit 1
    HONG="$HOME/.flow-agent-chrome-hong-$(date +%Y%m%d-%H%M%S)"
    mv "$PROFILE" "$HONG" && cp -Rc "$B" "$PROFILE" || { echo "LỖI khi khôi phục"; exit 1; }
    echo "Đã khôi phục hồ sơ từ $B (hồ sơ cũ giữ ở $HONG, xoá tay khi chắc chắn không cần)."
    echo "Mở lại: tools/mo-chrome-agent.sh --hien"
    exit 0 ;;
  --an|--hien|--ngoai) MUON="${1#--}"; RO_RANG=1 ;;
  "") MUON="$(che_do_config)"; RO_RANG=0 ;;
  *) sed -n 2,20p "$0"; exit 1 ;;
esac
case "$MUON" in an|hien|ngoai) ;; *) echo "LỖI: chế độ \"$MUON\" không hợp lệ (an | hien | ngoai)"; exit 1 ;; esac

if cong_mo; then
  # Cổng đang mở: phải đúng là Chrome hồ sơ LÀM VIDEO FLOW, không phải Chrome khác
  if ! dang_chay_agent; then
    echo "LỖI: cổng $PORT đang là một Chrome KHÁC, không phải hồ sơ \"$TEN_HO_SO\". Tắt Chrome đó rồi chạy lại script này."
    exit 2
  fi
  DANG="$(che_do_dang_chay)"
  if [ "$DANG" = "$MUON" ] || [ "$RO_RANG" = 0 ]; then
    # Không gọi đổi chế độ rõ ràng → giữ chế độ đang chạy (tránh tắt ngang cửa sổ anh đang đăng nhập)
    mo_lai_tab_thieu
    echo "Chrome agent đã chạy: hồ sơ \"$(ten_that)\" ($PROFILE), cổng $PORT, chế độ $DANG"
    [ "$DANG" != "$MUON" ] && echo "(config muốn chế độ $MUON; đổi bằng: tools/mo-chrome-agent.sh --$MUON)"
    exit 0
  fi
  # hien ↔ ngoai: cùng là Chrome có cửa sổ, chỉ dời cửa sổ, không cần tắt
  if [ "$DANG" = hien ] && [ "$MUON" = ngoai ]; then
    node "$ROOT/tools/an-chrome.mjs" an && touch "$PROFILE/.che_do_ngoai"; exit $?
  fi
  if [ "$DANG" = ngoai ] && [ "$MUON" = hien ]; then
    node "$ROOT/tools/an-chrome.mjs" hien && rm -f "$PROFILE/.che_do_ngoai"; exit $?
  fi
  echo "Đổi chế độ Chrome agent: $DANG → $MUON (tắt êm rồi mở lại)"
  tat_em || exit 1
fi

# Lần đầu chạy ẩn: sao lưu hồ sơ trước, phòng khi chế độ ẩn làm mất đăng nhập
if [ "$MUON" = "an" ] && [ -z "$(ban_sao_luu_moi_nhat)" ]; then
  sao_luu || exit 1
fi
khoi_dong "$MUON"
