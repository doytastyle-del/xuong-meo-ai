#!/bin/bash
# Vẽ ảnh khung đầu các cảnh bằng Nano Banana trong Google Flow (chế độ Hình ảnh, 0 tín dụng). Làm 26/11, lắp lại 27/11.
# CHỈ DỰ PHÒNG: ChatGPT vẫn vẽ ảnh như thường; khi ChatGPT báo hết lượt vẽ ảnh của gói, chatgpt-lam-bai.sh gọi script này
# (Cài đặt → Flow → "Hết lượt vẽ ảnh ChatGPT thì vẽ bằng Flow", mặc định bật). Kịch bản + prompt vẫn do ChatGPT viết.
#   1) mở dự án Flow của kênh, tải ảnh tham chiếu lên (ảnh vật dụng thật, mặt chuẩn host) với tên riêng ${MA}_tc_*_<giờ>.*
#   2) TRƯỚC  = vẽ mới theo prompt/anh_truoc.txt (+ ảnh vật dụng)
#   3) cảnh giữa (kênh > 2 cảnh) = sửa ảnh TRƯỚC theo prompt/anh_cK.txt
#   4) SAU    = sửa ảnh TRƯỚC theo prompt/anh_sau.txt + mặt chuẩn host + màu áo của video
# Dùng: tools/ve-anh-nano.sh output/NGAY/MA [--mat <ảnh mặt chuẩn>]
#       tools/ve-anh-nano.sh output/NGAY/MA --sua-sau "<lệnh sửa>" [--mat …]   # sửa riêng ảnh SAU (Claude soi thấy lỗi)
#       tools/ve-anh-nano.sh output/NGAY/MA --chi-sau [--mat …]   # vẽ lại riêng ảnh SAU từ ảnh TRƯỚC đang có (giữ TRƯỚC + cảnh đã render)
# Mô hình / tư duy: data/cai-dat-app.json (nano_mo_hinh, nano_tu_duy), biến NANO_MO_HINH / NANO_TU_DUY ghi đè.
# Mã thoát: 0 xong · 2 hết giờ · 3 lỗi giao diện Flow · 4 Nano Banana báo lỗi · 5 vẽ ảnh bị tính tín dụng (không gửi)
set -o pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT" || exit 1
D="${1%/}"; shift
MAT=""; SUA_SAU=""; CHI_SAU=""; KHONG_SAU=""
# 30/11: --khong-sau = chỉ vẽ ảnh CHỈ CÓ TAY còn thiếu (TRƯỚC, cảnh giữa), không vẽ SAU (mặt host do Nano vẽ thì Flow chặn)
while [ -n "$1" ]; do case "$1" in --mat) MAT="$2"; shift 2;; --sua-sau) SUA_SAU="$2"; shift 2;; --chi-sau) CHI_SAU=1; shift;; --khong-sau) KHONG_SAU=1; shift;; *) shift;; esac; done
[ -d "$D" ] || { sed -n 2,12p "$0"; exit 1; }
MA="$(basename "$D")"; K="${MA##*-}"
F="tools/flow.sh"
T0=$(date +%s)
moc() { echo "[$(( $(date +%s) - T0 ))s] $*"; }
read -r NMH_CFG NTD_CFG URL <<< "$(python3 -c "
import json
c = {}
try: c = json.load(open('data/cai-dat-app.json'))
except Exception: pass
k = next((x for x in json.load(open('config/kenh.json'))['cac_kenh'] if x['ma'] == '$K'), {})
print((c.get('nano_mo_hinh') or 'Nano Banana 2.1').replace(' ', '_'), (c.get('nano_tu_duy') or 'Cao').replace(' ', '_'), k.get('flow_project_url') or '-')
")"
export NANO_MO_HINH="${NANO_MO_HINH:-${NMH_CFG//_/ }}" NANO_TU_DUY="${NANO_TU_DUY:-${NTD_CFG//_/ }}"
[ "$URL" != "-" ] || { echo "LOI: kênh $K chưa có dự án Flow (mục Nhân vật → Tạo dự án Flow)"; exit 3; }
[ -z "$MAT" ] && MAT="$(ls -t characters/"$K"-mat-chuan.png output/*/*-"$K"/ref_mat_*.png 2>/dev/null | head -1)"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"; pkill -f "cdp-giu-focus.mjs [0-9]* flow.google.com" 2>/dev/null' EXIT
GIO=$(date +%H%M%S)   # tên ảnh tham chiếu riêng cho lần chạy này (chạy lại cùng bài không lấy nhầm ảnh cũ)

la_khoc_doc() {  # đúng khổ dọc 9:16 (rộng/cao 0,53–0,60)
  python3 - "$1" <<'PY'
import subprocess, sys
o = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", sys.argv[1]], capture_output=True, text=True).stdout
w = int(o.split("pixelWidth:")[1].split()[0]); h = int(o.split("pixelHeight:")[1].split()[0])
sys.exit(0 if 0.53 <= w / h <= 0.60 else 1)
PY
}
tai_ref() {  # tai_ref <file> <tên ngắn> → chép thành ${MA}_tc_<tên>_<giờ>.<đuôi>, tải lên Flow, in tên trong Flow
  local f="$1" ten="${MA}_tc_${2}_${GIO}.${1##*.}"
  cp "$f" "$TMP/$ten" && echo "$TMP/$ten"
}
tai_len() {  # tải ảnh lên Flow; lỗi (menu "+" không hiện ô tải file) thì mở lại dự án, thử lại 1 lần
  $F tai-len "$@" | sed 's/^/  /' && return 0
  moc "Tải ảnh lên lỗi → mở lại dự án, thử lại 1 lần"; $F mo "$URL" >/dev/null 2>&1; sleep 2
  $F tai-len "$@" | sed 's/^/  /'
}
ve() {  # ve <nhãn> <prompt.txt> <file_ra> [tên ảnh tham chiếu …] — vẽ, lỗi thì mở lại dự án vẽ lại 1 lần
  local nhan="$1" pf="$2" ra="$3" R RC lan; shift 3
  for lan in 1 2; do
    R=$($F ve-anh "$pf" "$ra" "$@" 2>&1); RC=$?; echo "  $R" | tail -3
    if [ $RC -eq 0 ]; then
      la_khoc_doc "$ra" && return 0
      R="ảnh ra sai khổ ($(sips -g pixelWidth -g pixelHeight "$ra" | awk '/pixel/{printf $2" "}'))"; RC=3
    fi
    [ $RC -eq 5 ] && return 5
    [ $lan = 1 ] && { moc "Vẽ $nhan lỗi (mã $RC: ${R##*$'\n'}) → mở lại dự án, vẽ lại 1 lần"; $F mo "$URL" >/dev/null 2>&1; sleep 2; }
  done
  echo "DUNG_NANO ($nhan): $R"; return $RC
}

moc "Mở dự án Flow $K (vẽ ảnh bằng $NANO_MO_HINH · tư duy $NANO_TU_DUY · 0 tín dụng)"
$F mo "$URL" | sed 's/^/  /' || { echo "DUNG_NANO (mo): không vào được dự án Flow"; exit 3; }

# ---- sửa riêng ảnh SAU (lam-video: Claude soi thấy chỉ SAU sai)
if [ -n "$SUA_SAU" ]; then
  [ -s "$D/sau.png" ] || { echo "LOI: chưa có $D/sau.png"; exit 1; }
  REF=("$(tai_ref "$D/sau.png" sau)"); [ -s "$MAT" ] && REF+=("$(tai_ref "$MAT" mat)")
  moc "Tải ${#REF[@]} ảnh tham chiếu lên"; tai_len "${REF[@]}" || { echo "DUNG_NANO (tai-len): không tải được ảnh tham chiếu"; exit 3; }
  { echo "Edit the attached AFTER photo (the scene with the host). Fix exactly this (Vietnamese instruction): $SUA_SAU"
    echo "Keep the same camera angle, framing, background, objects and the host.$([ -s "$MAT" ] && echo " The host's face, hair and identifying features must match the attached face reference portrait (a fictional character, not a real person).") Vertical 9:16 smartphone photo, no text, no logos."
  } > "$D/nano_tin_sua_sau.txt"
  cp "$D/sau.png" "$D/sau_truoc_khi_sua.png"
  moc "SỬA ẢNH SAU bằng $NANO_MO_HINH"
  N=(); for r in "${REF[@]}"; do N+=("$(basename "$r")"); done
  ve "SAU (sửa)" "$D/nano_tin_sua_sau.txt" "$TMP/sau.png" "${N[@]}"; RC=$?
  [ $RC -eq 0 ] || exit $RC
  mv "$TMP/sau.png" "$D/sau.png"; moc "XONG_SUA_SAU $D/sau.png"; exit 0
fi

[ -s "$D/prompt/anh_truoc.txt" ] && [ -s "$D/prompt/anh_sau.txt" ] || { echo "LOI: thiếu $D/prompt/anh_truoc.txt hoặc anh_sau.txt"; exit 1; }

if [ "$KHONG_SAU" = 1 ] && [ -s "$D/truoc.png" ]; then
  THIEU=0; for PK in "$D"/prompt/anh_c[0-9]*.txt; do [[ "$(basename "$PK")" =~ ^anh_c([0-9]+)\.txt$ ]] && [ ! -s "$D/canh_${BASH_REMATCH[1]}.png" ] && THIEU=$((THIEU+1)); done
  [ "$THIEU" = 0 ] && { moc "XONG_NANO_TAY: ảnh TRƯỚC đã có, không có ảnh cảnh giữa nào thiếu · ảnh SAU chờ ChatGPT"; exit 0; }
fi
if [ "$CHI_SAU" = 1 ]; then   # 27/11: vd Flow từ chối cảnh cuối vì mặt host → vẽ lại riêng SAU, TRƯỚC và cảnh đã render giữ nguyên
  [ -s "$D/truoc.png" ] || { echo "LOI: chưa có $D/truoc.png"; exit 1; }
  MAT_REF=""; [ -n "$MAT" ] && [ -s "$MAT" ] && MAT_REF="$(tai_ref "$MAT" mat)"
  TR_REF="$(tai_ref "$D/truoc.png" truoc)"
  moc "Tải ảnh TRƯỚC${MAT_REF:+ + mặt chuẩn host} lên Flow"
  tai_len "$TR_REF" ${MAT_REF:+"$MAT_REF"} || { echo "DUNG_NANO (tai-len): không tải được ảnh tham chiếu"; exit 3; }
  TR="$(basename "$TR_REF")"
  [ -s "$D/sau.png" ] && mv "$D/sau.png" "$D/sau_cu_$(date +%H%M%S).png"
else
# ---- 1) ảnh tham chiếu: vật dụng thật + mặt chuẩn host
VAT=(); i=0; for f in "$D"/tham_chieu/vat_*; do [ -s "$f" ] || continue; i=$((i+1)); VAT+=("$(tai_ref "$f" "vat$i")"); done
REF=("${VAT[@]}"); MAT_REF=""
if [ -n "$MAT" ] && [ -s "$MAT" ]; then cp "$MAT" "$D/" 2>/dev/null; MAT_REF="$(tai_ref "$MAT" mat)"; REF+=("$MAT_REF"); fi
if [ ${#REF[@]} -gt 0 ]; then
  moc "Tải ${#REF[@]} ảnh tham chiếu lên Flow (${#VAT[@]} vật dụng${MAT_REF:+, mặt chuẩn host})"
  tai_len "${REF[@]}" || { echo "DUNG_NANO (tai-len): không tải được ảnh tham chiếu"; exit 3; }
fi

# ---- 2) TRƯỚC
moc "TẠO ẢNH TRƯỚC bằng $NANO_MO_HINH${VAT:+ (kèm ${#VAT[@]} ảnh vật dụng thật)}"
if [ ${#VAT[@]} -gt 0 ]; then
  LUAT="The attached reference image(s) show the REAL household item(s) used in this tip: draw exactly that item (shape, color, cap, printed label) as in the reference. Apart from that printed label, no text and no logos."
else
  LUAT="No text, no labels, no logos."
fi
if [ "$KHONG_SAU" = 1 ] && [ -s "$D/truoc.png" ]; then
  moc "Giữ ảnh TRƯỚC đã có (ChatGPT vẽ trước khi hết lượt)"
else
{ echo "Create ONE new vertical 9:16 photo that looks like a real smartphone snapshot, following the description below exactly. $LUAT"; echo; cat "$D/prompt/anh_truoc.txt"; } > "$D/nano_tin_truoc.txt"
N=(); for r in "${VAT[@]}"; do N+=("$(basename "$r")"); done
ve "TRƯỚC" "$D/nano_tin_truoc.txt" "$D/truoc.png" "${N[@]}" || exit $?
fi

# TRƯỚC thành ảnh tham chiếu cho các ảnh sau (sửa chính ảnh này)
TR_REF="$(tai_ref "$D/truoc.png" truoc)"
$F mo "$URL" >/dev/null 2>&1   # vừa vẽ xong thì menu "+" không hiện ô tải file (thử 26/11) → mở lại dự án trước
tai_len "$TR_REF" || { echo "DUNG_NANO (tai-len): không tải được ảnh TRƯỚC làm tham chiếu"; exit 3; }
TR="$(basename "$TR_REF")"

# ---- 3) cảnh giữa (kênh > 2 cảnh)
for PK in "$D"/prompt/anh_c[0-9]*.txt; do
  [[ "$(basename "$PK")" =~ ^anh_c[0-9]+\.txt$ ]] || continue   # bỏ bản phụ (anh_c2_lan2.txt…)
  kc=$(basename "$PK" .txt | sed 's/anh_c//')
  [ "$KHONG_SAU" = 1 ] && [ -s "$D/canh_$kc.png" ] && continue   # đã có thì giữ
  moc "TẠO ẢNH CẢNH $kc (sửa từ ảnh TRƯỚC)"
  { echo "Edit the attached reference photo (the BEFORE photo). Keep the exact same camera angle, framing, background and objects; only change the state of the objects to match step $kc described below, with two hands doing that step. Only two hands, no head, no face. Vertical 9:16, no text."; echo; cat "$PK"; } > "$D/nano_tin_canh_$kc.txt"
  ve "CẢNH $kc" "$D/nano_tin_canh_$kc.txt" "$D/canh_$kc.png" "$TR" || exit $?
done

fi   # hết phần vẽ TRƯỚC + cảnh giữa (bỏ qua khi --chi-sau)
if [ "$KHONG_SAU" = 1 ]; then
  moc "XONG_NANO_TAY: $(ls "$D"/truoc.png "$D"/canh_*.png 2>/dev/null | wc -l | tr -d ' ') ảnh chỉ có tay · ảnh SAU chờ ChatGPT"; exit 0
fi

# ---- 4) SAU: sửa ảnh TRƯỚC + mặt chuẩn host + màu áo
moc "TẠO ẢNH SAU (sửa từ ảnh TRƯỚC${MAT_REF:+ + mặt chuẩn host})"
MAU="$(cat "$D/mau_ao.txt" 2>/dev/null)"
KIEU_EN="$(python3 tools/chatgpt_viet_ca.py kieu-ao "$K" 2>/dev/null | cut -d'|' -f2)"
if [ -n "$MAT_REF" ]; then
  MO_DAU="Edit the attached BEFORE photo (the scene without a person) into the AFTER photo described below. Keep the exact same camera angle, framing, background and objects. The other attached image is the face reference of the host (a fictional character, not a real person): the host's face, hair, identifying features and build must match that portrait exactly."
else
  MO_DAU="Edit the attached BEFORE photo into the AFTER photo described below. Keep the exact same camera angle, framing, background and objects."
fi
[ -n "$MAU" ] && MO_DAU="$MO_DAU The host wears a plain ${KIEU_EN:-crew-neck cotton t-shirt} in ${MAU#*|} color, ordinary slightly worn cotton, lightly faded; do NOT keep the shirt color from the face reference."
{ echo "$MO_DAU Vertical 9:16 smartphone photo, no text, no logos."; echo; cat "$D/prompt/anh_sau.txt"; } > "$D/nano_tin_sau.txt"
N=("$TR"); [ -n "$MAT_REF" ] && N+=("$(basename "$MAT_REF")")
ve "SAU" "$D/nano_tin_sau.txt" "$D/sau.png" "${N[@]}" || exit $?

moc "XONG_NANO: $(ls "$D"/truoc.png "$D"/canh_*.png "$D"/sau.png 2>/dev/null | wc -l | tr -d ' ') ảnh · $NANO_MO_HINH · tư duy $NANO_TU_DUY · 0 tín dụng"
