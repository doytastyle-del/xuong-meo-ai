#!/bin/bash
# Làm TRỌN 1 video liền mạch, không để Claude nghĩ giữa từng lệnh (anh chốt 25/11/2026: app phải nhanh như làm tay).
#   1) ChatGPT viết kịch bản + 9 khối prompt theo master kênh → cổng máy (kb_nhanh kiem + tach_khoi) → ảnh TRƯỚC/SAU
#   2) Claude soi cặp ảnh bằng 1 lệnh ngắn (Sonnet, chỉ đọc ảnh) → sai thì làm lại ảnh (tối đa 2 lần)
#   3) Flow 2 cảnh × 8 giây (Omni 1.2 Flash, x1) → ghép final
#   4) Claude soi khung hình video bằng 1 lệnh ngắn → làm lại cảnh hỏng (tối đa 2 lần) hoặc phóng nhẹ C1 khi ló đầu ở góc
#   5) Bàn giao tự động (tools/ban_giao.py): BAN-GIAO.md + checklist, sổ cái, Phòng xem
# Dùng: tools/lam-video.sh <K> <NGAY_DANG> ["đề tài"] [--thu]
#   --thu: làm tới hết ảnh + soi ảnh, Flow chỉ chạy thử (đọc giá, KHÔNG gửi, 0 tín dụng), rồi dừng.
#   Chạy lại cùng NGAY_DANG thì làm tiếp từ bước còn thiếu (đã có ảnh thì bỏ qua ChatGPT; đã có final thì bỏ qua Flow).
# Ảnh vật dụng tham chiếu (anh kéo vào app, 25/11): biến THAM_CHIEU="ảnh1|ảnh2" → chép vào $D/tham_chieu/vat_N.*,
#   ChatGPT nhận kèm khi viết và khi vẽ ảnh TRƯỚC; nhãn in sẵn trên vật dụng được giữ (anh chốt 25/11).
# Dòng máy đọc cho app: @@BUOC <kich_ban|anh|flow|kiem_tra|ban_giao> · @@KET_QUA XONG <final.mp4> · @@KET_QUA DUNG <lý do>
# Mã thoát: 0 xong · 1 dừng (lý do ở dòng @@KET_QUA DUNG)
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT" || exit 1
# 30/11: giữ máy Mac không ngủ trong lúc làm video (máy ngủ thì mọi bước chỉ chạy trong vài chục giây tỉnh dậy mỗi 15 phút).
# Gập nắp MacBook không cắm màn hình ngoài thì macOS vẫn ngủ: đừng gập nắp khi đang làm video.
command -v caffeinate >/dev/null 2>&1 && { caffeinate -i -s -m -w $$ >/dev/null 2>&1 & }
K="$1"; NGAY="$2"; DE_TAI="$3"; THU=0
for a in "$@"; do [ "$a" = "--thu" ] && THU=1; done
[ "$DE_TAI" = "--thu" ] && DE_TAI=""
[ -n "$K" ] && [[ "$NGAY" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || { sed -n 2,13p "$0"; exit 1; }
MA="$NGAY-$K"; D="output/$NGAY/$MA"; KBF="data/kich-ban/$MA.json"; TT="$D/lam_video.json"
mkdir -p "$D"
T0=$(date +%s)
moc() { echo "[$(( $(date +%s) - T0 ))s] $*"; }
buoc() { echo "@@BUOC $1"; ghi bat_dau_buoc "$1" "$(date +%s)"; }
dung() { moc "DỪNG: $1"; ghi dung "$1"; echo "@@KET_QUA DUNG $1"; exit 1; }
ghi() {  # ghi <khóa> <giá trị> [giá trị 2] vào lam_video.json (trạng thái để chạy tiếp + bàn giao)
  python3 - "$TT" "$@" <<'PY'
import json, os, re, sys, time
p, k, *v = sys.argv[1:]
d = json.load(open(p)) if os.path.exists(p) else {"bat_dau": int(time.time()), "anh_lan": 1, "c1_lan": 1, "c2_lan": 1, "soi_anh": [], "soi_video": [], "sua": [], "loi_con_ton": [], "moc": {}}
if k == "bat_dau_buoc": d["moc"][v[0]] = int(v[1])
elif k in ("soi_anh", "soi_video", "sua", "loi_con_ton"): d[k].append(json.loads(v[0]) if v[0].startswith("{") else v[0])
elif k == "anh_lan" or re.fullmatch(r"c\d+_lan", k): d[k] = d.get(k, 1) + 1
else: d[k] = v[0]
d["ket_thuc"] = int(time.time())
json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)
PY
}
doc_tt() { python3 -c "import json,sys; print(json.load(open('$TT')).get('$1', ''))" 2>/dev/null; }

# ---- cấu hình kênh + Claude soi
read -r URL AVA GIA_CFG <<< "$(python3 -c "
import json; c=json.load(open('config/kenh.json'))
k=next((x for x in c['cac_kenh'] if x['ma']=='$K'),{})
print(k.get('flow_project_url') or '-', k.get('avatar_overlay') or '-', c.get('flow_gia_toi_da_moi_canh') or 30)")"
export FLOW_MO_HINH="${FLOW_MO_HINH:-$(python3 -c "import json; print(json.load(open('config/kenh.json')).get('flow_mo_hinh') or 'Omni 1.2 Flash')")}"
export FLOW_GIA_TOI_DA="${FLOW_GIA_TOI_DA:-$GIA_CFG}"
[ "$URL" != "-" ] || dung "kênh $K chưa có dự án Flow (flow_project_url trong config/kenh.json)"
CLAUDE="$(command -v claude)"; [ -n "$CLAUDE" ] || CLAUDE="$(ls -d "$HOME"/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude 2>/dev/null | sort -V | tail -1)"
SOI_MO_HINH="${SOI_MO_HINH:-sonnet}"
FINAL_S=$(python3 -c "import json; print(round(16 / float(json.load(open('config/kenh.json')).get('toc_do_video', 1)), 1))" 2>/dev/null || echo 16)
hoi_claude() {  # hoi_claude <câu hỏi> → in 1 dòng JSON (rỗng {} nếu lỗi). Claude chỉ được đọc file, không chạy lệnh.
  [ -x "$CLAUDE" ] || { echo '{}'; return; }
  # 30/11: chạy nền + canh giờ thật (quá 180 giây thì kill -9; "perl alarm" không cắt được Claude);
  # trả rỗng (Claude lỗi thoáng qua: quá tải, hạn mức…) thì thử lại 1 lần; câu trả lời thô + lỗi lưu $D/_claude_tho.txt để xem
  local ra kq lan pid canh
  ra=$(mktemp)
  for lan in 1 2; do
    "$CLAUDE" -p "$1" --model "$SOI_MO_HINH" --allowedTools Read --output-format text < /dev/null > "$ra" 2> "$ra.err" & pid=$!
    ( sleep 180; kill -9 "$pid" 2>/dev/null ) </dev/null >/dev/null 2>&1 & canh=$!   # không giữ ống ra của $(…)
    wait "$pid" 2>/dev/null; kill "$canh" 2>/dev/null; wait "$canh" 2>/dev/null
    kq=$(python3 -c 'import sys,re,json
t=sys.stdin.read(); m=re.findall(r"\{[^{}]*\}", t, re.S)
try: print(json.dumps(json.loads(m[-1]), ensure_ascii=False))
except Exception: print("{}")' < "$ra")
    { echo "=== $(date +%H:%M:%S) lần $lan"; cat "$ra"; echo "--- lỗi:"; cat "$ra.err"; } >> "${D:-/tmp}/_claude_tho.txt" 2>/dev/null
    [ "$kq" != "{}" ] && break
    [ $lan = 1 ] && sleep 5
  done
  rm -f "$ra" "$ra.err"
  echo "$kq"
}
jget() { python3 -c "import json,sys; d=json.loads(sys.argv[1] or '{}'); v=d.get(sys.argv[2], ''); print(str(v).lower() if isinstance(v,bool) else v)" "$1" "$2"; }
# 30/11: Claude có lúc trả kiểu khác {"truoc":"dat","sau":"dat","lam_lai":"khong"} (thiếu ô "dat") → app tưởng chưa đạt, vẽ lại cả 2 ảnh.
# jdat in true khi: dat = true/"dat"/"đạt"; hoặc thiếu ô dat mà lam_lai/hanh_dong = "khong", hoặc mọi ô truoc/sau/... đều "dat".
jdat() { python3 -c "
import json,sys
try: d=json.loads(sys.argv[1] or '{}')
except Exception: d={}
v=d.get('dat')
if isinstance(v,bool): print('true' if v else 'false')
elif str(v).strip().lower() in ('true','dat','đạt'): print('true')
elif v is None and d and (str(d.get('lam_lai',d.get('hanh_dong',''))).strip().lower()=='khong' or all(str(d[k]).strip().lower() in ('dat','đạt') for k in d if k in ('truoc','sau') or k.startswith('anh'))) and not any(str(d.get(k,'')).strip().lower() in ('ca_hai','sau') for k in ('lam_lai',)): print('true')
else: print('false')" "$1"; }

if [ -f "$D/BAN-GIAO.md" ] && [ -f "$D/final.mp4" ]; then dung "kênh $K đã có video ngày $NGAY ($D)"; fi
moc "Video $MA${DE_TAI:+ · đề tài: $DE_TAI}${THU:+$([ $THU = 1 ] && echo ' · CHẠY THỬ')}"

# ---- Flow vừa báo "hoạt động bất thường" (chống tự động của Google, 26/11) → tạm dừng 2 giờ, không dội thêm lệnh vào Flow
BT="output/_app/flow_bat_thuong.txt"
TAM_DUNG_BT=$(python3 -c "import json; print(1 if (json.load(open('data/cai-dat-app.json')).get('flow_tam_dung_bat_thuong')) else 0)" 2>/dev/null || echo 0)   # công tắc ở Cài đặt → Flow
if [ "$TAM_DUNG_BT" = 1 ] && [ -s "$BT" ] && [ -z "$FLOW_BO_QUA_TAM_DUNG" ]; then
  CON=$(( $(cat "$BT" | head -1) + 7200 - $(date +%s) ))
  [ "$CON" -gt 0 ] && dung "Google Flow vừa báo \"hoạt động bất thường\" lúc $(date -r "$(head -1 "$BT")" +%H:%M): tạm dừng làm video tới $(date -r $(( $(head -1 "$BT") + 7200 )) +%H:%M) để tránh bị khoá tài khoản (chưa tốn gì)"
fi

# ---- chuẩn bị trình duyệt (ChatGPT trong cửa sổ app, Flow trong Chrome agent)
tools/mo-chatgpt-app.sh >/dev/null 2>&1 || true
tools/mo-chrome-agent.sh >/dev/null 2>&1 || dung "Chrome agent (Flow) không mở được"

# ---- 1) kịch bản + prompt + ảnh (bỏ qua nếu đã có từ lần chạy trước)
KB=$(python3 -c "import json; d=json.load(open('$KBF')); print(d['kich_ban'][-1]['id'])" 2>/dev/null)
if { { [ -n "$DE_TAI" ] && [ "$DE_TAI" != "$(doc_tt de_tai)" ]; } || [ -n "$THAM_CHIEU" ]; } && [ -n "$KB" ] && [ ! -f "$D/BAN-GIAO.md" ] && { [ -s "$D/truoc.png" ] || [ -s "$D/prompt/c1.txt" ]; }; then
  # 25/11: anh nhập đề tài mới cho ngày đang có bài dở → script cũ lấy luôn bài dở, bỏ qua đề tài. Giờ cất bài dở, làm bài mới.
  CU="$D/_bai_do_$(date +%Y%m%d-%H%M%S)"; mkdir -p "$CU"
  find "$D" -maxdepth 1 -mindepth 1 ! -name "_bai_do_*" ! -name "lam_video.json" -exec mv {} "$CU/" \;
  rm -f "$TT"
  python3 - "$KBF" "$KB" <<'PY'
import json, sys
p, kb = sys.argv[1], sys.argv[2]; d = json.load(open(p))
for x in d["kich_ban"]:
    if x.get("id") == kb: x["bo_do"] = "anh đặt đề tài mới cho ngày này (25/11), bài dở cất ở thư mục _bai_do_*"
json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)
PY
  moc "Ngày $NGAY có bài dở $KB; anh đặt đề tài/ảnh vật dụng mới → cất bài dở vào $(basename "$CU"), làm bài mới"
  ghi sua "Cất bài dở $KB của ngày này vào $(basename "$CU") vì anh đặt đề tài/ảnh vật dụng mới"
  KB=""
fi
if [ -n "$THAM_CHIEU" ]; then   # ảnh vật dụng anh gửi kèm
  rm -rf "$D/tham_chieu"; mkdir -p "$D/tham_chieu"; i=0
  IFS='|' read -r -a TC_DS <<< "$THAM_CHIEU"
  for f in "${TC_DS[@]}"; do [ -s "$f" ] || continue; i=$((i+1)); cp "$f" "$D/tham_chieu/vat_$i.${f##*.}"; done
  moc "Ảnh vật dụng tham chiếu: $i ảnh (ChatGPT nhận kèm khi viết và khi vẽ ảnh TRƯỚC)"
fi
TC_ANH="$(for f in "$D"/tham_chieu/vat_*; do [ -s "$f" ] && printf '%s; ' "$ROOT/$f"; done)"
TC_SOI_ANH=""; TC_SOI_VIDEO=""
if [ -n "$TC_ANH" ]; then
  TC_SOI_ANH="
Anh gửi ảnh vật dụng THẬT dùng trong mẹo (đọc bằng Read): $TC_ANH. Vật dụng đó phải có trong ảnh TRƯỚC và giống ảnh thật (dáng, màu, nắp). Nhãn và chữ in sẵn trên vật dụng đó được giữ (anh cho phép), KHÔNG tính là lỗi chữ hay logo. Thêm lỗi phải bắt: vật dụng khác hẳn ảnh thật, hoặc thiếu vật dụng đó."
  TC_SOI_VIDEO=" Ngoại lệ: nhãn và chữ in sẵn trên vật dụng thật (chai, hộp) anh gửi ảnh tham chiếu không tính là chữ lạ."
fi
lam_truoc_canh_tay() {  # 30/11: ChatGPT hết lượt vẽ ảnh, Nano đã vẽ ảnh chỉ có tay → Claude soi ảnh TRƯỚC; đạt thì Flow làm TRƯỚC các cảnh
  # chỉ có tay (lưu _canh_dat_*, chạy lại không làm lại); cảnh cuối có host chờ ChatGPT vẽ ảnh SAU
  [ -s "$D/truoc.png" ] && [ ! -s "$D/sau.png" ] || return 0
  local TKB KQT
  TKB=$(python3 -c "import json; d=json.load(open('$KBF')); k=next(x for x in d['kich_ban'] if x['id']=='$KB'); print(k.get('truoc',''))" 2>/dev/null)
  moc "Claude soi ảnh TRƯỚC (vẽ khi ChatGPT hết lượt)"
  KQT=$(hoi_claude "Bạn soi 1 ảnh TRƯỚC cho video mẹo vặt. Dùng công cụ Read đọc ảnh $ROOT/$D/truoc.png. Kịch bản muốn: TRƯỚC = $TKB. Tiêu chí: vật mục tiêu rõ, bẩn hoặc hỏng nặng, đúng vật như kịch bản, chỉ có 2 tay (không đầu, không mặt), không chữ hoặc logo rõ, không thú nuôi; mẹo côn trùng phải thấy rõ đàn côn trùng đông. Dấu ngôi sao lấp lánh nhỏ ở góc dưới phải là dấu công cụ, bỏ qua. Chỉ bắt lỗi làm hỏng video. Trả lời đúng 1 dòng JSON: {\"dat\": true hoặc false, \"loi\": \"<ngắn, tiếng Việt>\"}")
  echo "  KẾT QUẢ SOI ẢNH TRƯỚC: $KQT"
  [ "$(jdat "$KQT")" = "true" ] || { moc "Ảnh TRƯỚC chưa đạt ($(jget "$KQT" loi)) → không làm trước cảnh tay"; return 0; }
  buoc flow
  moc "Flow làm trước các cảnh chỉ có tay (cảnh cuối có host chờ ảnh SAU của ChatGPT)"
  CHI_CANH_CO_ANH=1 tools/flow-lam-canh.sh "$D" 2>&1 | sed -l 's/^/  /'
  # 01/12: Flow thiếu tín dụng ngay ở cảnh tay → dừng, báo đúng là hết tín dụng (trước đây báo "chờ ChatGPT", anh tưởng app lỗi)
  [ "${PIPESTATUS[0]}" = 7 ] && dung "Flow HẾT hoặc KHÔNG ĐỦ TÍN DỤNG để làm video (mỗi cảnh 24 tín dụng). Anh nạp thêm hoặc chờ Flow đặt lại hằng tháng, rồi bấm Chạy lại; kịch bản và ảnh TRƯỚC đã giữ.${LY:+ (ChatGPT cũng đang hết lượt vẽ ảnh: $LY)}"
  return 0
}
cho_luot_ve_sau() {  # 01/12: ChatGPT hết lượt vẽ ảnh, giờ có lại lượt trong vòng 60 phút → app TỰ CHỜ rồi vẽ tiếp ảnh SAU
  # (trước đây video dừng, anh phải canh giờ bấm Chạy lại; nhìn như app lỗi). Trả 1 = không chờ được → dừng như cũ.
  local GIO S RC2 lan2
  GIO=$(printf '%s' "$LY" | grep -oE '[0-9]{1,2}:[0-9]{2}' | tail -1)
  [ -n "$GIO" ] && [ -n "$KB" ] && [ -s "$D/truoc.png" ] && [ -s "$D/prompt/anh_sau.txt" ] || return 1
  S=$(python3 -c "
import datetime as d, sys
h, m = map(int, sys.argv[1].split(':')); n = d.datetime.now()
t = n.replace(hour=h, minute=m, second=0, microsecond=0)
if t < n - d.timedelta(minutes=5): t += d.timedelta(days=1)
print(max(0, int((t - n).total_seconds())) + 90)" "$GIO" 2>/dev/null)
  [ -n "$S" ] && [ "$S" -le 3690 ] || return 1
  buoc anh
  moc "ChatGPT có lại lượt vẽ ảnh lúc $GIO → app tự chờ khoảng $(( (S + 59) / 60 )) phút rồi vẽ tiếp ảnh SAU (anh không cần bấm gì)"
  sleep "$S"
  for lan2 in 1 2; do
    tools/chatgpt-lam-bai.sh "$D" "$KBF" "$KB" --chi-sau 2>&1 | sed -l 's/^/  /'
    RC2=${PIPESTATUS[0]}
    [ "$RC2" = 0 ] && return 0
    [ "$RC2" = 8 ] && [ "$lan2" = 1 ] && { moc "ChatGPT vẫn chưa có lượt vẽ ảnh → chờ thêm 10 phút"; sleep 600; continue; }
    LY=$(python3 -c "import json; print(json.load(open('$D/chatgpt_ket_qua.json')).get('ghi_chu_script',''))" 2>/dev/null)
    return 1
  done
  return 1
}
if [ -s "$D/truoc.png" ] && [ -s "$D/sau.png" ] && [ -s "$D/prompt/c1.txt" ] && [ -n "$KB" ]; then
  moc "Đã có kịch bản $KB + ảnh từ lần chạy trước → bỏ qua ChatGPT"
  echo "@@BUOC anh"
elif [ -n "$KB" ] && [ -s "$D/truoc.png" ] && [ ! -s "$D/sau.png" ] && [ -s "$D/prompt/anh_sau.txt" ] && [ -s "$D/prompt/c1.txt" ]; then
  buoc anh   # 30/11: đã có ảnh TRƯỚC (vd Nano vẽ lúc ChatGPT hết lượt) → ChatGPT chỉ vẽ ảnh SAU, giữ TRƯỚC và cảnh đã render
  moc "Đã có kịch bản $KB + ảnh TRƯỚC → ChatGPT chỉ vẽ ảnh SAU"
  tools/chatgpt-lam-bai.sh "$D" "$KBF" "$KB" --chi-sau 2>&1 | sed -l 's/^/  /'
  RC=${PIPESTATUS[0]}
  LY=$(python3 -c "import json; print(json.load(open('$D/chatgpt_ket_qua.json')).get('ghi_chu_script',''))" 2>/dev/null)
  case "$RC" in 0) ;; 8) lam_truoc_canh_tay; cho_luot_ve_sau || dung "${LY:-ChatGPT hết lượt vẽ ảnh của gói}. Ảnh SAU (có host) chờ ChatGPT; tới giờ đó bấm Chạy lại (cảnh tay đã làm sẽ dùng lại)";;
    4) dung "ChatGPT không vẽ được ảnh SAU (xem nhật ký)";; 2) dung "hết giờ chờ ChatGPT vẽ ảnh SAU";; *) dung "vẽ ảnh SAU dừng (mã $RC)";; esac
elif [ -n "$KB" ] && [ -s "$D/prompt/anh_truoc.txt" ] && [ -s "$D/prompt/anh_sau.txt" ] && [ -s "$D/prompt/c1.txt" ] && [ -s "$D/prompt/c2.txt" ]; then
  buoc anh   # 26/11: lần trước dừng ở bước vẽ ảnh → giữ kịch bản + prompt, chỉ vẽ lại 2 ảnh trong chat mới
  moc "Đã có kịch bản $KB + prompt từ lần chạy trước → chỉ vẽ ảnh (chat mới)"
  tools/chatgpt-lam-bai.sh "$D" "$KBF" "$KB" --chi-anh 2>&1 | sed -l 's/^/  /'
  RC=${PIPESTATUS[0]}
  LY=$(python3 -c "import json; print(json.load(open('$D/chatgpt_ket_qua.json')).get('ghi_chu_script',''))" 2>/dev/null)
  [ "$RC" != 0 ] && case "$LY" in *Nano*) dung "$LY";; esac   # 27/11: Nano Banana vẽ thay (ChatGPT hết lượt) cũng lỗi → báo đúng lỗi
  case "$RC" in 0) ;; 8) lam_truoc_canh_tay; cho_luot_ve_sau || dung "${LY:-ChatGPT hết lượt vẽ ảnh của gói}. Ảnh SAU (có host) chờ ChatGPT; tới giờ đó bấm Chạy lại (cảnh tay đã làm sẽ dùng lại)";; 4) dung "ChatGPT không vẽ được ảnh (xem nhật ký)";; 2) dung "hết giờ chờ ChatGPT vẽ ảnh";; *) dung "vẽ ảnh dừng (mã $RC)";; esac
else
  buoc kich_ban
  ghi de_tai "$DE_TAI"   # để lần chạy tiếp biết bài dở này làm theo đề tài nào
  moc "ChatGPT viết kịch bản + 9 khối prompt theo master kênh, rồi vẽ ảnh"
  tools/chatgpt-lam-bai.sh "$D" --viet-ca "$DE_TAI" 2>&1 | while IFS= read -r l; do
    echo "  $l"; case "$l" in *"TẠO ẢNH TRƯỚC"*) echo "@@BUOC anh";; esac
  done
  RC=${PIPESTATUS[0]}
  KB=$(python3 -c "import json; d=json.load(open('$KBF')); print(d['kich_ban'][-1]['id'])" 2>/dev/null)
  if [ "$RC" != 0 ]; then
    LY=$(python3 -c "import json; print(json.load(open('$D/chatgpt_ket_qua.json')).get('ghi_chu_script',''))" 2>/dev/null)
    case "$RC" in 8) lam_truoc_canh_tay; cho_luot_ve_sau || dung "${LY:-ChatGPT hết lượt vẽ ảnh của gói}. Kịch bản đã xong, ảnh SAU (có host) chờ ChatGPT; tới giờ đó bấm Chạy lại (cảnh tay đã làm sẽ dùng lại)";; 4) dung "ChatGPT báo lỗi hoặc giới hạn${LY:+: $LY}";; 5) dung "kịch bản/prompt còn lỗi sau 1 lần nhờ ChatGPT sửa (xem $D/kiem_cong.txt, tach_khoi.txt)";;
      2) dung "hết giờ chờ ChatGPT${LY:+: $LY}";; *) dung "ChatGPT dừng (mã $RC)${LY:+: $LY}";; esac
  fi
fi

# ---- 2) Claude soi cặp ảnh (tối đa 2 lần làm lại)
TRUOC_KB=$(python3 -c "import json; d=json.load(open('$KBF')); k=next(x for x in d['kich_ban'] if x['id']=='$KB'); print(k.get('truoc',''))" 2>/dev/null)
SAU_KB=$(python3 -c "import json; d=json.load(open('$KBF')); k=next(x for x in d['kich_ban'] if x['id']=='$KB'); print(k.get('sau',''))" 2>/dev/null)
MAU_AO_VN="$(cut -d'|' -f1 "$D/mau_ao.txt" 2>/dev/null)"
HOST_SOI="$(python3 -c "
import json
nv = {}
try: nv = json.load(open('data/nhan-vat/$K.json'))
except Exception: pass
ao = {'ao_ba_ba': 'áo bà ba trơn', 'ao_so_mi': 'áo sơ mi cũ xắn tay'}.get(nv.get('kieu_ao'), 'áo thun trơn')
dh = (nv.get('dau_hieu') or 'kính gọng đen').rstrip('.')
print(f\"host {nv.get('ten_nv') or 'của kênh'} ({'nữ' if nv.get('gioi_tinh') == 'nu' else 'nam'}, {dh}), mặc {ao}\")
" 2>/dev/null)"
[ -n "$HOST_SOI" ] || HOST_SOI="host đeo kính gọng đen, mặc áo thun trơn"
SO_CANH=$(python3 -c "import json; d=json.load(open('$KBF')); k=next(x for x in d['kich_ban'] if x['id']=='$KB'); print(max([2]+[i for i in range(1,9) if k.get(f'c{i}_thoai')]))" 2>/dev/null || echo 2)
FINAL_S=$(python3 -c "import json; print(round($SO_CANH * 8 / float(json.load(open('config/kenh.json')).get('toc_do_video', 1)), 1))" 2>/dev/null || echo 16)
if [ "$SO_CANH" -gt 2 ]; then   # 26/11: 2–8 cảnh
  SOI_ANH_BO_CUC="$SO_CANH ảnh từ trái sang phải: ảnh 1 = ảnh TRƯỚC (khung đầu C1), ảnh 2…$((SO_CANH-1)) = khung đầu các cảnh giữa, ảnh $SO_CANH = ảnh SAU (khung đầu cảnh cuối)"
  SOI_ANH_GIUA="
Tiêu chí ảnh cảnh giữa: cùng góc máy, khung, vật với TRƯỚC; chỉ có 2 tay (không đầu, không mặt); vật tiến triển dần đúng từng bước, CHƯA sạch hẳn; không chữ, logo, thú nuôi. Ảnh cảnh giữa sai thì lam_lai = ca_hai."
else
  SOI_ANH_BO_CUC="nửa trái = ảnh TRƯỚC, nửa phải = ảnh SAU"; SOI_ANH_GIUA=""
fi
CU_WOW=$(python3 -c "import json; d=json.load(open('$KBF')); k=next(x for x in d['kich_ban'] if x['id']=='$KB'); print(k.get('cu_wow',''))" 2>/dev/null)
ve_anh_bang() { python3 -c "import json; print(json.load(open('$D/chatgpt_ket_qua.json')).get('ve_anh') or 'chatgpt')" 2>/dev/null || echo chatgpt; }
for lan in 1 2 3; do
  moc "Claude soi cặp ảnh (lần $lan)"
  NANO_SOI=""; [ "$(ve_anh_bang)" = nano_banana ] && NANO_SOI=" Ảnh vẽ bằng Nano Banana (ChatGPT hết lượt) có dấu ngôi sao lấp lánh nhỏ (hoặc chữ \"AI\") mờ ở góc dưới phải: đó là dấu của công cụ, bỏ qua, không tính là chữ hoặc logo."
  KQ=$(hoi_claude "Bạn soi ảnh cho 1 video mẹo vặt. Dùng công cụ Read đọc ảnh $ROOT/$D/cap_doi.jpg ($SOI_ANH_BO_CUC). Kịch bản muốn: TRƯỚC = $TRUOC_KB | SAU = $SAU_KB.
Tiêu chí TRƯỚC: vật mục tiêu rõ, bẩn hoặc hỏng nặng, tương phản với nền; đúng vật như kịch bản, không vật lạ; chỉ có 2 tay (không đầu, không mặt); không chữ, logo, thú nuôi; giống ảnh điện thoại thật. Mẹo côn trùng (kịch bản TRƯỚC có kiến, gián, ruồi…): PHẢI thấy rõ đàn côn trùng đông bu vào vật; không có hoặc lèo tèo vài con là lỗi, lam_lai = ca_hai.
Tiêu chí SAU: cùng góc máy, khung, vật với TRƯỚC (không lùi máy); vật mục tiêu sạch tuyệt đối; không còn 2 tay cũ; có $HOST_SOI${MAU_AO_VN:+ màu $MAU_AO_VN (sai màu hẳn là lỗi, lam_lai = sau)}, mặt quay 3/4 nằm trọn trong khung, không che vật; host đeo đúng 1 đồng hồ đen ở cổ tay TRÁI của chính host, cổ tay phải để trần (host quay mặt về máy nên tay TRÁI của host nằm ở phía bên PHẢI của ảnh; tay đang chỉ về phía trái ảnh thường là tay PHẢI của host); không chữ, con vật, không còn con côn trùng nào. Host KHÔNG được để lộ bàn chân trần (phải mang dép/giày hoặc chân ngoài khung) và trong ảnh không có bột trắng để hở trên đĩa/khay (Flow chặn chính sách, 30/11): sai thì lam_lai = sau, lenh_sua_sau nói rõ "host đi dép" / "đựng bột trong hũ có nắp".$SOI_ANH_GIUA
CHỈ bắt lỗi làm hỏng video (sai vật, sai cảnh, mất cú lột xác, lộ mặt ở TRƯỚC, thiếu host hoặc sai host, đồng hồ của host ở sai tay, khung SAU lệch hẳn TRƯỚC, chữ hoặc logo rõ). Lỗi vặt bỏ qua.$TC_SOI_ANH$NANO_SOI
Trả lời đúng 1 dòng JSON, không thêm gì khác: {\"dat\": true hoặc false, \"lam_lai\": \"khong\" hoặc \"ca_hai\" (TRƯỚC sai) hoặc \"sau\" (chỉ SAU sai), \"loi\": \"<ngắn, tiếng Việt>\", \"lenh_sua_sau\": \"<nếu lam_lai là sau: lệnh sửa ảnh SAU cụ thể, tiếng Việt>\"}")
  echo "  KẾT QUẢ SOI ẢNH: $KQ"; ghi soi_anh "${KQ:-{\}}"
  [ "$(jdat "$KQ")" = "true" ] && break
  [ "$KQ" = "{}" ] && { moc "Claude không trả lời được → coi như đạt, ghi để anh soi lại"; ghi loi_con_ton "Chưa soi được cặp ảnh bằng máy, anh xem cap_doi.jpg"; break; }
  [ "$lan" = 3 ] && dung "ảnh chưa đạt sau 2 lần làm lại: $(jget "$KQ" loi)"
  if [ "$(jget "$KQ" lam_lai)" = "sau" ] && [ "$(ve_anh_bang)" = nano_banana ]; then   # 27/11: ảnh do Nano vẽ (ChatGPT hết lượt) → Nano sửa luôn
    moc "Sửa ảnh SAU bằng Nano Banana: $(jget "$KQ" lenh_sua_sau)"
    tools/ve-anh-nano.sh "$D" --sua-sau "$(jget "$KQ" lenh_sua_sau)" 2>&1 | sed -l 's/^/  /'
    [ "${PIPESTATUS[0]}" = 0 ] || dung "Nano Banana không sửa được ảnh SAU (xem nhật ký)"
    ghi sua "Ảnh SAU sửa lần $lan (Nano Banana): $(jget "$KQ" loi)"
  elif [ "$(jget "$KQ" lam_lai)" = "sau" ]; then
    moc "Sửa ảnh SAU: $(jget "$KQ" lenh_sua_sau)"
    # đính kèm ảnh SAU hiện tại + mặt chuẩn host, để sửa đúng ảnh dù cuộc chat đã đổi (chạy tiếp từ lần trước)
    tools/chatgpt.sh tai-anh-len "$D/sau.png" >/dev/null || dung "không đính kèm được ảnh SAU"
    MATR="$(ls "$D"/ref_mat_*.png 2>/dev/null | head -1)"; [ -n "$MATR" ] && tools/chatgpt.sh tai-anh-len "$MATR" >/dev/null
    N0=$(tools/chatgpt.sh dem-anh | tr -d '"')
    tools/chatgpt.sh gui-chu "SỬA ẢNH SAU. Ảnh đính kèm thứ nhất là ảnh SAU hiện tại${MATR:+, ảnh thứ hai là mặt chuẩn của host (nhân vật hư cấu)}. Sửa CHÍNH ảnh thứ nhất: $(jget "$KQ" lenh_sua_sau). Giữ nguyên góc máy, khung hình, vật, mặt host; ảnh dọc 9:16, không chữ." >/dev/null || dung "không gửi được lệnh sửa ảnh SAU"
    R=$(tools/chatgpt.sh cho-anh "${N0:-0}" 420); RC=$?
    if [ "$RC" = 8 ] && [ "$(python3 -c "import json; print(1 if json.load(open('data/cai-dat-app.json')).get('flow_ve_anh_khi_het_luot', True) else 0)" 2>/dev/null || echo 1)" = 1 ]; then
      moc "${R#HET_LUOT_ANH sau *s: } → sửa ảnh SAU bằng Nano Banana trong Flow"
      tools/ve-anh-nano.sh "$D" --sua-sau "$(jget "$KQ" lenh_sua_sau)" 2>&1 | sed -l 's/^/  /'
      [ "${PIPESTATUS[0]}" = 0 ] || dung "ChatGPT hết lượt vẽ ảnh và Nano Banana cũng không sửa được ảnh SAU (xem nhật ký)"
      ghi sua "Ảnh SAU sửa lần $lan (Nano Banana, ChatGPT hết lượt): $(jget "$KQ" loi)"
    else
      [ "$RC" = 8 ] && dung "${R#HET_LUOT_ANH sau *s: }. Tới giờ đó bấm Chạy lại"
      [ "$RC" = 0 ] || dung "hết giờ chờ ảnh SAU sửa lại"
      tools/chatgpt.sh tai-anh "$D/sau.png" >/dev/null || dung "không tải được ảnh SAU"
      ghi sua "Ảnh SAU sửa lần $lan: $(jget "$KQ" loi)"
    fi
  else
    moc "Vẽ lại cả 2 ảnh trong chat mới: $(jget "$KQ" loi)"
    tools/chatgpt-lam-bai.sh "$D" "$KBF" "$KB" --chi-anh 2>&1 | sed -l 's/^/  /'
    RC=${PIPESTATUS[0]}; [ "$RC" = 8 ] && dung "$(python3 -c "import json; print(json.load(open('$D/chatgpt_ket_qua.json')).get('ghi_chu_script',''))" 2>/dev/null). Tới giờ đó bấm Chạy lại"
    [ "$RC" = 0 ] || dung "vẽ lại ảnh không được"
    ghi anh_lan; ghi sua "Vẽ lại cả 2 ảnh lần $lan: $(jget "$KQ" loi)"
  fi
  tools/ghep_anh_canh.sh "$D"
done

# ---- 3) Flow
if [ "$THU" = 1 ]; then
  buoc flow
  moc "CHẠY THỬ Flow (đọc giá, không gửi, 0 tín dụng)"
  tools/flow-lam-canh.sh "$D" --thu 2>&1 | sed -l 's/^/  /'
  [ "${PIPESTATUS[0]}" = 0 ] || dung "Flow chạy thử lỗi (xem dòng trên)"
  dung "chạy thử xong: kịch bản $KB + ảnh đã có, Flow đặt đủ cài đặt và đọc được giá; chưa gửi Flow (0 tín dụng). Chạy lại không có --thu để làm thật."
fi
if [ -s "$D/final.mp4" ] && [ -s "$D/c1.mp4" ] && [ -s "$D/c2.mp4" ]; then
  moc "Đã có final.mp4 từ lần chạy trước → bỏ qua Flow"
else
  buoc flow
  moc "Flow làm $SO_CANH cảnh ($FLOW_MO_HINH, x1, 8 giây mỗi cảnh)"
  tools/flow-lam-canh.sh "$D" 2>&1 | tee "$D/_flow_log.txt" | sed -l 's/^/  /'
  RC=${PIPESTATUS[0]}
  case "$RC" in
    0|1) ;;
    4) dung "Flow hỏi \"Quyền sử dụng hình ảnh này\": anh xác nhận trong Flow rồi chạy lại";;
    5) dung "giá Flow vượt trần $FLOW_GIA_TOI_DA tín dụng/cảnh (không tự nâng trần)";;
    7) dung "Flow HẾT hoặc KHÔNG ĐỦ TÍN DỤNG để gửi cảnh (cảnh nào đã render đạt thì đã lưu, chạy lại không làm lại). Anh nạp thêm hoặc chờ đặt lại hằng tháng, rồi bấm Chạy lại; ảnh và kịch bản đã giữ.";;
    6) if grep -q "hoạt động bất thường" "$D/_flow_log.txt" 2>/dev/null; then
         date +%s > "$BT"
         dung "Flow từ chối tạo với câu \"hoạt động bất thường\"$(grep -q 'sắp dùng hết tín dụng' "$D/_flow_log.txt" && echo ', lúc đó Flow đang báo sắp hết tín dụng'): thường là do HẾT TÍN DỤNG (như lần 26/11). Anh kiểm tra tín dụng Flow, nạp thêm hoặc chờ đặt lại rồi bấm Chạy lại; ảnh và kịch bản đã giữ.$([ "$TAM_DUNG_BT" = 1 ] && echo ' App tạm dừng làm video 2 giờ (công tắc ở Cài đặt → Flow).')"
       fi
       dung "có cảnh Flow từ chối tạo (thường do nghi mặt giống người thật, đã hoàn tín dụng); cảnh đạt lưu ở $D/_canh_dat_*.mp4";;
    *) dung "Flow dừng (mã $RC), xem nhật ký";;
  esac
fi

# ---- 4) Claude soi video (tối đa 2 lần sửa)
lam_lai_canh() {  # lam_lai_canh cK → render lại 1 cảnh (x1), thay file, ghép lại (26/11: 2–8 cảnh)
  local c="$1" ANH P S0 MOC N
  MOC="^${MA}_(truoc|sau|canh_[0-9]+)\.png\$"
  if [ "$c" = c1 ]; then ANH="${MA}_truoc.png"; elif [ "$c" = "c$SO_CANH" ]; then ANH="${MA}_sau.png"; else ANH="${MA}_canh_${c#c}.png"; fi
  P="$D/prompt/$c.txt"
  N=$(( $(doc_tt "${c}_lan") + 1 ))
  [ "$N" -le 3 ] || { ghi loi_con_ton "$c: đã render 3 lần (hết giới hạn)"; return 1; }
  tools/flow.sh mo "$URL" >/dev/null 2>&1
  S0=$(tools/flow.sh tren "$MOC"); [ "$S0" = "-" ] && S0=""
  tools/flow.sh tao-thang "$ANH" "$P" | sed -l 's/^/  /'; [ "${PIPESTATUS[0]}" = 0 ] || return 1
  tools/flow.sh cho 1 "$MOC" "${#S0}" 900 > "$D/_moi.txt" || return 1
  cp "$D/$c.mp4" "$D/${c}_lan$((N-1)).mp4"
  tools/flow.sh tai-ve "$(head -1 "$D/_moi.txt")" "$D/$c.mp4" | sed -l 's/^/  /' || return 1
  ghi "${c}_lan"
  python3 - "$D" <<'PY'
import json, sys
p = f"{sys.argv[1]}/flow_ket_qua.json"; d = json.load(open(p)); d["tin_dung_flow"] = d.get("tin_dung_flow", 0) + 24; d["so_video_tao"] = d.get("so_video_tao", 2) + 1
json.dump(d, open(p, "w"), ensure_ascii=False, indent=2)
PY
}
phong_c1() {  # phóng nhẹ C1 6% (neo góc dưới trái) để đẩy đầu/tóc ló ở góc trên phải ra khỏi khung; không tốn tín dụng
  [ -s "$D/c1_goc_flow.mp4" ] || cp "$D/c1.mp4" "$D/c1_goc_flow.mp4"
  local W H; read -r W H <<< "$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=' ' "$D/c1_goc_flow.mp4")"
  ffmpeg -v error -y -i "$D/c1_goc_flow.mp4" -vf "scale=-2:$(( (H * 106 / 100) / 2 * 2 )),crop=$W:$H:0:ih-$H" -c:a copy -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p "$D/c1.mp4"
}
ghep_lai() {
  local A=""; [ "$AVA" != "-" ] && [ -f "$AVA" ] && A="$AVA"
  if [ "$SO_CANH" = 2 ]; then tools/ghep_video.sh "$D/c1.mp4" "$D/c2.mp4" "$D/final.mp4" $A | sed -l 's/^/  /'
  else local CL=(); for i in $(seq 1 "$SO_CANH"); do CL+=("$D/c$i.mp4"); done; tools/ghep_video.sh --nhieu "$D/final.mp4" "${A:--}" "${CL[@]}" | sed -l 's/^/  /'; fi
  for i in $(seq 1 "$SO_CANH"); do tools/qc_video.sh "$D/c$i.mp4" 8 >/dev/null 2>&1; done; tools/qc_video.sh "$D/final.mp4" "$FINAL_S" >/dev/null 2>&1
  ffmpeg -v error -y -ss 0.3 -i "$D/c1.mp4" -frames:v 1 "$D/bia.jpg"
}
buoc kiem_tra
for lan in 1 2 3; do
  # góc trên phải 2 giây cuối C1 (chỗ hay ló đầu người), phóng to để soi
  ffmpeg -v error -y -ss 6.0 -i "$D/c1.mp4" -vf "fps=2,crop=iw*0.36:ih*0.4:iw*0.64:0,scale=240:-1,tile=4x1" -frames:v 1 "$D/c1_goc_qc.jpg" 2>/dev/null
  AM=$(for c in $(seq -f "c%g" 1 "$SO_CANH"); do printf "%s %s dB; " "$c" "$(ffmpeg -v info -i "$D/$c.mp4" -af volumedetect -f null - 2>&1 | sed -nE 's/.*mean_volume: (-?[0-9.]+) dB.*/\1/p')"; done)
  moc "Claude soi video (lần $lan)"
  if [ "$SO_CANH" -gt 2 ]; then
    SOI_V_MO="Bạn soi video mẹo vặt $SO_CANH cảnh × 8 giây: C1 chỉ có tay làm mẹo, C2…C$((SO_CANH-1)) chỉ có tay làm tiếp từng bước (vật tiến triển dần, chưa sạch hẳn), C$SO_CANH host lộ mặt khoe kết quả. Gọi cảnh cuối là C$SO_CANH (các lỗi ghi 'C2' bên dưới là nói cảnh cuối)"
    SOI_V_ANH="$(for i in $(seq 1 "$SO_CANH"); do printf '%s ' "$ROOT/$D/c${i}_qc.jpg (6 khung C$i),"; done)"
    SOI_V_HD="$(for i in $(seq 1 "$SO_CANH"); do printf '\"lam_lai_c%s\" hoặc ' "$i"; done)"
  else
    SOI_V_MO="Bạn soi video mẹo vặt gồm C1 (8 giây, chỉ có tay làm mẹo) và C2 (8 giây, host lộ mặt khoe kết quả)"
    SOI_V_ANH="$ROOT/$D/c1_qc.jpg (6 khung C1), $ROOT/$D/c2_qc.jpg (6 khung C2),"
    SOI_V_HD='"lam_lai_c1" hoặc "lam_lai_c2" hoặc '
  fi
  KQ=$(hoi_claude "$SOI_V_MO; video ghép đã tăng tốc thành ${FINAL_S} giây (chủ kênh muốn nói nhanh hơn, không phải lỗi). Dùng công cụ Read đọc các ảnh: $SOI_V_ANH $ROOT/$D/final_qc.jpg (6 khung video ghép), $ROOT/$D/c1_goc_qc.jpg (góc trên bên phải 2 giây cuối C1, phóng to). Âm lượng trung bình: $AM (dưới -40 dB là gần như im lặng).
Lỗi PHẢI xử lý: C1 vật mục tiêu đã sạch hẳn giữa cảnh (mất cú lột xác); C1 mọc thêm tay hoặc vật lạ rõ ràng; C1 lộ mặt; đầu hoặc tóc người ló vào ở góc trên phải C1; C2 mặt host méo hoặc đổi mặt, bị cắt cằm; C2 vật bẩn lại; chữ lạ, thú nuôi hay con vật lớn; đen hình; gần như không có tiếng.
Khoảnh khắc wow kịch bản muốn ở cuối C1: ${CU_WOW:-không ghi}. Mẹo côn trùng: côn trùng bu ở đầu C1 rồi tản ra chạy ở 2–3 giây cuối C1 là ĐÚNG (cú wow, không phải lỗi sạch giữa cảnh); lỗi là C1 không có côn trùng, côn trùng biến mất trước giây 5, hoặc C2 còn côn trùng.
Lỗi vặt (đồng hồ hơi mờ, tay hơi khác) thì bỏ qua.$TC_SOI_VIDEO
Trả lời đúng 1 dòng JSON, không thêm gì khác: {\"dat\": true hoặc false, \"hanh_dong\": \"khong\" hoặc ${SOI_V_HD}\"phong_c1\" (chỉ khi lỗi duy nhất là đầu/tóc ló ở góc trên phải C1), \"loi\": \"<ngắn, tiếng Việt>\"}")
  echo "  KẾT QUẢ SOI VIDEO: $KQ"; ghi soi_video "${KQ:-{\}}"
  [ "$(jdat "$KQ")" = "true" ] && break
  [ "$KQ" = "{}" ] && { moc "Claude không trả lời được → ghi để anh soi lại"; ghi loi_con_ton "Chưa soi được video bằng máy, anh xem *_qc.jpg"; break; }
  if [ "$lan" = 3 ]; then ghi loi_con_ton "Video còn lỗi sau 2 lần sửa: $(jget "$KQ" loi)"; break; fi
  case "$(jget "$KQ" hanh_dong)" in
    phong_c1) moc "Phóng nhẹ C1 6% để bỏ đầu/tóc ló ở góc: $(jget "$KQ" loi)"; phong_c1; ghi sua "C1 phóng 6% (neo góc dưới trái) để bỏ đầu/tóc ló ở góc trên phải; bản gốc c1_goc_flow.mp4"; ghep_lai;;
    lam_lai_c[0-9]*) c=$(jget "$KQ" hanh_dong); c=${c#lam_lai_}; moc "Render lại $c: $(jget "$KQ" loi)"
      if lam_lai_canh "$c"; then ghi sua "Render lại $c: $(jget "$KQ" loi)"; ghep_lai; else ghi loi_con_ton "$c: $(jget "$KQ" loi) (không render lại được)"; break; fi;;
    *) ghi loi_con_ton "$(jget "$KQ" loi)"; break;;
  esac
done

# ---- 5) bàn giao
buoc ban_giao
python3 tools/ban_giao.py "$D" 2>&1 | sed -l 's/^/  /'
[ "${PIPESTATUS[0]}" = 0 ] || dung "bàn giao lỗi (video vẫn ở $D/final.mp4)"
TD=$(python3 -c "import json; print(json.load(open('$D/flow_ket_qua.json')).get('tin_dung_flow',''))" 2>/dev/null)
echo "@@TIN_DUNG $TD"
moc "XONG $D/final.mp4 · $TD tín dụng Flow"
echo "@@KET_QUA XONG $D/final.mp4"
