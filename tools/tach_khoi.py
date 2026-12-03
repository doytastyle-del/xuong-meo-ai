#!/usr/bin/env python3
"""Tách trả lời của ChatGPT (8 khối =====TEN=====) thành từng file + kiểm lỗi prompt theo luật kênh và chính sách.
Dùng: python3 tools/tach_khoi.py <tra_loi.txt> <thu_muc_ra> [so_tu_toi_da=32]
Thoát mã 0 = đạt (có thể kèm CẢNH BÁO); mã 1 = có LỖI (in danh sách để gửi ChatGPT sửa).
Từ cấm bổ sung lấy từ data/chinh-sach/tu-cam.json (agent chính sách cập nhật).
"""
import re, sys, os, json
from ngon_ngu import ho_so, ma_kenh_tu_duong, re_cta, dung_tieng   # 27/11: kênh tiếng Mông Cổ

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KHOI = ["ANH_TRUOC", "ANH_SAU", "C1", "C2", "CAPCUT", "CAPTION", "GHIM", "KIEM_TRA"]
TU_CAM_VIDEO = {"zalo", "inbox", "nhắn mình", "số điện thoại", "real person", "public figure",
                "celebrity", "messaging app", "phone number", "contact"}
TU_CAM_CAPTION = {"zalo", "shopee", "giỏ hàng", "http", "link", "gõ có", "gõ không"}
# Mồi tương tác (Meta engagement bait): rủi ro cao → LỖI; rủi ro thấp → CẢNH BÁO
RE_CTA_MAN = re.compile(r"thả tim[,.\s]+lưu lại kẻo trôi[,.\s]+theo dõi kênh[,.\s]+chia sẻ cho người nhà( nghen| nha| nhé)?[.!]?", re.I)   # CTA 4 lệnh của Mẫn (anh chốt 25/11/2026)
CTA_CAO = {"thả tim", "like", "bấm thích", "chia sẻ", "share", "tag", "gắn thẻ", "gõ chữ", "gõ số",
           "xem đến hết", "xem hết video"}
CTA_THAP = {"lưu lại", "theo dõi", "follow", "để lại bình luận", "comment"}

def nap_tu_cam():
    global TU_CAM_VIDEO, TU_CAM_CAPTION, CTA_CAO, CTA_THAP
    p = os.path.join(ROOT, "data", "chinh-sach", "tu-cam.json")
    if not os.path.exists(p):
        return
    try:
        d = json.load(open(p, encoding="utf-8"))
        TU_CAM_VIDEO |= {w.lower() for w in d.get("flow_prompt_cam", [])}
        TU_CAM_CAPTION |= {w.lower() for w in d.get("caption_cam", [])}
        for w in d.get("cta_rui_ro", []):
            w = w.lower()
            if w not in CTA_CAO and w not in {"bình luận"}:   # "bình luận" đứng một mình quá rộng
                CTA_THAP.add(w)
        CTA_THAP -= CTA_CAO
    except Exception as e:
        print("CANH_BAO: không đọc được tu-cam.json:", e)

def co_tu(text, w):
    """So khớp: từ ASCII theo ranh giới từ (tránh 'kill' khớp 'skill'); cụm có dấu tiếng Việt theo chuỗi con."""
    t = text.lower()
    if re.fullmatch(r"[a-z0-9 .\-@#']+", w):
        return re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", t) is not None
    return w in t

def main(src, outdir, max_words=32):
    nap_tu_cam()
    hs = ho_so(ma_kenh_tu_duong(os.path.abspath(outdir)))   # ngôn ngữ kênh suy từ thư mục video (…-K3/prompt)
    vi = hs["ma"] == "vi"
    if not vi:
        max_words = hs["tu_max"]
    rc = re_cta(hs["cta"])
    moi_cao, moi_thap = (CTA_CAO, CTA_THAP) if vi else (set(hs["moi_cao"]), set(hs["moi_thap"]))
    text = open(src, encoding="utf-8").read()
    os.makedirs(outdir, exist_ok=True)
    parts = re.split(r"=====\s*([A-Z_0-9]+)\s*=====", text)
    blocks = {}
    # Nhãn giao diện ChatGPT dính vào khối code khi chép chữ (vd "Văn bản thuần túy", "Sao chép") → bỏ, không để lọt vào prompt Flow
    NHAN_UI = {"văn bản thuần túy", "plain text", "plaintext", "text", "json", "sao chép", "copy", "copy code", "sao chép mã", "chỉnh sửa", "edit", "viết"}
    for i in range(1, len(parts) - 1, 2):
        b = parts[i + 1].strip().strip("`").strip()
        dong = b.splitlines()
        while dong and dong[0].strip().lower() in NHAN_UI:
            dong.pop(0)
        blocks[parts[i].strip()] = "\n".join(dong).strip()
    loi, canh_bao = [], []
    # 26/11: N cảnh (2–8). Cảnh giữa có ảnh khung đầu riêng ANH_C2…ANH_C{N-1}; cảnh cuối CN = host + CTA
    N = max([2] + [int(m.group(1)) for k in blocks for m in [re.fullmatch(r"C(\d+)", k)] if m])
    canh = [f"C{i}" for i in range(1, N + 1)]
    KHOI_N = ["ANH_TRUOC"] + [f"ANH_C{i}" for i in range(2, N)] + ["ANH_SAU"] + canh + ["CAPCUT", "CAPTION", "GHIM", "KIEM_TRA"]
    for k in KHOI_N:
        if not blocks.get(k):
            loi.append(f"Thiếu khối {k}")
        else:
            open(os.path.join(outdir, f"{k.lower()}.txt"), "w", encoding="utf-8").write(blocks[k] + "\n")
    if blocks.get("DICH_VI"):   # video không phải tiếng Việt: bản dịch tiếng Việt cho anh đọc
        open(os.path.join(outdir, "dich_vi.txt"), "w", encoding="utf-8").write(blocks["DICH_VI"] + "\n")
    elif not vi:
        canh_bao.append("Thiếu khối DICH_VI (bản dịch tiếng Việt): Kho video sẽ không có bản dịch")

    for k in canh:
        b = blocks.get(k, "")
        m = re.search(r'Script:\s*"(.+?)"', b, re.S)
        if not m:
            loi.append(f"{k}: không thấy dòng Script: \"...\"")
            continue
        script = m.group(1)
        n = len(script.split())
        if n > max_words:
            loi.append(f"{k}: thoại {n} từ > {max_words} từ, rút gọn")
        if not dung_tieng(script, hs):
            loi.append(f"{k}: thoại phải là {hs['ten']} (chữ Kirin), đang viết thứ tiếng khác")
        if vi and re.search(r"xăng", script, re.I):
            loi.append(f"{k}: thoại gọi tên 'xăng', đổi thành 'chút dung dịch này' (không đổi âm kiểu 'sân': cấm lách bộ lọc)")
        if re.search(r"\s[-–—]\s", script):
            loi.append(f"{k}: thoại có gạch ngang, thay bằng dấu phẩy hoặc dấu chấm")
        if k == canh[-1] and ((vi and RE_CTA_MAN.search(script)) or rc.search(script)):
            canh_bao.append(f"{k}: CTA 4 lệnh của Mẫn (anh chốt 25/11): rủi ro Meta hạ phân phối + không kiếm tiền")
            script = rc.sub("", RE_CTA_MAN.sub("", script) if vi else script)
        for w in sorted(moi_cao):
            if co_tu(script, w):
                loi.append(f"{k}: thoại có mồi tương tác '{w}' ngoài CTA 4 lệnh chuẩn cuối cảnh cuối")
        for w in sorted(moi_thap):
            if co_tu(script, w):
                canh_bao.append(f"{k}: thoại có '{w}': chỉ dùng khi gắn với giá trị, ưu tiên câu hỏi thật")
        for w in sorted(TU_CAM_VIDEO):
            if co_tu(b, w):
                loi.append(f"{k}: prompt chứa từ dễ bị Flow chặn '{w}' (bỏ, kể cả trong câu phủ định)")
        low = b.lower()
        # chỉ bắt kiểu viết tắt "same as C1 / scene 1 / previous / above…"; "the shirt color remains the same as in the attached start image" là câu bình thường (26/11 bắt nhầm, tốn 1 vòng sửa ~3 phút)
        if re.search(r"same as (in )?(the )?(c\d|scene|cảnh|previous|prior|above|before|earlier|prompt|block|first|last|other)", low) or "giống cảnh" in low:
            loi.append(f"{k}: có tham chiếu 'same as/giống cảnh', phải viết trọn mọi khối")
        if vi and k == canh[-1] and "đó thấy chưa" not in script.lower():
            loi.append(f"{k}: thoại cảnh cuối phải mở bằng 'Đó thấy chưa'")
    for k in [f"ANH_C{i}" for i in range(2, N)] + ["ANH_SAU"]:
        if blocks.get(k) and not blocks[k].lower().startswith("edit this exact image"):
            loi.append(f"{k}: phải bắt đầu bằng 'Edit this exact image.' (sửa từ ảnh TRƯỚC, không vẽ mới)")
        if k != "ANH_SAU" and blocks.get(k):
            for w in sorted(TU_CAM_VIDEO):
                if co_tu(blocks[k], w):
                    loi.append(f"{k}: prompt chứa từ dễ bị Flow chặn '{w}'")

    cap = blocks.get("CAPTION", "")
    ghim = blocks.get("GHIM", "")
    for ten, txt in [("CAPTION", cap), ("GHIM", ghim)]:
        for w in sorted(TU_CAM_CAPTION):
            if ten == "GHIM" and w in {"link", "http", "zalo", "shopee", "giỏ hàng"}:
                continue   # ghim được phép chứa chỗ mua khi bật luồng bán hàng riêng; kênh kéo view thì giám khảo đã chặn
            if co_tu(txt, w):
                loi.append(f"{ten}: chứa '{w}' (cấm theo chính sách/luật kênh)")
        for w in sorted(moi_cao):
            if co_tu(txt, w):
                loi.append(f"{ten}: có mồi tương tác '{w}'")
        if txt and not dung_tieng(txt, hs):
            loi.append(f"{ten}: phải viết bằng {hs['ten']} (chữ Kirin)")
    if cap:
        tags = re.findall(r"#\w+", cap)
        if vi and "#meovat" not in [t.lower() for t in tags]:
            loi.append("CAPTION: thiếu hashtag #meovat")
        if not vi and not tags:
            loi.append("CAPTION: thiếu dòng hashtag")
        if len(tags) > 5:
            loi.append(f"CAPTION: {len(tags)} hashtag > 5 (Meta: tối đa 5 hashtag cho hiệu quả tốt nhất)")
        # 27/11/2026 anh chốt: caption không còn dòng "Video và nhân vật được tạo bằng AI." (ban_giao.py tự gỡ nếu ChatGPT vẫn viết)

    if canh_bao:
        print("CANH_BAO:")
        for c in canh_bao: print(" -", c)
    if loi:
        print("LOI:")
        for l in loi: print(" -", l)
        open(os.path.join(outdir, "loi_prompt.txt"), "w", encoding="utf-8").write("\n".join(loi) + "\n")
        sys.exit(1)
    print("DAT: đủ 8 khối, thoại đúng độ dài, không từ cấm, không mồi tương tác rủi ro cao")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 32)
