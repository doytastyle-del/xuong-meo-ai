#!/usr/bin/env python3
"""Dựng MASTER PROMPT riêng cho 1 kênh từ KHUNG CỦA MÌNH (chatgpt/khuon-master/, bố cục bản HUONG-DAN-CHATGPT ngày 23/11).
Anh chốt 25/11/2026: master theo mẫu của mình (bản 23/11), không còn vá từ master gốc của Mẫn. Bên trong vẫn giữ các luật đã
kiểm chứng (payoff thấy được, Flow, giọng, khung hình), quyết định 25/11 (ChatGPT viết cả kịch bản + prompt trong 1 lượt,
8 giây, CTA 4 lệnh cuối C2, 2 ảnh TRƯỚC/SAU, không đọc lách bộ lọc, mỗi khối 1 ô copy) và bài học từ các video đã làm.

Mỗi video chỉ cần đính 2 tệp này vào ChatGPT + 1 câu chủ đề:
  chatgpt/master-<K>/MASTER-<K>.md        luật, quy trình, định dạng 9 khối, thẻ nhân vật
  chatgpt/master-<K>/KHUON-PROMPT-<K>.md  khuôn tiếng Anh ANH_TRUOC / ANH_SAU / C1 / C2 + 1 ví dụ thật của kênh
Dùng: python3 tools/tao_master_kenh.py K2
Chạy lại khi sửa khung (chatgpt/khuon-master/), thẻ nhân vật, cấu hình kênh, danh sách từ cấm, hoặc khi có video mới làm ví dụ tốt hơn.
"""
import json, os, re, sys
from ngon_ngu import ho_so   # 27/11: ngôn ngữ video theo kênh (Tiếng Việt / Tiếng Mông Cổ)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KHUNG = os.path.join(ROOT, "chatgpt", "khuon-master")
# CTA: theo kênh (config "cta", mặc định theo ngôn ngữ trong tools/ngon_ngu.py; tiếng Việt anh chốt 25/11/2026)
TU_XUNG = {"K2": "Tư"}   # host tự xưng trong thoại/caption ("kể Tư nghe")
TEN_TRU = {
    "ve_sinh_cuu_do": "vệ sinh, cứu đồ cháy, ố (nồi cháy, bồn cầu ố, dầu mỡ tường bếp, rỉ sét, đồ thờ xỉn)",
    "giat_giu": "giặt giũ, cứu áo quần",
    "bep_nau_an": "mẹo bếp nấu ăn",
    "do_dien_nha": "đồ điện trong nhà",
    "do_dung_nha": "đồ dùng trong nhà",
    "sua_chua_nha": "sửa chữa nhà bằng đồ bỏ đi",
    "con_trung_gam_nham": "côn trùng, gặm nhấm (phải có bằng chứng nhìn thấy)",
    "vuon_san": "vườn, cây, hoa",
}


def doc(*p):
    return open(os.path.join(*p), encoding="utf-8").read()


def nap(p, md=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return md


def the_nhan_vat(k):
    md = doc(ROOT, k["nhan_vat_file"])
    m = re.search(r"```\n(.*?)```", md, re.S)
    the = (m.group(1) if m else md).strip()
    truong = {}
    for dong in the.splitlines():
        if ":" in dong:
            a, b = dong.split(":", 1)
            truong[a.strip().upper()] = b.strip()
    return the, truong


def mo_ta_host(t):
    """Các cụm tiếng Anh về host lấy từ thẻ nhân vật (để khuôn dùng được cho mọi kênh)."""
    m = re.search(r"(Male|Female), (Vietnamese|Mongolian), about (\d+) years old(?:, from ([^.]+))?", t.get("IDENTITY", ""))
    if m:
        host_en = f"a warm {m.group(2)} {'man' if m.group(1) == 'Male' else 'woman'} about {m.group(3)} years old" + (f" from {m.group(4)}" if m.group(4) else "")
    else:
        host_en = "the recurring host of this channel"
    mat = re.sub(r"\s*Same face in every video\.?\s*$", "", t.get("FACE", "")).rstrip(".")
    kinh = re.sub(r",?\s*always worn\.?$", "", t.get("SIGNATURE ITEM", "")).rstrip(".")
    ao = re.search(r"rotating ([^.]+)", t.get("WARDROBE", ""))
    ao = " / ".join(x.strip() for x in ao.group(1).split(",")) if ao else "solid colour"
    nho = lambda s: s[:1].lower() + s[1:] if s else s
    return host_en, nho(mat), nho(kinh), ao, t.get("VOICE", "").strip()


def vi_du(ma):
    """Ví dụ thật: bài của kênh mà C1 và C2 đạt ngay lần render đầu, có đủ prompt ảnh + C1.
    30/11 (anh duyệt): KHÔNG lấy bài mới nhất nữa. Lấy bài mới nhất thì ChatGPT bắt chước rồi viết dài thêm, bài sau lại làm mẫu
    → prompt C1 phình từ ~900 từ (23–30/11, viết ~2 phút) lên ~3.450 từ (12/12, >5 phút). Chọn bài có C1 gần 1.000 từ nhất (700–1.300 từ ưu tiên)."""
    reg = nap(os.path.join(ROOT, "data", "registry.json"), []) or []
    ung = []
    for r in sorted((x for x in reg if x.get("kenh") == ma), key=lambda x: x.get("ma", ""), reverse=True):
        p1 = os.path.join(ROOT, "output", r["ma"][:10], r["ma"], "prompt", "c1.txt")
        if os.path.exists(p1):
            ung.append((len(open(p1, encoding="utf-8").read().split()), r))
    ung.sort(key=lambda x: (0 if 700 <= x[0] <= 1300 else 1, abs(x[0] - 1000)))   # sort ổn định: cùng mức thì bài mới hơn đứng trước
    for _, r in ung:
        d = os.path.join(ROOT, "output", r["ma"][:10], r["ma"])
        fk = nap(os.path.join(d, "flow_ket_qua.json"), {}) or {}
        tep = {n: os.path.join(d, "prompt", f"{n}.txt") for n in ("anh_truoc", "anh_sau", "c1")}
        if fk.get("c1_lan_render") != 1 or fk.get("c2_lan_render") != 1 or not all(os.path.exists(p) for p in tep.values()):
            continue
        if fk.get("sua_sau_flow") or fk.get("loi_con_ton"):   # cảnh phải vá sau Flow thì không làm mẫu
            continue
        co_cta = bool(r.get("co_cta_man")) and os.path.exists(os.path.join(d, "prompt", "c2.txt"))
        kb = {}
        if r.get("kich_ban_file") and r.get("id"):
            kb = next((x for x in (nap(os.path.join(ROOT, r["kich_ban_file"]), {}) or {}).get("kich_ban", []) if x.get("id") == r["id"]), {})
        truong = ("tieu_de", "tru", "kieu_hook", "vat_bat_ngo", "noi_dau", "cong_thuc", "truoc", "sau", "c1_hanh_dong", "c1_thoai") + (("c2_hanh_dong", "c2_thoai") if co_cta else ()) + ("an_toan", "tu_khoa_tra")
        gon = {k: kb[k] for k in truong if k in kb}
        doc_tep = lambda p: open(p, encoding="utf-8").read().strip()
        ghi = ("Màu áo host trong ví dụ chỉ là của bài đó; bài mới dùng màu áo tôi ghi trong tin nhắn. "
               + ("C2 của bài này đã kết bằng CTA 4 lệnh đúng chuẩn." if co_cta else
               "Bài này làm trước khi chốt CTA nên không đưa C2 vào ví dụ: C2 của bài mới viết theo khuôn mục 4 (kết bằng CTA 4 lệnh)."))
        phan = [f"## 5. Ví dụ thật của kênh: {r.get('tieu_de', '')} (đăng {r['ma'][8:10]}/{r['ma'][5:7]}, C1 và C2 đạt ngay lần render đầu)",
                f"Dùng làm chuẩn độ dài, độ chi tiết và cách khai vật. {ghi}",
                f"### KICH_BAN{'' if co_cta else ' (phần C1)'}\n```json\n{json.dumps(gon, ensure_ascii=False, indent=1)}\n```",
                f"### ANH_TRUOC\n```text\n{doc_tep(tep['anh_truoc'])}\n```",
                f"### ANH_SAU\n```text\n{doc_tep(tep['anh_sau'])}\n```",
                f"### C1\n```text\n{doc_tep(tep['c1'])}\n```"]
        if co_cta:
            phan.append(f"### C2\n```text\n{doc_tep(os.path.join(d, 'prompt', 'c2.txt'))}\n```")
        return "\n\n".join(phan) + "\n"
    return "## 5. Ví dụ thật của kênh\n\nKênh chưa có video nào đạt ngay lần render đầu. Viết theo khuôn mục 1–4.\n"


def ngon_ngu_kenh(hs, gt):
    """27/11: kênh không nói tiếng Việt → mục đè đầu master (thoại/caption/ghim/CapCut bằng ngôn ngữ kênh + khối DICH_VI). Tiếng Việt → rỗng."""
    if hs["ma"] == "vi":
        return ""
    tag = gt["HASHTAG"] if gt["HASHTAG"] and not gt["HASHTAG"].upper().startswith("#CHUADAT") else ""
    return f"""## NGÔN NGỮ KÊNH NÀY: {hs['ten'].upper()} (ĐỌC TRƯỚC: mục này THAY mọi luật tiếng Việt ở các mục dưới)
Kênh {gt['TEN_KENH']} làm video cho người xem {hs['nguoi_vn']}. Host {gt['HOST']} là người {hs['nguoi_vn']} hư cấu, nói tiếng Mông Cổ (Khalkha).
- **Viết bằng tiếng Mông Cổ (chữ Kirin):** lời thoại trong mọi dòng `Script: "…"` của các khối C1…CN, các trường `c*_thoai` trong KICH_BAN, khối CAPCUT, CAPTION, GHIM. Câu tự nhiên như người Mông Cổ nói ở nhà, ngắn, dễ hiểu; không dịch máy từng chữ; không chen tiếng Việt, tiếng Nga hay tiếng Anh.
- **Viết bằng tiếng Việt (để chủ kênh đọc):** các trường còn lại của KICH_BAN (tieu_de, noi_dau, cong_thuc, truoc, sau, các trường *_hanh_dong, an_toan, tu_khoa_tra…) và khối KIEM_TRA.
- **Viết bằng tiếng Anh như khuôn:** ANH_TRUOC, ANH_SAU, ANH_Ck và phần tả hình, âm thanh của các khối C (chỉ lời trong `Script:` là tiếng Mông Cổ). Khối VOICE/AUDIO ghi rõ: the host speaks natural Mongolian (Khalkha).
- **Bối cảnh:** nhà {hs['nguoi_vn']} bình thường (căn hộ ở Ulaanbaatar…), đồ dùng rẻ, nhà nào ở Mông Cổ cũng có. Hai tay trong cảnh là của ONE {hs['nguoi_en']} man/woman đúng giới tính host.
- **Câu mẫu tiếng Việt ở các mục dưới** ("…đúng không bà con?", "vầy nè", "Đó thấy chưa", "kể … nghe 👇") chỉ là KHUÔN Ý: viết câu cùng ý bằng tiếng Mông Cổ tự nhiên. Gọi khán giả là "{gt['XUNG_HO']}". Host tự xưng "{gt['TU_XUNG']}".
- **Cảnh cuối:** mở bằng 1 câu khoe kết quả ngắn bằng tiếng Mông Cổ, kết bằng CTA NGUYÊN VĂN, không sửa chữ nào: "{gt['CTA']}"
- **Độ dài thoại:** mỗi cảnh ≤ {hs['tu_max']} từ tiếng Mông Cổ (8 giây). Thay mọi giới hạn "32 từ" ở dưới.
- **CAPTION:** 5 dòng như mục CAPTION nhưng bằng tiếng Mông Cổ; dòng hashtag tối đa 5 hashtag tiếng Mông Cổ hoặc chữ Latin hợp chủ đề{(", có " + tag) if tag else ""}; không dùng hashtag tiếng Việt (#meovat…).
- **Thêm 1 khối cuối cùng** `=====DICH_VI=====` (sau KIEM_TRA, cũng trong 1 khung code): bản dịch TIẾNG VIỆT sát nghĩa của lời thoại từng cảnh, CAPTION, GHIM và chữ CAPCUT, để chủ kênh đọc hiểu. Khối này không đăng lên Facebook.
- Từ cấm Flow, luật an toàn và luật ảnh ở dưới vẫn giữ nguyên.

"""


def nhieu_canh(n, host, cta, tu_max=32):
    """Mục đè cấu trúc 2 cảnh khi kênh chọn N cảnh (26/11: 2–8 cảnh, cài ở mục Nhân vật). N = 2 thì trả rỗng."""
    if n <= 2:
        return ""
    giua = ", ".join(f"C{i}" for i in range(2, n))
    anh_giua = ", ".join(f"ANH_C{i}" for i in range(2, n))
    kb_giua = "\n".join(f' "c{i}_hanh_dong": "0–2,5s …; 2,5–5,5s …; 5,5–8s …",\n "c{i}_thoai": "<≤ {tu_max} từ, kể tiếp quá trình, không CTA>",' for i in range(2, n))
    return f"""## KÊNH NÀY LÀM {n} CẢNH (ĐỌC TRƯỚC: mục này THAY cấu trúc 2 cảnh ở các mục dưới)
Mỗi video {n} cảnh × 8 giây = {n * 8} giây (máy tăng tốc khi ghép). Mỗi cảnh có **1 ảnh khung đầu riêng**; Flow làm từng cảnh từ ảnh của cảnh đó.
- **C1 (chỉ có tay):** như khuôn C1: trạng thái TỆ NHẤT + tay bắt đầu làm mẹo. Ảnh khung đầu = ANH_TRUOC.
- **{giua} (cảnh giữa, chỉ có tay, không mặt):** mỗi cảnh là 1 bước rõ của quá trình (đổ, ngâm, chà, chờ phản ứng…), vật tiến triển DẦN qua từng cảnh nhưng CHƯA sạch hẳn. Ảnh khung đầu cảnh Ck = khối ANH_Ck: **sửa chính ảnh TRƯỚC** (bắt đầu bằng "Edit this exact image."), giữ nguyên góc máy, khung hình, nền, vật; chỉ đổi trạng thái vật đúng bước đó + tay đang làm bước đó. Prompt video cảnh giữa viết như khuôn C1 (đủ mọi khối khoá: VOICE, HANDS, OBJECT COUNT…), cú wow nhỏ cuối mỗi cảnh.
- **C{n} (cảnh cuối, {host} lộ mặt):** như khuôn C2: mở bằng KẾT QUẢ TUYỆT ĐỐI, host khoe, kết bằng CTA. Ảnh khung đầu = ANH_SAU (sửa từ ảnh TRƯỚC). Cú cắt C{n - 1} → C{n} là cú lột xác.
- **Thoại:** mỗi cảnh ≤ {tu_max} từ; C1 có "đúng không bà con?" + "vầy nè"; cảnh giữa kể tiếp quá trình, không CTA; CHỈ C{n} mở bằng "Đó thấy chưa" và kết bằng CTA nguyên văn "{cta}".
- **KICH_BAN** thêm các trường cho cảnh giữa (sau c1_thoai, trước c{n}_hanh_dong); cảnh cuối đổi tên thành c{n}_hanh_dong, c{n}_thoai:
```
{kb_giua}
 "c{n}_hanh_dong": "0–3s …; 3–5,5s …; 5,5–8s …",
 "c{n}_thoai": "Đó thấy chưa, … {cta}",
```
- **Khối trả về** (mỗi khối 1 khung code, đúng thứ tự): KICH_BAN, ANH_TRUOC, {anh_giua}, ANH_SAU, {", ".join(f"C{i}" for i in range(1, n + 1))}, CAPCUT, CAPTION, GHIM, KIEM_TRA. (Cảnh cuối là khối C{n}, KHÔNG có khối C2 riêng cho host nếu {n} > 2.)
- **Lượt vẽ ảnh:** tôi gửi lần lượt `TẠO ẢNH TRƯỚC`, rồi `TẠO ẢNH CẢNH k` (k = 2…{n - 1}, tôi đính ảnh TRƯỚC, bạn sửa chính ảnh TRƯỚC theo khối ANH_Ck), rồi `TẠO ẢNH SAU`.
- CAPCUT ghi mốc giây theo video {n * 8} giây; 4 icon CTA ở cuối C{n}.

"""


def main(ma):
    cfg = nap(os.path.join(ROOT, "config", "kenh.json"), {})
    k = next(x for x in cfg["cac_kenh"] if x["ma"] == ma)
    the, t = the_nhan_vat(k)
    host_en, mat, kinh, ao, giong_en = mo_ta_host(t)
    hs = ho_so(ma, cfg)
    CTA = hs["cta"]
    tu_cam = (nap(os.path.join(ROOT, "data", "chinh-sach", "tu-cam.json"), {}) or {}).get("flow_prompt_cam", [])
    tru = k.get("tru_uu_tien", [])
    gt = {
        "TEN_KENH": re.sub(r"\s*\(.*?\)", "", k.get("ten_kenh", ma)).strip(),
        "MA": ma,
        "HOST": t.get("CHARACTER NAME", "host của kênh"),
        "TU_XUNG": t.get("SELF NAME IN SPEECH") or TU_XUNG.get(ma, "em"),   # thẻ tạo trong app có dòng này
        "XUNG_HO": hs["xung_ho"],
        "KHAN_GIA": k.get("khan_gia", ""),
        "GIO_DANG": k.get("gio_dang", ""),
        "HASHTAG": k.get("hashtag_kenh", ""),
        "GIONG": "giọng " + k.get("giong", "Nam Bộ"),
        "GIONG_EN": giong_en,
        "GIONG_VO": re.sub(r";?\s*lips? (move in )?sync[^;.]*", "", giong_en).strip().rstrip(".;"),
        "HOST_EN": host_en,
        "HOST_MAT_EN": mat,
        "KINH_EN": kinh,
        "AO_EN": "SHIRT COLOR from my message (a different solid color every video)",   # 26/11: màu áo ngẫu nhiên mỗi video
        "TRU": ((k["chu_de"] + " (trụ: ") if k.get("chu_de") else "") + ("; ".join(TEN_TRU.get(x, x) for x in tru) if tru and tru != ["*"] else "mọi trụ mẹo nhà cửa") + (")" if k.get("chu_de") else ""),   # 26/11: chủ đề kênh anh ghi ở mục Nhân vật
        "MA_TRU": " | ".join(tru) if tru and tru != ["*"] else "ma_tru",
        "CTA": CTA,
        "TU_CAM_FLOW": ", ".join(f"`{w}`" for w in tu_cam),
        "THE_NHAN_VAT": the,
    }

    def dien(s):
        s = s.replace("{{VI_DU}}", vi_du(ma))
        for a, b in gt.items():
            s = s.replace("{{" + a + "}}", b)
        con = sorted(set(re.findall(r"\{\{([A-Z_]+)\}\}", s)))
        if con:
            print(f"CANH_BAO: còn chỗ chưa điền: {con}")
        return s

    master = dien(doc(KHUNG, "MASTER.md"))
    so_canh = max(2, min(8, int(k.get("so_canh") or 2)))   # 26/11: số phân cảnh của kênh (mục Nhân vật)
    phan_n = ngon_ngu_kenh(hs, gt) + nhieu_canh(so_canh, gt["HOST"], CTA, hs["tu_max"])
    if phan_n:
        i = master.find("## VAI TRÒ")
        master = master[:i] + phan_n + master[i:] if i >= 0 else phan_n + master
    khuon = dien(doc(KHUNG, "KHUON-PROMPT.md"))
    if t.get("IDENTITY", "").lower().startswith("female"):   # 26/11: host nữ (khung viết cho host nam)
        doi = [(r"\bman's\b", "woman's"), (r"\bman\b", "woman"), (r"\bmen\b", "women"), (r"\bHe\b", "She"), (r"\bhe\b", "she"),
               (r"\bHis\b", "Her"), (r"\bhis\b", "her"), (r"\bhimself\b", "herself"), (r"\bhim\b", "her")]
        for a, b in doi:
            khuon = re.sub(a, b, khuon)
            master = re.sub(a, b, master)
        master = master.replace("người đàn ông", "người phụ nữ")
    if hs["ma"] != "vi":   # 27/11: khuôn tiếng Anh viết cho host người Việt
        khuon = re.sub(r"\bVietnamese\b", hs["nguoi_en"], khuon)
        khuon = re.sub(r"Southern Vietnamese[^.;,\n]*accent", giong_en.split(";")[0] if giong_en else hs["nguoi_en"], khuon)
    if "glass" not in (kinh or "").lower():   # dấu hiệu nhận diện không phải kính
        khuon = khuon.replace("glasses reflect the daylight softly, ", "")
    opus = os.path.join(ROOT, "data", "nhan-vat", f"{ma}-khuon-opus.md")   # 26/11: prompt mẫu Opus viết lại theo nhân vật (mục Nhân vật)
    if os.path.exists(opus):
        i5 = khuon.find("## 5.")
        khuon = re.sub(r"^<!--.*?-->\n", "", open(opus, encoding="utf-8").read()).rstrip() + "\n\n" + (khuon[i5:] if i5 >= 0 else "")
        print("Dùng prompt mẫu Opus viết theo nhân vật cho mục 1–4")
    # Soát: khuôn tiếng Anh + ví dụ không được chứa từ cấm Flow (danh sách từ cấm trong MASTER thì được, vì đó là để cấm)
    phan_anh = re.findall(r"```text\n(.*?)```", khuon, re.S) + [b for b in re.findall(r"```\n(.*?)```", khuon, re.S)]
    vi_pham = sorted({w for w in tu_cam for b in phan_anh if re.search(r"(?<![a-zà-ỹ])" + re.escape(w.lower()) + r"(?![a-zà-ỹ])", b.lower())})
    if vi_pham:
        print(f"CANH_BAO: khuôn/ví dụ có từ cấm Flow: {vi_pham}")

    out = os.path.join(ROOT, "chatgpt", f"master-{ma}")
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, f"MASTER-{ma}.md"), "w", encoding="utf-8").write(master)
    open(os.path.join(out, f"KHUON-PROMPT-{ma}.md"), "w", encoding="utf-8").write(khuon)
    print(f"DA_DUNG {out}: MASTER-{ma}.md ({len(master)} ký tự) + KHUON-PROMPT-{ma}.md ({len(khuon)} ký tự) · host {gt['HOST']}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(1)
    main(sys.argv[1])
