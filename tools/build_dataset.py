#!/usr/bin/env python3
"""Gộp danh sách Reels (kenh_<id>.json) + metadata yt-dlp (meta/<id>.json) -> dataset.json
Dùng: python3 tools/build_dataset.py data/channel_scan
"""
import json, os, re, sys, glob, datetime

def parse_views(v):
    v = (v or '').replace(',', '.').strip()
    m = re.match(r'([\d.]+)\s*(K|triệu|tr|M)?', v)
    if not m: return None
    n = float(m.group(1)); u = m.group(2)
    return int(n*1000) if u == 'K' else int(n*1_000_000) if u else int(n)

def main(folder):
    rows = []
    for f in sorted(glob.glob(os.path.join(folder, 'kenh_*.json'))):
        ch = json.load(open(f))
        for i, r in enumerate(ch['reels']):
            if isinstance(r, list): r = {'id': r[0], 'views': r[1]}
            mp = os.path.join(folder, 'meta', f"{r['id']}.json")
            m = {}
            if os.path.exists(mp) and os.path.getsize(mp) > 0:
                try: m = json.loads(open(mp).read().strip().splitlines()[-1])
                except Exception: pass
            title = m.get('title') or ''
            rx = re.search(r'([\d.,]+[KM]?) reactions', title)
            ts = m.get('timestamp')
            rows.append(dict(
                channel=ch['name'].strip(), page_id=ch['page_id'], id=r['id'],
                url=f"https://www.facebook.com/reel/{r['id']}/",
                views=parse_views(r['views']), views_txt=r['views'],
                caption=(m.get('description') or '').strip(),
                duration=m.get('duration'), date=m.get('upload_date'),
                hour_vn=(datetime.datetime.fromtimestamp(ts, datetime.UTC).hour + 7) % 24 if ts else None,
                reactions=rx.group(1) if rx else None, thumb=r.get('thumb')))
    out = os.path.join(folder, 'dataset.json')
    json.dump(rows, open(out, 'w'), ensure_ascii=False, indent=1)
    print(f"{len(rows)} reels -> {out}")

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'data/channel_scan')
