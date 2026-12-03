#!/bin/bash
# Quét toàn bộ Reels công khai của 1 trang Facebook -> JSON [id, views_text]
# Dùng: tools/scan_reels.sh <page_id|tên trang> <output.json>   (mã số → profile.php?id=…; tên trang → facebook.com/<tên>/reels/)
#   Đặt FLOW_CDP=9222 để dùng Chrome agent đã đăng nhập Facebook (không bị tường đăng nhập, lấy đủ mọi Reels).
#   Không đặt: dùng trình duyệt ẩn danh (một số page chỉ lấy được ~20 Reels).
set -e
PAGE_ID="$1"; OUT="$2"
SESSION="scan_$PAGE_ID"
if [ -n "$FLOW_CDP" ]; then AB_OPTS=(--cdp "$FLOW_CDP"); else AB_OPTS=(--session "$SESSION"); fi
if [[ "$PAGE_ID" =~ ^[0-9]+$ ]]; then TRANG="https://www.facebook.com/profile.php?id=${PAGE_ID}&sk=reels_tab"; else TRANG="https://www.facebook.com/${PAGE_ID}/reels/"; fi
agent-browser "${AB_OPTS[@]}" open "$TRANG" >/dev/null
agent-browser "${AB_OPTS[@]}" wait 4000 >/dev/null
# Đóng popup "Xem thêm trên Facebook" (nếu có) để trang cuộn được
agent-browser "${AB_OPTS[@]}" eval '(()=>{const b=document.querySelector("[role=dialog] [aria-label=\"Đóng\"], [role=dialog] [aria-label=\"Close\"]"); if(b) b.click(); return !!b})()' >/dev/null 2>&1 || true
agent-browser "${AB_OPTS[@]}" wait 1500 >/dev/null
agent-browser "${AB_OPTS[@]}" eval '(async () => {
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  let last=0, stable=0;
  for (let i=0;i<120 && stable<4;i++){
    const x=document.querySelector("[role=dialog] [aria-label=\"Đóng\"], [role=dialog] [aria-label=\"Close\"]"); if(x){x.click(); await sleep(800);}
    window.scrollTo(0, document.body.scrollHeight); await sleep(2200);
    const n=new Set([...document.querySelectorAll("a[href*=\"/reel/\"]")].map(a=>a.href.split("?")[0])).size;
    if(n===last) stable++; else {stable=0; last=n;}
  }
  const seen=new Set(); const out=[];
  document.querySelectorAll("a[href*=\"/reel/\"]").forEach(a=>{const h=a.href.split("?")[0]; if(seen.has(h))return; seen.add(h); out.push([h.split("/reel/")[1].replace("/",""),(a.innerText||"").trim()]);});
  const name=(document.querySelector("h1")||{}).innerText||"";
  return JSON.stringify({page_id:"'"$PAGE_ID"'", name, scanned_at:new Date().toISOString(), reels:out});
})()' > "$OUT.raw"
[ -z "$FLOW_CDP" ] && agent-browser --session "$SESSION" close >/dev/null 2>&1 || true
python3 - "$OUT.raw" "$OUT" <<'PY'
import json,sys
raw=open(sys.argv[1]).read().strip()
d=json.loads(raw)
if isinstance(d,str): d=json.loads(d)
json.dump(d,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
print(d['name'], len(d['reels']), 'reels')
PY
rm -f "$OUT.raw"
