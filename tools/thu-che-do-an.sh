#!/bin/bash
# Kiểm Chrome agent (chế độ nào cũng được, thường dùng sau khi chuyển sang chạy ẩn --an) còn đủ cho quy trình không.
# Không bấm gì trên Facebook, không gửi Flow, không đăng gì.
# Dùng:
#   tools/thu-che-do-an.sh                                   # kiểm đăng nhập ChatGPT, Flow (dự án K2), Facebook + dấu hiệu bị chặn
#   tools/thu-che-do-an.sh --gui-chatgpt                     # + mở chat mới, đính ảnh mặt chú Tư, hỏi 1 câu ngắn, chờ trả lời
#                                                            #   (thử tải file lên + gửi + nhận ở chế độ ẩn; tốn 1 lượt ChatGPT)
#   tools/thu-che-do-an.sh --flow-thu output/2026-11-27/2026-11-27-K2
#                                                            # + chạy flow-lam-canh.sh --thu: đặt cài đặt, khung đầu, prompt C1, đọc giá rồi
#                                                            #   xoá câu lệnh, KHÔNG gửi (0 tín dụng). Dùng ảnh mốc đã có trong dự án.
# Mã thoát: 0 = không có mục KHÔNG ĐẠT (CẢNH BÁO vẫn tính là dùng được cho sản xuất); 1 = có mục KHÔNG ĐẠT.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT" || exit 1
PORT="${FLOW_CDP:-9222}"
PHIEN=kiem; CONG="$PORT"
ab() { agent-browser --cdp "$CONG" --session "$PHIEN" "$@"; }   # mỗi trang 1 phiên, không chuyển tab qua lại
js() { ab eval "$1" 2>/dev/null | python3 -c "import sys,json; s=sys.stdin.read().strip()
try: s=json.loads(s)
except Exception: pass
print(s)"; }
KQ=(); LOI=0
ghi() { KQ+=("$1|$2|$3"); [ "$2" = "KHÔNG ĐẠT" ] && LOI=1; return 0; }   # ghi <mục> <ĐẠT|KHÔNG ĐẠT|CẢNH BÁO> <ghi chú>
chon_tab() {  # chon_tab <host> [url_mo_neu_khong_co]
  local L t; L=$(ab tab list 2>/dev/null)
  t=$(echo "$L" | grep -m1 "$1" | sed -E 's/.*\[(t[0-9]+)\].*/\1/')
  if [ -n "$t" ]; then ab tab "$t" >/dev/null 2>&1; else ab tab new "${2:-https://$1/}" >/dev/null 2>&1; fi
  sleep 3
}
JS_CHAN='/Just a moment|Verify you are human|Xác minh bạn là con người|unusual traffic|lưu lượng truy cập bất thường|Checking your browser/i.test(document.title+" "+(document.body?document.body.innerText.slice(0,3000):""))'

echo "== Chrome agent"
TT="$(tools/mo-chrome-agent.sh trang-thai)"; echo "$TT"
echo "$TT" | grep -q "đang chạy" || { echo "Chrome agent chưa chạy. Mở: tools/mo-chrome-agent.sh --an"; exit 1; }
CHE_DO="$(echo "$TT" | sed -nE 's/.*chế độ ([a-z]+).*/\1/p' | head -1)"

# ---- ChatGPT (cửa sổ riêng trong app, cổng 9223)
CONG="${CHATGPT_CDP:-9223}"; PHIEN=chatgpt; chon_tab "chatgpt.com" "https://chatgpt.com/"
R=$(js "JSON.stringify({chan: $JS_CHAN, o: !!document.querySelector('#prompt-textarea, form div.ProseMirror[role=textbox]'), dn: !!document.querySelector('[data-testid=login-button]'), wd: navigator.webdriver, ua: navigator.userAgent, brands: (navigator.userAgentData&&navigator.userAgentData.brands||[]).map(b=>b.brand).join(',')})")
echo "ChatGPT: $R"
if echo "$R" | grep -q '"chan": *true\|"chan":true'; then ghi "ChatGPT đăng nhập" "KHÔNG ĐẠT" "trang chống bot (Cloudflare) chặn; KHÔNG tự vượt, quay về --hien hoặc --ngoai"
elif echo "$R" | grep -q '"dn": *true\|"dn":true'; then ghi "ChatGPT đăng nhập" "KHÔNG ĐẠT" "hiện nút Đăng nhập (mất phiên)"
elif echo "$R" | grep -q '"o": *true\|"o":true'; then ghi "ChatGPT đăng nhập" "ĐẠT" "có ô chat, không có nút Đăng nhập"
else ghi "ChatGPT đăng nhập" "KHÔNG ĐẠT" "không thấy ô chat"; fi

# ---- Flow (dự án K2)
URL_K2=$(python3 -c "import json; c=json.load(open('config/kenh.json')); print(next((k.get('flow_project_url') or '' for k in c['cac_kenh'] if k['ma']=='K2'),''))")
CONG="$PORT"; PHIEN=flow; chon_tab "flow.google.com" "$URL_K2"
[ -n "$URL_K2" ] && { ab open "$URL_K2?hl=vi" >/dev/null 2>&1; sleep 6; }
R=$(js "JSON.stringify({url: location.href, chan: $JS_CHAN, o: document.querySelectorAll('[role=group]').length})")
echo "Flow: $R"
if echo "$R" | grep -q '/project/' && ! echo "$R" | grep -q '"chan": *true\|"chan":true'; then ghi "Flow mở dự án K2" "ĐẠT" "$(echo "$R" | sed -nE 's/.*"o": *([0-9]+).*/\1/p') ô trong lưới"
elif echo "$R" | grep -q 'accounts.google.com\|/about'; then ghi "Flow mở dự án K2" "KHÔNG ĐẠT" "bị đưa về trang đăng nhập/giới thiệu (mất phiên Google hoặc Google chặn chế độ ẩn)"
else ghi "Flow mở dự án K2" "KHÔNG ĐẠT" "$R"; fi

# ---- Facebook (chỉ xem, không bấm)
CONG="$PORT"; PHIEN=facebook; chon_tab "facebook.com" "https://www.facebook.com/"
R=$(js "JSON.stringify({url: location.href, chan: $JS_CHAN, form: !!document.querySelector('input[name=email]')})")
echo "Facebook: $R"
if echo "$R" | grep -q '"form": *true\|"form":true\|/login\|checkpoint'; then ghi "Facebook đăng nhập" "CẢNH BÁO" "chưa đăng nhập (sản xuất không cần; vòng học quét view cần → anh đăng nhập ở chế độ --hien)"
else ghi "Facebook đăng nhập" "ĐẠT" "không có form đăng nhập"; fi

# ---- Tuỳ chọn
while [ -n "$1" ]; do
  case "$1" in
    --gui-chatgpt)
      ANH="output/2026-11-24/2026-11-24-K2/ref_mat_chu_tu.png"; OUT="$(mktemp)"
      if tools/chatgpt.sh moi >/dev/null && tools/chatgpt.sh tai-anh-len "$ANH" >/dev/null \
         && tools/chatgpt.sh gui-chu "Trong ảnh có mấy người? Chỉ trả lời 1 con số." >/dev/null \
         && tools/chatgpt.sh cho 120 >/dev/null && tools/chatgpt.sh tra-loi "$OUT" >/dev/null; then
        TL="$(tr -d '\n' < "$OUT" | cut -c1-60)"
        echo "$TL" | grep -q '[0-9]\|một\|hai' && ghi "ChatGPT tải ảnh + gửi + nhận" "ĐẠT" "trả lời: $TL" || ghi "ChatGPT tải ảnh + gửi + nhận" "KHÔNG ĐẠT" "trả lời lạ: $TL"
      else ghi "ChatGPT tải ảnh + gửi + nhận" "KHÔNG ĐẠT" "một bước chatgpt.sh lỗi (chạy tay từng bước để xem)"; fi
      rm -f "$OUT"; shift ;;
    --flow-thu)
      D="$2"; shift 2
      LOG="$(mktemp)"
      if tools/flow-lam-canh.sh "$D" --thu > "$LOG" 2>&1 && grep -q "tín dụng" "$LOG"; then
        ghi "Flow đặt cài đặt + đọc giá (--thu)" "ĐẠT" "$(grep -m1 'tín dụng' "$LOG" | cut -c1-80)"
      else ghi "Flow đặt cài đặt + đọc giá (--thu)" "KHÔNG ĐẠT" "xem log: $LOG"; fi
      tail -5 "$LOG" ;;
    *) echo "Bỏ qua tuỳ chọn lạ: $1"; shift ;;
  esac
done

echo
echo "== KẾT QUẢ (Chrome agent chế độ $CHE_DO)"
for k in "${KQ[@]}"; do IFS='|' read -r a b c <<< "$k"; printf '%-36s %-10s %s\n' "$a" "$b" "$c"; done
[ "$LOI" = 0 ] && echo "DÙNG ĐƯỢC CHO SẢN XUẤT (đọc dòng CẢNH BÁO nếu có)" || echo "CÓ MỤC KHÔNG ĐẠT → chế độ này chưa dùng được; quay về: tools/mo-chrome-agent.sh --hien"
# Dòng máy đọc (app Xưởng Mẹo dùng): KQ_JSON:[{"ten":…,"kq":…,"ghi_chu":…}]
python3 -c 'import json,sys,os,datetime
muc=[dict(zip(("ten","kq","ghi_chu"),x.split("|",2))) for x in sys.argv[2:]]
print("KQ_JSON:"+json.dumps(muc, ensure_ascii=False))
os.makedirs(os.path.join(sys.argv[1],"output","_app"), exist_ok=True)
json.dump({"thoi_gian": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "muc": muc}, open(os.path.join(sys.argv[1],"output","_app","kiem_gan_nhat.json"),"w"), ensure_ascii=False)' "$ROOT" "${KQ[@]}"
exit "$LOI"
