#!/bin/bash
# Tạo 1 dự án Google Flow mới cho kênh (anh chốt 26/11/2026: mục Nhân vật tự tạo dự án, không cần anh dán link).
# Mở trang chủ Flow trong Chrome agent → bấm "Dự án mới" (toạ độ) → chờ link /project/<id> → đặt tên dự án → ghi config/kenh.json.
# Không tốn tín dụng, không xoá gì, không đổi cài đặt tài khoản.
# Dùng: tools/flow-tao-du-an.sh <K> ["tên dự án"]
# Dòng máy đọc cho app: @@KET_QUA XONG <link> · @@KET_QUA DUNG <lý do>
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT" || exit 1
[ -f app/.path ] && export PATH="$(cat app/.path):$PATH"
K="$1"; TEN="${2:-Xưởng Mẹo $1}"
[[ "$K" =~ ^K[0-9]+$ ]] || { sed -n 2,6p "$0"; exit 1; }
AB=(agent-browser --cdp "${FLOW_CDP:-9222}" --session flow)
dung() { echo "DỪNG: $1"; echo "@@KET_QUA DUNG $1"; exit 1; }
bam() {  # bam "<biểu thức JS trả về phần tử>": bấm chuột thật vào giữa phần tử
  local P X Y
  P=$("${AB[@]}" eval "(()=>{const e=($1); if(!e) return ''; e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); return Math.round(r.x+r.width/2)+' '+Math.round(r.y+r.height/2)})()" 2>/dev/null | tr -d '"')
  [ -n "$P" ] || return 1
  read -r X Y <<< "$P"; "${AB[@]}" mouse move "$X" "$Y" >/dev/null; sleep 0.3; "${AB[@]}" mouse down >/dev/null; sleep 0.08; "${AB[@]}" mouse up >/dev/null
}

tools/mo-chrome-agent.sh >/dev/null 2>&1 || dung "Chrome agent (Flow) không mở được"
echo "Mở trang chủ Flow"
"${AB[@]}" open "https://flow.google.com/?hl=vi" >/dev/null 2>&1   # 01/12: giao diện tiếng Việt dù tài khoản để tiếng Anh; "${AB[@]}" wait 3500 >/dev/null
DN=$("${AB[@]}" eval '/Đăng nhập|Sign in/.test(document.body.innerText.slice(0,2000)) && !document.querySelector("[aria-label*=\"Tài khoản Google\"],[aria-label*=\"Google Account\"]") ? "CHUA" : "OK"' 2>/dev/null | tr -d '"')
[ "$DN" = "OK" ] || dung "Flow chưa đăng nhập (Cài đặt → Tài khoản → Mở cửa sổ Chrome để đăng nhập Flow)"
CU=$("${AB[@]}" eval 'JSON.stringify([...document.querySelectorAll("a[href*=\"/project/\"]")].map(a=>a.href.split("?")[0]))' 2>/dev/null)

echo "Bấm \"Dự án mới\""
bam '[...document.querySelectorAll("button,[role=button],a")].find(e=>e.offsetWidth>0 && /Dự án mới|New project/i.test(e.innerText||e.getAttribute("aria-label")||""))' || dung "không thấy nút \"Dự án mới\" trên trang chủ Flow (giao diện đổi?)"
URL=""
for i in $(seq 1 40); do
  sleep 0.5
  U=$("${AB[@]}" eval 'location.href' 2>/dev/null | tr -d '"')
  if [[ "$U" =~ /project/[A-Za-z0-9-]+ ]]; then URL="$(echo "$U" | sed -E 's#(/project/[A-Za-z0-9-]+).*#\1#')"; break; fi
done
[ -n "$URL" ] || dung "bấm \"Dự án mới\" nhưng chưa thấy mở dự án sau 20 giây"
echo "Đã tạo dự án: $URL"

# đặt tên dự án (lỗi thì bỏ qua, chỉ là tên hiển thị)
"${AB[@]}" wait 2500 >/dev/null
DOI=$("${AB[@]}" eval '(()=>{const e=[...document.querySelectorAll("input,[contenteditable=true]")].find(x=>x.offsetWidth>0 && /tiêu đề|title|tên dự án|project name|Văn bản có thể chỉnh sửa|Editable text/i.test((x.getAttribute("aria-label")||"")+(x.getAttribute("placeholder")||""))); return e?"CO":"KHONG"})()' 2>/dev/null | tr -d '"')
if [ "$DOI" = "CO" ]; then
  bam '[...document.querySelectorAll("input,[contenteditable=true]")].find(x=>x.offsetWidth>0 && /tiêu đề|title|tên dự án|project name|Văn bản có thể chỉnh sửa|Editable text/i.test((x.getAttribute("aria-label")||"")+(x.getAttribute("placeholder")||"")))' \
    && { "${AB[@]}" eval '(()=>{const e=document.activeElement; if(e&&e.select) e.select(); return 1})()' >/dev/null 2>&1   # chọn hết tên cũ (phím Cmd+A không ăn ô này)
         "${AB[@]}" keyboard inserttext "$TEN" >/dev/null 2>&1; "${AB[@]}" press Enter >/dev/null 2>&1; echo "Đặt tên dự án: $TEN"; }
else
  echo "Chưa đặt được tên dự án (không thấy ô tên ngay trong dự án), anh đổi tên trong Flow sau nếu muốn"
fi

python3 - "$K" "$URL" <<'PY'
import json, os, sys
k, url = sys.argv[1], sys.argv[2]
p = "config/kenh.json"; c = json.load(open(p, encoding="utf-8"))
for x in c["cac_kenh"]:
    if x["ma"] == k:
        x["flow_project_url"] = url
t = p + ".tmp"; open(t, "w", encoding="utf-8").write(json.dumps(c, ensure_ascii=False, indent=2) + "\n"); os.replace(t, p)
PY
echo "@@KET_QUA XONG $URL"
