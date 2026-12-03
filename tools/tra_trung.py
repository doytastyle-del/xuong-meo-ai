#!/usr/bin/env python3
"""Tra trùng 1 đề tài với 3 kênh tham chiếu (dataset.json) + kênh mình (registry.json).
Dùng: python3 tools/tra_trung.py "từ khoá 1" ["từ khoá 2" ...]
Mỗi từ khoá có thể gồm nhiều biến thể ngăn bởi '|', ví dụ "ron tủ lạnh|gioăng|ron cao su".
In ra mọi video khớp (sắp theo view), để biên kịch dán kết quả vào trường trung_kenh_tham_chieu.
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main(kws):
    ds = json.load(open(os.path.join(ROOT, "data/channel_scan/dataset.json"), encoding="utf-8"))
    reg = json.load(open(os.path.join(ROOT, "data/registry.json"), encoding="utf-8"))
    for kw in kws:
        pat = re.compile("|".join(re.escape(x.strip()) for x in kw.split("|")), re.I)
        hits = sorted([r for r in ds if pat.search(r.get("caption") or "")], key=lambda r: -(r["views"] or 0))
        mine = [e for e in reg if pat.search((e.get("caption") or "") + " " + (e.get("tieu_de") or ""))]
        print(f"== '{kw}': {len(hits)} video kênh tham chiếu, {len(mine)} video kênh mình")
        for r in hits[:8]:
            print(f"   {r['views_txt']:>10} | {r['channel'][:12]:12s} | {r['date']} | {r['caption'][:120].replace(chr(10),' ')}")
        for e in mine:
            print(f"   [KÊNH MÌNH] {e.get('ma')} {e.get('ngay_tao')} {e.get('tieu_de')}")
        if not hits and not mine:
            print("   (không trùng)")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    main(sys.argv[1:])
