#!/bin/bash
# Điều khiển ChatGPT web qua Chrome agent (CDP). Yêu cầu: tools/mo-chrome-agent.sh đang chạy, đã đăng nhập chatgpt.com
# Dùng:
#   tools/chatgpt.sh moi                       # mở cuộc chat mới
#   tools/chatgpt.sh mo <url>                  # mở lại cuộc chat cũ
#   tools/chatgpt.sh gui <file.txt>            # dán nội dung file vào ô chat và gửi
#   tools/chatgpt.sh gui-chu "<lệnh ngắn>"      # gửi 1 câu ngắn (vd: "TẠO ẢNH TRƯỚC")
#   tools/chatgpt.sh tai-anh-len <file.png>    # đính kèm ảnh vào ô chat (gửi sau bằng gui-chu)
#   tools/chatgpt.sh tai-tep-len <file.md> ...  # đính kèm tệp (vd master prompt tham khảo) vào ô chat
#   tools/chatgpt.sh cho [giây_tối_đa]          # chờ ChatGPT trả lời xong (mặc định 300s)
#   tools/chatgpt.sh dem-anh                     # đếm ảnh lớn đang có trong cuộc chat
#   tools/chatgpt.sh cho-anh <N> [giây]          # chờ tới khi có hơn N ảnh (ảnh mới tạo xong)
#   tools/chatgpt.sh tra-loi <out.txt>          # lưu nội dung trả lời cuối cùng ra file
#   tools/chatgpt.sh tai-anh <out.png> [vt]     # tải ảnh ChatGPT vừa tạo (vt=1 ảnh cuối, 2 ảnh kế cuối)
#   tools/chatgpt.sh url                        # in URL cuộc chat hiện tại
set -e
# 25/11: ChatGPT chạy trong cửa sổ riêng của app Xưởng Mẹo (app/trinh-duyet, cổng 9223), tách khỏi Chrome agent của Flow
# → tài khoản Google của Flow không bị lẫn, không giành quyền máy anh. Đặt CHATGPT_CDP=9222 để quay về Chrome agent.
PORT="${CHATGPT_CDP:-9223}"
AB="agent-browser --cdp $PORT --session chatgpt"   # phiên riêng: giữ tab ChatGPT, không chuyển tab (chuyển tab làm cửa sổ nhảy lên, 25/11)
# Selector (giao diện 23/11/2026): ô nhập là ProseMirror NẰM TRONG <form>, aria-label "Hỏi ChatGPT".
# CẢNH BÁO: khối "Viết" (caption/ghim) trong câu trả lời cũ cũng là ProseMirror role=textbox (aria-label "Bắt đầu viết")
# → không được lấy ProseMirror đầu tiên, sẽ gõ đè lên caption của ChatGPT thay vì gửi tin.
O_NHAP='form div.ProseMirror[role="textbox"]'
# 24/11: trang có thể có 2 ô "Hỏi ChatGPT" trong <form>, 1 ô ẩn (0×0) đứng trước → phải lấy ô ĐANG HIỆN
JS_TIM_O='([...document.querySelectorAll("form div.ProseMirror[role=\"textbox\"]")].find(e=>{const r=e.getBoundingClientRect(); return r.width>0&&r.height>0})||document.querySelector("form div.ProseMirror[role=\"textbox\"]")||document.querySelector("#prompt-textarea"))'
# Nút gửi: trả về TOẠ ĐỘ giữa nút để bấm chuột thật (anh yêu cầu 23/11: không dùng element.click() bằng JS)
JS_TOA_DO_GUI='(()=>{document.getAnimations().forEach(a=>{try{a.finish()}catch(e){}}); const b=[...document.querySelectorAll("button")].find(b=>/^(gửi|send)/i.test(b.getAttribute("aria-label")||"")||b.getAttribute("data-testid")==="send-button"); if(!b||b.disabled) return ""; b.scrollIntoView({block:"nearest"}); const r=b.getBoundingClientRect(); if(r.width<1||r.height<1||r.x<0||r.y<0||r.right>innerWidth||r.bottom>innerHeight) return ""; return Math.round(r.x+r.width/2)+" "+Math.round(r.y+r.height/2)})()'
JS_BAN='(()=>!![...document.querySelectorAll("button")].find(b=>(/^(dừng|ngừng|stop)/i.test(b.getAttribute("aria-label")||"")||/stop-button/.test(b.getAttribute("data-testid")||""))&&b.offsetWidth>0&&b.offsetHeight>0))()'   # chỉ nút đang hiện (25/11: có nút Ngừng ẩn 0×0)
# Giữ tab đang mở nếu là ChatGPT (tránh nhảy sang cuộc chat anh đang xem); nếu không thì chuyển sang tab ChatGPT đầu tiên
chon_tab_chatgpt() { local L t; L=$($AB tab list 2>/dev/null); echo "$L" | grep -q "^→.*chatgpt.com" && return 0; t=$(echo "$L" | grep -m1 "chatgpt.com" | sed -E 's/.*\[(t[0-9]+)\].*/\1/'); [ -n "$t" ] && $AB tab "$t" >/dev/null 2>&1; }
# Cửa sổ Chrome agent bị app khác che → ChatGPT không nhận Enter/nút gửi (23/11). Giữ tab ChatGPT "đang focus" bằng CDP.
giu_focus() { pgrep -f "cdp-giu-focus.mjs [0-9]* chatgpt.com" >/dev/null 2>&1 || { FLOW_CDP="$PORT" nohup node "$(dirname "$0")/cdp-giu-focus.mjs" 1800 chatgpt.com >/dev/null 2>&1 & sleep 1.5; }; }
N0_FILE="${TMPDIR:-/tmp}/chatgpt_sh_n0"
K0_FILE="${TMPDIR:-/tmp}/chatgpt_sh_k0"
A0_FILE="${TMPDIR:-/tmp}/chatgpt_sh_a0"   # 30/11: mã các ảnh "được tạo" đang có lúc gửi lệnh vẽ (ChatGPT ẩn ảnh cũ trong chat dài → đếm số ảnh bị sai)
JS_MA_ANH='[...document.querySelectorAll("main img")].filter(i=>i.complete && i.naturalWidth>=512 && /được tạo|generated/i.test(i.alt||"")).map(i=>{const s=i.currentSrc||i.src; const m=s.match(/[?&]id=([^&]+)/); return m?m[1]:s.split("?")[0]}).join(",")'   # 30/11: khoá lượt trả lời cuối lúc gửi (cuộc trò chuyện dài thì ChatGPT ẩn tin cũ, đếm số tin bị sai)
khoa_tl_cuoi() { $AB eval '(()=>{const u=[...document.querySelectorAll("[data-content-search-unit-key]")].filter(e=>/:assistant$/.test(e.getAttribute("data-content-search-unit-key")||"")); return u.length?u[u.length-1].getAttribute("data-content-search-unit-key"):""})()' 2>/dev/null | tr -d '"'; }
co_tl_moi() {  # in 1 nếu tin cuối trên trang là câu trả lời có khoá khác lượt trả lời lúc gửi
  local k0; k0=$(cat "$K0_FILE" 2>/dev/null)
  $AB eval "(()=>{const u=[...document.querySelectorAll('[data-content-search-unit-key]')]; const c=u[u.length-1]; if(!c) return 0; const k=c.getAttribute('data-content-search-unit-key')||''; return (/:assistant\$/.test(k) && k!=='$k0') ? 1 : 0})()" 2>/dev/null | tr -d '"'
}
# 30/11: bộ nhớ tệp ChatGPT đầy → sau khi đính kèm hiện hộp "Tệp chỉ được thêm vào cuộc trò chuyện" che nút gửi
# (bấm gửi trúng "Quản lý dung lượng" → nhảy sang trang Tệp). Tệp vẫn dùng được trong cuộc trò chuyện, chỉ không lưu vào kho.
# → bấm chuột thật vào nút X "Đóng hộp thoại". KHÔNG bấm "Quản lý dung lượng", KHÔNG xoá tệp nào.
JS_HOP_DL='(()=>{const d=[...document.querySelectorAll("[role=dialog],[role=alertdialog]")].find(x=>x.offsetWidth>0&&/dung lượng|storage is full|not enough storage|chỉ được thêm vào cuộc trò chuyện|only be added to/i.test(x.innerText)); if(!d) return ""; const b=[...d.querySelectorAll("button")].find(b=>/^(đóng|close)/i.test((b.getAttribute("aria-label")||"").trim())); if(!b) return "KHONG_NUT"; const r=b.getBoundingClientRect(); return Math.round(r.x+r.width/2)+" "+Math.round(r.y+r.height/2)})()'
dong_hop_dung_luong() {   # in DA_DONG nếu có hộp và đã đóng
  local P X Y i
  for i in 1 2 3; do
    P=$($AB eval "$JS_HOP_DL" 2>/dev/null | tr -d '"')
    [ -z "$P" ] && return 0
    if [ "$P" = "KHONG_NUT" ]; then $AB press Escape >/dev/null 2>&1; else read -r X Y <<< "$P"; $AB mouse move "$X" "$Y" >/dev/null; sleep 0.25; $AB mouse down >/dev/null; sleep 0.06; $AB mouse up >/dev/null; fi
    sleep 0.6
    [ -z "$($AB eval "$JS_HOP_DL" 2>/dev/null | tr -d '"')" ] && { echo "DA_DONG_HOP_DUNG_LUONG" >&2; return 0; }
  done
  return 0
}
dem_tl() { $AB eval 'document.querySelectorAll("[data-markdown-text-style=\"assistant-message\"], [data-message-author-role=\"assistant\"]").length' 2>/dev/null | tr -d '"'; }
cmd="$1"; shift || true
# 30/11: cửa sổ app có thêm trang (thanh.html, trang app) → phiên điều khiển có lúc nhảy sang đó, chờ ảnh/chữ trên trang trống.
# Mọi lệnh (trừ mở trang mới) đều chọn lại đúng tab chatgpt.com trước.
case "$cmd" in moi|mo|"") ;; *) chon_tab_chatgpt ;; esac

case "$cmd" in
  moi)
    chon_tab_chatgpt
    $AB open "https://chatgpt.com/" >/dev/null 2>&1 || true   # open hay báo hết giờ dù trang đã tải xong → kiểm ô nhập bên dưới
    $AB wait 3000 >/dev/null
    $AB eval "$JS_TIM_O ? \"OK\" : \"KHONG_THAY_O_NHAP (chưa đăng nhập hoặc giao diện đổi, dùng snapshot để dò)\""
    ;;
  mo)
    $AB open "$1" >/dev/null; $AB wait 3000 >/dev/null; echo OK ;;
  mo-phien)
    # 26/11: mở lại cuộc trò chuyện cũ của kênh. OK = mở được, có ô nhập và còn tin cũ; MAT = bị xoá / không tải được → tạo mới
    chon_tab_chatgpt
    $AB open "$1" >/dev/null 2>&1 || true
    $AB wait 3500 >/dev/null
    $AB eval "(()=>{const id='$(echo "$1" | sed -E 's#.*/c/([A-Za-z0-9-]+).*#\1#')'; const t=document.body.innerText; if(!location.href.includes(id)) return 'MAT'; if(/Không tìm thấy cuộc trò chuyện|Unable to load conversation|Conversation not found|cuộc trò chuyện này không tồn tại/i.test(t)) return 'MAT'; if(!($JS_TIM_O)) return 'MAT'; return (document.querySelectorAll('[data-markdown-text-style], [data-message-author-role], [data-testid^=conversation-turn]').length || /Bạn đã nói|You said/.test(t)) ? 'OK' : 'MAT'})()" 2>/dev/null | tr -d '"'
    ;;
  gui|gui-chu)
    chon_tab_chatgpt; giu_focus
    dem_tl > "$N0_FILE"   # số câu trả lời trước khi gửi → lệnh "cho" chờ câu trả lời MỚI
    khoa_tl_cuoi > "$K0_FILE"
    if [ "$cmd" = "gui" ]; then NOIDUNG="$(cat "$1")"; else NOIDUNG="$1"; fi
    dong_hop_dung_luong
    # Đặt con trỏ vào ô nhập: BẤM CHUỘT THẬT vào giữa ô (toạ độ), rồi đưa con trỏ về cuối bằng JS.
    # (Chỉ focus bằng JS có lúc không ăn sau câu trả lời dài → gõ vào hư không, 24/11.)
    P=$($AB eval "(()=>{const e=$JS_TIM_O; if(!e) return ''; e.scrollIntoView({block:'nearest'}); const r=e.getBoundingClientRect(); if(r.width<1) return ''; return Math.round(r.x+Math.min(r.width/2,200))+' '+Math.round(r.y+Math.min(r.height/2,14))})()" 2>/dev/null | tr -d '"')
    if [ -n "$P" ]; then read -r X Y <<< "$P"; $AB mouse move "$X" "$Y" >/dev/null; sleep 0.3; $AB mouse down >/dev/null; sleep 0.06; $AB mouse up >/dev/null; sleep 0.4; fi
    $AB eval "(()=>{const e=$JS_TIM_O; if(!e) return 'KHONG_THAY'; e.focus(); const r=document.createRange(); r.selectNodeContents(e); r.collapse(false); const s=getSelection(); s.removeAllRanges(); s.addRange(r); return 'FOCUS'})()" >/dev/null
    # Xoá sạch ô nhập trước khi gõ (tránh dính chữ thừa từ lần trước)
    $AB press "Meta+a" >/dev/null 2>&1; $AB press Backspace >/dev/null 2>&1
    $AB keyboard inserttext "$NOIDUNG" >/dev/null
    $AB wait 1200 >/dev/null
    con_chu() { $AB eval "(()=>{const e=$JS_TIM_O; return e?e.innerText.trim().length:-1})()" 2>/dev/null | tr -d '"'; }
    [ "$(con_chu)" -gt 0 ] 2>/dev/null || { echo "KHONG_GO_DUOC: ô nhập vẫn trống sau khi gõ (chưa focus được ô)"; exit 3; }
    # Tin dài (vd 14 nghìn ký tự) → ô nhập còn đang dựng lại, bấm sớm sẽ trượt: chờ độ dài chữ đứng yên rồi mới bấm
    l0=-1; for i in 1 2 3 4 5 6 7 8 9 10; do l1=$(con_chu); [ "$l1" = "$l0" ] && break; l0=$l1; sleep 0.7; done
    r="Enter"
    for lan in 1 2; do   # bấm toạ độ nút gửi, trượt thì bấm lại 1 lần
      dong_hop_dung_luong
      P=$($AB eval "$JS_TOA_DO_GUI" 2>/dev/null | tr -d '"')
      [ -n "$P" ] || { sleep 1; continue; }
      read -r X Y <<< "$P"; $AB mouse move "$X" "$Y" >/dev/null; sleep 0.4; $AB mouse down >/dev/null; sleep 0.08; $AB mouse up >/dev/null
      r="nút gửi (toạ độ)"; $AB wait 2000 >/dev/null
      [ "$(con_chu)" -gt 0 ] 2>/dev/null || break
    done
    if [ "$(con_chu)" -gt 0 ] 2>/dev/null; then $AB press Enter >/dev/null; r="phím Enter (dự phòng)"; $AB wait 1500 >/dev/null; fi
    [ "$(con_chu)" -gt 0 ] 2>/dev/null && { echo "CHUA_GUI_DUOC: chữ vẫn nằm trong ô nhập"; exit 3; }
    echo "DA_GUI (${#NOIDUNG} ky tu, cach gui: $r)"
    ;;
  tai-tep-len)
    # Đính kèm 1 hay nhiều tệp (vd 3 tệp master prompt). Giữ nguyên đường dẫn có dấu cách (25/11: "FLOW VIDEO", "Master prompt meo-v1").
    chon_tab_chatgpt; giu_focus
    TEP=(); for f in "$@"; do TEP+=("$(python3 -c 'import os,sys;print(os.path.abspath(sys.argv[1]))' "$f")"); done
    for f in "${TEP[@]}"; do [ -s "$f" ] || { echo "LOI: khong thay file $f"; exit 3; }; done
    $AB upload 'input[aria-label="Đính kèm tệp"]' "${TEP[@]}" >/dev/null 2>&1 \
      || $AB upload 'input[type="file"]:not([accept*="image"])' "${TEP[@]}" >/dev/null 2>&1 \
      || $AB upload 'input[type="file"]' "${TEP[@]}" >/dev/null 2>&1 || { echo "LOI_TAI_LEN_TEP"; exit 3; }
    TEN_JSON=$(python3 -c 'import json,os,sys; print(json.dumps([os.path.basename(x) for x in sys.argv[1:]]))' "${TEP[@]}")
    for i in $(seq 1 100); do   # chờ tối đa 30 giây: mỗi tệp có nút "Loại bỏ <tên>" và hết vòng tiến độ
      xong=$($AB eval "(()=>{const ten=$TEN_JSON; const f=(document.querySelector('#prompt-textarea')||document.body).closest('form')||document; const nhan=[...f.querySelectorAll('button')].map(b=>b.getAttribute('aria-label')||''); const du=ten.every(t=>nhan.some(n=>n.includes(t))); const quay=f.querySelectorAll('[role=progressbar], circle').length; return du&&!quay?'XONG':'CHUA'})()" 2>/dev/null | tr -d '"')
      [ "$xong" = "XONG" ] && break; sleep 0.3
    done
    [ "$xong" = "XONG" ] || { echo "LOI_TAI_LEN_TEP (chưa thấy đủ ${#TEP[@]} tệp trong ô nhập sau 30 giây)"; exit 3; }
    for i in 1 2 3 4 5 6; do [ -n "$($AB eval "$JS_HOP_DL" 2>/dev/null | tr -d '"')" ] && break; sleep 0.5; done
    dong_hop_dung_luong
    echo "DA_DINH_KEM_TEP ${#TEP[@]} tệp"
    ;;
  tai-anh-len)
    chon_tab_chatgpt; giu_focus
    F="$(python3 -c 'import os,sys;print(os.path.abspath(sys.argv[1]))' "$1")"   # đường dẫn tương đối → "Tệp trống"
    [ -s "$F" ] || { echo "LOI: khong thay file $F"; exit 3; }
    $AB upload 'input[aria-label="Đính kèm ảnh"]' "$F" >/dev/null 2>&1 || $AB upload 'input[type="file"]' "$F" >/dev/null
    # Chờ tải xong theo điều kiện (25/11: ảnh ~1,2 giây): ô nhập có nút "Loại bỏ <tên tệp>" và hết vòng tiến độ. Tối đa 20 giây.
    TEN_TEP="$(basename "$F")"; TEN_JS="$(printf '%s' "$TEN_TEP" | tr -d "'\"\\\\")"   # 30/11: ${TEN_TEP//'/} trong chuỗi "…" làm hỏng lệnh JS → luôn rỗng, chờ đủ 66 vòng (~21 giây)
    for i in $(seq 1 66); do
      xong=$($AB eval "(()=>{const f=(document.querySelector('#prompt-textarea')||document.body).closest('form')||document; const co=[...f.querySelectorAll('button')].some(b=>(b.getAttribute('aria-label')||'').includes('$TEN_JS')); const quay=f.querySelectorAll('[role=progressbar], circle').length; return co&&!quay?'XONG':'CHUA'})()" 2>/dev/null | tr -d '"')
      [ "$xong" = "XONG" ] && break; sleep 0.3
    done
    for i in 1 2 3 4; do [ -n "$($AB eval "$JS_HOP_DL" 2>/dev/null | tr -d '"')" ] && break; sleep 0.5; done
    dong_hop_dung_luong
    loi=$($AB eval '(()=>/Tệp trống|tải lên thất bại|upload failed/i.test(document.body.innerText)?"LOI":"OK")()' | tr -d '"')
    [ "$loi" = "OK" ] || { echo "LOI_TAI_LEN $F"; exit 3; }
    echo "DA_DINH_KEM $F"
    ;;
  cung-tin)
    # 30/11: tin cuối của mình trong cuộc trò chuyện đang mở có đúng là câu lệnh trong <file> không (chạy lại sau khi hết giờ chờ:
    # ChatGPT vẫn đang viết hoặc đã viết xong → khỏi gửi lại). Đúng thì in CUNG và đặt mốc để lệnh "cho" chờ đúng câu trả lời đó.
    F_TIN="$1"; [ -s "$F_TIN" ] || { echo "KHAC"; exit 0; }
    MAU=$(python3 -c "import sys,re; print(re.sub(r'\s+',' ',open(sys.argv[1],encoding='utf-8').read()).strip()[:300])" "$F_TIN")
    KQ=$($AB eval "(()=>{const u=[...document.querySelectorAll('[data-content-search-unit-key]')]; const vai=e=>(e.getAttribute('data-content-search-unit-key')||'').split(':').pop(); const us=u.filter(e=>vai(e)==='user'); if(!us.length) return 'KHAC|0'; const cu=us[us.length-1]; const sau=u.slice(u.indexOf(cu)+1); if(sau.some(e=>vai(e)==='user')) return 'KHAC|0'; const t=cu.innerText.replace(/\s+/g,' ').trim(); const m=$(python3 -c "import json,sys; print(json.dumps(sys.argv[1]))" "$MAU"); return (t.includes(m.slice(0,200))?'CUNG':'KHAC')+'|'+sau.filter(e=>vai(e)==='assistant').length})()" 2>/dev/null | tr -d '"')
    if [ "${KQ%%|*}" = "CUNG" ]; then
      echo $(( $(dem_tl) - ${KQ##*|} )) > "$N0_FILE"
      # khoá lượt trả lời ngay TRƯỚC tin của mình (câu trả lời sau tin đó, nếu có, là câu cần lấy)
      $AB eval "(()=>{const u=[...document.querySelectorAll('[data-content-search-unit-key]')]; const vai=e=>(e.getAttribute('data-content-search-unit-key')||'').split(':').pop(); const us=u.filter(e=>vai(e)==='user'); const cu=us[us.length-1]; const truoc=u.slice(0,u.indexOf(cu)).filter(e=>vai(e)==='assistant'); return truoc.length?truoc[truoc.length-1].getAttribute('data-content-search-unit-key'):''})()" 2>/dev/null | tr -d '"' > "$K0_FILE"
      echo "CUNG"
    else echo "KHAC"; fi
    ;;
  cho)
    # Xong khi: đã có câu trả lời MỚI (nhiều hơn lúc gửi) VÀ không còn nút Ngừng, hoặc độ dài ổn định 15s
    MAX="${1:-300}"; t=0; last=-1; stable=0; N0=$(cat "$N0_FILE" 2>/dev/null || echo 0)
    sleep 2
    while [ $t -lt "$MAX" ]; do
      chon_tab_chatgpt
      # ChatGPT lỗi kết nối phía họ (24/11: "Không nhận được phản hồi từ ChatGPT") → báo ngay, đừng chờ hết giờ
      if [ "$($AB eval '/Không nhận được phản hồi từ ChatGPT|Something went wrong|Đã xảy ra lỗi/.test(document.body.innerText)' 2>/dev/null | tr -d '"')" = "true" ]; then
        echo "LOI_CHATGPT: không nhận được phản hồi → mở chat mới (chatgpt.sh moi) rồi gửi lại; đừng bấm Thử lại (bấm là mất tin)"; exit 4; fi
      n=$(dem_tl); if [ "${n:-0}" -le "${N0:-0}" ] && [ "$(co_tl_moi)" != 1 ]; then sleep 2; t=$((t+2)); continue; fi   # 30/11: đếm hoặc khoá lượt trả lời
      busy=$($AB eval "$JS_BAN" 2>/dev/null | tr -d '"')
      len=$($AB eval '(()=>{const m=[...document.querySelectorAll("[data-message-author-role=\"assistant\"], [data-markdown-text-style=\"assistant-message\"]")]; return m.length? m[m.length-1].innerText.length : 0})()' 2>/dev/null | tr -d '"')
      if [ "$busy" = "false" ] && [ "${len:-0}" -gt 0 ]; then sleep 1; echo "XONG sau ${t}s ($len ky tu)"; exit 0; fi
      if [ "$len" = "$last" ] && [ "${len:-0}" -gt 0 ]; then stable=$((stable+1)); else stable=0; fi
      if [ $stable -ge 3 ]; then echo "XONG (on dinh) sau ${t}s ($len ky tu)"; exit 0; fi
      last="$len"; sleep 2; t=$((t+2))
    done
    echo "HET_GIO ${MAX}s"; exit 2
    ;;
  cho-anh)
    # Chờ ảnh mới vẽ xong rồi trả về NGAY (25/11: trước đây 8 giây mới kiểm 1 lần + chờ thêm 5 giây → chậm).
    # Xong khi: số ảnh "được tạo" (>=512px, đã tải) > N VÀ không còn nút Ngừng VÀ link ảnh cuối đứng yên qua 2 lần kiểm.
    N="${1:-0}"; MAX="${2:-300}"; t0=$(date +%s); cu=""; on=0
    # 26/11 (bài 08/12): ChatGPT báo "Lượt tạo ảnh chưa thành công… Không tạo được ảnh" mà máy không nhận ra → chờ hết 300s.
    # Giờ đọc ~900 ký tự cuối trang để bắt câu báo lỗi; ChatGPT đứng yên ~20s mà không có ảnh mới, không "Đang tạo" → trả lời chữ, mã 6.
    # 27/11: tin trả lời cuối báo hết lượt vẽ ảnh của gói → mã 8 (HET_LUOT_ANH … có lại lượt sau HH:MM).
    JS_ANH='(()=>{const a=[...document.querySelectorAll("main img")].filter(i=>i.complete && i.naturalWidth>=512 && /được tạo|generated/i.test(i.alt||"")); const ban=!![...document.querySelectorAll("button")].find(b=>(/^(dừng|ngừng|stop)/i.test(b.getAttribute("aria-label")||"")||/stop-button/.test(b.getAttribute("data-testid")||""))&&b.offsetWidth>0&&b.offsetHeight>0); const m=document.querySelector("main"); const duoi=(m?m.innerText:document.body.innerText).slice(-900); const loi=/Không nhận được phản hồi từ ChatGPT|Không tạo được ảnh|tạo ảnh chưa thành công|chưa thành công do công cụ|Something went wrong|Đã xảy ra lỗi|đã đạt (đến )?giới hạn|reached (the|your) (current )?limit|vi phạm chính sách|content policy|không thể tạo|couldn.t generate|unable to generate|image generation failed/i.test(duoi); const dang=/Đang tạo hình ảnh|Đang tạo ảnh|Creating image|Generating image/i.test(duoi); const u=[...document.querySelectorAll("[data-content-search-unit-key]")]; const cuoi=u[u.length-1]; const tlCuoi=(cuoi&&/:assistant$/.test(cuoi.getAttribute("data-content-search-unit-key")||""))?cuoi.innerText:(u.length?"":duoi); let het=""; if(/không còn đủ lượt|hết lượt (tạo|vẽ|sử dụng)|có thêm lượt sau|giới hạn tạo (hình )?ảnh|image generation limit|hit (the|your) [a-z ]*limit|more images? (after|at|in) /i.test(tlCuoi)){const g=tlCuoi.match(/sau\s*(\d{1,2}[:h]\d{2})|after\s*(\d{1,2}:\d{2}(\s*[AP]M)?)/i); het=g?(g[1]||g[2]):"?";} const coTl=(cuoi&&/:assistant$/.test(cuoi.getAttribute("data-content-search-unit-key")||"")&&cuoi.innerText.trim().length>20)?1:0; return a.length+"|"+(ban?1:0)+"|"+(loi?1:0)+"|"+(dang?1:0)+"|"+het+"|"+coTl+"|"+(a.length?(a[a.length-1].currentSrc||a[a.length-1].src).slice(-80):"")})()'
    im=0
    while [ $(( $(date +%s) - t0 )) -lt "$MAX" ]; do
      chon_tab_chatgpt
      out=$($AB eval "$JS_ANH" 2>/dev/null | tr -d '"')   # tách riêng: IFS='|' đặt trước read làm hỏng việc tách lệnh $AB
      IFS='|' read -r c ban loi dang het cotl src <<< "$out"
      da=$(( $(date +%s) - t0 ))
      MOI=$($AB eval "(()=>{const cu=new Set(($(python3 -c "import json,sys; print(json.dumps(open(sys.argv[1]).read().strip()))" "$A0_FILE" 2>/dev/null || echo '""')).split(',').filter(Boolean)); const ds=($JS_MA_ANH).split(',').filter(Boolean); return ds.filter(k=>!cu.has(k)).length})()" 2>/dev/null | tr -d '"')
      [ -s "$A0_FILE" ] && [ "${MOI:-0}" -gt 0 ] 2>/dev/null && c=$(( N + 1 ))   # có ảnh mã mới = có ảnh mới (dù số đếm không tăng)
      if [ -n "$het" ] && [ "$ban" = "0" ]; then   # 27/11: gói ChatGPT hết lượt vẽ ảnh ("có thêm lượt sau 22:08") → dừng ngay, gửi lại cũng vô ích
        echo "HET_LUOT_ANH sau ${da}s: ChatGPT hết lượt vẽ ảnh của gói$([ "$het" != "?" ] && echo ", có lại lượt sau $het")"; exit 8; fi
      if [ "${c:-0}" -gt "$N" ] && [ "$ban" = "0" ]; then
        if [ "$src" = "$cu" ]; then on=$((on+1)); else on=0; cu="$src"; fi
        if [ $on -ge 1 ]; then echo "CO_ANH sau ${da}s (tong $c anh)"; exit 0; fi
      elif [ "$loi" = "1" ] && [ "$ban" = "0" ] && [ $da -ge 6 ]; then
        echo "LOI_CHATGPT_ANH sau ${da}s: ChatGPT báo không tạo được ảnh / lỗi / giới hạn"; exit 4
      elif [ "$ban" = "0" ] && [ "$dang" = "0" ] && [ "${c:-0}" -le "$N" ] && [ "$cotl" != "0" ]; then   # 30/11: chỉ khi ChatGPT ĐÃ trả lời (bằng chữ); còn im thì chờ tiếp
        im=$((im+1))
        if [ $da -ge 30 ] && [ $im -ge 14 ]; then echo "CHATGPT_KHONG_VE sau ${da}s: ChatGPT trả lời chữ, không có ảnh mới"; exit 6; fi
      else
        im=0
      fi
      sleep 1.5
    done
    echo "HET_GIO_CHO_ANH ${MAX}s"; exit 2
    ;;
  dem-anh)
    $AB eval "$JS_MA_ANH" 2>/dev/null | tr -d '"' > "$A0_FILE"   # 30/11: nhớ mã ảnh đang có → cho-anh nhận ảnh MỚI theo mã, không chỉ theo số đếm
    $AB eval '[...document.querySelectorAll("main img")].filter(i=>i.complete && i.naturalWidth>=512 && /được tạo|generated/i.test(i.alt||"")).length' | tr -d '"' ;;
  tra-loi)
    chon_tab_chatgpt
    OUT="$1"
    # 25/11 (bài 2026-11-30-K2): câu trả lời dài thì các khung code nằm ngoài màn hình bị ChatGPT ẩn khi vẽ → innerText RỖNG
    # (máy tưởng ChatGPT thiếu khối C1/C2/CAPCUT…, dừng mã 5 dù ChatGPT viết đủ). Giờ: khung code lấy textContent (bỏ thanh
    # "Văn bản thuần túy/Sao chép" có data-markdown-copy="exclude"), đoạn thường lấy innerText, rỗng thì textContent.
    $AB eval '(()=>{const m=[...document.querySelectorAll("[data-message-author-role=\"assistant\"], [data-markdown-text-style=\"assistant-message\"]")]; if(!m.length) return "KHONG_CO_TRA_LOI"; let g=m[m.length-1]; g=g.querySelector("[data-markdown-text-style=\"assistant-message\"]")||g; const lay=(el)=>{ if(el.matches("[data-code-block],pre")||el.querySelector("[data-code-block],pre")){ const c=el.cloneNode(true); c.querySelectorAll("[data-markdown-copy=\"exclude\"],button").forEach(x=>x.remove()); return c.textContent; } const t=el.innerText; return (t&&t.trim())?t:el.textContent; }; const con=[...g.children]; if(!con.length) return g.innerText||g.textContent; return con.map(lay).join("\n\n");})()' \
      | python3 -c "import sys,json; s=sys.stdin.read().strip();
try: s=json.loads(s)
except Exception: pass
open(sys.argv[1],'w').write(s); print('DA_LUU', len(s), 'ky tu')" "$OUT"
    ;;
  tai-anh)
    chon_tab_chatgpt
    OUT="$1"; VT="${2:-1}"   # VT=1: ảnh cuối cùng, 2: ảnh kế cuối...
    $AB eval '(async()=>{
      const imgs=[...document.querySelectorAll("main img")].filter(i=>i.naturalWidth>=512 && /được tạo|generated/i.test(i.alt||""));
      if(!imgs.length) return JSON.stringify({err:"KHONG_THAY_ANH"});
      const k=imgs.length-'"$VT"'; if(k<0) return JSON.stringify({err:"KHONG_DU_ANH"});
      const src=imgs[k].currentSrc||imgs[k].src;
      try{
        const r=await fetch(src,{credentials:"include"}); const b=await r.blob();
        const d=await new Promise(res=>{const f=new FileReader(); f.onload=()=>res(f.result); f.readAsDataURL(b);});
        return JSON.stringify({src, data:d.split(",")[1], w:imgs[k].naturalWidth, h:imgs[k].naturalHeight});
      }catch(e){ return JSON.stringify({err:String(e), src}); }
    })()' | python3 -c "
import sys,json,base64,subprocess
raw=sys.stdin.read().strip()
d=json.loads(raw)
if isinstance(d,str): d=json.loads(d)
out=sys.argv[1]
if d.get('data'):
    open(out,'wb').write(base64.b64decode(d['data'])); print('DA_TAI', out, d.get('w'),'x',d.get('h'))
elif d.get('src','').startswith('http'):
    subprocess.run(['curl','-sL','-o',out,d['src']],check=True); print('DA_TAI (curl)', out)
else:
    print('LOI', d.get('err')); sys.exit(3)
" "$OUT"
    ;;
  dong-hop)   # đóng hộp báo "bộ nhớ tệp đầy" nếu đang hiện
    dong_hop_dung_luong 2>&1; echo OK ;;
  url)
    $AB get url ;;
  *)
    sed -n 2,13p "$0"; exit 1 ;;
esac
