#!/usr/bin/env python3
"""Ngôn ngữ video của từng kênh (anh chốt 27/11/2026): mỗi nhân vật chọn Tiếng Việt hoặc Tiếng Mông Cổ ở mục Nhân vật.
Video tiếng Mông Cổ: lời thoại, CAPCUT, CAPTION, GHIM bằng tiếng Mông Cổ (chữ Kirin); KICH_BAN mô tả bằng tiếng Việt;
ChatGPT trả thêm khối DICH_VI (bản dịch tiếng Việt) để anh đọc hiểu. Prompt ảnh và Flow vẫn tiếng Anh.
Config kênh (config/kenh.json → cac_kenh[]): "ngon_ngu": "vi" | "mn", "cta": câu CTA nguyên văn cuối video (trống = mặc định theo ngôn ngữ).
Dùng trong Python:  from ngon_ngu import ho_so, ma_kenh_tu_duong, re_cta
Dùng trong bash:    python3 tools/ngon_ngu.py <K hoặc đường dẫn có -K2> <khoá>   (vd: ma, ao_nha_vn, whisper, nghe_giong)
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HO_SO = {
    "vi": {
        "ma": "vi", "ten": "Tiếng Việt",
        "giong": {   # tên trong app → mô tả tiếng Anh cho thẻ nhân vật
            "Miền Tây": "Southern Vietnamese, Mekong Delta accent",
            "Sài Gòn": "Southern Vietnamese, Saigon accent",
            "Sài Gòn – Miền Tây": "Southern Vietnamese, Saigon and Mekong Delta accent",
        },
        "giong_cfg": "Nam Bộ",
        "cta": "Thả tim, lưu lại kẻo trôi, theo dõi kênh, chia sẻ cho người nhà nghen.",   # anh chốt 25/11/2026
        "xung_ho": "bà con",
        "tu_max": 32,
        "nguoi_en": "Vietnamese", "nguoi_vn": "Việt",
        "que_en": "the Mekong Delta",
        "da_en": "natural tanned southern skin, real skin texture",
        "ao_en": "everyday slightly faded cotton like a Mekong countryside {nguoi} wears at home",
        "ao_nha_vn": "kiểu người quê miền Tây mặc ở nhà",
        "dau_hieu_nam_en": "a checkered krama scarf around the neck",
        "voice_khong": "never Northern, never Central, never a flat broadcast voice",
        "nha_en": "Ordinary Vietnamese home settings (kitchen, living room, bathroom, doorstep, yard), natural daylight, phone-camera realism.",
        "whisper": "vi",
        "nghe_giong": "Anh nghe xem có đúng giọng Nam Bộ không, C1 có đủ tới \"vầy nè\", cảnh cuối có đủ câu cuối không.",
        "mo_cuoi": "Đó thấy chưa",
        "moi_cao": [], "moi_thap": [],   # tiếng Việt dùng danh sách sẵn trong tach_khoi.py / kb_nhanh.py
    },
    "mn": {
        "ma": "mn", "ten": "Tiếng Mông Cổ",
        "giong": {
            "Ulaanbaatar (Khalkha)": "Mongolian (Khalkha), standard Ulaanbaatar accent",
            "Thảo nguyên (Khalkha)": "Mongolian (Khalkha), warm rural countryside accent",
        },
        "giong_cfg": "Mông Cổ",
        # Bản nháp em dịch từ CTA tiếng Việt (Bấm tim, lưu lại, theo dõi kênh, chia sẻ cho gia đình nhé); anh nhờ người biết tiếng Mông Cổ duyệt, sửa ở mục Nhân vật
        "cta": "Зүрх дараад, хадгалаад, сувгаа дагаад, гэр бүлдээ хуваалцаарай.",
        "xung_ho": "та бүхэн",
        "tu_max": 24,   # chữ Mông Cổ dài hơn tiếng Việt; 8 giây nói được ít từ hơn (chỉnh lại sau video thử)
        "nguoi_en": "Mongolian", "nguoi_vn": "Mông Cổ",
        "que_en": "Ulaanbaatar",
        "da_en": "natural Mongolian skin tone with real texture, slightly weathered cheeks",
        "ao_en": "everyday slightly faded cotton like an ordinary Mongolian {nguoi} wears at home",
        "ao_nha_vn": "kiểu người Mông Cổ bình thường mặc ở nhà",
        "dau_hieu_nam_en": "a simple knitted wool cap",
        "voice_khong": "speaks only natural fluent Mongolian (Khalkha), never Russian, never Chinese, never English, never a flat broadcast voice",
        "nha_en": "Ordinary Mongolian home settings (Ulaanbaatar apartment kitchen, living room, bathroom, entrance hall, balcony), natural daylight, phone-camera realism.",
        "whisper": "mn",
        "nghe_giong": "Anh nhờ người biết tiếng Mông Cổ nghe: nói đúng tiếng Mông Cổ, rõ lời, đủ câu cuối, không lẫn tiếng khác.",
        "mo_cuoi": "",
        # mồi tương tác bằng tiếng Mông Cổ (ngoài câu CTA chuẩn cuối video): cao = LỖI, thấp = CẢNH BÁO
        "moi_cao": ["лайк", "like", "share", "хуваалц", "таг", "tag", "коммент бич", "сэтгэгдэл бич", "дуустал нь үз", "эцэс хүртэл үз"],
        "moi_thap": ["дагаарай", "дагаад", "хадгалаарай", "subscribe"],
    },
}
RE_KIRIN = re.compile(r"[А-Яа-яЁёӨөҮү]")
RE_VIET = re.compile(r"[ăâđêôơưàáạảãằắặẳẵầấậẩẫèéẹẻẽềếệểễìíịỉĩòóọỏõồốộổỗờớợởỡùúụủũừứựửữỳýỵỷỹ]", re.I)


def dung_tieng(txt, hs):
    """Chữ (bỏ hashtag) có đúng ngôn ngữ kênh không. Tiếng Mông Cổ: phải có chữ Kirin và không có chữ tiếng Việt có dấu."""
    if hs["ma"] == "vi":
        return True
    t = re.sub(r"#\w+", "", txt or "")
    return bool(RE_KIRIN.search(t)) and not RE_VIET.search(t)


def nap_cfg():
    try:
        return json.load(open(os.path.join(ROOT, "config", "kenh.json"), encoding="utf-8"))
    except Exception:
        return {}


def ma_kenh_tu_duong(p):
    """'output/2026-12-12/2026-12-12-K3/prompt' hoặc 'data/kich-ban/2026-12-12-K3.json' → 'K3' (không có → '')."""
    m = re.search(r"-(K\d+)(?=[/._\s-]|$)", str(p))
    return m.group(1) if m else (str(p) if re.fullmatch(r"K\d+", str(p)) else "")


def ho_so(ma_kenh=None, cfg=None):
    """Hồ sơ ngôn ngữ của kênh (đã gộp câu CTA và cách gọi khán giả riêng của kênh). Không rõ kênh → tiếng Việt."""
    cfg = cfg if cfg is not None else nap_cfg()
    k = next((x for x in cfg.get("cac_kenh", []) if x.get("ma") == ma_kenh), {}) if ma_kenh else {}
    hs = dict(HO_SO.get(k.get("ngon_ngu") or "vi", HO_SO["vi"]))
    hs["cta"] = (k.get("cta") or "").strip() or hs["cta"]
    xh = (k.get("xung_ho_khan_gia") or "").strip()
    if xh and not (hs["ma"] == "mn" and xh == HO_SO["vi"]["xung_ho"]):
        hs["xung_ho"] = xh
    if hs["ma"] == "vi":
        hs["tu_max"] = cfg.get("tu_thoai_toi_da_moi_canh", hs["tu_max"])
    return hs


def re_cta(cta):
    """Regex khớp câu CTA (bỏ qua dấu câu, khoảng trắng, hoa thường)."""
    tu = re.findall(r"\w+", cta or "")
    return re.compile(r"\W+".join(re.escape(t) for t in tu) + r"[.!]?", re.I) if tu else re.compile(r"(?!x)x")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(1)
    v = ho_so(ma_kenh_tu_duong(sys.argv[1])).get(sys.argv[2], "")
    print(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
