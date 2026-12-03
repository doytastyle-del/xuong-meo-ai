#!/usr/bin/env python3
"""Tạo thẻ nhân vật (host) cho 1 kênh từ thông tin anh nhập trong app (mục Nhân vật, anh chốt 26/11/2026).
  data/nhan-vat/<K>.json  thông tin tiếng Việt anh nhập (tên, xưng, giới tính, tuổi, quê, mặt, dấu hiệu, kiểu áo, tính cách…)
  → characters/<K>-nhan-vat.md  thẻ tiếng Anh (khối code đầu tiên) dán vào ChatGPT + Flow; tools/tao_master_kenh.py đọc thẻ này.
  Phần khung (IDENTITY, giọng, áo đổi màu trầm mỗi video, đồng hồ cổ tay trái, máy quay) máy tự điền;
  phần mô tả tự do (mặt, dấu hiệu, dáng, tính cách) nhờ Claude dịch sang tiếng Anh ngắn gọn, lỗi thì giữ nguyên tiếng Việt.
  Ảnh nhân vật anh thêm: characters/<K>-mat-chuan.png (ảnh mặt chuẩn đính kèm khi ChatGPT vẽ ảnh SAU).
Dùng: python3 tools/nhan_vat.py lam-the <K>
"""
import datetime, glob, json, os, re, shutil, subprocess, sys, unicodedata
from ngon_ngu import ho_so   # 27/11: ngôn ngữ video theo kênh (Tiếng Việt / Tiếng Mông Cổ)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DNV = os.path.join(ROOT, "data", "nhan-vat")
KIEU_AO = {   # mã → (tiếng Việt, tiếng Anh)
    "ao_thun": ("áo thun trơn cổ tròn", "crew-neck cotton t-shirt, short sleeves"),
    "ao_ba_ba": ("áo bà ba trơn", "traditional Vietnamese ba ba blouse, plain fabric"),
    "ao_so_mi": ("áo sơ mi cũ xắn tay", "old button-up cotton work shirt with rolled-up sleeves"),
    "ao_deel": ("áo deel Mông Cổ trơn", "plain traditional Mongolian deel robe in simple everyday fabric, sleeves pushed up"),
}
MAU_TRAM = "only dark muted countryside tones: dark olive, ash grey, earthy brown, coffee brown, faded dark denim, navy, forest green, muted teal, dark terracotta, brick red, burgundy, charcoal, rust brown, slate, indigo; never bright or pastel"
# giọng → tiếng Anh: tools/ngon_ngu.py (HO_SO[...]["giong"])


def nap(p, md=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return md


KIRIN_LATIN = dict(zip("абвгдеёжзийклмнөопрстуүфхцчшщъыьэюя",
                       ["a", "b", "v", "g", "d", "ye", "yo", "j", "z", "i", "i", "k", "l", "m", "n", "o", "o", "p", "r", "s", "t", "u", "u",
                        "f", "kh", "ts", "ch", "sh", "sh", "", "y", "i", "e", "yu", "ya"]))


def khong_dau(s):
    # 27/11: tên/quê chữ Kirin (nhân vật tiếng Mông Cổ) → chữ Latin trước khi bỏ dấu, kẻo mất hết ("Бат ах" → "Bat akh")
    s = "".join((KIRIN_LATIN.get(c.lower(), c).capitalize() if c.isupper() else KIRIN_LATIN.get(c, c)) for c in (s or ""))
    s = unicodedata.normalize("NFD", s).replace("đ", "d").replace("Đ", "D")
    return re.sub(r"[^A-Za-z0-9 ,]", "", "".join(c for c in s if unicodedata.category(c) != "Mn")).strip(" ,")


def tim_claude():
    p = shutil.which("claude")
    if p:
        return p
    ds = sorted(glob.glob(os.path.expanduser("~/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude")),
                key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s)])
    return ds[-1] if ds else None


TRU = {"ve_sinh_cuu_do": "vệ sinh, cứu đồ cháy, ố", "giat_giu": "giặt giũ, cứu áo quần", "bep_nau_an": "mẹo bếp nấu ăn",
       "do_dien_nha": "đồ điện trong nhà", "do_dung_nha": "đồ dùng trong nhà", "sua_chua_nha": "sửa chữa nhà bằng đồ bỏ đi",
       "con_trung_gam_nham": "côn trùng, gặm nhấm", "vuon_san": "vườn, cây, hoa"}


def hieu(ma, nv, nhin_anh=True):
    """1 lệnh Claude (26/11): nhìn ảnh nhân vật (nếu có) tả những gì anh để trống, dịch những ô anh gõ, chọn trụ + khán giả theo chủ đề kênh.
    Trả về dict; lỗi → {} (khi đó dùng nguyên chữ tiếng Việt)."""
    claude = tim_claude()
    anh = os.path.join(ROOT, "characters", f"{ma}-mat-chuan.png") if nhin_anh else "/khong-nhin-anh"   # 26/11: không thay ảnh thì khỏi nhìn lại
    if not claude:
        return {}
    go = {k: (nv.get(k) or "").strip() for k in ("mat", "dau_hieu", "than_hinh", "tinh_cach")}
    hs = ho_so(ma)
    nn = "" if hs["ma"] == "vi" else f"\nKênh này nói {hs['ten']} cho khán giả người {hs['nguoi_vn']} (host là người {hs['nguoi_vn']}, nhà cửa kiểu {hs['nguoi_vn']}); khán giả và mô tả kênh vẫn viết bằng tiếng Việt."
    cau = f"""Bạn dựng thẻ nhân vật HƯ CẤU cho kênh Facebook Reels mẹo vặt nhà cửa (video AI, Google Flow).{nn}
{"Dùng công cụ Read đọc ảnh nhân vật: " + anh + ". Tả đúng những gì THẤY trong ảnh (không đoán danh tính, không nhắc người thật hay người nổi tiếng)." if os.path.exists(anh) else "Không có ảnh."}
Thông tin anh đã gõ (ô nào có chữ thì GIỮ ĐÚNG Ý và dịch sang tiếng Anh; ô trống thì tả từ ảnh):
- Giới tính: {nv.get('gioi_tinh') or '(trống)'} · tuổi: {nv.get('tuoi') or '(trống)'}
- Khuôn mặt, tóc: {go['mat'] or '(trống)'}
- Dấu hiệu nhận diện (luôn có mọi video): {go['dau_hieu'] or '(trống: chọn 1 món dễ thấy trong ảnh như kính, kẹp tóc, khăn rằn, nốt ruồi)'}
- Dáng người: {go['than_hinh'] or '(trống)'}
- Tính cách: {go['tinh_cach'] or '(trống: suy từ nét mặt + chủ đề kênh, ấm áp, gần gũi)'}
Chủ đề kênh anh ghi: {nv.get('chu_de') or '(trống)'}
Danh sách mã trụ (chọn 1–4 mã hợp chủ đề nhất): {json.dumps(TRU, ensure_ascii=False)}
Trả ĐÚNG 1 khối JSON, không thêm chữ nào:
{{"gioi_tinh": "nam|nu", "tuoi": số, "mat_vn": "...", "mat_en": "...", "dau_hieu_vn": "...", "dau_hieu_en": "...", "than_hinh_vn": "...", "than_hinh_en": "...", "tinh_cach_vn": "...", "tinh_cach_en": "...", "kieu_ao": "ao_thun|ao_ba_ba|ao_so_mi|ao_deel (theo áo trong ảnh)", "tru": ["mã"], "khan_gia": "<khán giả hợp chủ đề, tiếng Việt, ngắn>", "mo_ta_kenh": "<1 câu tiếng Việt: kênh làm mẹo gì, cho ai>"}}
Tiếng Anh ngắn gọn, tả được bằng hình."""
    try:
        r = subprocess.run([claude, "-p", cau, "--model", "sonnet", "--allowedTools", "Read", "--output-format", "text"],
                           capture_output=True, text=True, timeout=200, stdin=subprocess.DEVNULL, cwd=ROOT)
        t = r.stdout
        return json.loads(t[t.find("{"): t.rfind("}") + 1])
    except Exception:
        return {}


def dich(nv):
    """Nhờ Claude dịch phần mô tả tự do sang tiếng Anh (câu ngắn, tả được bằng hình). Lỗi → giữ tiếng Việt."""
    goc = {k: (nv.get(k) or "").strip() for k in ("mat", "dau_hieu", "than_hinh", "tinh_cach")}
    claude = tim_claude()
    if not claude or not any(goc.values()):
        return goc, False
    cau = ("Dịch sang tiếng Anh ngắn gọn, tả được bằng hình, dùng cho thẻ nhân vật hư cấu của video AI (Google Flow). "
           "Giữ đúng ý, không thêm chi tiết mới, không nhắc người thật hay người nổi tiếng. Trả ĐÚNG 1 dòng JSON, không thêm chữ nào: "
           '{"mat": "...", "dau_hieu": "...", "than_hinh": "...", "tinh_cach": "..."}\n'
           f"Giới tính: {nv.get('gioi_tinh')}, tuổi: {nv.get('tuoi')}.\n" + json.dumps(goc, ensure_ascii=False))
    try:
        r = subprocess.run([claude, "-p", cau, "--model", "sonnet", "--output-format", "text"], capture_output=True, text=True,
                           timeout=150, stdin=subprocess.DEVNULL, cwd=ROOT)
        t = r.stdout
        d = json.loads(t[t.find("{"): t.rfind("}") + 1])
        return {k: (d.get(k) or goc[k]).strip() for k in goc}, True
    except Exception:
        return goc, False


def viet_khuon_opus(ma):
    """Opus viết lại PROMPT MẪU của kênh (KHUON-PROMPT mục 1–4: khuôn ANH_TRUOC, ANH_SAU, C1, C2) theo đúng nhân vật (anh chốt 26/11).
    Giữ nguyên bố cục, mọi khối khoá và luật; chỉ đo ni theo nhân vật (giới, mặt, dấu hiệu, kiểu áo, giọng, cử chỉ) + chủ đề kênh.
    Máy kiểm (đủ 4 mục, đủ khối khoá, không từ cấm Flow, không rút ngắn) rồi lưu data/nhan-vat/<K>-khuon-opus.md;
    tools/tao_master_kenh.py dùng bản này cho mục 1–4 (mục 5 ví dụ vẫn tự lấy từ video thật của kênh). Lỗi → giữ bản máy."""
    claude = tim_claude()
    p = os.path.join(ROOT, "chatgpt", f"master-{ma}", f"KHUON-PROMPT-{ma}.md")
    if not claude or not os.path.exists(p):
        return "bỏ qua (thiếu Claude hoặc khuôn)"
    may = open(p, encoding="utf-8").read()
    i5 = may.find("## 5.")
    goc = may[:i5].rstrip() if i5 > 0 else may
    the = re.search(r"```\n(.*?)```", open(os.path.join(ROOT, "characters", f"{ma}-nhan-vat.md"), encoding="utf-8").read(), re.S)
    nv = nap(os.path.join(DNV, f"{ma}.json"), {}) or {}
    tu_cam = (nap(os.path.join(ROOT, "data", "chinh-sach", "tu-cam.json"), {}) or {}).get("flow_prompt_cam", [])
    cfg_k = next((x for x in (nap(os.path.join(ROOT, "config", "kenh.json"), {}) or {}).get("cac_kenh", []) if x.get("ma") == ma), {})
    so_canh = max(2, min(8, int(cfg_k.get("so_canh") or 2)))   # 26/11: số phân cảnh của kênh
    yeu_cau_n = ("" if so_canh <= 2 else
                 f"- KÊNH NÀY {so_canh} CẢNH (master có mục \"KÊNH NÀY LÀM {so_canh} CẢNH\"): giữ 4 mục khuôn, rồi THÊM 2 mục sau mục 4: "
                 f"\"## 4b. ANH_Ck (ảnh khung đầu cảnh giữa, k = 2…{so_canh - 1})\" (bắt đầu 'Edit this exact image.', sửa chính ảnh TRƯỚC, chỉ có tay, vật tiến triển đúng bước) "
                 f"và \"## 4c. Ck cảnh giữa (8 giây, chỉ có tay)\" (đủ khối khoá như C1, mỗi cảnh 1 bước + cú wow nhỏ cuối cảnh). Ghi rõ: cảnh cuối là C{so_canh} dùng khuôn mục 4 (host + CTA), khung đầu = ANH_SAU.\n")
    hs = ho_so(ma)
    yeu_cau_nn = ("" if hs["ma"] == "vi" else
                  f"- NGÔN NGỮ: host nói {hs['ten']} (Khalkha). Mọi khối VOICE/AUDIO ghi rõ spoken language is Mongolian; dòng Script: \"…\" là chỗ trống cho lời thoại tiếng Mông Cổ "
                  f"(ví dụ ghi dạng [lời thoại tiếng Mông Cổ, chữ Kirin, ≤ {hs['tu_max']} từ]); bỏ mọi chi tiết Việt Nam (giọng Nam Bộ, đồ vật, bối cảnh): tay là của ONE {hs['nguoi_en']} man/woman, bối cảnh nhà {hs['nguoi_vn']} bình thường. "
                  f"CTA cuối cảnh cuối nguyên văn: \"{hs['cta']}\".\n")
    tam = os.path.join(DNV, f"_{ma}-khuon-goc.md")
    open(tam, "w", encoding="utf-8").write(goc)
    anh = os.path.join(ROOT, "characters", f"{ma}-mat-chuan.png")
    cau = f"""Bạn là Claude Opus. Viết lại PROMPT MẪU (khuôn prompt) cho kênh {ma} theo đúng NHÂN VẬT của kênh này.
Dùng công cụ Read đọc khuôn hiện tại (máy điền từ khung chung): {tam}{("; và ảnh nhân vật: " + anh) if os.path.exists(anh) else ""}.
Thẻ nhân vật:
{the.group(1).strip() if the else ''}
Chủ đề kênh: {nv.get('chu_de') or '(như khung chung: mẹo vặt nhà cửa)'}

Yêu cầu:
- GIỮ NGUYÊN bố cục: tiêu đề, phần mở đầu, 4 mục "## 1. ANH_TRUOC", "## 2. ANH_SAU", "## 3. C1", "## 4. C2", mọi khối khoá (VOICE LOCK, FICTIONAL CHARACTER LOCK, OBJECT COUNT LOCK, CAMERA, STYLE NOTES…), mọi chỗ trống [ … ], mốc giây, CTA, luật tay vào từ mép PHẢI + 1 đồng hồ đen cổ tay TRÁI.
- ĐO NI theo nhân vật: tả host đúng thẻ (giới tính, tuổi, khuôn mặt, tóc, dấu hiệu nhận diện luôn có, kiểu áo + câu màu áo theo tin nhắn, dáng, giọng, cử chỉ và cách khoe kết quả hợp tính cách); đổi đại từ he/she cho đúng; bỏ chi tiết không hợp nhân vật (vd kính nếu nhân vật không đeo kính).
- Hợp chủ đề kênh: ví dụ trong ngoặc vuông, gợi ý vật và bối cảnh hợp chủ đề.
{yeu_cau_n}{yeu_cau_nn}- Prompt tiếng Anh, dài và chi tiết như bản cũ (không rút gọn). Không viết các từ cấm Flow này ở BẤT KỲ đâu, kể cả câu phủ định: {', '.join(tu_cam)}.
- Không nói nhân vật là người thật; không nhắc người nổi tiếng.
Trả lời ĐÚNG định dạng, không thêm gì khác:
=====KHUON=====
<toàn bộ khuôn mới, từ tiêu đề tới hết mục 4>
=====GHI_CHU=====
<tiếng Việt, 2–4 gạch đầu dòng: đã đo ni những gì>"""
    try:
        r = subprocess.run([claude, "-p", cau, "--model", "opus", "--allowedTools", "Read", "--output-format", "json"],
                           capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL, cwd=ROOT)
        j = json.loads(r.stdout or "{}")
    except Exception as e:
        return f"Opus lỗi ({str(e)[:100]}), giữ bản máy"
    finally:
        try:
            os.remove(tam)
        except OSError:
            pass
    t = j.get("result") or ""
    m = re.search(r"=====KHUON=====\s*(.*?)\s*=====GHI_CHU=====\s*(.*)", t, re.S)
    if not m:
        return "Opus trả sai định dạng, giữ bản máy"
    moi, ghi_chu = m.group(1).strip().strip("`").strip(), m.group(2).strip()
    loi = [f"thiếu mục {x}" for x in ("## 1.", "## 2.", "## 3.", "## 4.") if x not in moi]
    loi += [f"mất khối {x}" for x in ("FICTIONAL CHARACTER LOCK", "OBJECT COUNT LOCK", "VOICE") if x in goc and x not in moi]
    loi += [f"có từ cấm Flow '{w}'" for w in tu_cam if re.search(r"(?<![a-zà-ỹ])" + re.escape(w.lower()) + r"(?![a-zà-ỹ])", moi.lower())]
    if len(moi) < 0.8 * len(goc):
        loi.append(f"ngắn hơn hẳn bản máy ({len(moi)} so với {len(goc)} ký tự)")
    if loi:
        return "bản Opus chưa qua kiểm máy (" + "; ".join(loi)[:200] + "), giữ bản máy"
    open(os.path.join(DNV, f"{ma}-khuon-opus.md"), "w", encoding="utf-8").write(
        f"<!-- Opus viết lại theo nhân vật {datetime.date.today().strftime('%d/%m/%Y')} (dùng gói Claude, trừ hạn mức; quy đổi giá API ~{j.get('total_cost_usd', 0):.2f} USD) -->\n{moi}\n")
    open(os.path.join(DNV, f"{ma}-khuon-opus-ghi-chu.md"), "w", encoding="utf-8").write(ghi_chu + "\n")
    return "Opus đã viết lại prompt mẫu theo nhân vật (dùng gói Claude, không tính tiền thêm)"


def lam_the(ma, opus=True, nhin_anh=True, bo_khuon=None):
    nv = nap(os.path.join(DNV, f"{ma}.json"), {}) or {}
    if not nv.get("ten_nv"):
        print("LOI: chưa có tên nhân vật"); sys.exit(1)
    h = hieu(ma, nv, nhin_anh)
    # ô anh để trống → lấy từ ảnh (tiếng Việt để anh xem/sửa trong app); ô anh gõ → giữ nguyên
    for k in ("mat", "dau_hieu", "than_hinh", "tinh_cach"):
        if not (nv.get(k) or "").strip() and h.get(f"{k}_vn"):
            nv[k] = h[f"{k}_vn"].strip()
    if nv.get("gioi_tinh") not in ("nam", "nu") and h.get("gioi_tinh") in ("nam", "nu"):
        nv["gioi_tinh"] = h["gioi_tinh"]
    if not nv.get("tuoi") and str(h.get("tuoi") or "").isdigit():
        nv["tuoi"] = int(h["tuoi"])
    if not nv.get("kieu_ao_chon") and h.get("kieu_ao") in KIEU_AO:
        nv["kieu_ao"] = nv.get("kieu_ao") or h["kieu_ao"]
    json.dump(nv, open(os.path.join(DNV, f"{ma}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    nu = nv.get("gioi_tinh") == "nu"
    if all(h.get(f"{k}_en") for k in ("mat", "dau_hieu")):
        en = {k: (h.get(f"{k}_en") or nv.get(k) or "").strip() for k in ("mat", "dau_hieu", "than_hinh", "tinh_cach")}
        da_dich = True
    else:
        en, da_dich = dich(nv)
    tuoi = int(nv.get("tuoi") or (38 if nu else 45))
    # chủ đề kênh → trụ + khán giả + mô tả kênh trong config (tao_master_kenh dùng để viết master riêng cho kênh)
    tru = [x for x in (h.get("tru") or []) if x in TRU]
    if nv.get("chu_de") or tru:
        p = os.path.join(ROOT, "config", "kenh.json"); c = nap(p, {})
        for kk in c.get("cac_kenh", []):
            if kk.get("ma") == ma:
                if nv.get("chu_de"):
                    kk["chu_de"] = nv["chu_de"]
                if tru:
                    kk["tru_uu_tien"] = tru
                if h.get("khan_gia") and (nv.get("chu_de") or not kk.get("khan_gia")):
                    kk["khan_gia"] = h["khan_gia"]
                if h.get("mo_ta_kenh"):
                    kk["ghi_chu"] = h["mo_ta_kenh"]
        t = p + ".tmp"; open(t, "w", encoding="utf-8").write(json.dumps(c, ensure_ascii=False, indent=2) + "\n"); os.replace(t, p)
    hs = ho_so(ma)
    que = khong_dau(nv.get("que") or hs["que_en"]) or hs["que_en"]
    kieu_vn, kieu_en = KIEU_AO.get(nv.get("kieu_ao") or "ao_thun", KIEU_AO["ao_thun"])
    giong = hs["giong"].get(nv.get("giong") or "", next(iter(hs["giong"].values())))
    nguoi = "woman" if nu else "man"
    ten_ascii = khong_dau(nv["ten_nv"]) or ma
    dau_hieu = re.sub(r",?\s*always worn\.?$", "", en["dau_hieu"].strip().rstrip("."), flags=re.I) or ("a small wooden hair clip" if nu else hs["dau_hieu_nam_en"])
    the = "\n".join([
        f"CHARACTER NAME: @{ten_ascii}",
        "FICTIONAL CHARACTER LOCK: An original fictional character created for a home-tips video channel; a consistent recurring host across all videos.",
        f"IDENTITY: {'Female' if nu else 'Male'}, {hs['nguoi_en']}, about {tuoi} years old, from {que}. Warm, down-to-earth home-tips host, next-door energy, not a polished TV presenter.",
        f"BODY: {en['than_hinh'].rstrip('.') or 'Average build'}, {hs['da_en']}.",
        f"FACE: {en['mat'].rstrip('.')}. Real skin with pores, no airbrushed beauty look{', no heavy makeup' if nu else ''}. Same face in every video.",
        f"SIGNATURE ITEM: {dau_hieu}, always worn.",
        f"WARDROBE: Plain {kieu_en}, solid color, no print, no logo, no text; {hs['ao_en'].format(nguoi=nguoi)}; "
        f"the color changes every video (the shirt color given in the message, {MAU_TRAM}). Never white, never an apron.",
        "ACCESSORY: ONE black smartwatch with a black band on the LEFT wrist only; right wrist always bare.",
        f"HANDS: Practical {'slender' if nu else 'slightly weathered'} hands, short trimmed nails, precise tidy movements.",
        f"PERSONALITY: {en['tinh_cach'].rstrip('.') or 'Warm, cheerful, sincere'}; talks to the audience like family; practical, honest, never hard-selling.",
        f"VOICE: {giong}, {'warm friendly female' if nu else 'mature warm male'} voice, clear, unhurried but brisk; {hs['voice_khong']}; lips sync exactly when speaking.",
        *([] if hs["ma"] == "vi" else [f"SPOKEN LANGUAGE: All dialogue is spoken in {hs['nguoi_en']} (Khalkha), Cyrillic script in the Script lines."]),
        f"SETTINGS: {hs['nha_en']}",
        "CAMERA DEFAULTS: Hands-only scenes show only the two hands and forearms entering from the right edge, no face. Talking scenes show the whole face, three-quarters to camera, never cropped at the chin.",
        f"SELF NAME IN SPEECH: {(nv.get('xung') or nv['ten_nv'].split()[-1]).strip()}",
        "NEGATIVE: never beautified or airbrushed, never two watches, never a watch on the right wrist, never changing face or hairstyle, never on-screen text.",
    ])
    cfg = nap(os.path.join(ROOT, "config", "kenh.json"), {}) or {}
    ten_kenh = next((k.get("ten_kenh") for k in cfg.get("cac_kenh", []) if k.get("ma") == ma), ma)
    md = f"""# THẺ NHÂN VẬT {ma}: {ten_kenh}

> Host là **nhân vật hư cấu do AI tạo**, không dựa trên ảnh người thật. Không bao giờ nói host là người thật, kể cả khi trả lời bình luận (chính sách Google/OpenAI/Meta).
> Trạng thái: **ĐÃ CHỐT** {datetime.date.today().strftime('%d/%m/%Y')}, anh tạo trong app (mục Nhân vật). Sửa trong app, đừng sửa tay tệp này.
> Ảnh mặt chuẩn: `characters/{ma}-mat-chuan.png` (anh thêm trong app) · ảnh góc video: `characters/{ma}-avatar.png`.

## Thông tin anh nhập
- Tên: {nv['ten_nv']} · xưng "{nv.get('xung') or ''}" · {'nữ' if nu else 'nam'} {tuoi} tuổi · {nv.get('que') or ''} · giọng {nv.get('giong') or ''} · {hs['ten']}
- Mặt, tóc: {nv.get('mat') or ''}
- Dấu hiệu: {nv.get('dau_hieu') or ''}
- Dáng: {nv.get('than_hinh') or ''}
- Áo: {kieu_vn}, màu trầm đổi mỗi video
- Tính cách: {nv.get('tinh_cach') or ''}
- Chủ đề kênh: {nv.get('chu_de') or ''}
{'' if da_dich else '- (Chưa dịch được bằng Claude: phần mô tả đang để tiếng Việt, ChatGPT vẫn hiểu.)'}

## Thẻ (tiếng Anh, dán vào ChatGPT + Flow)

```
{the}
```
"""
    p = os.path.join(ROOT, "characters", f"{ma}-nhan-vat.md")
    if os.path.exists(p):
        os.makedirs(os.path.join(ROOT, "characters", "_cu"), exist_ok=True)
        shutil.copy2(p, os.path.join(ROOT, "characters", "_cu", f"{ma}-nhan-vat-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}.md"))
    open(p, "w", encoding="utf-8").write(md)
    print(f"DA_TAO_THE {p} · {'đã dịch' if da_dich else 'chưa dịch'}")
    cu = os.path.join(DNV, f"{ma}-khuon-opus.md")   # nhân vật đổi → bản Opus cũ không còn đúng: dựng bản máy trước, rồi Opus viết lại
    if os.path.exists(cu) and (opus if bo_khuon is None else bo_khuon):   # chỉ bỏ khi Opus sắp viết lại (thay ảnh / đổi giới, dấu hiệu, kiểu áo)
        os.replace(cu, cu.replace(".md", f"-cu-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}.md"))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "tao_master_kenh.py"), ma], capture_output=True, text=True, cwd=ROOT)
    print((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "tao_master_kenh: không in gì")
    if opus:
        viet_khuon(ma)


def viet_khuon(ma):
    """Opus viết lại prompt mẫu theo nhân vật rồi dựng lại master kênh (app chạy nền sau khi lưu nhân vật)."""
    kq = viet_khuon_opus(ma)
    print(kq, flush=True)
    if kq.startswith("Opus đã viết lại"):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "tao_master_kenh.py"), ma], capture_output=True, text=True, cwd=ROOT)
        print((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "", flush=True)
        print(f"@@KET_QUA XONG {kq}", flush=True)
    else:
        print(f"@@KET_QUA DUNG {kq}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "lam-the":
        lam_the(sys.argv[2], opus="--khong-opus" not in sys.argv, nhin_anh="--khong-nhin-anh" not in sys.argv,
                bo_khuon=True if "--bo-khuon-opus" in sys.argv else None)
    elif len(sys.argv) == 3 and sys.argv[1] == "viet-khuon":
        viet_khuon(sys.argv[2])
    else:
        print(__doc__); sys.exit(1)
