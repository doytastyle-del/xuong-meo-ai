#!/bin/bash
# Chạy trọn phần Flow cho 1 bài: tải ảnh → TẠO TRỰC TIẾP (tắt tác nhân) C1 + C2, mỗi cảnh x1 = ĐÚNG 2 video → chờ → tải về
#   → tự nhận C1/C2 → kiểm lỗi → ghép final 16 giây (che logo theo config) → dựng Phòng xem.
#   26/11: 2–8 cảnh (kênh chọn ở mục Nhân vật): đủ N ảnh khung đầu (truoc, canh_2…, sau) + N prompt (prompt/c1…cN), N × 24 tín dụng.
# Mô hình + giá trần lấy từ config/kenh.json: flow_mo_hinh, flow_gia_toi_da_moi_canh (ghi đè bằng FLOW_MO_HINH / FLOW_GIA_TOI_DA).
# Đầu vào: thư mục bài D=output/NGAY/MA có truoc.png, sau.png và prompt C1/C2
#   (prompt_flow/video_c1.txt + video_c2.txt, hoặc prompt/c1.txt + c2.txt).
# Dùng: tools/flow-lam-canh.sh output/2026-11-24/2026-11-24-K2 [--thu]
#   --thu: đặt xong cài đặt + khung đầu + prompt của C1, đọc giá rồi XOÁ câu lệnh, không gửi (không tốn tín dụng).
#   --tai-lai: KHÔNG tải ảnh, KHÔNG gửi; chỉ tải 2 video nằm trên ảnh mốc của bài rồi nhận cảnh/kiểm lỗi/ghép (cứu khi bước sau lỗi).
# Mã thoát thêm (26/11): 7 = Flow báo đã hết tín dụng, chưa gửi gì.
# Cần: config/kenh.json → cac_kenh[].flow_project_url của kênh (mã kênh lấy từ đuôi MA, vd -K2).
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
D="${1%/}"; THU="$2"; MA="$(basename "$D")"; K="${MA##*-}"
F="tools/flow.sh"
t0=$(date +%s); moc() { echo "[$(( $(date +%s)-t0 ))s] $*"; }
# 30/11: CHI_CANH_CO_ANH=1 = chỉ làm các cảnh đã có ảnh khung đầu (vd cảnh tay khi ảnh SAU còn chờ ChatGPT), lưu _canh_dat_* rồi dừng mã 9
for f in truoc.png $([ "${CHI_CANH_CO_ANH:-0}" = 1 ] || echo sau.png); do [ -s "$D/$f" ] || { echo "LOI: thiếu $D/$f"; exit 1; }; done
# 26/11: 2–8 cảnh. Ảnh khung đầu: truoc.png (C1), canh_2.png … canh_{N-1}.png (cảnh giữa), sau.png (cảnh cuối)
ANH=("$D/truoc.png"); for f in "$D"/canh_[0-9]*.png; do [[ "$(basename "$f")" =~ ^canh_[0-9]+\.png$ ]] && ANH+=("$f"); done; [ -s "$D/sau.png" ] && ANH+=("$D/sau.png")
N=${#ANH[@]}
PR=()
if [ "$N" = 2 ] && [ -s "$D/prompt_flow/video_c1.txt" ] && [ -s "$D/prompt_flow/video_c2.txt" ]; then PR=("$D/prompt_flow/video_c1.txt" "$D/prompt_flow/video_c2.txt")
else for i in $(seq 1 "$N"); do [ -s "$D/prompt/c$i.txt" ] || { echo "LOI: thiếu prompt C$i trong $D (video $N cảnh)"; exit 1; }; PR+=("$D/prompt/c$i.txt"); done; fi
P1="${PR[0]}"; P2="${PR[$((N-1))]}"
read -r URL AVA GIA_CFG <<< "$(python3 -c "
import json; c=json.load(open('config/kenh.json'))
k=next((x for x in c['cac_kenh'] if x['ma']=='$K'),{})
print(k.get('flow_project_url') or '-', k.get('avatar_overlay') or '-', c.get('flow_gia_toi_da_moi_canh') or 30)")"
MH_CFG="$(python3 -c "import json; print(json.load(open('config/kenh.json')).get('flow_mo_hinh') or 'Omni 1.2 Flash')")"
export FLOW_MO_HINH="${FLOW_MO_HINH:-$MH_CFG}" FLOW_GIA_TOI_DA="${FLOW_GIA_TOI_DA:-$GIA_CFG}"
[ "$URL" != "-" ] || { echo "LOI: kênh $K chưa có flow_project_url trong config/kenh.json (tạo dự án Flow cho kênh trước)"; exit 1; }
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"; pkill -f cdp-giu-focus.mjs 2>/dev/null' EXIT
A=(); for f in "${ANH[@]}"; do cp "$f" "$TMP/${MA}_$(basename "$f")"; A+=("$TMP/${MA}_$(basename "$f")"); done
A1="${A[0]}"; A2="${A[$((N-1))]}"

moc "Mở dự án Flow $K"; $F mo "$URL"
# 26/11: đọc dòng báo tín dụng trên trang trước khi gửi (lần Flow báo "hoạt động bất thường" 26/11 thật ra là do hết tín dụng)
TD_BAO=$(agent-browser --cdp "${FLOW_CDP:-9222}" --session flow eval '(()=>{const t=document.body.innerText; return /đã dùng hết tín dụng|out of credits|no credits left/i.test(t) ? "HET" : (/sắp dùng hết tín dụng|running low on credits/i.test(t) ? "SAP_HET" : "")})()' 2>/dev/null | tr -d '"' || true)
[ "$TD_BAO" = "HET" ] && { echo "HET_TIN_DUNG: Flow báo đã dùng hết tín dụng (chưa gửi cảnh nào)"; exit 7; }
[ "$TD_BAO" = "SAP_HET" ] && moc "CẢNH BÁO: Flow báo sắp dùng hết tín dụng (nạp thêm hoặc chờ đặt lại hằng tháng)"
if [ "$THU" = "--thu" ]; then
  moc "Chạy thử C1: $FLOW_MO_HINH, x1, giá trần $FLOW_GIA_TOI_DA (dùng ảnh ${MA}_truoc.png đã có trong dự án nếu có)"
  TEN=$(agent-browser --cdp "${FLOW_CDP:-9222}" --session flow eval '[...document.querySelectorAll("[role=group]")].map(g=>g.getAttribute("aria-label")).find(n=>n==="'"${MA}_truoc.png"'")||""' | tr -d '"')
  [ -n "$TEN" ] || { $F tai-len "$A1"; TEN="$(basename "$A1")"; }
  $F tao-thang "$TEN" "$P1" --thu; moc "Xong chạy thử"; exit 0
fi

if [ "$THU" = "--tai-lai" ]; then
  moc "Tải lại: lấy $N video trên ảnh mốc của bài (không gửi gì mới)"
  MOC="^${MA}_(truoc|sau|canh_[0-9]+)\.png\$"
  set +e; $F cho "$N" "$MOC" 0 60 > "$TMP/moi.txt" 2> "$TMP/cho.err"; RC=$?; set -e
else
# 27/11: chạy lại → dùng lại cảnh đã đạt lần trước (_canh_dat_*.mp4) nếu khung đầu còn khớp ảnh hiện tại; chỉ render cảnh còn thiếu
ssim() { ffmpeg -v info -i "$1" -i "$2" -filter_complex "[0:v]select=eq(n\,0),scale=360:640,format=gray[a];[1:v]scale=360:640,format=gray[b];[a][b]ssim" -frames:v 1 -f null - 2>&1 | sed -nE 's/.*All:([0-9.]+).*/\1/p' | tail -1; }
CO_SAN=(); DUNG_LAI=0
for sf in "$D"/_canh_dat_*.mp4; do
  [ -s "$sf" ] || continue
  best=0; bi=0
  for i in $(seq 1 "$N"); do
    if [ -n "${CO_SAN[$i]}" ]; then continue; fi
    s=$(ssim "$sf" "${ANH[$((i-1))]}"); s=${s:-0}
    if python3 -c "import sys; sys.exit(0 if float('$s') > float('$best') else 1)"; then best=$s; bi=$i; fi
  done
  if [ "$bi" -gt 0 ] && python3 -c "import sys; sys.exit(0 if float('$best') >= 0.7 else 1)"; then
    CO_SAN[$bi]="$sf"; DUNG_LAI=$((DUNG_LAI+1)); moc "Dùng lại C$bi đã đạt lần trước ($(basename "$sf"), giống ảnh khung đầu $best): không render lại"
  fi
done
moc "Tải $N ảnh lên"; $F tai-len "${A[@]}"
# MỐC = 2 ảnh vừa tải lên. Flow xếp ô mới lên đầu lưới → video nằm TRÊN mốc là video của lượt này
# (không dựa vào tên ô hay link ảnh thu nhỏ: tên hay trùng/đổi, link có chữ ký đổi theo thời gian).
MOC="^${MA}_(truoc|sau|canh_[0-9]+)\.png\$"
S0=$($F tren "$MOC"); [ "$S0" = "-" ] && S0=""
[ "$S0" = "KHONG_THAY_MOC" ] && { moc "DUNG: không thấy ảnh mốc ${MA}_truoc/sau.png trong lưới"; exit 3; }
gui() { # gửi 1 cảnh; lỗi thì dừng cả bài (cảnh đã gửi trước đó vẫn đang render và đã tính tín dụng)
  local RCg=0; $F tao-thang "$1" "$2" > "$3" || RCg=$?; cat "$3"
  if [ "$RCg" = 3 ] && grep -q "KHONG_MO_DUOC_BANG_CAI_DAT" "$3"; then
    # chưa gửi gì (chưa tốn tín dụng): mở lại dự án rồi thử lại đúng 1 lần (25/11)
    moc "Không mở được bảng cài đặt → mở lại dự án, thử lại 1 lần"; $F mo "$URL" >/dev/null 2>&1; sleep 2
    RCg=0; $F tao-thang "$1" "$2" > "$3" || RCg=$?; cat "$3"
  fi
  if [ "$RCg" = 7 ]; then   # 27/11: Flow không đủ tín dụng (chưa gửi cảnh này); cảnh đã gửi trước đó vẫn render
    moc "DUNG: Flow không đủ tín dụng để gửi $(basename "$1")$4"; echo "HET_TIN_DUNG: Flow không đủ tín dụng"; exit 7
  fi
  [ "$RCg" = 0 ] || { moc "DUNG: gửi $(basename "$1") lỗi (mã $RCg)$4"; exit "$RCg"; }
}
gia_cua() { awk 'match($0,/[0-9]+ tín dụng/){print substr($0,RSTART,RLENGTH)+0; exit}' "$1"; }
GIA_TONG=0; M=0
for i in $(seq 1 "$N"); do
  if [ -n "${CO_SAN[$i]}" ]; then continue; fi
  M=$((M+1))
  moc "Gửi C$i ($FLOW_MO_HINH, x1$([ "$i" -gt 1 ] && echo ', render song song'))"
  gui "$(basename "${A[$((i-1))]}")" "${PR[$((i-1))]}" "$TMP/gui$i.txt" "$([ "$i" -gt 1 ] && echo ". C1…C$((i-1)) ĐÃ GỬI, đang render trên Flow")"
  g=$(gia_cua "$TMP/gui$i.txt"); GIA_TONG=$(( GIA_TONG + ${g:-0} ))
done
GIA1=$GIA_TONG; GIA2=0
moc "Chờ Flow render đúng $M cảnh (Omni 1.2 Flash / Veo Fast thường 1–3 phút)"
if [ "$M" -gt 0 ]; then set +e; $F cho "$M" "$MOC" "${#S0}" 900 > "$TMP/moi.txt" 2> "$TMP/cho.err"; RC=$?; set -e; else RC=0; : > "$TMP/moi.txt"; : > "$TMP/cho.err"; fi
fi
M="${M:-$N}"
cat "$TMP/cho.err" >&2
moc "Đã xong: $(tr '\n' ' ' < "$TMP/moi.txt")"
i=0; while IFS= read -r k; do [ -n "$k" ] || continue; i=$((i+1)); $F tai-ve "$k" "$TMP/v$i.mp4"; done < <(head -"$M" "$TMP/moi.txt")
if [ "$RC" != 0 ]; then
  # Có cảnh hỏng (vd Flow chặn vì nghi người nổi tiếng, đã hoàn tín dụng) hoặc hết giờ: lưu cảnh đạt để chạy lại chỉ render cảnh hỏng
  GIO_L=$(date +%H%M%S)
  for v in "$TMP"/v*.mp4; do [ -s "$v" ] && cp "$v" "$D/_canh_dat_${GIO_L}_$(basename "$v")"; done
  moc "DUNG: có cảnh hỏng hoặc hết giờ (mã $RC). Cảnh đạt đã lưu $D/_canh_dat_*.mp4. Render lại cảnh hỏng: tools/flow.sh tao-thang <tên_ảnh> <prompt.txt>"
  exit "$RC"
fi

if [ "${CHI_CANH_CO_ANH:-0}" = 1 ]; then   # chỉ làm cảnh tay: lưu lại, chưa ghép (cảnh cuối còn chờ ảnh SAU)
  GIO_L=$(date +%H%M%S); n=0
  for v in "$TMP"/v*.mp4; do [ -s "$v" ] && { cp "$v" "$D/_canh_dat_${GIO_L}_$(basename "$v")"; n=$((n+1)); }; done
  GIA_TONG="${GIA_TONG:-0}" python3 - "$D" <<'PY'
import json, os, sys
p = os.path.join(sys.argv[1], "flow_ket_qua.json"); d = json.load(open(p)) if os.path.exists(p) else {}
d["tin_dung_flow"] = d.get("tin_dung_flow", 0) + int(os.environ.get("GIA_TONG") or 0); json.dump(d, open(p, "w"), ensure_ascii=False, indent=2)
PY
  moc "CHO_ANH_SAU: đã làm trước $n cảnh tay (lưu _canh_dat_*), $DUNG_LAI cảnh có sẵn; cảnh cuối chờ ảnh SAU"; exit 9
fi
# cảnh dùng lại từ lần trước nối vào sau các video mới tải → đủ N video rồi nhận cảnh như thường
for i in $(seq 1 "$N"); do if [ -n "${CO_SAN[$i]}" ]; then M=$((M+1)); cp "${CO_SAN[$i]}" "$TMP/v$M.mp4"; fi; done
# Nhận cảnh: khung đầu của mỗi video giống ảnh nào hơn (SSIM) thì là cảnh đó
ssim() { ffmpeg -v info -i "$1" -i "$2" -filter_complex "[0:v]select=eq(n\,0),scale=360:640,format=gray[a];[1:v]scale=360:640,format=gray[b];[a][b]ssim" -frames:v 1 -f null - 2>&1 | sed -nE 's/.*All:([0-9.]+).*/\1/p' | tail -1; }
# N video × N ảnh: điểm giống của mọi cặp → ghép tham lam cặp giống nhất trước (2 cảnh: y như cách cũ)
: > "$TMP/ssim.txt"
for j in $(seq 1 "$N"); do for i in $(seq 1 "$N"); do echo "$j $i $(ssim "$TMP/v$j.mp4" "${ANH[$((i-1))]}")" >> "$TMP/ssim.txt"; done; done
python3 - "$TMP/ssim.txt" "$TMP" "$D" <<'PY'
import os, shutil, sys
ds = [l.split() for l in open(sys.argv[1]) if len(l.split()) == 3]
ds = sorted(((float(s or 0), int(j), int(i)) for j, i, s in ds), reverse=True)
dung_v, dung_c, gan = set(), set(), {}
for s, j, i in ds:
    if j not in dung_v and i not in dung_c:
        gan[j] = i; dung_v.add(j); dung_c.add(i)
for j, i in gan.items():
    shutil.move(os.path.join(sys.argv[2], f"v{j}.mp4"), os.path.join(sys.argv[3], f"c{i}.mp4"))
print("GHEP_CANH " + " · ".join(f"video {j} → C{i}" for j, i in sorted(gan.items())))
PY
moc "Nhận cảnh xong ($N cảnh, theo ảnh khung đầu$([ "$DUNG_LAI" -gt 0 ] 2>/dev/null && echo ", $DUNG_LAI cảnh dùng lại"))"
if [ "$DUNG_LAI" -gt 0 ] 2>/dev/null; then rm -f "$D"/_canh_dat_*.mp4; fi   # đã dùng xong, chạy lần sau không lấy nhầm

LOI=0
for i in $(seq 1 "$N"); do tools/qc_video.sh "$D/c$i.mp4" 8 || LOI=1; done
[ "$AVA" != "-" ] && [ -f "$AVA" ] || AVA=""
if [ "$N" = 2 ]; then tools/ghep_video.sh "$D/c1.mp4" "$D/c2.mp4" "$D/final.mp4" $AVA
else CL=(); for i in $(seq 1 "$N"); do CL+=("$D/c$i.mp4"); done; tools/ghep_video.sh --nhieu "$D/final.mp4" "${AVA:--}" "${CL[@]}"; fi
FINAL_S=$(python3 -c "import json; print(round($N * 8 / float(json.load(open('config/kenh.json')).get('toc_do_video', 1)), 1))" 2>/dev/null || echo 16)
tools/qc_video.sh "$D/final.mp4" "$FINAL_S" || LOI=1
ffmpeg -v error -y -ss 0.3 -i "$D/c1.mp4" -frames:v 1 "$D/bia.jpg"
SO_CANH="$N" GIA1="${GIA1:-0}" GIA2="${GIA2:-0}" python3 - "$D" "$K" <<'EOF'
import json, sys, subprocess, os
D, K = sys.argv[1], sys.argv[2]
c = json.load(open('config/kenh.json'))
dur = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{D}/final.mp4'],capture_output=True,text=True).stdout or 0)
p = f'{D}/flow_ket_qua.json'
old = json.load(open(p)) if os.path.exists(p) else {}
g1, g2 = int(os.environ.get('GIA1') or 0), int(os.environ.get('GIA2') or 0)
old.update({"mo_hinh": os.environ.get('FLOW_MO_HINH','Omni 1.2 Flash') + ", tạo trực tiếp (tắt tác nhân), 9:16, x1, 720p gốc",
            "so_video_tao": int(os.environ.get('SO_CANH') or 2), "so_canh": int(os.environ.get('SO_CANH') or 2), "tin_dung_flow": old.get('tin_dung_flow', 0) + g1 + g2,
            "watermark": c.get('watermark_phuong_an'),
            "final": "final.mp4", "thoi_luong": round(dur, 1), "chay_bang": "tools/flow-lam-canh.sh"})
json.dump(old, open(p,'w'), ensure_ascii=False, indent=2)
EOF
python3 tools/trang_xem.py >/dev/null
moc "XONG $D/final.mp4 (kiểm lỗi: $([ $LOI = 0 ] && echo đạt || echo 'CÓ CẢNH BÁO, soi lại *_qc.jpg'))"
exit $LOI
