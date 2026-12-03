#!/usr/bin/env python3
"""Đo độ khớp giữa điểm chấm và view thật (Spearman), để hiệu chỉnh bộ chấm.
Đầu vào: JSON list [{"id":..., "tong": 93, "chi_tiet": {"tuong_phan": 22, ...}, "views": 123000}, ...]
Dùng: python3 tools/hieu_chinh.py <file_diem.json> [nguong=95]
"""
import json, math, sys, statistics

def rank(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs); i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]: j += 1
        for k in range(i, j + 1): r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r

def spearman(a, b):
    if len(a) < 3: return float("nan")
    ra, rb = rank(a), rank(b)
    ma, mb = statistics.mean(ra), statistics.mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den if den else float("nan")

def main(path, nguong=95):
    rows = [r for r in json.load(open(path, encoding="utf-8")) if r.get("views")]
    lv = [math.log10(max(1, r["views"])) for r in rows]
    print(f"n = {len(rows)}")
    print(f"Spearman(tổng điểm, log view) = {spearman([r['tong'] for r in rows], lv):.3f}")
    keys = sorted({k for r in rows for k in r.get("chi_tiet", {})})
    print("Theo tiêu chí:")
    for k in keys:
        print(f"  {k:16s} {spearman([r['chi_tiet'].get(k, 0) for r in rows], lv):+.3f}")
    med = statistics.median(r["views"] for r in rows)
    hi = [r for r in rows if r["tong"] >= nguong]
    if hi:
        p = sum(1 for r in hi if r["views"] > med) / len(hi)
        print(f"Bài ≥{nguong}: {len(hi)} bài, {p:.0%} vượt trung vị view ({med:,.0f}). Cần ≥ 60%.")
    else:
        print(f"Không có bài nào ≥{nguong}.")
    # nhóm điểm
    for lo, hi_ in [(0, 80), (80, 90), (90, 95), (95, 101)]:
        g = [r["views"] for r in rows if lo <= r["tong"] < hi_]
        if g: print(f"  điểm {lo}-{hi_-1}: n={len(g)} trung vị view {statistics.median(g):,.0f}")

if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 95)
