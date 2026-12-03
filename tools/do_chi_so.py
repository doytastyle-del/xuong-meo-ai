#!/usr/bin/env python3
"""Chụp số liệu cả 3 kênh của anh (mỗi kênh 1 thư mục data/chi-so/<K>/) + khớp với registry + tính view mốc 24h/72h/7 ngày + chỉ số tương đối.
Dùng: FLOW_CDP=9222 python3 tools/do_chi_so.py [--khong-quet]
  --khong-quet: không quét lại, chỉ tính lại từ ảnh chụp sẵn có.
"""
import json, os, re, sys, subprocess, datetime, difflib, statistics, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CFG = json.load(open("config/kenh.json", encoding="utf-8"))
NOW = datetime.datetime.now(datetime.timezone.utc)
NGAY = datetime.date.today().isoformat()
DIR = "data/chi-so"; META = os.path.join(DIR, "meta")

def parse_views(v):
    v = (v or "").replace(",", ".").strip()
    m = re.match(r"([\d.]+)\s*(K|triệu|tr|M)?", v)
    if not m: return None
    n = float(m.group(1)); u = m.group(2)
    return int(n * 1000) if u == "K" else int(n * 1_000_000) if u else int(n)

def meta(reel_id):
    p = os.path.join(META, f"{reel_id}.json")
    if not (os.path.exists(p) and os.path.getsize(p) > 0):
        out = subprocess.run(["yt-dlp", "--no-update", "--socket-timeout", "30", "--skip-download", "--dump-json",
                              f"https://www.facebook.com/reel/{reel_id}/"], capture_output=True, text=True)
        open(p, "w").write(out.stdout)
    try:
        return json.loads(open(p).read().strip().splitlines()[-1])
    except Exception:
        return {}

def interp(hist, post_ts, hours):
    """Nội suy view tại mốc `hours` sau khi đăng từ lịch sử [(ts, views)]."""
    target = post_ts + hours * 3600
    pts = sorted(hist)
    before = [p for p in pts if p[0] <= target]
    after = [p for p in pts if p[0] >= target]
    if before and after:
        (t0, v0), (t1, v1) = before[-1], after[0]
        if t1 == t0: return v0, "chinh_xac"
        return int(v0 + (v1 - v0) * (target - t0) / (t1 - t0)), "noi_suy"
    if before and not after:
        return None, "chua_toi"          # video chưa đủ tuổi
    if after and not before:
        # chụp đầu tiên đã trễ hơn mốc → ước lượng tỷ lệ theo thời gian (thô)
        t1, v1 = after[0]
        age1 = max(1, (t1 - post_ts) / 3600)
        return int(v1 * min(1.0, hours / age1)), "uoc_luong"
    return None, "khong_co"

def main():
    kenh_co_page = [k for k in CFG["cac_kenh"] if k.get("page_id")]
    if not kenh_co_page:
        print("CHUA_CO_KENH: dán link kênh Facebook cho ít nhất 1 nhân vật (app → Nhân vật → Sửa), app tự điền page_id."); return
    for k in kenh_co_page:
        print(f"\n######## {k['ma']} · {k['ten_kenh']} ########")
        mot_kenh(k)

def mot_kenh(K):
    global DIR, META
    DIR = os.path.join("data/chi-so", K["ma"]); META = os.path.join(DIR, "meta")
    os.makedirs(META, exist_ok=True)
    snap_path = os.path.join(DIR, f"{NGAY}.json")
    if "--khong-quet" not in sys.argv:
        raw = os.path.join(DIR, f"_quet_{NGAY}.json")
        subprocess.run(["tools/scan_reels.sh", str(K["page_id"]), raw], check=True, env=os.environ.copy())
        reels = json.load(open(raw))["reels"]
        snap = {"ts": NOW.timestamp(), "ngay": NGAY,
                "reels": {(r[0] if isinstance(r, list) else r["id"]): parse_views(r[1] if isinstance(r, list) else r["views"]) for r in reels}}
        json.dump(snap, open(snap_path, "w"), ensure_ascii=False, indent=1)
        os.remove(raw)
    snaps = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(DIR, "20*.json")))]
    if not snaps:
        print("CHUA_CO_ANH_CHUP"); return
    latest = snaps[-1]["reels"]

    reg_all = json.load(open("data/registry.json", encoding="utf-8"))
    reg = [e for e in reg_all if e.get("kenh") == K["ma"]]
    known = {e.get("reel_id") for e in reg_all if e.get("reel_id")}
    cho = [e for e in reg if e.get("trang_thai") == "cho_dang" and not e.get("reel_id")]
    # Khớp video mới đăng với registry theo caption
    if cho:
        for rid in list(latest)[:30]:          # 30 Reels mới nhất
            if rid in known: continue
            m = meta(rid); cap = (m.get("description") or "").strip()
            if not cap: continue
            best, score = None, 0
            for e in cho:
                s = difflib.SequenceMatcher(None, cap[:300].lower(), (e.get("caption") or "")[:300].lower()).ratio()
                if s > score: best, score = e, s
            if best and score >= 0.6:
                best.update(reel_id=rid, trang_thai="da_dang", do_khop_caption=round(score, 2),
                            ngay_dang=datetime.datetime.fromtimestamp(m.get("timestamp") or NOW.timestamp(), datetime.timezone.utc).isoformat(),
                            post_ts=m.get("timestamp"))
                cho.remove(best); known.add(rid)
    # Tính view theo mốc
    for e in reg:
        rid = e.get("reel_id")
        if not rid: continue
        if not e.get("post_ts"):
            e["post_ts"] = meta(rid).get("timestamp")
        hist = [(s["ts"], s["reels"][rid]) for s in snaps if rid in s["reels"] and s["reels"][rid] is not None]
        e["views_hien_tai"] = latest.get(rid)
        if e.get("post_ts"):
            e["views"] = {}
            for lab, h in [("24h", 24), ("72h", 72), ("7d", 168)]:
                v, kieu = interp(hist, e["post_ts"], h)
                if v is not None: e["views"][lab] = v; e["views"][lab + "_kieu"] = kieu
    # Chỉ số tương đối
    v72 = [e for e in reg if e.get("views", {}).get("72h")]
    v72.sort(key=lambda e: e.get("post_ts") or 0)
    all_now = [v for v in latest.values() if v]
    base_kenh = statistics.median(all_now) if all_now else None
    for i, e in enumerate(v72):
        prev = [x["views"]["72h"] for x in v72[max(0, i - 20):i]]
        base = statistics.median(prev) if len(prev) >= 5 else base_kenh
        if base: e["chi_so_tuong_doi"] = round(e["views"]["72h"] / base, 2)
    json.dump(reg_all, open("data/registry.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"ANH_CHUP {NGAY}: {len(latest)} Reels, trung vị kênh hiện tại {base_kenh:,.0f}" if base_kenh else f"ANH_CHUP {NGAY}")
    print("ma | reel_id | view hiện tại | 24h | 72h | 7d | chỉ số")
    for e in reg:
        if e.get("reel_id"):
            v = e.get("views", {})
            print(f"{e['ma']} | {e['reel_id']} | {e.get('views_hien_tai')} | {v.get('24h','-')} | {v.get('72h','-')} | {v.get('7d','-')} | {e.get('chi_so_tuong_doi','-')}")
    con_cho = [e["ma"] for e in reg if e.get("trang_thai") == "cho_dang"]
    if con_cho: print("CHUA_KHOP (chưa đăng hoặc caption bị sửa nhiều):", ", ".join(con_cho))

if __name__ == "__main__":
    main()
