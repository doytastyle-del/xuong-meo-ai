#!/usr/bin/env python3
"""Tự sửa từ dễ bị Flow chặn trong các khối prompt TIẾNG ANH (30/11/2026), thay vì nhờ ChatGPT viết lại cả 9 khối (~100 nghìn ký tự, 5–8 phút)
chỉ vì 1 chữ. Chỉ đụng các khối ANH_TRUOC, ANH_SAU, ANH_Ck, C1…CN; KHÔNG đụng dòng Script: "…" (lời thoại), KICH_BAN, CAPTION, GHIM.
  - Viết lại theo mẫu an toàn: "makes … contact (with)" → "touches", "in contact with" → "touching", "contact" → "touch".
  - Từ còn lại (vd "not a real person", "no children", "no fire"): bỏ nguyên câu chứa từ đó (thường là câu phủ định).
30/11: caption quá 5 hashtag → giữ #meovat (kênh tiếng Việt) + hashtag kênh, rồi lấy thêm theo thứ tự cho đủ 5.
Dùng: python3 tools/sua_tu_cam.py <tra_loi.txt> [mã kênh]   (sửa tại chỗ, bản gốc cất <tra_loi>.truoc_sua_tu_cam.txt; in số chỗ đã sửa)
"""
import json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KHOI_PROMPT = re.compile(r"^(ANH_TRUOC|ANH_SAU|ANH_C\d+|C\d+)$")
def _cham(dong_tu):
    """'makes gentle physical surface contact (with)' → 'gently touches (the surface)'; giữ ý nhẹ tay và bề mặt."""
    def f(m):
        tt = m.group(1).lower()
        nhe = "gently " if any(w in tt for w in ("gentle", "light", "soft", "careful", "delicate")) else ""
        tan = "" if m.group(2) else (" the surface" if "surface" in tt else "")
        return f"{nhe}{dong_tu}{tan}"
    return f


VIET_LAI = [
    (re.compile(r"\bmakes?\s+(?:a\s+)?((?:[a-z]+\s+){0,3})contact(\s+with)?\b", re.I), _cham("touches")),
    (re.compile(r"\bmaking\s+(?:a\s+)?((?:[a-z]+\s+){0,3})contact(\s+with)?\b", re.I), _cham("touching")),
    (re.compile(r"\bin\s+contact\s+with\b", re.I), "touching"),
    (re.compile(r"\bcontacts\b", re.I), "touches"),
    (re.compile(r"\bcontact\b", re.I), "touch"),
]


def tu_cam():
    s = {"real person", "public figure", "celebrity", "messaging app", "phone number", "contact"}
    try:
        s |= {w.lower() for w in json.load(open(os.path.join(ROOT, "data", "chinh-sach", "tu-cam.json"), encoding="utf-8")).get("flow_prompt_cam", [])}
    except Exception:
        pass
    return {w for w in s if re.fullmatch(r"[a-z0-9 .\-'@]+", w)}   # chỉ từ tiếng Anh (prompt Flow viết tiếng Anh)


def co(w, t):
    return re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", t.lower()) is not None


def sua_doan(txt, ds):
    """Sửa 1 đoạn prompt (không phải dòng Script). Trả (đoạn mới, số chỗ sửa)."""
    n = 0
    for rx, thay in VIET_LAI:
        txt, k = rx.subn(thay, txt); n += k
    cau = re.split(r"(?<=[.!?])\s+", txt)
    giu = []
    for c in cau:
        if any(co(w, c) for w in ds):
            n += 1
            continue
        giu.append(c)
    return " ".join(giu) if n else txt, n


def gon_hashtag(txt, tag_kenh=""):
    """Dòng nào có hơn 5 hashtag thì giữ 5: #meovat, hashtag kênh, rồi theo thứ tự xuất hiện."""
    n = 0
    dong = txt.split("\n")
    for i, d in enumerate(dong):
        tags = re.findall(r"#\w+", d)
        if len(tags) <= 5:
            continue
        uu = [t for t in tags if t.lower() == "#meovat"] + [t for t in tags if tag_kenh and t.lower() == tag_kenh.lower()]
        giu = list(dict.fromkeys(uu + tags))[:5]
        giu = [t for t in tags if t in giu]   # giữ thứ tự gốc
        dong[i] = re.sub(r"(#\w+\s*)+", "", d).rstrip() + (" " if re.sub(r"(#\w+\s*)+", "", d).strip() else "") + " ".join(dict.fromkeys(giu))
        dong[i] = dong[i].strip()
        n += 1
    return "\n".join(dong), n


def main(p, ma=""):
    goc = open(p, encoding="utf-8").read()
    tag_kenh = ""
    if ma:
        try:
            tag_kenh = next((k.get("hashtag_kenh") or "") for k in json.load(open(os.path.join(ROOT, "config", "kenh.json"), encoding="utf-8"))["cac_kenh"] if k.get("ma") == ma)
        except Exception:
            pass
    ds = tu_cam()
    phan = re.split(r"(=====\s*[A-Z_0-9]+\s*=====)", goc)
    tong = 0
    for i in range(1, len(phan) - 1, 2):
        ten = re.sub(r"[=\s]", "", phan[i])
        if ten == "CAPTION":
            phan[i + 1], n = gon_hashtag(phan[i + 1], tag_kenh); tong += n
            continue
        if not KHOI_PROMPT.match(ten):
            continue
        dong_moi = []
        for d in phan[i + 1].split("\n"):
            if re.match(r'\s*Script\s*:', d):   # lời thoại: để nguyên (từ cấm trong thoại thì vẫn nhờ ChatGPT)
                dong_moi.append(d); continue
            d2, n = sua_doan(d, ds)
            tong += n; dong_moi.append(d2)
        phan[i + 1] = "\n".join(dong_moi)
    if tong:
        shutil.copy2(p, p.replace(".txt", "") + ".truoc_sua_tu_cam.txt")
        open(p, "w", encoding="utf-8").write("".join(phan))
    print(f"DA_SUA_TU_CAM {tong} chỗ")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        print(__doc__); sys.exit(1)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else "")
