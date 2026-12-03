#!/bin/bash
# Điều khiển Google Flow (kiểm chứng 23–24/11/2026) qua Chrome agent hồ sơ "LÀM VIDEO FLOW" (CDP 9222).
# Dùng:
#   tools/flow.sh mo <project_url>                          # mở dự án Flow của kênh
#   tools/flow.sh tai-len <file>...                         # tải ảnh lên dự án (đặt tên riêng theo mã bài để không trùng)
#   tools/flow.sh tao-thang <tên_ảnh_trong_flow> <prompt.txt> [--thu]
#                                                           # CÁCH CHÍNH (anh chốt 24/11): TẮT tác nhân, tạo trực tiếp ĐÚNG 1 video 8 giây
#                                                           # Video · Khung hình · 9:16 · 720p · 8 giây · x1 · mô hình $FLOW_MO_HINH, ảnh làm khung "Bắt đầu".
#                                                           # Kiểm đủ cài đặt + giá ≤ FLOW_GIA_TOI_DA rồi mới bấm gửi.
#                                                           # --thu: đặt xong mọi thứ, báo giá, rồi XOÁ câu lệnh, không gửi (không tốn tín dụng)
#   tools/flow.sh ds-video                                  # liệt kê tên ô video đã xong (mới nhất trước)
#   tools/flow.sh tren "<regex tên ảnh mốc>"                # trạng thái ô video NẰM TRÊN ảnh mốc (X xong, D đang, H hỏng), mới nhất trước
#   tools/flow.sh cho <N> "<regex ảnh mốc>" <số_ô_cũ> [giây] # chờ N video mới (trên mốc) xong, in "#k" để tải; mã 6 = có cảnh hỏng, 2 = hết giờ
#   tools/flow.sh tai-ve <#k | tên_ô> <out.mp4>             # tải bản 720p gốc (#k = video xong thứ k, 0 = mới nhất)
#   (cũ, qua tác nhân, đắt hơn) tools/flow.sh cai-dat [mô hình] · tools/flow.sh tao <tên_ảnh> <prompt.txt> [--thu]
# Biến môi trường: FLOW_MO_HINH (mặc định "Omni 1.2 Flash"; flow-lam-canh.sh lấy từ config flow_mo_hinh), FLOW_GIA_TOI_DA (mặc định 30 tín dụng/cảnh; tác nhân + Quality cần 100),
#   FLOW_DONG_Y=1 cho phép tự bấm "Tôi đồng ý" ở hộp "Quyền sử dụng hình ảnh này" (mặc định: dừng, hỏi anh).
set -e
PORT="${FLOW_CDP:-9222}"
AB="agent-browser --cdp $PORT --session flow"   # phiên riêng: giữ tab Flow, không chuyển tab (chuyển tab làm cửa sổ nhảy lên, 25/11)
GIA_TOI_DA="${FLOW_GIA_TOI_DA:-30}"
MO_HINH="${FLOW_MO_HINH:-Omni 1.2 Flash}"
cmd="$1"; shift || true

chon_tab_flow() {
  local L t; L=$($AB tab list 2>/dev/null)
  echo "$L" | grep -q "^→.*flow.google.com" && return 0
  t=$(echo "$L" | grep -m1 "flow.google.com" | sed -E 's/.*\[(t[0-9]+)\].*/\1/')
  if [ -n "$t" ]; then $AB tab "$t" >/dev/null 2>&1; else $AB tab new "https://flow.google.com" >/dev/null 2>&1; sleep 4; fi
}
js() { $AB eval "$1" 2>/dev/null | python3 -c "import sys,json; s=sys.stdin.read().strip()
try: s=json.loads(s)
except Exception: pass
print(s)"; }
giu_focus() { # Flow chỉ gửi lệnh khi trang "đang focus"; cửa sổ Chrome agent luôn bị che → bật giả lập focus (chạy nền)
  # 25/11: chỉ tính bộ giữ focus của FLOW (bộ của ChatGPT "… chatgpt.com" chạy song song từng làm Flow tưởng đã có, bỏ qua)
  pgrep -f "cdp-giu-focus.mjs [0-9]* flow.google.com" >/dev/null 2>&1 && return 0
  FLOW_CDP="$PORT" nohup node "$(dirname "$0")/cdp-giu-focus.mjs" "${FLOW_GIU_FOCUS_GIAY:-1800}" flow.google.com >/dev/null 2>&1 &
  sleep 1.5
}
xong_hieu_ung() { # Cửa sổ Chrome bị che/thu nhỏ → trang "ẩn" → hiệu ứng (bảng trượt, màn tải mờ dần) đứng hình giữa chừng,
  # toạ độ phần tử lệch khỏi chỗ hiện trên màn hình và mọi cú bấm đều trượt. Ép mọi hiệu ứng kết thúc ngay.
  js '(()=>{document.getAnimations().forEach(a=>{try{a.finish()}catch(e){}}); return 1})()' >/dev/null
}
ref_cua() { # ref của phần tử đầu tiên/cuối cùng khớp mẫu trong snapshot -i: ref_cua "<mẫu grep>" [last]
  xong_hieu_ung
  local L; L=$($AB snapshot -i 2>/dev/null | grep -F "$1" | grep -v "disabled")
  [ "$2" = "last" ] && L=$(echo "$L" | tail -1) || L=$(echo "$L" | head -1)
  echo "$L" | sed -nE 's/.*ref=(e[0-9]+).*/\1/p'
}
bam_toa_do() { # bấm chuột thật (CDP mouse move/down/up) vào giữa phần tử: bam_toa_do "<biểu thức JS trả về phần tử>"
  xong_hieu_ung
  local P; P=$(js "(()=>{const b=($1); if(!b) return ''; b.scrollIntoView({block:'nearest'}); const r=b.getBoundingClientRect(); if(r.width<1||r.height<1||r.x<0||r.y<0||r.right>innerWidth||r.bottom>innerHeight) return ''; return Math.round(r.x+r.width/2)+' '+Math.round(r.y+r.height/2)})()")
  [ -n "$P" ] || { echo "KHONG_THAY"; return 0; }
  read -r X Y <<< "$P"; $AB mouse move "$X" "$Y" >/dev/null; sleep 0.3; $AB mouse down >/dev/null; $AB mouse up >/dev/null
  echo "OK"
}
bam_nut() { # bấm theo TOẠ ĐỘ nút có aria-label hoặc chữ đúng bằng $1 (chỉ nút đang hiện trong khung nhìn)
  bam_toa_do "[...document.querySelectorAll('button')].filter(b=>((b.getAttribute('aria-label')||'').trim()==='$1'||b.innerText.trim()==='$1')&&!b.disabled).find(b=>{const r=b.getBoundingClientRect(); return r.width>0&&r.height>0&&r.right>0&&r.x<innerWidth})"
}
bam_radio() { # chọn 1 nút radio trong bảng cài đặt tạo trực tiếp theo nhãn ("Video", "Khung hình", "9:16", "720p", "x1"), bấm toạ độ
  local SEL="[...document.querySelectorAll('[role=radio]')].find(r=>{const t=r.innerText.replace(/\\s+/g,' ').trim(); return t==='$1'||t.endsWith(' $1')})"
  local S; S=$(js "(()=>{const r=$SEL; return r?r.getAttribute('aria-checked'):'none'})()")
  [ "$S" = "true" ] || [ "$S" = "none" ] && return 0
  bam_toa_do "$SEL" >/dev/null; sleep 0.5
}
len_dau() { # lưới ô của Flow là danh sách CUỘN ẢO (cdk-virtual-scroll): chỉ ô gần khung nhìn mới có trong DOM → cuộn lên đầu (ô mới nhất)
  js '(()=>{document.querySelectorAll(".cdk-virtual-scrollable,cdk-virtual-scroll-viewport").forEach(e=>{e.scrollTop=0}); return 1})()' >/dev/null; sleep 0.6
}
bam_o() { # bấm vào giữa 1 ô [role=group] theo aria-label (ô ảnh/video trong lưới)
  xong_hieu_ung
  local P; P=$(js "(()=>{const g=$( [ "$1" = "__DATA_TAI_VE__" ] && echo "document.querySelector('[data-tai-ve]')" || echo "[...document.querySelectorAll('[role=group]')].find(g=>(g.getAttribute('aria-label')||'')===$(python3 -c 'import json,sys;print(json.dumps(sys.argv[1]))' "$1"))" ); if(!g) return ''; g.scrollIntoView({block:'center'}); const r=g.getBoundingClientRect(); return Math.round(r.x+r.width/2)+' '+Math.round(r.y+r.height/2)})()")
  [ -n "$P" ] || return 1
  read -r X Y <<< "$P"; $AB mouse move "$X" "$Y" >/dev/null; sleep 0.8; $AB mouse down >/dev/null; $AB mouse up >/dev/null
}
cho_tai_xong() { # màn che "flow-loading-page" mờ dần bằng hiệu ứng CSS; khi cửa sổ Chrome bị app khác che (document.hidden)
  # hiệu ứng không chạy xong nên màn che nằm mãi, chặn mọi cú bấm → trang đã tải xong (có ô "Bạn muốn tạo gì?") thì gỡ nó.
  for i in $(seq 1 20); do
    xong_hieu_ung
    [ "$(js '!!document.querySelector("flow-loading-page")')" = "True" ] || return 0
    if [ "$i" -ge 4 ] && [ "$(js "$JS_CO_O_SOAN")" = "True" ]; then
      js '(()=>{document.querySelectorAll("flow-loading-page").forEach(e=>e.remove()); return 1})()' >/dev/null; return 0
    fi
    sleep 0.5
  done
}
bam_bang_cai_dat_ve_chat() { # bảng tác nhân đang ở trang cài đặt → bấm "Quay lại" tới khi về khung chat
  for i in 1 2 3; do
    [ "$(js "$JS_CO_O_SOAN")" = "True" ] && return 0
    bam_nut "Quay lại" >/dev/null 2>&1 || true; sleep 0.8
  done
}
# Ô soạn: tác nhân bật = "Bạn muốn tạo gì?" / "Mô tả mục tiêu của bạn" (bảng bên: "Tiếp theo là gì?");
#   tác nhân tắt (tạo trực tiếp) = "Bạn muốn tạo những gì?"
JS_CO_O_SOAN='!![...document.querySelectorAll("[contenteditable=true],textarea")].find(e=>/Bạn muốn tạo (những )?gì|Tiếp theo là gì|Mô tả mục tiêu/.test(e.getAttribute("aria-label")||""))'
JS_O_TRUC_TIEP='[...document.querySelectorAll("[contenteditable=true],textarea")].find(e=>(e.getAttribute("aria-label")||"").includes("Bạn muốn tạo những gì"))'
# Ô video đã xong (mới nhất trước), in tên ô. KHÔNG có mã cố định nào trong ô: tên hay trùng/đổi, đường dẫn ảnh thu nhỏ
# là link có chữ ký Flow cấp lại theo thời gian (24/11 đã nhận nhầm video cũ vì dựa vào nó) → nhận video mới bằng MỐC (xem tren).
JS_DS_VIDEO='[...document.querySelectorAll("[role=group]")].filter(g=>{const n=g.getAttribute("aria-label")||""; return n && !/^Thư viện/.test(n) && !/\.(png|jpe?g|webp|gif|heic|heif)$/i.test(n) && /play_circle/.test(g.innerText) && !/\d+%/.test(g.innerText)}).map(g=>(g.getAttribute("aria-label")||"").replace(/\s+/g," ").slice(0,60)).join("\n")'
# Trạng thái các ô VIDEO nằm phía TRÊN ô mốc (ô ảnh đầu tiên có tên khớp regex), mới nhất trước: X = xong, D = đang/chưa có hình, H = hỏng.
# Flow luôn xếp ô mới lên đầu lưới, ảnh của bài được tải lên ngay trước khi gửi → ô video trên mốc = video của lượt này.
js_tren() { # js_tren "<regex tên ô mốc>" → "XD" | KHONG_THAY_MOC ; gọi len_dau trước
  local RE; RE=$(python3 -c 'import json,sys;print(json.dumps(sys.argv[1]))' "$1")
  js "(()=>{const re=new RegExp($RE); const gs=[...document.querySelectorAll('[role=group]')]; const i=gs.findIndex(g=>re.test(g.getAttribute('aria-label')||'')); if(i<0) return 'KHONG_THAY_MOC'; return gs.slice(0,i).filter(g=>{const n=g.getAttribute('aria-label')||''; return n && !/^Thư viện/.test(n) && !/\\.(png|jpe?g|webp|gif|heic|heif)\$/i.test(n)}).map(g=>{const t=g.innerText; return /Không thành công|Failed/.test(t)?'H':((/\\d+%/.test(t)||!/play_circle/.test(t))?'D':'X')}).join('')||'-'})()"
}
# Ô báo "Không thành công" trong phần lưới đang hiện → "tên :: lời báo"
JS_DS_HONG='[...document.querySelectorAll("[role=group]")].filter(g=>/Không thành công|Failed/.test(g.innerText)).map(g=>(g.getAttribute("aria-label")||"?").replace(/\s+/g," ").slice(0,60)+" :: "+g.innerText.replace(/\s+/g," ").replace(/^warning /,"").slice(0,160)).join("\n")'

JS_THIEU_TD='!![...document.querySelectorAll("button")].find(b=>(b.getAttribute("aria-label")||"")==="Cảnh báo về việc không đủ tín dụng"&&b.offsetWidth>0)'   # 27/11: Flow thay nút gửi bằng nút cảnh báo này khi thiếu tín dụng
case "$cmd" in
  mo)
    chon_tab_flow; giu_focus
    # 01/12: tài khoản Google để giao diện tiếng Anh thì nhãn nút Flow là tiếng Anh, mọi lệnh bấm (tìm nút theo nhãn tiếng Việt) hỏng
    # → luôn mở kèm ?hl=vi (chỉ đổi ngôn ngữ trang đang mở, không đổi cài đặt tài khoản)
    U="$1"; case "$U" in *hl=*) ;; *\?*) U="$U&hl=vi" ;; *) U="$U?hl=vi" ;; esac
    $AB open "$U" >/dev/null; $AB wait 3000 >/dev/null; cho_tai_xong
    ok=$(js "$JS_CO_O_SOAN")
    [ "$ok" = "True" ] || [ "$ok" = "true" ] || { echo "KHONG_VAO_DUOC_DU_AN (chưa đăng nhập hoặc giao diện đổi)"; exit 3; }
    echo "OK $(js 'document.title')"
    ;;

  cai-dat)
    chon_tab_flow; giu_focus
    MH="${1:-$MO_HINH}"
    bam_nut "Cài đặt tác nhân" >/dev/null; sleep 1.2
    cur=$(js '(()=>{const b=[...document.querySelectorAll("button")].find(b=>/Chế độ mặc định cho video/.test(b.getAttribute("aria-label")||b.innerText)); return b?(b.getAttribute("aria-label")||b.innerText):""})()')
    if echo "$cur" | grep -q "$MH, 9:16, 1 kết quả"; then echo "DA_DUNG: $MH, 9:16, 1 kết quả"; bam_nut "Quay lại" >/dev/null 2>&1 || true; exit 0; fi
    bam_toa_do "[...document.querySelectorAll('button')].find(b=>/Chế độ mặc định cho video/.test(b.getAttribute('aria-label')||b.innerText))" >/dev/null; sleep 1.2
    bam_toa_do "[...document.querySelectorAll('label')].find(e=>e.innerText.replace(/radio_button_\\w+/,'').trim().startsWith('$MH'))" >/dev/null; sleep 0.5
    for v in "9:16" "x1"; do R=$(ref_cua "radio \"$v\""); [ -n "$R" ] && $AB click @"$R" >/dev/null 2>&1 || true; sleep 0.4; done
    bam_nut "Quay lại" >/dev/null; sleep 0.8
    cur=$(js '(()=>{const b=[...document.querySelectorAll("button")].find(b=>/Chế độ mặc định cho video/.test(b.getAttribute("aria-label")||b.innerText)); return b?(b.getAttribute("aria-label")||b.innerText):""})()')
    bam_nut "Quay lại" >/dev/null 2>&1 || true
    echo "$cur" | grep -q "$MH, 9:16, 1 kết quả" && echo "DA_DAT: $MH, 9:16, 1 kết quả" || { echo "LOI_CAI_DAT: $cur"; exit 3; }
    ;;

  tai-len)
    chon_tab_flow; giu_focus
    FILES=(); for f in "$@"; do FILES+=("$(python3 -c 'import os,sys;print(os.path.abspath(sys.argv[1]))' "$f")"); done
    cho_tai_xong
    co=$(js '!!document.querySelector("input[type=file][name=Filedata]")')
    if [ "$co" != "True" ]; then
      # Ô file ẩn chỉ xuất hiện khi mở menu "+" rồi RÊ CHUỘT vào "Tải lên" (không bấm: bấm sẽ mở hộp chọn file của máy)
      bam_nut "Trình đơn thêm nội dung nghe nhìn" >/dev/null; sleep 1.2
      M=$(ref_cua 'menuitem "Tải lên"')   # chữ thật là "upload\nTải lên" (tên icon đứng trước) → tìm theo snapshot
      [ -n "$M" ] && { $AB hover @"$M" >/dev/null; sleep 1.2; }
      co=$(js '!!document.querySelector("input[type=file][name=Filedata]")')
      [ "$co" = "True" ] || { $AB press Escape >/dev/null; echo "KHONG_THAY_O_TAI_FILE (menu + > Tải lên)"; exit 3; }
    fi
    # Tải lên KHI MENU CÒN MỞ: bấm Esc đóng menu thì ô file biến mất theo
    $AB upload 'input[type=file][name=Filedata]' "${FILES[@]}" >/dev/null
    sleep 1; $AB press Escape >/dev/null 2>&1 || true
    for i in $(seq 1 40); do
      sleep 2
      if [ "$(js '!![...document.querySelectorAll("button")].find(b=>b.innerText.trim()==="Tôi đồng ý")')" = "True" ]; then
        if [ "$FLOW_DONG_Y" = "1" ]; then bam_nut "Tôi đồng ý" >/dev/null; echo "DA_BAM_DONG_Y (FLOW_DONG_Y=1)";
        else echo "CAN_ANH_DONG_Y: Flow hiện hộp 'Quyền sử dụng hình ảnh này'. Hỏi anh, rồi chạy lại với FLOW_DONG_Y=1"; exit 4; fi
      fi
      xong=1
      for f in "${FILES[@]}"; do
        n=$(basename "$f")
        s=$(js "(()=>{const g=[...document.querySelectorAll('[role=group]')].find(g=>g.getAttribute('aria-label')==='$n'); return !g?'CHUA':(/\\d+%/.test(g.innerText)?'DANG':'XONG')})()")
        [ "$s" = "XONG" ] || xong=0
      done
      [ $xong = 1 ] && { echo "DA_TAI_LEN ${#FILES[@]} file"; exit 0; }
    done
    echo "HET_GIO_TAI_LEN"; exit 2
    ;;

  tao)
    chon_tab_flow; giu_focus
    TEN="$1"; PF="$2"; THU="$3"
    [ -s "$PF" ] || { echo "LOI: không thấy prompt $PF"; exit 1; }
    cho_tai_xong; bam_bang_cai_dat_ve_chat
    bam_nut "Xoá câu lệnh" >/dev/null 2>&1 || true   # bỏ thành phần/câu lệnh còn sót từ lần trước
    bam_nut "Thêm thành phần vào ô nhập câu lệnh" >/dev/null; sleep 1.2
    # Bấm vào dòng trong danh sách KHÔNG chọn được (chỉ tô sáng khi rê chuột; nút "Thêm" lấy mục đang xem trước,
    # mặc định là mục mới nhất, thường là video) → gõ tên vào ô tìm kiếm để danh sách chỉ còn đúng ảnh cần.
    S=$(ref_cua 'textbox "Tìm kiếm thành phần"'); [ -n "$S" ] || { echo "KHONG_THAY_O_TIM_THANH_PHAN"; exit 3; }
    $AB click @"$S" >/dev/null; $AB keyboard inserttext "$TEN" >/dev/null
    for i in $(seq 1 10); do
      sleep 0.8
      DS=$(js '[...new Set([...document.querySelectorAll("[role=option]")].map(o=>o.innerText.replace(/\s+/g," ").trim()))].join("|")')  # bỏ trùng (chạy lại cùng bài → ảnh trùng tên)
      [ "$DS" = "$TEN Hình ảnh" ] && break
    done
    [ "$DS" = "$TEN Hình ảnh" ] || { $AB press Escape >/dev/null; echo "KHONG_LOC_DUOC_ANH $TEN (danh sách: $DS)"; exit 3; }
    [ "$(bam_nut 'Thêm vào câu lệnh')" = "OK" ] || { echo "KHONG_THAY_NUT 'Thêm vào câu lệnh'"; exit 3; }
    sleep 1.5
    # Kiểm: ảnh đính kèm phải trùng ảnh của ô cùng tên trong lưới
    KHOP=$(js "(()=>{const c=document.querySelector('button[aria-label=\"Thành phần\"] img'); const g=[...document.querySelectorAll('[role=group]')].find(g=>g.getAttribute('aria-label')==='$TEN'); const gi=g&&g.querySelector('img'); if(!c) return 'KHONG_CO_ANH_DINH_KEM'; if(!gi) return 'KHONG_THAY_O_LUOI'; const k=s=>(s||'').split('/').pop().split('=')[0]; return k(c.src)===k(gi.src)?'KHOP':'LECH'})()")
    [ "$KHOP" = "KHOP" ] || { bam_nut "Xoá câu lệnh" >/dev/null 2>&1; echo "LOI_DINH_KEM: $KHOP"; exit 3; }
    T=$(ref_cua 'textbox "Bạn muốn tạo gì?"' last); $AB click @"$T" >/dev/null
    LOI_DAN="Tạo 1 video 8 giây, khung dọc 9:16, mô hình $MO_HINH, 1 kết quả. Dùng ảnh $TEN đã đính kèm làm KHUNG BẮT ĐẦU (start frame, chế độ khung hình thành video), không đặt khung kết thúc. Dùng NGUYÊN VĂN prompt dưới đây làm prompt video, không viết lại, không dịch, không rút gọn, giữ nguyên câu thoại tiếng Việt:"
    [ "$FLOW_KHONG_LOI_DAN" = "1" ] && LOI_DAN=""   # dùng khi chỉ hỏi tác nhân (không tạo video)
    $AB keyboard inserttext "$LOI_DAN

$(cat "$PF")" >/dev/null
    sleep 0.8
    B0=$(js '(document.body.innerText.match(/chi phí là \d+ tín dụng/g)||[]).length')
    # Gửi: bấm TOẠ ĐỘ nút mũi tên "Bắt đầu tạo"; còn chữ trong ô soạn thì dự phòng bằng phím Enter
    bam_nut "Bắt đầu tạo" >/dev/null; GUI_BANG="nút gửi (toạ độ)"
    sleep 2
    con_chu() { js '(()=>{const t=[...document.querySelectorAll("[contenteditable=true],textarea")].find(e=>(e.getAttribute("aria-label")||"").includes("Bạn muốn tạo gì")); return t?(t.innerText||t.value||"").trim().length:-1})()'; }
    if [ "$(con_chu)" -ge 50 ] 2>/dev/null; then
      js '(()=>{const t=[...document.querySelectorAll("[contenteditable=true],textarea")].find(e=>(e.getAttribute("aria-label")||"").includes("Bạn muốn tạo gì")); t.focus(); const r=document.createRange(); r.selectNodeContents(t); r.collapse(false); const s=getSelection(); s.removeAllRanges(); s.addRange(r); return 1})()' >/dev/null
      $AB press Enter >/dev/null; sleep 2; GUI_BANG="phím Enter (dự phòng)"
    fi
    CON=$(js '(()=>{const t=[...document.querySelectorAll("[contenteditable=true],textarea")].find(e=>(e.getAttribute("aria-label")||"").includes("Bạn muốn tạo gì")); return t?(t.innerText||t.value||"").trim().length:-1})()')
    [ "${CON:-0}" -ge 50 ] && [ "$(js "$JS_THIEU_TD")" = "true" ] && { echo "KHONG_DU_TIN_DUNG: Flow không đủ tín dụng. Chưa gửi."; exit 7; }
    [ "${CON:-0}" -lt 50 ] || { echo "CHUA_GUI_DUOC: lệnh vẫn nằm trong ô soạn"; exit 3; }
    GIA=""
    for i in $(seq 1 60); do
      sleep 2
      B=$(js '(document.body.innerText.match(/chi phí là \d+ tín dụng/g)||[]).length')
      if [ "${B:-0}" -gt "${B0:-0}" ] && [ -n "$(ref_cua 'radio "Phê duyệt"' last)" ]; then
        GIA=$(js '(()=>{const m=document.body.innerText.match(/chi phí là (\d+) tín dụng/g); return m[m.length-1].match(/\d+/)[0]})()'); break
      fi
    done
    [ -n "$GIA" ] || { echo "KHONG_THAY_BAO_GIA (tác nhân chưa hỏi xác nhận sau 120s)"; exit 2; }
    if [ "$THU" = "--thu" ] || [ "$GIA" -gt "$GIA_TOI_DA" ]; then
      $AB click @"$(ref_cua 'radio "Từ chối"' last)" >/dev/null
      [ "$THU" = "--thu" ] && { echo "THU_XONG: gửi bằng $GUI_BANG, báo giá $GIA tín dụng, đã bấm Từ chối (không tốn tín dụng)"; exit 0; }
      echo "QUA_GIA: $GIA > $GIA_TOI_DA tín dụng, đã từ chối"; exit 5
    fi
    D0=$(js '(document.body.innerText.match(/đã bắt đầu/g)||[]).length')
    $AB click @"$(ref_cua 'radio "Phê duyệt"' last)" >/dev/null
    for i in $(seq 1 30); do
      sleep 2
      D1=$(js '(document.body.innerText.match(/đã bắt đầu/g)||[]).length')
      [ "${D1:-0}" -gt "${D0:-0}" ] && { echo "DA_GUI $TEN ($GIA tín dụng, gửi bằng $GUI_BANG)"; exit 0; }
    done
    echo "DA_DUYET_NHUNG_CHUA_THAY_BAT_DAU $TEN ($GIA tín dụng)"; exit 2
    ;;

  ve-anh)
    # 26/11: vẽ 1 ảnh bằng Nano Banana trong Flow (chế độ Hình ảnh, 0 tín dụng). 27/11: chỉ dùng khi ChatGPT hết lượt vẽ ảnh (Cài đặt → Flow), tools/ve-anh-nano.sh gọi.
    # Dùng: flow.sh ve-anh <prompt.txt> <file_ra.png> [tên ảnh tham chiếu có trong dự án …]
    # Mô hình / cấp độ tư duy: biến NANO_MO_HINH (mặc định "Nano Banana 2.1"), NANO_TU_DUY (Thấp | Trung bình | Cao, mặc định Cao)
    chon_tab_flow; giu_focus
    PF="$1"; RA="$2"; shift 2
    [ -s "$PF" ] || { echo "LOI: không thấy prompt $PF"; exit 1; }
    NMH="${NANO_MO_HINH:-Nano Banana 2.1}"; NTD="${NANO_TU_DUY:-Cao}"
    cho_tai_xong
    for i in 1 2 3; do
      [ "$(js '(()=>{const b=[...document.querySelectorAll("button")].find(b=>(b.getAttribute("aria-label")||"")==="Tác nhân Flow"); return b?b.getAttribute("aria-pressed"):"none"})()')" = "true" ] || break
      bam_nut "Tác nhân Flow" >/dev/null; sleep 1.5
    done
    [ "$(js "!!$JS_O_TRUC_TIEP")" = "True" ] || { echo "KHONG_TAT_DUOC_TAC_NHAN (không thấy ô 'Bạn muốn tạo những gì?')"; exit 3; }
    bam_nut "Xoá câu lệnh" >/dev/null 2>&1 || true; sleep 0.8
    bam_nut "Điều kiện kích hoạt cài đặt" >/dev/null; sleep 1.2
    [ "$(js '[...document.querySelectorAll("[role=radio]")].length')" -gt 0 ] 2>/dev/null || { echo "KHONG_MO_DUOC_BANG_CAI_DAT"; exit 3; }
    bam_radio "Hình ảnh"; sleep 0.8
    MH_HIEN() { js '(()=>{const b=[...document.querySelectorAll("button")].find(b=>(b.getAttribute("aria-label")||"")==="Chọn nhóm mô hình"); return b?b.innerText.replace("arrow_drop_down","").replace(/[^\p{L}\p{N} .]/gu,"").replace(/\s+/g," ").trim():""})()'; }
    if [ "$(MH_HIEN)" != "$NMH" ]; then
      bam_nut "Chọn nhóm mô hình" >/dev/null; sleep 1
      if [ "$(bam_toa_do "[...document.querySelectorAll('[role=menuitem]')].find(m=>m.innerText.replace(/[^\\p{L}\\p{N} .]/gu,'').replace(/\\s+/g,' ').trim()==='$NMH')")" != "OK" ]; then
        DSM=$(js '[...document.querySelectorAll("[role=menuitem]")].map(m=>m.innerText.replace(/\s+/g," ").trim()).join(" | ")')
        $AB press Escape >/dev/null; $AB press Escape >/dev/null
        echo "KHONG_THAY_MO_HINH '$NMH' (Flow đang có: $DSM)"; exit 3
      fi
      sleep 1
    fi
    for v in "9:16" "$NTD" "x1"; do bam_radio "$v"; done
    sleep 0.5
    CAI=$(js "(()=>{const on=[...document.querySelectorAll('[role=radio]')].filter(r=>r.getAttribute('aria-checked')==='true').map(r=>r.innerText.replace(/\\s+/g,' ').trim()); const has=l=>on.some(t=>t===l||t.endsWith(' '+l)); return ['Hình ảnh','9:16','$NTD','x1'].every(has)?'DUNG':'SAI: '+on.join(', ')})()")
    GIA=$(js '((document.body.innerText.match(/tốn (\d+) tín dụng/)||[])[1]||"")')
    MH_DA="$(MH_HIEN)"
    $AB press Escape >/dev/null; sleep 0.8
    [ "$CAI" = "DUNG" ] && [ "$MH_DA" = "$NMH" ] || { echo "LOI_CAI_DAT_ANH: $CAI | mô hình: $MH_DA"; exit 3; }
    [ "$GIA" = "0" ] || { echo "QUA_GIA_ANH: vẽ ảnh tốn '$GIA' tín dụng (chỉ cho 0). Không gửi."; exit 5; }
    # ảnh tham chiếu (thành phần): lọc đúng tên → "Thêm vào câu lệnh"
    for TEN in "$@"; do
      [ "$(bam_nut 'Thêm thành phần vào ô nhập câu lệnh')" = "OK" ] || { echo "KHONG_THAY_NUT_THEM_THANH_PHAN"; exit 3; }
      sleep 1.2
      S=$(ref_cua 'textbox "Tìm kiếm thành phần"'); [ -n "$S" ] || { $AB press Escape >/dev/null; echo "KHONG_THAY_O_TIM_THANH_PHAN"; exit 3; }
      $AB click @"$S" >/dev/null; $AB keyboard inserttext "$TEN" >/dev/null
      for i in $(seq 1 10); do
        sleep 0.8
        DS=$(js '[...new Set([...document.querySelectorAll("[role=option]")].map(o=>o.innerText.replace(/\s+/g," ").trim()))].join("|")')
        [ "$DS" = "$TEN" ] || [ "$DS" = "$TEN Hình ảnh" ] && break
      done
      [ "$DS" = "$TEN" ] || [ "$DS" = "$TEN Hình ảnh" ] || { $AB press Escape >/dev/null; echo "KHONG_LOC_DUOC_ANH $TEN (danh sách: $DS)"; exit 3; }
      [ "$(bam_nut 'Thêm vào câu lệnh')" = "OK" ] || { $AB press Escape >/dev/null; echo "KHONG_THAY_NUT 'Thêm vào câu lệnh'"; exit 3; }
      sleep 1.5; xong_hieu_ung
    done
    T=$(ref_cua 'textbox "Bạn muốn tạo những gì?"' last); [ -n "$T" ] || { echo "KHONG_THAY_O_SOAN"; exit 3; }
    $AB click @"$T" >/dev/null; $AB keyboard inserttext "$(cat "$PF")" >/dev/null
    sleep 0.8
    con_chu() { js "(()=>{const t=$JS_O_TRUC_TIEP; return t?(t.innerText||t.value||'').trim().length:-1})()"; }
    [ "$(con_chu)" -ge 30 ] 2>/dev/null || { bam_nut "Xoá câu lệnh" >/dev/null 2>&1; echo "LOI_GO_PROMPT (ô soạn trống)"; exit 3; }
    len_dau
    JS_DAU='(()=>{const g=document.querySelector("[role=group]"); if(!g) return "|0|"; const i=g.querySelector("img"); return (i?i.src:"")+"|"+(/\d+%/.test(g.innerText)?1:0)+"|"+(/Không thành công|thất bại|failed/i.test(g.innerText)?1:0)})()'
    DAU0=$(js "$JS_DAU" | cut -d'|' -f1)
    bam_nut "Bắt đầu tạo" >/dev/null; sleep 2.5
    if [ "$(con_chu)" -ge 30 ] 2>/dev/null; then
      js "(()=>{const t=$JS_O_TRUC_TIEP; t.focus(); const r=document.createRange(); r.selectNodeContents(t); r.collapse(false); const s=getSelection(); s.removeAllRanges(); s.addRange(r); return 1})()" >/dev/null
      $AB press Enter >/dev/null; sleep 2.5
    fi
    [ "$(con_chu)" -lt 30 ] 2>/dev/null || { echo "CHUA_GUI_DUOC: lệnh vẫn nằm trong ô soạn"; exit 3; }
    t0=$(date +%s); SRC=""
    while [ $(( $(date +%s) - t0 )) -lt "${NANO_CHO_GIAY:-300}" ]; do
      sleep 3; len_dau
      V=$(js "$JS_DAU"); IFS='|' read -r src dang loi <<< "$V"   # tính trước: IFS đặt trước read làm hỏng việc tách lệnh $AB
      [ "$loi" = "1" ] && { echo "NANO_LOI: Flow báo vẽ ảnh không thành công"; exit 4; }
      if [ -n "$src" ] && [ "$src" != "$DAU0" ] && [ "$dang" = "0" ]; then SRC="$src"; break; fi
    done
    [ -n "$SRC" ] || { echo "HET_GIO_VE_ANH ${NANO_CHO_GIAY:-300}s"; exit 2; }
    js "(async()=>{const r=await fetch('$SRC'.replace(/=s\\d+(-rw)?\$/,'')+'=s0',{credentials:'include'}); const b=await r.blob(); const d=await new Promise(res=>{const f=new FileReader(); f.onload=()=>res(f.result); f.readAsDataURL(b)}); return d.split(',')[1]})()" \
      | python3 -c "import sys,base64; open(sys.argv[1],'wb').write(base64.b64decode(sys.stdin.read().strip().strip('\"')))" "$RA" || { echo "KHONG_TAI_DUOC_ANH"; exit 3; }
    [ -s "$RA" ] || { echo "KHONG_TAI_DUOC_ANH"; exit 3; }
    echo "DA_VE $RA ($(sips -g pixelWidth -g pixelHeight "$RA" 2>/dev/null | awk '/pixel/{printf $2" "}')) · $NMH · tư duy $NTD · 0 tín dụng · $(( $(date +%s) - t0 ))s"
    exit 0
    ;;

  tao-thang)
    # TẠO TRỰC TIẾP (tắt tác nhân Flow). Mỗi lần gửi = ĐÚNG 1 video (x1). Anh chốt 24/11/2026: video 16 giây = 2 lần tạo 8 giây rồi ghép.
    chon_tab_flow; giu_focus
    TEN="$1"; PF="$2"; THU="$3"
    [ -s "$PF" ] || { echo "LOI: không thấy prompt $PF"; exit 1; }
    cho_tai_xong
    # 1. Tắt tác nhân: nút ngôi sao "Tác nhân Flow" (aria-pressed=true = đang bật, icon spark_off = đã tắt)
    for i in 1 2 3; do
      [ "$(js '(()=>{const b=[...document.querySelectorAll("button")].find(b=>(b.getAttribute("aria-label")||"")==="Tác nhân Flow"); return b?b.getAttribute("aria-pressed"):"none"})()')" = "true" ] || break
      bam_nut "Tác nhân Flow" >/dev/null; sleep 1.5
    done
    [ "$(js "!!$JS_O_TRUC_TIEP")" = "True" ] || { echo "KHONG_TAT_DUOC_TAC_NHAN (không thấy ô 'Bạn muốn tạo những gì?')"; exit 3; }
    # 2. Bỏ câu lệnh + khung hình còn sót từ lần trước
    bam_nut "Xoá câu lệnh" >/dev/null 2>&1 || true; sleep 0.8
    # 3. Cài đặt (nút chip "Điều kiện kích hoạt cài đặt"): Video → mô hình → Khung hình → 9:16 → 720p → x1
    bam_nut "Điều kiện kích hoạt cài đặt" >/dev/null; sleep 1.2
    [ "$(js '[...document.querySelectorAll("[role=radio]")].length')" -gt 0 ] 2>/dev/null || { echo "KHONG_MO_DUOC_BANG_CAI_DAT"; exit 3; }
    bam_radio "Video"
    MH_HIEN() { js '(()=>{const b=[...document.querySelectorAll("button")].find(b=>(b.getAttribute("aria-label")||"")==="Chọn nhóm mô hình"); return b?b.innerText.replace("arrow_drop_down","").replace(/\s+/g," ").trim():""})()'; }
    if [ "$(MH_HIEN)" != "$MO_HINH" ]; then
      bam_nut "Chọn nhóm mô hình" >/dev/null; sleep 1
      if [ "$(bam_toa_do "[...document.querySelectorAll('[role=menuitem]')].find(m=>m.innerText.replace(/\\s+/g,' ').includes('$MO_HINH'))")" != "OK" ]; then
        DSM=$(js '[...document.querySelectorAll("[role=menuitem]")].map(m=>m.innerText.replace(/\s+/g," ").trim()).join(" | ")')
        $AB press Escape >/dev/null; $AB press Escape >/dev/null
        echo "KHONG_THAY_MO_HINH '$MO_HINH' (Flow đang có: $DSM)"; exit 3
      fi
      sleep 1
    fi
    for v in "Khung hình" "9:16" "720p" "x1"; do bam_radio "$v"; done
    # Omni 1.2 Flash có thanh trượt "Độ dài" (nấc 0–12 = 3–15 giây, giá theo độ dài): giữ đúng 8 giây.
    # Bấm toạ độ vào núm (ô range phủ cả thanh, bấm đúng núm thì giá trị không đổi) cho có focus, rồi chỉnh bằng phím mũi tên.
    DAI() { js '(()=>{const v=document.querySelector(".duration-slider-value"); return v?((v.innerText.match(/\d+/)||["?"])[0]):"-"})()'; }
    if [ "$(DAI)" != "-" ] && [ "$(DAI)" != "8" ]; then
      bam_toa_do "document.querySelector('.duration-slider .mdc-slider__thumb')" >/dev/null; sleep 0.4
      for i in $(seq 1 15); do
        d=$(DAI); [ "$d" = "8" ] && break
        if [ "$d" -gt 8 ] 2>/dev/null; then $AB press ArrowLeft >/dev/null; else $AB press ArrowRight >/dev/null; fi; sleep 0.3
      done
    fi
    DAI_DA="$(DAI)"
    sleep 0.5
    CAI=$(js '(()=>{const on=[...document.querySelectorAll("[role=radio]")].filter(r=>r.getAttribute("aria-checked")==="true").map(r=>r.innerText.replace(/\s+/g," ").trim()); const has=l=>on.some(t=>t===l||t.endsWith(" "+l)); return ["Video","Khung hình","9:16","x1"].every(has)?"DUNG":"SAI: "+on.join(", ")})()')
    GIA=$(js '((document.body.innerText.match(/tốn (\d+) tín dụng/)||[])[1]||"")')
    MH_DA="$(MH_HIEN)"
    $AB press Escape >/dev/null; sleep 0.8
    CHIP=$(js '(()=>{const b=[...document.querySelectorAll("button")].find(b=>(b.getAttribute("aria-label")||"")==="Điều kiện kích hoạt cài đặt"); return b?b.innerText.replace(/\s+/g," ").trim():""})()')
    [ "$CAI" = "DUNG" ] && [ "$MH_DA" = "$MO_HINH" ] || { echo "LOI_CAI_DAT: $CAI | mô hình: $MH_DA | chip: $CHIP"; exit 3; }
    [ "$DAI_DA" = "-" ] || [ "$DAI_DA" = "8" ] || { echo "LOI_DO_DAI: $DAI_DA giây (phải 8)"; exit 3; }
    case "$CHIP" in *Video*"8 giây"*9_16*x1) ;; *) echo "LOI_CAI_DAT_CHIP: '$CHIP' (phải là Video · … · 8 giây 9_16 x1)"; exit 3;; esac
    [ -n "$GIA" ] || { echo "KHONG_DOC_DUOC_GIA"; exit 3; }
    [ "$GIA" -le "$GIA_TOI_DA" ] || { echo "QUA_GIA: $GIA > $GIA_TOI_DA tín dụng/cảnh ($MO_HINH). Không gửi."; exit 5; }
    # 4. Khung đầu: ô "Bắt đầu" → lọc đúng tên ảnh → "Thêm vào câu lệnh" (bấm dòng trong danh sách không chọn được)
    [ "$(bam_nut 'Bắt đầu')" = "OK" ] || { echo "KHONG_THAY_O_BAT_DAU (chưa ở chế độ Khung hình?)"; exit 3; }
    sleep 1.2
    S=$(ref_cua 'textbox "Tìm kiếm thành phần"'); [ -n "$S" ] || { $AB press Escape >/dev/null; echo "KHONG_THAY_O_TIM_THANH_PHAN"; exit 3; }
    $AB click @"$S" >/dev/null; $AB keyboard inserttext "$TEN" >/dev/null
    for i in $(seq 1 10); do
      sleep 0.8
      DS=$(js '[...new Set([...document.querySelectorAll("[role=option]")].map(o=>o.innerText.replace(/\s+/g," ").trim()))].join("|")')
      [ "$DS" = "$TEN" ] || [ "$DS" = "$TEN Hình ảnh" ] && break
    done
    [ "$DS" = "$TEN" ] || [ "$DS" = "$TEN Hình ảnh" ] || { $AB press Escape >/dev/null; echo "KHONG_LOC_DUOC_ANH $TEN (danh sách: $DS)"; exit 3; }
    [ "$(bam_nut 'Thêm vào câu lệnh')" = "OK" ] || { $AB press Escape >/dev/null; echo "KHONG_THAY_NUT 'Thêm vào câu lệnh'"; exit 3; }
    sleep 1.5; xong_hieu_ung
    # Kiểm: ô bên TRÁI nút hoán đổi (khung đầu) có ảnh trùng ô cùng tên trong lưới; ô bên PHẢI (khung cuối) vẫn trống
    KHOP=$(js "(()=>{const bs=[...document.querySelectorAll('button')]; const sw=bs.find(b=>(b.getAttribute('aria-label')||'')==='Hoán đổi khung hình đầu tiên và cuối cùng'); if(!sw) return 'KHONG_THAY_O_KHUNG'; const R=sw.getBoundingClientRect(); const hang=bs.filter(b=>{const r=b.getBoundingClientRect(); return b!==sw&&r.width>0&&Math.abs((r.y+r.height/2)-(R.y+R.height/2))<40}); const trai=hang.filter(b=>b.getBoundingClientRect().x<R.x).sort((a,b)=>b.getBoundingClientRect().x-a.getBoundingClientRect().x)[0]; const phai=hang.filter(b=>b.getBoundingClientRect().x>R.x).sort((a,b)=>a.getBoundingClientRect().x-b.getBoundingClientRect().x)[0]; const c=trai&&trai.querySelector('img'); if(!c) return 'KHUNG_DAU_TRONG'; if(phai&&phai.querySelector('img')) return 'KHUNG_CUOI_CO_ANH'; const g=[...document.querySelectorAll('[role=group]')].find(g=>g.getAttribute('aria-label')==='$TEN'); const gi=g&&g.querySelector('img'); if(!gi) return 'KHONG_THAY_O_LUOI'; const k=s=>(s||'').split('/').pop().split('?')[0].split('=')[0]; return k(c.src)===k(gi.src)?'KHOP':'LECH'})()")
    [ "$KHOP" = "KHOP" ] || { bam_nut "Xoá câu lệnh" >/dev/null 2>&1; echo "LOI_KHUNG_DAU: $KHOP"; exit 3; }
    # 5. Prompt nguyên văn (không lời dẫn: chế độ trực tiếp đưa thẳng prompt cho mô hình)
    T=$(ref_cua 'textbox "Bạn muốn tạo những gì?"' last); [ -n "$T" ] || { echo "KHONG_THAY_O_SOAN"; exit 3; }
    $AB click @"$T" >/dev/null; $AB keyboard inserttext "$(cat "$PF")" >/dev/null
    sleep 0.8
    con_chu() { js "(()=>{const t=$JS_O_TRUC_TIEP; return t?(t.innerText||t.value||'').trim().length:-1})()"; }
    [ "$(con_chu)" -ge 50 ] 2>/dev/null || { bam_nut "Xoá câu lệnh" >/dev/null 2>&1; echo "LOI_GO_PROMPT (ô soạn trống)"; exit 3; }
    TOM="$MO_HINH · 9:16 · 8 giây · x1 · $GIA tín dụng · khung đầu $TEN"
    if [ "$THU" = "--thu" ]; then
      bam_nut "Xoá câu lệnh" >/dev/null 2>&1 || true
      echo "THU_XONG: $TOM · chip '$CHIP' · đã xoá câu lệnh, KHÔNG gửi (không tốn tín dụng)"; exit 0
    fi
    # 27/11: thiếu tín dụng thì Flow thay nút gửi bằng nút "Cảnh báo về việc không đủ tín dụng" → dừng, báo rõ (mã 7), xoá câu lệnh
    for i in 1 2 3 4 5; do [ "$(js "$JS_THIEU_TD")" = "true" ] && break; [ -n "$(js '[...document.querySelectorAll("button")].some(b=>(b.getAttribute("aria-label")||"")==="Bắt đầu tạo"&&b.offsetWidth>0&&!b.disabled)?1:""' | tr -d '"')" ] && break; sleep 0.5; done   # 01/12: giá tính chậm, nút cảnh báo hiện sau ~1 giây
    if [ "$(js "$JS_THIEU_TD")" = "true" ]; then
      bam_nut "Xoá câu lệnh" >/dev/null 2>&1 || true
      echo "KHONG_DU_TIN_DUNG: Flow không đủ tín dụng cho cảnh này ($GIA tín dụng). Chưa gửi."; exit 7
    fi
    # 6. Gửi: bấm TOẠ ĐỘ nút "Bắt đầu tạo"; chữ còn trong ô thì dự phòng phím Enter
    MOC="^$(printf '%s' "$TEN" | sed 's/[.[\*^$()+?{|]/\\&/g')\$"
    len_dau; S0=$(js_tren "$MOC"); [ "$S0" = "-" ] && S0=""
    bam_nut "Bắt đầu tạo" >/dev/null; GUI_BANG="nút gửi (toạ độ)"
    sleep 2.5
    if [ "$(con_chu)" -ge 50 ] 2>/dev/null; then
      js "(()=>{const t=$JS_O_TRUC_TIEP; t.focus(); const r=document.createRange(); r.selectNodeContents(t); r.collapse(false); const s=getSelection(); s.removeAllRanges(); s.addRange(r); return 1})()" >/dev/null
      $AB press Enter >/dev/null; sleep 2.5; GUI_BANG="phím Enter (dự phòng)"
    fi
    if [ "$(con_chu)" -ge 50 ] 2>/dev/null && [ "$(js "$JS_THIEU_TD")" = "true" ]; then   # 01/12: video 19/12 báo nhầm "gửi lỗi (mã 3)"
      bam_nut "Xoá câu lệnh" >/dev/null 2>&1 || true
      echo "KHONG_DU_TIN_DUNG: Flow không đủ tín dụng cho cảnh này ($GIA tín dụng). Chưa gửi."; exit 7
    fi
    [ "$(con_chu)" -lt 50 ] 2>/dev/null || { echo "CHUA_GUI_DUOC: lệnh vẫn nằm trong ô soạn"; exit 3; }
    # Kiểm số ô mới: x1 thì đúng 1 ô
    # Kiểm số ô mới phía trên ảnh khung đầu: x1 thì đúng 1 ô
    MOI=0
    for i in $(seq 1 15); do sleep 2; len_dau; S1=$(js_tren "$MOC"); [ "$S1" = "-" ] && S1=""; MOI=$(( ${#S1} - ${#S0} )); [ "$MOI" -ge 1 ] && break; done
    sleep 4; len_dau; S1=$(js_tren "$MOC"); [ "$S1" = "-" ] && S1=""; MOI=$(( ${#S1} - ${#S0} ))
    if [ "$MOI" -gt 1 ]; then echo "DA_GUI $TEN ($TOM, gửi bằng $GUI_BANG) · CANH_BAO: thấy $MOI ô mới trên mốc, kiểm lại x1"
    elif [ "$MOI" -lt 1 ]; then echo "DA_GUI $TEN ($TOM, gửi bằng $GUI_BANG) · CANH_BAO: chưa thấy ô mới trên ảnh $TEN"
    else echo "DA_GUI $TEN ($TOM, gửi bằng $GUI_BANG) · 1 ô mới"; fi
    exit 0
    ;;

  ds-video)
    chon_tab_flow; len_dau; js "$JS_DS_VIDEO" ;;

  tren)
    chon_tab_flow; len_dau; js_tren "$1" ;;

  cho)
    # cho <số_video_mới> <regex_tên_ô_mốc> <số_ô_video_trên_mốc_trước_khi_gửi> [giây]
    # Video mới = các ô video trên mốc vượt quá số cũ (luôn nằm trên cùng). In "#k" (thứ tự trong các video đã xong, 0 = mới nhất) để tai-ve.
    chon_tab_flow
    N="$1"; MOC="$2"; T0="${3:-0}"; MAX="${4:-900}"; t=0; S=""
    while [ $t -lt "$MAX" ]; do
      len_dau; S=$(js_tren "$MOC"); [ "$S" = "-" ] && S=""
      [ "$S" = "KHONG_THAY_MOC" ] && { echo "KHONG_THAY_MOC $MOC (ảnh mốc chưa tải lên hoặc tên khác)" >&2; exit 3; }
      M=$(( ${#S} - T0 ))
      if [ "$M" -ge "$N" ]; then
        MOI="${S:0:$N}"
        case "$MOI" in *D*) ;; *)
          k=0; for ((j=0; j<N; j++)); do [ "${MOI:$j:1}" = "X" ] && { echo "#$k"; k=$((k+1)); }; done
          nh=$(printf '%s' "$MOI" | tr -cd 'H' | wc -c | tr -d ' ')
          if [ "$nh" -gt 0 ]; then
            len_dau; js "$JS_DS_HONG" | head -n "$nh" | sed 's/^/LOI_TAO: /' >&2
            echo "CO_CANH_HONG $nh (trạng thái ô mới: $MOI)" >&2; exit 6
          fi
          exit 0;;
        esac
      fi
      sleep 15; t=$((t+15))
    done
    echo "HET_GIO_CHO_VIDEO ${MAX}s (ô trên mốc: '$S', cũ $T0, cần $N)" >&2; exit 2
    ;;

  tai-ve)
    chon_tab_flow; giu_focus
    TEN="$1"; OUT="$(python3 -c 'import os,sys;print(os.path.abspath(sys.argv[1]))' "$2")"
    cho_tai_xong
    bam_bang_cai_dat_ve_chat
    # "#k" = ô video đã xong thứ k (0 = mới nhất), lấy từ lệnh cho. Tên ô hay trùng/đổi → không tải theo tên.
    if [ "${TEN#\#}" != "$TEN" ]; then
      len_dau
      CHON="v[${TEN#\#}]"
      R=$(js "(()=>{document.querySelectorAll('[data-tai-ve]').forEach(e=>e.removeAttribute('data-tai-ve')); const k=g=>{const i=g.querySelector('img'); return i?(i.getAttribute('src')||'').split('/').pop().split('?')[0].split('=')[0]:''}; const v=[...document.querySelectorAll('[role=group]')].filter(g=>{const n=g.getAttribute('aria-label')||''; return n && !/^Thư viện/.test(n) && !/\\.(png|jpe?g|webp|gif|heic|heif)$/i.test(n) && /play_circle/.test(g.innerText) && !/\\d+%/.test(g.innerText)}); const g=$CHON; if(!g) return ''; g.setAttribute('data-tai-ve','1'); return 'OK'})()")
      [ "$R" = "OK" ] || { echo "KHONG_CO_VIDEO $TEN"; exit 3; }
      TEN="__DATA_TAI_VE__"
    fi
    for lan in 1 2; do   # bấm lại 1 lần nếu chưa mở được ô (lần đầu hay trượt do hiệu ứng hover)
      bam_o "$TEN" || { echo "KHONG_THAY_O $TEN"; exit 3; }
      for i in $(seq 1 10); do sleep 0.8; R=$(ref_cua 'button "Tải nội dung nghe nhìn xuống"'); [ -n "$R" ] && break; done
      [ -n "$R" ] && break
    done
    [ -n "$R" ] || { echo "KHONG_MO_DUOC $TEN"; exit 3; }
    $AB click @"$R" >/dev/null; sleep 1
    M=$(ref_cua 'menuitem "720p'); [ -n "$M" ] || { echo "KHONG_THAY_720p"; exit 3; }
    $AB download @"$M" "$OUT" >/dev/null
    bam_nut "Nút quay lại để quay về trang trước" >/dev/null 2>&1 || $AB press Escape >/dev/null; sleep 1
    [ -s "$OUT" ] && echo "DA_TAI $OUT $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s" || { echo "LOI_TAI $TEN"; exit 3; }
    ;;

  *) sed -n 2,16p "$0"; exit 1 ;;
esac
