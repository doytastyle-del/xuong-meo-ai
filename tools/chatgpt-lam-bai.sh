#!/bin/bash
# Chạy TRỌN phần ChatGPT cho 1 bài, liền một mạch, không chờ Claude xen giữa từng bước (25/11: anh phàn nàn ChatGPT vẽ xong
# mà lâu mới có lệnh tiếp → nguyên nhân là mỗi bước phải chờ Claude nghĩ + các lệnh chờ cứng). Claude chỉ soi ảnh 1 lần ở cuối.
#   1) chat mới → gửi kịch bản → chờ 8 khối → tách khối (lỗi thì tự nhờ ChatGPT sửa 1 lần) → tự kiểm prompt C1/C2
#   2) TẠO ẢNH TRƯỚC → chờ (kiểm 1,5 giây/lần) → tải truoc.png
#   3) đính kèm truoc.png + ảnh mặt chuẩn host → TẠO ẢNH SAU theo khối ANH_SAU → chờ → tải sau.png
#   4) ghép cap_doi.jpg, chép caption/ghim/capcut, ghi chatgpt_ket_qua.json (kèm thời gian từng bước)
# Dùng (MẶC ĐỊNH từ 25/11): tools/chatgpt-lam-bai.sh output/NGAY/MA --viet-ca ["đề tài"] [--mat <ảnh mặt chuẩn>]
#   → ChatGPT viết CẢ kịch bản + prompt (câu lệnh gọn, mỗi khối 1 ô copy), máy kiểm cổng, rồi vẽ ảnh.
# Cách cũ: tools/chatgpt-lam-bai.sh output/NGAY/MA data/kich-ban/<file>.json KB_ID [--mat …] [--chi-anh]
# Mã thoát: 0 xong (Claude soi cap_doi.jpg rồi mới sang Flow) · 3 lỗi giao diện/gửi · 4 ChatGPT báo lỗi/giới hạn
#           5 prompt còn LỖI sau 1 lần nhờ sửa (Claude xử lý tay theo skill) · 2 hết giờ
set -o pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT" || exit 1
D="${1%/}"; VIET_CA=0; DE_TAI=""
if [ "$2" = "--viet-ca" ]; then
  VIET_CA=1; DE_TAI="$3"; KB_FILE="data/kich-ban/$(basename "$D").json"; KB_ID="(chưa có)"; shift; shift; [ -n "$1" ] && shift
else
  KB_FILE="$2"; KB_ID="$3"; shift 3 2>/dev/null
fi
MAT=""; CHI_ANH=0; CHI_SAU=0
# 30/11: --chi-sau = giữ ảnh TRƯỚC (+ ảnh cảnh giữa) đã có, ChatGPT chỉ vẽ ảnh SAU (vd ảnh tay do Nano vẽ lúc ChatGPT hết lượt)
while [ -n "$1" ]; do case "$1" in --mat) MAT="$2"; shift 2;; --chi-anh) CHI_ANH=1; shift;; --chi-sau) CHI_ANH=1; CHI_SAU=1; shift;; *) shift;; esac; done
[ -n "$D" ] && { [ "$VIET_CA" = 1 ] || { [ -s "$KB_FILE" ] && [ -n "$KB_ID" ]; }; } || { sed -n 2,14p "$0"; exit 1; }
MA="$(basename "$D")"; K="${MA##*-}"
C="tools/chatgpt.sh"
mkdir -p "$D"
# ảnh vật dụng THẬT anh gửi kèm (lam-video.sh chép vào $D/tham_chieu/vat_N.*): đính kèm khi viết và khi vẽ ảnh TRƯỚC
TC=(); for f in "$D"/tham_chieu/vat_*; do [ -s "$f" ] && TC+=("$f"); done
dinh_kem_vat() { local f; for f in "${TC[@]}"; do $C tai-anh-len "$f" >/dev/null || return 3; done; }
T0=$(date +%s); TB=$T0; MOC=()
moc() { local n; n=$(date +%s); echo "[$((n-T0))s] $*"; }
la_khoc_doc() {  # ảnh có đúng khổ dọc 9:16 không (rộng/cao 0,53–0,60)
  python3 - "$1" <<'PY'
import subprocess, sys
o = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", sys.argv[1]], capture_output=True, text=True).stdout
w = int(o.split("pixelWidth:")[1].split()[0]); h = int(o.split("pixelHeight:")[1].split()[0])
sys.exit(0 if 0.53 <= w / h <= 0.60 else 1)
PY
}
sua_khoc() {  # sua_khoc <TRƯỚC|SAU> <file>: nhờ ChatGPT đổi sang khổ dọc 9:16, chờ, tải lại (1 lần)
  moc "Ảnh $1 sai khổ ($(sips -g pixelWidth -g pixelHeight "$2" | awk '/pixel/{printf $2" "}')) → nhờ sửa sang dọc 9:16"
  local n0; n0=$($C dem-anh | tr -d '"')
  $C gui-chu "SỬA ẢNH $1: chuyển sang khổ DỌC 9:16 (1080×1920). Giữ nguyên nội dung, góc máy, vật, ánh sáng; chỉ đổi khổ ảnh." >/dev/null || return 3
  $C cho-anh "${n0:-0}" 240 >/dev/null || return 2
  $C tai-anh "$2" >/dev/null || return 3
}
xong_buoc() { local n; n=$(date +%s); MOC+=("$1:$((n-TB))"); TB=$n; }
dung() { echo "DUNG_CHATGPT ($2): $3"; ghi_kq false "$3"; exit "$1"; }
het_luot() {   # 30/11 (anh duyệt): gói ChatGPT hết lượt vẽ ảnh → Nano Banana (Flow) vẽ ngay các ảnh CHỈ CÓ TAY (TRƯỚC, cảnh giữa) còn thiếu;
  # ảnh SAU có mặt host CHỜ ChatGPT có lượt lại (Flow từ chối làm video từ mặt host do Nano vẽ: thử 4/4 lần 27–30/11). Mã 8 + ghi cho_sau.
  [ "$1" = 8 ] || return 0
  xong_buoc "$2"
  local ly="${R#HET_LUOT_ANH sau *s: }" bat rc
  bat=$(python3 -c "import json; print(1 if json.load(open('data/cai-dat-app.json')).get('flow_ve_anh_khi_het_luot', True) else 0)" 2>/dev/null || echo 1)
  if [ "$bat" = 1 ]; then
    moc "$ly → Nano Banana trong Flow vẽ trước các ảnh chỉ có tay (0 tín dụng); ảnh SAU có mặt host chờ ChatGPT"
    tools/ve-anh-nano.sh "$D" ${MAT:+--mat "$MAT"} --khong-sau 2>&1 | sed -l 's/^/  /'; rc=${PIPESTATUS[0]}
    xong_buoc anh_nano
    [ "$rc" = 0 ] || moc "Nano Banana vẽ ảnh tay lỗi (mã $rc), bỏ qua"
  fi
  python3 - "$D" <<'PY'
import json, os, sys
p = os.path.join(sys.argv[1], "chatgpt_ket_qua.json"); kq = json.load(open(p)) if os.path.exists(p) else {}
kq["cho_sau"] = True; json.dump(kq, open(p, "w"), ensure_ascii=False, indent=1)
PY
  dung 8 "het-luot-anh" "$ly"
}
ghi_kq() {
  python3 - "$D" "$1" "$2" "${MOC[@]}" <<'PY'
import json, sys, os
d, dat, ghi = sys.argv[1], sys.argv[2] == "true", sys.argv[3]
moc = dict(x.split(":") for x in sys.argv[4:])
p = os.path.join(d, "chatgpt_ket_qua.json")
kq = json.load(open(p)) if os.path.exists(p) else {}
kq.update({"chay_bang": "tools/chatgpt-lam-bai.sh", "xong": dat, "giay_tung_buoc": {k: int(v) for k, v in moc.items()},
           "tong_giay": sum(int(v) for v in moc.values()), "ghi_chu_script": ghi})
url = os.path.join(d, "chatgpt_url.txt")
if os.path.exists(url): kq["chat_url"] = open(url).read().strip()
canh = os.path.join(d, "canh_bao_prompt.txt")
kq["canh_bao_prompt"] = [l.strip() for l in open(canh)] if os.path.exists(canh) else []
json.dump(kq, open(p, "w"), ensure_ascii=False, indent=1)
PY
}

# Ảnh mặt chuẩn của host kênh (đã qua Flow, không bị chặn "giống người nổi tiếng")
if [ -z "$MAT" ]; then
  MAT="$(ls -t characters/"$K"-mat-chuan.png output/*/*-"$K"/ref_mat_*.png 2>/dev/null | head -1)"
fi

# ---------------- 1) bộ prompt
if [ "$VIET_CA" = 1 ]; then
  # 25/11 anh chốt: ChatGPT viết CẢ kịch bản lẫn 8 khối prompt trong 1 lượt; câu lệnh gọn (~6 nghìn ký tự thay vì 14 nghìn),
  # mỗi khối trả trong 1 ô copy. Claude chỉ kiểm cổng (an toàn/chính sách/trùng/số từ) và soi ảnh.
  NGAY="${MA%-*}"
  MAU_AO="$(python3 tools/chatgpt_viet_ca.py mau-ao "$D" "$K" 2>/dev/null)"   # màu áo host ngẫu nhiên (26/11), ghi $D/mau_ao.txt
  [ -n "$MAU_AO" ] && moc "Áo host video này: ${MAU_AO%%|*}"
  MP="chatgpt/master-$K"   # master prompt của kênh, dựng từ khung của mình chatgpt/khuon-master/ (anh chốt 25/11: theo bản 23/11)
  [ -s "$MP/MASTER-$K.md" ] || python3 tools/tao_master_kenh.py "$K" >/dev/null || dung 3 "master" "không dựng được master prompt của kênh $K"
  # 26/11: mỗi kênh 1 cuộc trò chuyện dùng lại; tạo mới khi cũ bị xoá, master đổi hoặc đã đủ 6 bài (data/chatgpt-phien.json)
  PHIEN="$(python3 tools/chatgpt_viet_ca.py phien-lay "$K" 2>/dev/null)"; DUNG_LAI=0
  if [ -n "$PHIEN" ]; then
    moc "Mở lại cuộc trò chuyện cũ của kênh $K"
    [ "$($C mo-phien "$PHIEN")" = "OK" ] && DUNG_LAI=1 || moc "Cuộc trò chuyện cũ không mở được (bị xoá?) → tạo mới"
  fi
  MAU_AO="$MAU_AO" SO_ANH_VAT=${#TC[@]} DUNG_LAI_PHIEN=$DUNG_LAI python3 tools/chatgpt_viet_ca.py tin "$K" "$NGAY" "$D/chatgpt_tin1.txt" "$DE_TAI" >/dev/null || dung 3 "tin1" "không ghép được câu lệnh"
  if [ "$DUNG_LAI" = 0 ]; then
    moc "Mở chat mới"
    $C moi | grep -q OK || dung 3 "moi" "không thấy ô nhập ChatGPT (chưa đăng nhập hoặc giao diện đổi)"
    moc "Kéo 2 tệp master prompt của kênh vào ChatGPT"
    $C tai-tep-len "$MP/MASTER-$K.md" "$MP/KHUON-PROMPT-$K.md" | sed 's/^/  /' || dung 3 "dinh-kem-master" "không đính kèm được tệp master prompt"
  fi
  if [ ${#TC[@]} -gt 0 ]; then moc "Kèm ${#TC[@]} ảnh vật dụng thật"; dinh_kem_vat || dung 3 "dinh-kem-vat" "không đính kèm được ảnh vật dụng"; fi
  if [ "$DUNG_LAI" = 1 ] && [ "$($C cung-tin "$D/chatgpt_tin1.txt")" = "CUNG" ]; then
    # 30/11: lần trước hết giờ chờ nhưng ChatGPT vẫn viết tiếp bài của đúng câu lệnh này → không gửi lại, chờ tiếp / lấy luôn
    moc "Câu lệnh này đã gửi ở lần chạy trước, ChatGPT đã/đang trả lời → không gửi lại, lấy câu trả lời đó"
  else
    moc "Gửi chủ đề ($(wc -m < "$D/chatgpt_tin1.txt" | tr -d ' ') ký tự) → ChatGPT viết kịch bản + prompt theo master"
    $C gui "$D/chatgpt_tin1.txt" || dung 3 "gui" "không gửi được câu lệnh"
  fi
  R=$($C cho 900); RC=$?; echo "  $R"   # 30/11: câu trả lời dài 75–90 nghìn ký tự, 5 phút không đủ → chờ tối đa 15 phút
  [ $RC -eq 4 ] && dung 4 "cho" "ChatGPT không phản hồi (mở chat mới rồi chạy lại)"
  [ $RC -ne 0 ] && dung 2 "cho" "hết giờ chờ kịch bản + prompt (ChatGPT có thể vẫn đang viết: bấm Chạy lại, app lấy tiếp câu trả lời đó, không gửi lại)"
  $C tra-loi "$D/chatgpt_tra_loi_1.txt" >/dev/null; $C url > "$D/chatgpt_url.txt"
  python3 tools/chatgpt_viet_ca.py phien-ghi "$K" "$(cat "$D/chatgpt_url.txt")" "$([ "$DUNG_LAI" = 1 ] && echo cu || echo moi)" 2>/dev/null
  TL="$D/chatgpt_tra_loi_1.txt"
  KQ=$(python3 tools/chatgpt_viet_ca.py nhan "$TL" "$K" "$NGAY" 2>&1); echo "  $KQ"
  KB_ID=$(echo "$KQ" | awk '/^KB_ID/{print $2}')
  kiem_ca() {   # cổng kịch bản (kb_nhanh kiem) + kiểm prompt (tach_khoi); in danh sách LỖI (rỗng = đạt)
    [ -n "$KB_ID" ] && python3 tools/kb_nhanh.py kiem "$KB_FILE" --id "$KB_ID" > "$D/kiem_cong.txt" 2>&1
    python3 tools/tach_khoi.py "$TL" "$D/prompt" > "$D/tach_khoi.txt" 2>&1
    { [ -z "$KB_ID" ] && echo "KICH_BAN: $KQ"; grep -E "LỖI|LOI:" "$D/kiem_cong.txt" 2>/dev/null | grep -v "^CÓ LỖI\|QUA_CONG" | head -8
      sed -n '/^LOI/,$p' "$D/tach_khoi.txt" | tail -n +2 | head -10; } | grep -v '^$'
  }
  sua_tai_cho() {   # 30/11: chỉ còn lỗi máy tự sửa được (từ tiếng Anh Flow hay chặn trong khối prompt; caption quá 5 hashtag)
    # → sửa tại chỗ vài giây, khỏi nhờ ChatGPT viết lại cả 9 khối (5–8 phút).
    # 01/12: chạy cả SAU lượt ChatGPT sửa (video 19/12 dừng vì ChatGPT thêm #meovat bị thiếu → thành 6 hashtag).
    [ -n "$LOI_TXT" ] && [ -z "$(echo "$LOI_TXT" | grep -v 'prompt chứa từ dễ bị Flow chặn' | grep -v 'hashtag > 5' | grep -v ' · LỖI · ')" ] || return 0
    moc "Chỉ còn lỗi máy tự sửa được → sửa tại chỗ, không nhờ ChatGPT viết lại"
    python3 tools/sua_tu_cam.py "$TL" "$K" | sed 's/^/  /'
    KQ=$(python3 tools/chatgpt_viet_ca.py nhan "$TL" "$K" "$NGAY" ${KB_ID:+--thay "$KB_ID"} 2>&1); echo "  $KQ"
    KB_ID=$(echo "$KQ" | awk '/^KB_ID/{print $2}')
    LOI_TXT="$(kiem_ca)"
  }
  LOI_TXT="$(kiem_ca)"
  sua_tai_cho
  if [ -n "$LOI_TXT" ]; then
    moc "Có lỗi → nhờ ChatGPT sửa 1 lần:"; echo "$LOI_TXT" | sed 's/^/  - /'
    $C gui-chu "Sửa các lỗi sau rồi trả lại ĐỦ 9 khối như cũ (mỗi khối 1 khung code, KICH_BAN là JSON): $(echo "$LOI_TXT" | tr '\n' ' ')" >/dev/null || dung 3 "gui-sua" "không gửi được yêu cầu sửa"
    $C cho 900 >/dev/null || dung 2 "cho-sua" "hết giờ chờ bản sửa"
    TL="$D/chatgpt_tra_loi_2.txt"; $C tra-loi "$TL" >/dev/null
    KQ=$(python3 tools/chatgpt_viet_ca.py nhan "$TL" "$K" "$NGAY" ${KB_ID:+--thay "$KB_ID"} 2>&1); echo "  $KQ"
    KB_ID=$(echo "$KQ" | awk '/^KB_ID/{print $2}')
    LOI_TXT="$(kiem_ca)"
    sua_tai_cho
    [ -n "$LOI_TXT" ] && { echo "$LOI_TXT"; xong_buoc prompt; dung 5 "cong" "kịch bản/prompt còn lỗi sau 1 lần sửa (xem kiem_cong.txt, tach_khoi.txt)"; }
  fi
  python3 tools/kb_nhanh.py chon "$KB_FILE" --ghi >/dev/null 2>&1
  moc "Kịch bản $KB_ID qua cổng: $(python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(next(k for k in d['kich_ban'] if k['id']==sys.argv[2]).get('tieu_de',''))" "$KB_FILE" "$KB_ID")"
  xong_buoc prompt
elif [ "$CHI_ANH" = 1 ]; then
  # 25/11 anh chốt: Claude viết kịch bản + 8 khối prompt trong 1 lần (prompt_goc.txt → tach_khoi → prompt/*.txt),
  # ChatGPT CHỈ tạo ảnh → bỏ hẳn lượt ChatGPT viết prompt (~1–2 phút + vòng sửa định dạng).
  [ -s "$D/prompt/anh_truoc.txt" ] && [ -s "$D/prompt/anh_sau.txt" ] || dung 5 "chi-anh" "thiếu $D/prompt/anh_truoc.txt hoặc anh_sau.txt (Claude chưa viết prompt)"
  PHIEN="$(python3 tools/chatgpt_viet_ca.py phien-lay "$K" --bat-ky 2>/dev/null)"   # vẽ lại ảnh: dùng luôn cuộc trò chuyện của kênh (prompt gửi đủ, không cần master)
  if [ -n "$PHIEN" ] && [ "$($C mo-phien "$PHIEN")" = "OK" ]; then
    moc "Vẽ ảnh trong cuộc trò chuyện cũ của kênh $K"
  else
    moc "Mở chat mới (chỉ tạo ảnh)"
    $C moi | grep -q OK || dung 3 "moi" "không thấy ô nhập ChatGPT (chưa đăng nhập hoặc giao diện đổi)"
  fi
  $C url > "$D/chatgpt_url.txt" 2>/dev/null
  xong_buoc prompt
else
python3 tools/tao_tin_nhan_chatgpt.py "$KB_FILE" "$KB_ID" "$D/chatgpt_tin1.txt" || dung 3 "tin1" "không ghép được tin nhắn"
moc "Mở chat mới"
$C moi | grep -q OK || dung 3 "moi" "không thấy ô nhập ChatGPT (chưa đăng nhập hoặc giao diện đổi)"
moc "Gửi kịch bản ($(wc -c < "$D/chatgpt_tin1.txt" | tr -d ' ') byte)"
$C gui "$D/chatgpt_tin1.txt" || dung 3 "gui" "không gửi được kịch bản"
R=$($C cho 900); RC=$?; echo "$R"
[ $RC -eq 4 ] && dung 4 "cho" "ChatGPT không phản hồi (mở chat mới rồi chạy lại)"
[ $RC -ne 0 ] && dung 2 "cho" "hết giờ chờ bộ prompt"
$C tra-loi "$D/chatgpt_tra_loi_1.txt" >/dev/null; $C url > "$D/chatgpt_url.txt"
python3 tools/tach_khoi.py "$D/chatgpt_tra_loi_1.txt" "$D/prompt" > "$D/tach_khoi.txt" 2>&1
if grep -q "^LOI" "$D/tach_khoi.txt"; then
  moc "Prompt có lỗi → nhờ ChatGPT sửa 1 lần"
  LOI_TXT="$(sed -n '/^LOI/,$p' "$D/tach_khoi.txt" | tail -n +2 | head -20)"
  $C gui-chu "Sửa các lỗi sau rồi trả lại ĐỦ 8 khối, đúng định dạng: $LOI_TXT" >/dev/null || dung 3 "gui-sua" "không gửi được yêu cầu sửa"
  $C cho 900 >/dev/null || dung 2 "cho-sua" "hết giờ chờ bản sửa"
  $C tra-loi "$D/chatgpt_tra_loi_2.txt" >/dev/null
  python3 tools/tach_khoi.py "$D/chatgpt_tra_loi_2.txt" "$D/prompt" > "$D/tach_khoi.txt" 2>&1
  grep -q "^LOI" "$D/tach_khoi.txt" && { cat "$D/tach_khoi.txt"; xong_buoc prompt; dung 5 "tach_khoi" "prompt còn lỗi sau 1 lần sửa (xem tach_khoi.txt)"; }
fi
# Tự kiểm C1/C2 theo skill (thoại nguyên văn, cảnh C1 chỉ chuẩn bị, C2 mở bằng kết quả, khoá số vật). Chỉ cảnh báo, không chặn ảnh.
python3 - "$KB_FILE" "$KB_ID" "$D/prompt" > "$D/canh_bao_prompt.txt" <<'PY'
import json, re, sys, os, unicodedata
kb = next(k for k in json.load(open(sys.argv[1]))["kich_ban"] if k["id"] == sys.argv[2])
chuan = lambda s: re.sub(r"[^\w]", "", unicodedata.normalize("NFC", s or "").lower())
N = max([2] + [i for i in range(1, 9) if kb.get(f"c{i}_thoai")])   # 26/11: 2–8 cảnh; cảnh cuối = host
for canh, dau in [("c1", ["PREPARATION SCENE", "OBJECT COUNT"])] + [(f"c{i}", ["OBJECT COUNT"]) for i in range(2, N)] + [(f"c{N}", ["START STATE", "OBJECT COUNT"])]:
    f = os.path.join(sys.argv[3], f"{canh}.txt")
    t = open(f).read() if os.path.exists(f) else ""
    if not t: print(f"{canh.upper()}: thiếu file prompt"); continue
    if chuan(kb.get(f"{canh}_thoai")) not in chuan(t): print(f"{canh.upper()}: thoại không giữ nguyên văn kịch bản")
    for m in dau:
        if m.lower() not in t.lower(): print(f"{canh.upper()}: thiếu khối {m}")
PY
xong_buoc prompt
[ -s "$D/canh_bao_prompt.txt" ] && { moc "Cảnh báo prompt (Claude xem lại trước Flow):"; sed 's/^/  - /' "$D/canh_bao_prompt.txt"; }
fi

ban_giao_anh() {   # 4) bàn giao cho Claude soi (gọi ở cuối, hoặc sau khi Nano Banana vẽ thay lúc ChatGPT hết lượt)
  tools/ghep_anh_canh.sh "$D"   # ảnh khung đầu mọi cảnh cạnh nhau (2 cảnh: TRƯỚC | SAU như cũ)
  for f in capcut caption ghim; do [ -s "$D/prompt/$f.txt" ] && cp "$D/prompt/$f.txt" "$D/$f.txt"; done
  VE_ANH="${VE_ANH:-chatgpt}" python3 - "$D" "$MAT" <<'PY'
import json, os, sys
d, mat = sys.argv[1], sys.argv[2]
p = os.path.join(d, "chatgpt_ket_qua.json")
kq = json.load(open(p)) if os.path.exists(p) else {}
kq.update({"prompt_dat": True, "anh_truoc_lan": 1, "anh_sau_lan": 1, "co_host_trong_anh_sau": bool(mat),
           "ref_mat": os.path.basename(mat) if mat else None, "chua_soi": True, "ve_anh": os.environ.get("VE_ANH", "chatgpt")})
json.dump(kq, open(p, "w"), ensure_ascii=False, indent=1)
PY
  ghi_kq true "xong$([ "$VE_ANH" = nano_banana ] && echo " (ảnh vẽ bằng Nano Banana vì ChatGPT hết lượt vẽ ảnh)"); Claude soi cap_doi.jpg (tương phản, khớp bối cảnh, host) rồi mới sang Flow"
  moc "XONG_CHATGPT: $D/cap_doi.jpg · ${MOC[*]}"
  exit 0
}

if [ "$CHI_SAU" = 1 ] && [ -s "$D/truoc.png" ]; then
  moc "Giữ ảnh TRƯỚC đã có (chỉ vẽ ảnh SAU)"
else
# ---------------- 2) ảnh TRƯỚC
moc "TẠO ẢNH TRƯỚC${TC:+ (kèm ${#TC[@]} ảnh vật dụng thật)}"
N0=$($C dem-anh | tr -d '"')
if [ "$CHI_ANH" = 1 ] || [ "$VIET_CA" = 1 ]; then
  # 25/11 (bài 30/11): chỉ gõ "TẠO ẢNH TRƯỚC" sau câu trả lời rất dài thì ChatGPT vẽ bừa (ruộng bậc thang) → luôn gửi kèm NGUYÊN VĂN khối ANH_TRUOC
  if [ ${#TC[@]} -gt 0 ]; then
    dinh_kem_vat || dung 3 "dinh-kem-vat" "không đính kèm được ảnh vật dụng"
    LUAT_CHU="Ảnh đính kèm là vật dụng THẬT dùng trong mẹo: vẽ đúng vật đó y như ảnh (dáng, màu, nắp, nhãn in sẵn). Ngoài nhãn đó không thêm chữ, logo nào."
  else
    LUAT_CHU="Không chữ, không nhãn, không logo."
  fi
  { echo "TẠO ẢNH TRƯỚC: tạo 1 ảnh DỌC 9:16 (1080×1920), giống ảnh chụp điện thoại thật, đúng NGUYÊN VĂN khối ANH_TRUOC dưới đây. $LUAT_CHU"; echo; cat "$D/prompt/anh_truoc.txt"; } > "$D/chatgpt_tin_truoc.txt"
  moc "  gửi lệnh vẽ TRƯỚC…"   # 30/11: ghi giờ từng bước nhỏ (lần 12:18 kẹt ~16 phút trước khi ChatGPT bắt đầu vẽ SAU, chưa rõ bước nào)
  $C gui "$D/chatgpt_tin_truoc.txt" >/dev/null || dung 3 "gui-truoc" "không gửi được lệnh tạo ảnh TRƯỚC"
  moc "  đã gửi lệnh vẽ TRƯỚC"
else
  $C gui-chu "TẠO ẢNH TRƯỚC (ảnh DỌC 9:16, 1080×1920)" >/dev/null || dung 3 "gui-truoc" "không gửi được lệnh TẠO ẢNH TRƯỚC"
fi
R=$($C cho-anh "${N0:-0}" 300); RC=$?; echo "  $R"; het_luot $RC anh
if [ $RC -eq 4 ] || [ $RC -eq 6 ]; then   # 26/11: lượt vẽ lỗi phía ChatGPT ("công cụ nhận nhầm…") → gửi lại lệnh vẽ 1 lần
  moc "Vẽ ảnh TRƯỚC lỗi → gửi lại lệnh vẽ (1 lần)"
  N0=$($C dem-anh | tr -d '"')
  $C gui-chu "TẠO ẢNH TRƯỚC: tạo 1 ảnh MỚI hoàn toàn (không chỉnh sửa ảnh nào), ảnh DỌC 9:16, đúng NGUYÊN VĂN khối ANH_TRUOC ở tin nhắn trên. ${LUAT_CHU:-Không chữ, không nhãn, không logo.}" >/dev/null || dung 3 "gui-truoc-2" "không gửi lại được lệnh tạo ảnh TRƯỚC"
  R=$($C cho-anh "${N0:-0}" 300); RC=$?; echo "  $R"; het_luot $RC anh
fi
[ $RC -eq 4 ] || [ $RC -eq 6 ] && { xong_buoc anh_truoc; dung 4 "cho-anh-truoc" "ChatGPT không vẽ được ảnh TRƯỚC sau 2 lần (${R})"; }
[ $RC -ne 0 ] && { xong_buoc anh_truoc; dung 2 "cho-anh-truoc" "hết giờ chờ ảnh TRƯỚC"; }
$C tai-anh "$D/truoc.png" | sed 's/^/  /' || dung 3 "tai-truoc" "không tải được ảnh TRƯỚC"
la_khoc_doc "$D/truoc.png" || sua_khoc "TRƯỚC" "$D/truoc.png" || dung 2 "sua-khoc-truoc" "ảnh TRƯỚC sai khổ, nhờ sửa không được"
xong_buoc anh_truoc
fi

# ---------------- 2b) ảnh khung đầu cảnh giữa (kênh > 2 cảnh, 26/11): sửa chính ảnh TRƯỚC theo khối ANH_Ck, chỉ có tay
for PK in "$D"/prompt/anh_c[0-9]*.txt; do
  [[ "$(basename "$PK")" =~ ^anh_c[0-9]+\.txt$ ]] || continue   # bỏ bản phụ (anh_c2_lan2.txt…)
  kc=$(basename "$PK" .txt | sed 's/anh_c//')
  [ "$CHI_SAU" = 1 ] && [ -s "$D/canh_$kc.png" ] && continue   # --chi-sau: giữ ảnh cảnh giữa đã có
  moc "TẠO ẢNH CẢNH $kc (sửa từ ảnh TRƯỚC)"
  $C tai-anh-len "$D/truoc.png" >/dev/null || dung 3 "dinh-kem" "không đính kèm được truoc.png"
  { echo "TẠO ẢNH CẢNH $kc. Ảnh đính kèm là ảnh TRƯỚC. Sửa CHÍNH ảnh này theo khối ANH_C$kc dưới đây: giữ nguyên góc máy, khung hình, nền và các vật; chỉ đổi trạng thái vật đúng bước của cảnh $kc và tay đang làm bước đó. Chỉ có 2 tay, không đầu, không mặt. Ảnh DỌC 9:16, không chữ."; echo; cat "$PK"; } > "$D/chatgpt_tin_canh_$kc.txt"
  N0=$($C dem-anh | tr -d '"')
  $C gui "$D/chatgpt_tin_canh_$kc.txt" >/dev/null || dung 3 "gui-canh" "không gửi được lệnh tạo ảnh cảnh $kc"
  R=$($C cho-anh "${N0:-0}" 360); RC=$?; echo "  $R"; het_luot $RC anh
  if [ $RC -eq 4 ] || [ $RC -eq 6 ]; then
    moc "Vẽ ảnh cảnh $kc lỗi → gửi lại lệnh vẽ (1 lần)"
    N0=$($C dem-anh | tr -d '"')
    $C gui-chu "TẠO ẢNH CẢNH $kc: sửa CHÍNH ảnh TRƯỚC (ảnh đính kèm ở tin nhắn trên) theo đúng khối ANH_C$kc ở tin nhắn trên. Ảnh DỌC 9:16." >/dev/null || dung 3 "gui-canh-2" "không gửi lại được lệnh tạo ảnh cảnh $kc"
    R=$($C cho-anh "${N0:-0}" 360); RC=$?; echo "  $R"; het_luot $RC anh
  fi
  [ $RC -eq 0 ] || dung 4 "cho-anh-canh" "ChatGPT không vẽ được ảnh cảnh $kc (${R})"
  $C tai-anh "$D/canh_$kc.png" | sed 's/^/  /' || dung 3 "tai-canh" "không tải được ảnh cảnh $kc"
  la_khoc_doc "$D/canh_$kc.png" || sua_khoc "CẢNH $kc" "$D/canh_$kc.png" || dung 2 "sua-khoc-canh" "ảnh cảnh $kc sai khổ, nhờ sửa không được"
done

# ---------------- 3) ảnh SAU (sửa từ chính ảnh TRƯỚC, đính kèm mặt chuẩn host)
moc "TẠO ẢNH SAU (đính kèm truoc.png${MAT:+ + $(basename "$MAT")})"
moc "  đính kèm truoc.png…"
$C tai-anh-len "$D/truoc.png" >/dev/null || dung 3 "dinh-kem" "không đính kèm được truoc.png"
moc "  đã đính kèm truoc.png"
if [ -n "$MAT" ] && [ -s "$MAT" ]; then
  cp "$MAT" "$D/" 2>/dev/null
  $C tai-anh-len "$MAT" >/dev/null || dung 3 "dinh-kem" "không đính kèm được ảnh mặt chuẩn"
  moc "  đã đính kèm ảnh mặt chuẩn"
  MO_DAU="TẠO ẢNH SAU. Ảnh thứ nhất đính kèm là ảnh TRƯỚC vừa tạo. Ảnh thứ hai là mặt chuẩn của host (nhân vật hư cấu, không phải người thật): mặt, tóc, dấu hiệu nhận diện, dáng phải ĐÚNG như người trong ảnh thứ hai. Sửa CHÍNH ảnh thứ nhất theo khối ANH_SAU dưới đây, giữ nguyên góc máy, khung hình, nền và các vật. Host mang dép, KHÔNG để lộ bàn chân trần; bột trắng (đường, muối, bột…) nếu có thì đựng trong hũ có nắp, không để hở trên đĩa."   # 30/11: chân trần + đĩa bột trắng để hở = Flow chặn chính sách
else
  MO_DAU="TẠO ẢNH SAU. Ảnh đính kèm là ảnh TRƯỚC vừa tạo. Sửa CHÍNH ảnh này theo khối ANH_SAU dưới đây, giữ nguyên góc máy, khung hình, nền và các vật. Host mang dép, KHÔNG để lộ bàn chân trần; bột trắng (đường, muối, bột…) nếu có thì đựng trong hũ có nắp, không để hở trên đĩa."
fi
MAU="$(cat "$D/mau_ao.txt" 2>/dev/null)"
KIEU="$(python3 tools/chatgpt_viet_ca.py kieu-ao "$K" 2>/dev/null | cut -d'|' -f1)"
[ -n "$MAU" ] && MO_DAU="$MO_DAU Host mặc ${KIEU:-áo thun trơn cổ tròn} MÀU ${MAU%%|*} (${MAU#*|}), cotton thường, hơi cũ, bạc màu nhẹ, $(python3 tools/ngon_ngu.py "$K" ao_nha_vn 2>/dev/null || echo "kiểu người quê miền Tây mặc ở nhà"); KHÔNG giữ màu áo của người trong ảnh mặt chuẩn."
{ echo "$MO_DAU"; echo; cat "$D/prompt/anh_sau.txt"; } > "$D/chatgpt_tin_sau.txt"
N0=$($C dem-anh | tr -d '"')
moc "  gửi lệnh vẽ SAU…"
$C gui "$D/chatgpt_tin_sau.txt" >/dev/null || dung 3 "gui-sau" "không gửi được lệnh TẠO ẢNH SAU"
moc "  đã gửi lệnh vẽ SAU"
R=$($C cho-anh "${N0:-0}" 360); RC=$?; echo "  $R"; het_luot $RC anh
if [ $RC -eq 4 ] || [ $RC -eq 6 ]; then   # lượt vẽ lỗi → gửi lại lệnh vẽ 1 lần (ảnh đính kèm vẫn ở tin nhắn trên)
  moc "Vẽ ảnh SAU lỗi → gửi lại lệnh vẽ (1 lần)"
  N0=$($C dem-anh | tr -d '"')
  $C gui-chu "TẠO ẢNH SAU: sửa CHÍNH ảnh TRƯỚC (ảnh thứ nhất đính kèm ở tin nhắn trên) theo đúng khối ANH_SAU ở tin nhắn trên, mặt host đúng ảnh thứ hai, giữ nguyên góc máy, khung hình, nền và các vật. Ảnh DỌC 9:16.${MAU:+ Áo thun trơn màu ${MAU%%|*}.}" >/dev/null || dung 3 "gui-sau-2" "không gửi lại được lệnh tạo ảnh SAU"
  R=$($C cho-anh "${N0:-0}" 360); RC=$?; echo "  $R"; het_luot $RC anh
fi
[ $RC -eq 4 ] || [ $RC -eq 6 ] && { xong_buoc anh_sau; dung 4 "cho-anh-sau" "ChatGPT không vẽ được ảnh SAU sau 2 lần (${R})"; }
[ $RC -ne 0 ] && { xong_buoc anh_sau; dung 2 "cho-anh-sau" "hết giờ chờ ảnh SAU"; }
$C tai-anh "$D/sau.png" | sed 's/^/  /' || dung 3 "tai-sau" "không tải được ảnh SAU"
la_khoc_doc "$D/sau.png" || sua_khoc "SAU" "$D/sau.png" || dung 2 "sua-khoc-sau" "ảnh SAU sai khổ, nhờ sửa không được"
xong_buoc anh_sau

ban_giao_anh
