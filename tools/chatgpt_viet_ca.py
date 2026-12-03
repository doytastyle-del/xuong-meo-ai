#!/usr/bin/env python3
"""ChatGPT viết CẢ kịch bản lẫn prompt trong 1 lượt (anh chốt 25/11/2026): kéo 3 tệp MASTER PROMPT của kênh
(chatgpt/master-<K>/MASTER-<K>.md + KHUON-PROMPT-<K>.md, dựng bằng tools/tao_master_kenh.py từ khung của mình
chatgpt/khuon-master/, bố cục bản 23/11) + 1 câu chủ đề.
Mỗi khối ChatGPT trả trong 1 ô copy (khung code).
Dùng:
  python3 tools/chatgpt_viet_ca.py tin  <K> <NGAY_DANG> <out.txt> [đề tài]   # ghép câu lệnh gửi ChatGPT
  python3 tools/chatgpt_viet_ca.py nhan <tra_loi.txt> <K> <NGAY_DANG> [--thay KB_id]  # khối KICH_BAN → data/kich-ban/<NGAY>-<K>.json, in KB_id
"""
import datetime, glob, json, os, re, sys
from ngon_ngu import ho_so   # 27/11: kênh tiếng Mông Cổ

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
KHOI = ["KICH_BAN", "ANH_TRUOC", "ANH_SAU", "C1", "C2", "CAPCUT", "CAPTION", "GHIM", "KIEM_TRA"]
DONG_THE = ("CHARACTER NAME", "FICTIONAL CHARACTER LOCK", "IDENTITY", "FACE", "SIGNATURE ITEM", "WARDROBE", "ACCESSORY", "VOICE", "NEGATIVE")


def nap(p, md=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return md


def kenh_cfg(ma):
    c = nap(P("config/kenh.json"), {})
    return next(k for k in c.get("cac_kenh", []) if k["ma"] == ma)


def the_gon(k):
    """Thẻ nhân vật rút gọn: chỉ các dòng cần cho ảnh SAU và C2."""
    md = open(P(k["nhan_vat_file"]), encoding="utf-8").read()
    m = re.search(r"```\n(.*?)```", md, re.S)
    the = m.group(1) if m else md
    return "\n".join(l for l in the.splitlines() if l.split(":")[0].strip().upper() in DONG_THE)


def da_lam(ma, ngay):
    """Đề tài kênh đã làm/đã viết trong 60 ngày (để ChatGPT tránh trùng vật + cách)."""
    d0 = datetime.date.fromisoformat(ngay) - datetime.timedelta(days=60)
    ds = []
    for r in nap(P("data/registry.json"), []) or []:
        if r.get("kenh") == ma and (r.get("ma") or "")[:10] >= d0.isoformat():
            ds.append(r.get("tieu_de", ""))
    for f in sorted(glob.glob(P("data/kich-ban/*.json"))):
        for kb in (nap(f, {}) or {}).get("kich_ban", []):
            if (kb.get("kenh") or kb.get("kenh_de_xuat")) == ma and kb.get("tieu_de") and kb["tieu_de"] not in ds:
                ds.append(kb["tieu_de"])
    gon, thay = [], set()
    for t in ds:
        x = t.split(":")[0].strip().capitalize()
        if x.lower() not in thay:
            thay.add(x.lower()); gon.append(x)
    return gon[-14:]


def mua_vu(ngay):
    t = open(P("data/playbook.md"), encoding="utf-8").read()
    m = re.search(r"\| Cuối 11 → hết tháng 1 \| (.+?) \|", t)
    thang = int(ngay[5:7])
    if thang in (11, 12, 1) and m:
        return "dọn nhà Tết"
    return ""


MAU_AO = [   # anh chốt 26/11/2026: màu áo host ngẫu nhiên mỗi video, CHỈ màu trầm hợp người quê miền Tây (áo thun trơn, không trắng)
    ("xanh rêu", "dark olive green"), ("xám tro", "dark ash grey"), ("nâu đất", "earthy brown"), ("nâu cà phê", "dark coffee brown"),
    ("xanh dương bạc màu", "faded dark denim blue"), ("tím than", "dark navy"), ("xanh lá đậm", "dark forest green"),
    ("xanh cổ vịt", "dark muted teal"), ("cam đất", "dark terracotta"), ("đỏ gạch", "dark brick red"), ("đỏ đô", "dark burgundy"),
    ("xám chì", "charcoal grey"), ("nâu đỏ", "dark rust brown"), ("xám xanh", "dark slate blue-grey"), ("xanh chàm", "deep indigo"),
]
KIEU_AO_MA = {"ao_thun": ("áo thun trơn cổ tròn", "crew-neck cotton t-shirt"), "ao_ba_ba": ("áo bà ba trơn", "traditional Vietnamese ba ba blouse"),
              "ao_so_mi": ("áo sơ mi cũ xắn tay", "old button-up cotton work shirt with rolled-up sleeves")}


def kieu_ao(ma):
    """(kiểu áo tiếng Việt, tiếng Anh) của host kênh ma, theo mục Nhân vật trong app (data/nhan-vat/<K>.json)."""
    nv = nap(P("data", "nhan-vat", f"{ma}.json"), {}) or {}
    vn, en = KIEU_AO_MA.get(nv.get("kieu_ao") or "ao_thun", KIEU_AO_MA["ao_thun"])
    nguoi = "woman" if nv.get("gioi_tinh") == "nu" else "man"
    return vn, f"{en}, everyday slightly faded cotton, a bit loose, like a Mekong Delta countryside {nguoi} wears at home"


def mau_ao(d, ma):
    """Màu áo host cho bài ở thư mục d: giữ màu đã chọn (vẽ lại vẫn đúng màu), chưa có thì bốc ngẫu nhiên, tránh 2 bài gần nhất."""
    import random
    p = os.path.join(d, "mau_ao.txt")
    if os.path.exists(p) and "|" in open(p, encoding="utf-8").read():
        return open(p, encoding="utf-8").read().strip()
    ds = MAU_AO + [tuple(x) for x in (kenh_cfg(ma).get("mau_ao") or []) if len(x) == 2]
    gan = sorted(glob.glob(P("output", "*", f"*-{ma}", "mau_ao.txt")), key=os.path.getmtime)[-2:]
    tranh = {open(f, encoding="utf-8").read().split("|")[0].strip() for f in gan}
    vn, en = random.choice([x for x in ds if x[0] not in tranh] or ds)
    os.makedirs(d, exist_ok=True)
    open(p, "w", encoding="utf-8").write(f"{vn}|{en}\n")
    return f"{vn}|{en}"


F_PHIEN = P("data", "chatgpt-phien.json")   # 26/11: mỗi kênh 1 cuộc trò chuyện ChatGPT dùng lại (anh chốt)


def bam_master(ma):
    import hashlib
    h = hashlib.sha1()
    for f in (f"MASTER-{ma}.md", f"KHUON-PROMPT-{ma}.md"):
        try:
            h.update(open(P("chatgpt", f"master-{ma}", f), "rb").read())
        except OSError:
            pass
    return h.hexdigest()[:12]


def phien_lay(ma, can_master=True):
    """Link cuộc trò chuyện cũ của kênh nếu còn dùng được: master chưa đổi, chưa đủ N bài (cấu hình chatgpt_so_bai_moi_phien, mặc định 6)."""
    ph = (nap(F_PHIEN, {}) or {}).get(ma) or {}
    n = int((nap(P("data", "cai-dat-app.json"), {}) or {}).get("chatgpt_so_bai_moi_phien") or 6)
    if not ph.get("url") or "/c/" not in ph["url"]:
        return ""
    if can_master and (ph.get("master") != bam_master(ma) or int(ph.get("so_bai") or 0) >= n):
        return ""
    return ph["url"]


def phien_ghi(ma, url, cu):
    d = nap(F_PHIEN, {}) or {}
    ph = d.get(ma) or {}
    if cu == "cu" and ph.get("url") == url:
        ph["so_bai"] = int(ph.get("so_bai") or 0) + 1
    else:
        ph = {"url": url, "so_bai": 1, "master": bam_master(ma), "tao_luc": datetime.datetime.now().isoformat(timespec="seconds")}
    ph["cap_nhat"] = datetime.datetime.now().isoformat(timespec="seconds")
    d[ma] = ph
    json.dump(d, open(F_PHIEN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def tin(ma, ngay, out, de_tai=""):
    k = kenh_cfg(ma)
    ten = re.sub(r"\s*\(.*?\)", "", k.get("ten_kenh", ma)).strip()
    mv = mua_vu(ngay)
    mo_dau = (f"BÀI MỚI. Vẫn làm theo đúng MASTER PROMPT đã gửi ở đầu cuộc trò chuyện này (MASTER-{ma}.md và KHUON-PROMPT-{ma}.md), viết mới hoàn toàn, không lặp bài trước."
              if os.environ.get("DUNG_LAI_PHIEN") == "1" else
              f"Làm theo MASTER PROMPT đính kèm (đọc kỹ cả 2 tệp: MASTER-{ma}.md và KHUON-PROMPT-{ma}.md).")
    s = f"""{mo_dau}
Đề tài: {de_tai or ("tự chốt mẹo mạnh nhất, đúng mùa (" + mv + ")") if mv or not de_tai else de_tai}
Kênh đã làm, đừng trùng: {"; ".join(da_lam(ma, ngay)) or "chưa có"}.
Trả đúng 9 khối, mỗi khối 1 khung code, như mục ĐỊNH DẠNG ĐẦU RA trong MASTER-{ma}.md.
"""
    hs = ho_so(ma)
    if hs["ma"] != "vi":   # làm đúng mục NGÔN NGỮ KÊNH trong MASTER
        s += (f"Kênh này nói {hs['ten']}: lời thoại (Script, c*_thoai), CAPCUT, CAPTION, GHIM viết tiếng Mông Cổ chữ Kirin; KICH_BAN mô tả và KIEM_TRA viết tiếng Việt; "
              f"thêm khối DICH_VI cuối cùng (bản dịch tiếng Việt). Thoại mỗi cảnh ≤ {hs['tu_max']} từ; cảnh cuối kết bằng CTA nguyên văn: \"{hs['cta']}\"\n")
    n_canh = max(2, min(8, int(k.get("so_canh") or 2)))   # 26/11: số phân cảnh của kênh (mục Nhân vật)
    if n_canh > 2:
        s += (f"Video này {n_canh} cảnh × 8 giây (làm đúng mục \"KÊNH NÀY LÀM {n_canh} CẢNH\" trong MASTER): trả đủ khối ANH_C2…ANH_C{n_canh - 1} "
              f"và C1…C{n_canh}; cảnh cuối C{n_canh} là host khoe kết quả + CTA.\n")
    if os.environ.get("MAU_AO") and "|" in os.environ["MAU_AO"]:
        vn, en = os.environ["MAU_AO"].split("|", 1)
        kvn, ken = kieu_ao(ma)
        s += (f"Áo host video này: {kvn} màu {vn}, cotton thường, hơi cũ, bạc màu nhẹ, {hs['ao_nha_vn']} "
              f"(tiếng Anh: plain {en} {ken}). Dùng đúng áo này trong ANH_SAU và C2, không lấy màu áo trong ảnh mặt chuẩn hay trong ví dụ.\n")
    so_anh = int(os.environ.get("SO_ANH_VAT") or 0)
    if so_anh:
        s += (f"Kèm {so_anh} ảnh vật dụng THẬT tôi dùng trong mẹo: đó là vật chính của mẹo, kịch bản và mọi prompt dùng đúng vật này "
              "(làm theo mục ẢNH VẬT DỤNG THAM CHIẾU trong MASTER).\n")
    s = re.sub(r"\n{3,}", "\n\n", s)
    open(out, "w", encoding="utf-8").write(s)
    print(f"DA_TAO {out} {len(s)} ky tu | kênh {ma}")


def tach_khoi(text):
    parts = re.split(r"=====\s*([A-Z_0-9]+)\s*=====", text)
    return {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def id_moi():
    so = [int(m.group(1)) for f in glob.glob(P("data/kich-ban/*.json")) for kb in (nap(f, {}) or {}).get("kich_ban", [])
          for m in [re.match(r"KB(\d+)$", str(kb.get("id", "")))] if m]
    return f"KB{max(so, default=0) + 1}"


def nhan(src, ma, ngay, thay=None):
    b = tach_khoi(open(src, encoding="utf-8").read()).get("KICH_BAN", "")
    m = re.search(r"\{.*\}", b, re.S)
    if not m:
        print("LOI: không thấy JSON trong khối KICH_BAN"); sys.exit(1)
    try:
        kb = json.loads(m.group(0))
    except Exception as e:
        print(f"LOI: JSON khối KICH_BAN hỏng: {e}"); sys.exit(1)
    p = P("data/kich-ban", f"{ngay}-{ma}.json")
    d = nap(p, None) or {"ngay": datetime.date.today().isoformat(), "ngay_dang_du_kien": ngay, "kenh": ma,
                         "ghi_chu": "ChatGPT viết cả kịch bản + prompt (anh chốt 25/11/2026)", "kich_ban": [], "chon": []}
    caption = tach_khoi(open(src, encoding="utf-8").read()).get("CAPTION", "")
    caption = "\n".join(l for l in caption.strip().strip("`").splitlines() if l.strip().lower() not in {"text", "văn bản thuần túy", "plaintext"}).strip()
    kb.update({"id": thay or id_moi(), "nhanh": "chatgpt", "kenh_de_xuat": ma, "kenh": ma, "nguon": "chatgpt_viet_ca", "caption": kb.get("caption") or caption})
    d["kich_ban"] = [x for x in d["kich_ban"] if x.get("id") != kb["id"]] + [kb]
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"KB_ID {kb['id']} {p} | {kb.get('tieu_de', '')}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 4 and a[0] == "tin":
        tin(a[1], a[2], a[3], a[4] if len(a) > 4 else "")
    elif len(a) in (2, 3) and a[0] == "phien-lay":
        print(phien_lay(a[1], can_master=not (len(a) == 3 and a[2] == "--bat-ky")))
    elif len(a) == 4 and a[0] == "phien-ghi":
        phien_ghi(a[1], a[2], a[3])
    elif len(a) == 2 and a[0] == "kieu-ao":
        print("|".join(kieu_ao(a[1])))
    elif len(a) == 3 and a[0] == "mau-ao":
        print(mau_ao(a[1], a[2]))
    elif len(a) in (4, 6) and a[0] == "nhan":
        nhan(a[1], a[2], a[3], a[5] if len(a) == 6 and a[4] == "--thay" else None)
    else:
        print(__doc__); sys.exit(1)
