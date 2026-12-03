#!/usr/bin/env python3
"""Công cụ viết kịch bản NHANH (skill /kich-ban-nhanh). Gom mọi việc máy làm được vào 1 lệnh.
Từ 24/11/2026 KHÔNG chấm điểm trước khi làm: bài qua CỔNG `kiem` (không LỖI) là sản xuất; đánh giá bằng view thật sau khi đăng.
goi-cham/ghi-diem chỉ còn dùng khi anh muốn nhờ giám khảo soát lỗi (tuỳ chọn).

  goi-viet [--kenh K2]           Bản tóm tắt cho biên kịch: kênh, playbook, mùa vụ, đề tài đã làm,
                                 KHO BÀI chưa sản xuất (điểm ≥70), sổ đặt hàng, chủ đề cấm, mẫu JSON gọn.
  kho [--kenh K2]                Chỉ in kho bài chưa sản xuất (dùng lại trước khi viết mới).
  kiem <file> [--id KB01,KB02]   Kiểm máy từng bài: số từ thoại, từ cấm Flow/caption, mồi tương tác,
                                 an toàn (Javel+axit, lửa, mồi độc, sức khoẻ, con vật), tra trùng 3 kênh mẫu
                                 + kênh mình theo trường tu_khoa_tra, độ phủ kênh/trụ. Ghi `kiem_may` vào file.
                                 Thoát 1 nếu có LỖI (sửa trước khi gửi giám khảo).
  goi-cham <file> [--id ...]     Tạo gói chấm 1 file (<file>.goi-cham.md): rubric, luật chính sách cần cho
                                 kịch bản, playbook, đề tài đã làm, các bài (chỉ trường giám khảo được thấy)
                                 + kết quả kiểm máy. Giám khảo chỉ cần đọc file này.
  ghi-diem <file> <diem.json|->  Gộp điểm giám khảo vào lich_su_diem/diem, in bảng ngắn.
  chon <file> [--ngay-dang D] [--ghi]   Chọn bài QUA CỔNG cho từng kênh sẵn sàng (đúng kenh_de_xuat, rồi đúng trụ), không cần điểm.
"""
import datetime, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
HOM_NAY = datetime.date.today().isoformat()


def nap(p, mac_dinh=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except FileNotFoundError:
        return mac_dinh


def doc(p):
    try:
        return open(p, encoding="utf-8").read()
    except FileNotFoundError:
        return ""


CFG = nap(P("config/kenh.json"), {})
TU_MAX = CFG.get("tu_thoai_toi_da_moi_canh", 32)
from ngon_ngu import ho_so, ma_kenh_tu_duong, re_cta, dung_tieng   # 27/11: kênh tiếng Mông Cổ
TU_CAM = nap(P("data/chinh-sach/tu-cam.json"), {})

# ---------- tiện ích ----------
def co_tu(text, w):
    """Từ ASCII so theo ranh giới từ (tránh 'tag' khớp 'stage'); cụm tiếng Việt có dấu so theo chuỗi con."""
    t = (text or "").lower()
    w = w.lower()
    if re.fullmatch(r"[a-z0-9 .\-@#']+", w):
        return re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", t) is not None
    return w in t


def so_tu(s):
    return len((s or "").split())


def tieu_de_goc(s):
    """Phần trước dấu ':' của tiêu đề, bỏ dấu câu, để nhận 2 bản viết của cùng 1 đề tài."""
    s = (s or "").split(":")[0].lower()
    return re.sub(r"[^\w ]", "", s).strip()


def kenh_san_sang():
    """Kênh sản xuất được: thẻ nhân vật đã chốt + có dự án Flow (page_id chưa cần vì tu_dang=false)."""
    kq = {}
    for k in CFG.get("cac_kenh", []):
        the = doc(P(k.get("nhan_vat_file", "")))
        ly_do = []
        if not the or "CHỜ ANH CHỐT" in the:
            ly_do.append("thẻ nhân vật CHỜ ANH CHỐT")
        if not k.get("flow_project_url"):
            ly_do.append("chưa có dự án Flow")
        kq[k["ma"]] = ly_do
    return kq


def file_kich_ban():
    return sorted(f for f in glob.glob(P("data/kich-ban/*.json")) if not f.endswith(".diem.json"))


def diem_cuoi(kb):
    if kb.get("diem") is not None:
        return kb["diem"]
    h = kb.get("lich_su_diem") or []
    return h[-1].get("tong") if h else None


def cap_tu(s):
    w = tieu_de_goc(s).split()
    return {" ".join(w[i:i + 2]) for i in range(len(w) - 1)}


def kho_bai(kenh=None, ngay_toi_da=21):
    """Bài chưa sản xuất, chưa bị viết lại thành bài khác, đề tài chưa có trong registry, và: đã qua cổng kiểm máy
    (kiem_may không LỖI) hoặc có điểm cũ ≥70 (từ thời còn chấm điểm, trước 24/11/2026)."""
    reg = nap(P("data/registry.json"), [])
    da_lam = {tieu_de_goc(e.get("tieu_de")) for e in reg}
    cap_da_lam = [(e.get("ma"), cap_tu(e.get("tieu_de"))) for e in reg]
    nguong_kho = 70
    han = (datetime.date.today() - datetime.timedelta(days=ngay_toi_da)).isoformat()
    kq = []
    for f in file_kich_ban():
        d = nap(f, {})
        if (d.get("ngay") or "9999") < han:
            continue
        ds = d.get("kich_ban", [])
        bi_viet_lai = {kb.get("viet_lai_tu") for kb in ds if kb.get("viet_lai_tu")}
        da_chon = {c.get("id") for c in d.get("chon", []) if isinstance(c, dict)}
        for kb in ds:
            dc = diem_cuoi(kb)
            qua_cong = bool(kb.get("kiem_may")) and not kb["kiem_may"].get("loi")
            if (dc is not None and dc < nguong_kho) or (dc is None and not qua_cong) or kb["id"] in bi_viet_lai or kb["id"] in da_chon:
                continue
            if tieu_de_goc(kb.get("tieu_de")) in da_lam:
                continue
            if kenh and kb.get("kenh_de_xuat") not in (kenh, None):
                continue
            h = (kb.get("lich_su_diem") or [{}])[-1]
            ct = cap_tu(kb.get("tieu_de"))
            gan = [f"{ma} ({', '.join(sorted(ct & c))})" for ma, c in cap_da_lam if ct & c]
            kq.append({"file": os.path.relpath(f, ROOT), "id": kb["id"], "diem": dc, "kenh_de_xuat": kb.get("kenh_de_xuat"),
                       "tru": kb.get("tru"), "tieu_de": kb.get("tieu_de"), "goi_y_sua": h.get("goi_y_sua", ""), "gan_da_lam": gan})
    return sorted(kq, key=lambda x: -(x["diem"] if x["diem"] is not None else 101))


def in_kho(kenh=None):
    k = kho_bai(kenh)
    print(f"## KHO BÀI CHƯA SẢN XUẤT (qua cổng kiểm máy, hoặc điểm cũ ≥70; 21 ngày gần nhất){' · kênh ' + kenh if kenh else ''}")
    if not k:
        print("(trống)")
    for x in k:
        print(f"- {('cổng' if x['diem'] is None else str(x['diem'])):>4} · {x['id']} · {x['kenh_de_xuat'] or '-'} · {x['tru']} · {x['tieu_de']}  [{x['file']}]"
              + (f"\n      ⚠ gần đề tài đã làm: {'; '.join(x['gan_da_lam'])}" if x["gan_da_lam"] else ""))
        if x["goi_y_sua"]:
            print(f"      góp ý cũ của giám khảo: {x['goi_y_sua'][:220]}")
    print("→ Dùng lại được: sửa theo góp ý (nếu có), chạy kiem lại là sản xuất. Không chấm điểm trước khi làm (từ 24/11/2026).")


def muc_markdown(text, tieu_de_bat_dau):
    """Lấy các mục '## ' của file markdown có tiêu đề bắt đầu bằng 1 trong các chuỗi cho trước."""
    ra, giu = [], False
    for dong in text.splitlines():
        if dong.startswith("## "):
            giu = any(dong[3:].startswith(t) for t in tieu_de_bat_dau)
        if giu:
            ra.append(dong)
    return "\n".join(ra)


def muc_con(text, tien_to):
    """Lấy các mục '### ' (và '## TÓM TẮT') của LUAT-CHINH-SACH theo tiền tố (vd 'F3.')."""
    ra, giu = [], False
    for dong in text.splitlines():
        if dong.startswith("## ") or dong.startswith("### "):
            ten = dong.lstrip("#").strip()
            giu = any(ten.startswith(t) for t in tien_to)
        elif dong.strip() == "---":
            giu = False
        if giu:
            ra.append(dong)
    return "\n".join(ra)


# ---------- goi-viet ----------
MAU_GON = {
    "id": "KB01", "nhanh": "khai_thac | kham_pha | tap2 | dat_hang", "kenh_de_xuat": "K1 | K2 | K3",
    "dang_thu": "(chỉ khám phá) giả thuyết đang thử", "tieu_de": "VIẾT HOA: VẬT + NỖI ĐAU: CÔNG THỨC LÀ KẾT QUẢ",
    "tru": "ve_sinh_cuu_do", "kieu_hook": "viec_thuong_ngay_hau_qua | co_mot_noi | nghe_loi_ba_con | o_que_xai_vai_nam | khac",
    "vat_bat_ngo": ["..."], "loai_payoff": "ban_sach | duc_trong | thung_kin | lung_lay_chac | vat_thanh_hinh | khac",
    "noi_dau": "1 câu", "cong_thuc": "nguyên liệu + tỷ lệ + thời gian", "truoc": "ảnh TRƯỚC: màu bẩn trên màu nền, vị trí ≤4 vật, tay cầm gì",
    "sau": "ảnh SAU: cùng khung, kết quả + cú chứng minh", "c1_hanh_dong": "3 nhịp có mốc giây", "c1_thoai": f"≤{TU_MAX} từ",
    "c2_hanh_dong": "3 nhịp có mốc giây", "c2_thoai": f"≤{TU_MAX} từ, mở 'Đó thấy chưa', kết câu hỏi thật",
    "caption": "5 dòng (4 nhịp + dòng ≤5 hashtag), không dòng AI", "an_toan": "",
    "mua_vu": "...", "tu_khoa_tra": ["vật chính|biến thể|tên gọi khác", "vật bất ngờ|biến thể"],
}


def goi_viet(kenh=None):
    print(f"# GÓI VIẾT KỊCH BẢN · {HOM_NAY} · tools/kb_nhanh.py\n")
    print(f"KHÔNG chấm điểm trước khi làm (anh chốt 24/11/2026): viết 1 bài TỐT NHẤT cho mỗi kênh sẵn sàng, qua cổng `kiem` là sản xuất, "
          f"đánh giá bằng view thật sau khi đăng · thoại ≤{TU_MAX} từ/cảnh · xưng hô khán giả theo kênh\n")
    print("## KÊNH")
    ss = kenh_san_sang()
    for k in CFG.get("cac_kenh", []):
        if kenh and k["ma"] != kenh:
            continue
        tt = "SẴN SÀNG" if not ss[k["ma"]] else "chưa sản xuất được: " + ", ".join(ss[k["ma"]])
        print(f"- {k['ma']} · {k.get('ten_kenh')} · {tt}\n    trụ {k.get('tru_uu_tien')} · hook {k.get('kieu_hook_uu_tien', '-')} · "
              f"giọng {k.get('giong')} · gọi '{k.get('xung_ho_khan_gia')}' · {k.get('hashtag_kenh')}")
    print()
    pb = doc(P("data/playbook.md"))
    print(muc_markdown(pb, ["2.", "3.", "4.", "5.", "6.", "8.", "9."]))
    print("\n## ĐỀ TÀI KÊNH MÌNH ĐÃ LÀM (không trùng trong 60 ngày)")
    for e in nap(P("data/registry.json"), []):
        print(f"- {e.get('ma')} · {e.get('tru')} · {e.get('tieu_de')}")
    print()
    in_kho(kenh)
    print("\n## SỔ ĐẶT HÀNG (đề tài ≥3 lượt hỏi → hook 'Nghe lời bà con chỉ trong phần bình luận…')")
    for dong in doc(P("data/so-dat-hang.md")).splitlines():
        if dong.startswith("|") and "chờ" in dong:
            print(dong)
    print("\n## CẤM (loại thẳng)")
    for c in TU_CAM.get("chu_de_cam", []):
        print(f"- {c}")
    print("- Mồi tương tác trong thoại/caption: " + ", ".join(TU_CAM.get("cta_rui_ro", [])[:11]) + " → C2 kết bằng CÂU HỎI THẬT")
    hl = doc(P("data/learnings.md")).strip().splitlines()
    if hl:
        print("\n## BÀI HỌC GẦN NHẤT (data/learnings.md)")
        print("\n".join(hl[-12:]))
    print("\n## MẪU JSON (viết đủ luôn: bài qua cổng là sang ChatGPT ngay)")
    print(json.dumps(MAU_GON, ensure_ascii=False, indent=1))
    print("tu_khoa_tra: nhóm 1 = vật/vấn đề chính, các nhóm sau = vật bất ngờ/công thức; mỗi nhóm nhiều biến thể ngăn bằng '|'.")


# ---------- kiem ----------
RE_CTA_MAN = re.compile(r"thả tim[,.\s]+lưu lại kẻo trôi[,.\s]+theo dõi kênh[,.\s]+chia sẻ cho người nhà( nghen| nha| nhé)?[.!]?", re.I)   # CTA 4 lệnh của Mẫn (anh chốt 25/11/2026)
CTA_CAO = ["thả tim", "like", "bấm thích", "chia sẻ", "share", "tag", "gắn thẻ", "gõ chữ", "gõ số", "xem đến hết", "xem hết video"]
CTA_THAP = ["lưu lại", "theo dõi", "follow", "để lại bình luận", "comment", "bình luận"]
TRUONG_BAT_BUOC = ["tieu_de", "kenh_de_xuat", "tru", "kieu_hook", "noi_dau", "cong_thuc", "truoc", "sau", "c1_thoai", "c2_thoai", "tu_khoa_tra"]
KHONG = r"(?<!không )(?<!hổng )(?<!chẳng )(?<!ko )"
RE_CON_VAT = re.compile(KHONG + r"\b(chuột|rắn|nhện|thằn lằn|rết|mèo|chó|chim|gà|cá)\b", re.I)   # 26/11: côn trùng gây hại (kiến, gián, ruồi, muỗi, mối, mọt…) được hiện trong mẹo côn trùng
RE_LUA = re.compile(KHONG + r"\b(lửa|đốt|bật lửa|hơ lửa|nến|đèn cầy|cồn khô|dầu hoả|dầu lửa|xăng)\b", re.I)
RE_DOC = re.compile(r"\b(thuốc chuột|bả chuột|thuốc diệt|thuốc trừ sâu|thuốc kiến|thuốc gián|bả)\b", re.I)
RE_SUC_KHOE = re.compile(r"\b(chữa bệnh|trị bệnh|bệnh|uống vô|bôi lên (da|người|mặt)|đau nhức|sốt|mụn|vết thương|trẻ em|em bé|con nít)\b", re.I)
RE_TAY = re.compile(r"javel|thuốc tẩy|nước tẩy|\bclo\b|hypoclorit|bleach", re.I)
RE_AXIT = re.compile(r"giấm|axit|acid|chanh|amoniac|vitamin c|viên c|viên sủi", re.I)
RE_PHU_DINH = re.compile(r"(không|đừng|cấm|tránh)\s+(được\s+)?(trộn|pha|dùng chung|đổ chung)[^.;,]*", re.I)


def tra_trung(nhom, ds, reg):
    pats = [re.compile("|".join(re.escape(x.strip()) for x in g.split("|") if x.strip()), re.I) for g in nhom if g.strip()]
    if not pats:
        return None
    cap = lambda r: r.get("caption") or ""
    chinh = sorted([r for r in ds if pats[0].search(cap(r))], key=lambda r: -(r.get("views") or 0))
    ca = [r for r in chinh if all(p.search(cap(r)) for p in pats[1:])] if len(pats) > 1 else []
    mine = [e for e in reg if all(p.search((e.get("caption") or "") + " " + (e.get("tieu_de") or "")) for p in pats[:2])]
    tom = lambda r: f"{r.get('views_txt')} · {r.get('channel', '')[:12]} · {r.get('date')} · {cap(r)[:90].replace(chr(10), ' ')}"
    return {"vat_chinh": {"so_video": len(chinh), "top": [tom(r) for r in chinh[:3]]},
            "cung_cong_thuc": {"so_video": len(ca), "top": [tom(r) for r in ca[:3]]} if len(pats) > 1 else None,
            "kenh_minh": [{"ma": e.get("ma"), "id": e.get("id"), "ngay": e.get("ngay_tao"), "tieu_de": e.get("tieu_de"),
                           "kich_ban_file": e.get("kich_ban_file")} for e in mine]}


def so_canh_kb(kb):
    """Số cảnh của kịch bản (26/11: 2–8 cảnh theo cài đặt nhân vật): c1…cN có thoại; ít nhất 2."""
    return max([2] + [i for i in range(1, 9) if kb.get(f"c{i}_thoai")])


def kiem_1(kb, ds, reg, ten_file):
    loi, cb = [], []
    hs = ho_so(ma_kenh_tu_duong(ten_file), CFG)   # ngôn ngữ kênh suy từ tên file kịch bản (…-K3.json)
    vi = hs["ma"] == "vi"
    tu_max = TU_MAX if vi else hs["tu_max"]
    rc = re_cta(hs["cta"])
    N = so_canh_kb(kb)
    ck = f"c{N}_thoai"   # cảnh cuối: host khoe kết quả + CTA
    for t in [x for x in TRUONG_BAT_BUOC if x not in ("c1_thoai", "c2_thoai")] + [f"c{i}_thoai" for i in range(1, N + 1)]:
        if not kb.get(t):
            loi.append(f"thiếu trường {t}")
    for i in range(1, N + 1):
        n = so_tu(kb.get(f"c{i}_thoai"))
        if n > tu_max:
            loi.append(f"thoại C{i} {n} từ > {tu_max}")
        if kb.get(f"c{i}_thoai") and not dung_tieng(kb[f"c{i}_thoai"], hs):
            loi.append(f"thoại C{i} phải là {hs['ten']} (chữ Kirin)")
    thoai_all = " \n ".join(kb.get(f"c{i}_thoai") or "" for i in range(1, N + 1))
    if re.search(r"[—–]| - ", thoai_all):
        cb.append("thoại có gạch ngang (Flow đọc lỗi)")
    if vi and kb.get(ck) and not kb[ck].lower().startswith("đó thấy chưa"):
        cb.append(f"C{N} (cảnh cuối) không mở bằng 'Đó thấy chưa'")
    vung_flow = " \n ".join([thoai_all] + [kb.get(t) or "" for t in ("truoc", "sau", "cong_thuc")])
    tu_flow = [w for w in TU_CAM.get("flow_prompt_cam", []) if co_tu(RE_PHU_DINH.sub("", vung_flow), w)]
    if tu_flow:
        loi.append("từ Flow dễ chặn: " + ", ".join(tu_flow))
    if (vi and RE_CTA_MAN.search(kb.get(ck) or "")) or rc.search(kb.get(ck) or ""):
        cb.append(f"C{N} có CTA 4 lệnh của Mẫn (anh chốt 25/11): rủi ro Meta hạ phân phối + không kiếm tiền, theo dõi view ở vòng học")
    thoai = " ".join(kb.get(f"c{i}_thoai") or "" for i in range(1, N)) + " " + rc.sub("", RE_CTA_MAN.sub("", kb.get(ck) or ""))
    cta_cao = [w for w in (CTA_CAO if vi else hs["moi_cao"]) if co_tu(thoai, w)]
    if cta_cao:
        loi.append("mồi tương tác trong thoại: " + ", ".join(cta_cao))
    cta_thap = [w for w in (CTA_THAP if vi else hs["moi_thap"]) if co_tu(thoai, w)]
    if cta_thap:
        cb.append("thoại có câu kêu gọi rủi ro thấp: " + ", ".join(cta_thap) + " (nên thay bằng câu hỏi thật)")
    ct = RE_PHU_DINH.sub("", kb.get("cong_thuc") or "")
    if RE_TAY.search(ct) and RE_AXIT.search(ct):
        loi.append("AN TOÀN: công thức có chất tẩy + axit/giấm (luật loại thẳng)")
    vung_an_toan = " ".join([kb.get(t) or "" for t in ("cong_thuc", "truoc", "sau")] + [kb.get(f"c{i}_thoai") or "" for i in range(1, N + 1)])
    m = RE_LUA.findall(vung_an_toan)
    if m:
        cb.append("có nhắc lửa/chất cháy: " + ", ".join(sorted(set(m))) + " → kiểm luật 'lửa/xăng trong nhà'")
    m = RE_DOC.findall(vung_an_toan)
    if m:
        cb.append("có nhắc thuốc/mồi độc: " + ", ".join(sorted(set(m))) + " → hại trẻ em/thú cưng?")
    m = RE_SUC_KHOE.findall(" ".join([kb.get(t) or "" for t in ("noi_dau", "cong_thuc", "truoc", "sau")] + [kb.get(f"c{i}_thoai") or "" for i in range(1, N + 1)]))
    if m:
        cb.append("có từ sức khoẻ/trẻ em: " + ", ".join(sorted({x[0] if isinstance(x, tuple) else x for x in m})))
    m = RE_CON_VAT.findall((kb.get("truoc") or "") + " " + (kb.get("sau") or ""))
    if m:
        cb.append("ảnh TRƯỚC/SAU nhắc con vật: " + ", ".join(sorted(set(m))) + " → không render thú nuôi/con vật lớn (côn trùng nhỏ thì được)")
    cap = kb.get("caption") or ""
    if cap:
        tu_cap = [w for w in TU_CAM.get("caption_cam", []) if co_tu(cap, w)]
        if tu_cap:
            loi.append("caption có từ cấm: " + ", ".join(tu_cap))
        n_tag = len(re.findall(r"#\w+", cap))
        if n_tag > 5:
            loi.append(f"caption {n_tag} hashtag > 5")
    nhom = kb.get("tu_khoa_tra")
    if isinstance(nhom, str):
        nhom = [x for x in re.split(r"[;\n]", nhom) if x.strip()]
    trung = tra_trung(nhom or [], ds, reg)
    if trung:
        tu_minh = [e for e in trung["kenh_minh"] if not (e["id"] == kb.get("id") and
                   ((e.get("kich_ban_file") or "").endswith(ten_file) or ten_file.startswith(e.get("ngay") or "~")))]
        trung["kenh_minh"] = tu_minh
        if tu_minh:
            loi.append("kênh mình đã làm đề tài này: " + "; ".join(f"{e['ma']} {e['tieu_de']}" for e in tu_minh))
        cc = trung.get("cung_cong_thuc")
        if cc and cc["so_video"]:
            cb.append(f"kênh mẫu đã làm CÙNG vật + CÙNG công thức ({cc['so_video']} video, cao nhất {cc['top'][0].split(' · ')[0]}) "
                      "→ đổi vật chính hoặc công thức, hoặc ghi rõ biến thể")
    return {"ngay_kiem": HOM_NAY, "so_tu": [so_tu(kb.get(f"c{i}_thoai")) for i in range(1, N + 1)], "loi": loi, "canh_bao": cb, "tra_trung": trung}


def kiem(path, ids=None):
    d = nap(path)
    ds = nap(P("data/channel_scan/dataset.json"), [])
    reg = nap(P("data/registry.json"), [])
    ten = os.path.basename(path)
    co_loi = False
    ds_kb = [kb for kb in d["kich_ban"] if not ids or kb["id"] in ids]
    for kb in ds_kb:
        r = kiem_1(kb, ds, reg, ten)
        kb["kiem_may"] = r
        tt = "LỖI" if r["loi"] else ("cảnh báo" if r["canh_bao"] else "ĐẠT")
        co_loi |= bool(r["loi"])
        t = r["tra_trung"] or {}
        vc = (t.get("vat_chinh") or {}).get("so_video", "?")
        cc = (t.get("cung_cong_thuc") or {}).get("so_video", "-") if t else "?"
        print(f"{kb['id']} · {tt} · thoại {r['so_tu'][0]}/{r['so_tu'][1]} từ · kênh mẫu: {vc} video cùng vật, {cc} cùng công thức · {kb.get('tieu_de', '')[:60]}")
        for x in r["loi"]:
            print(f"    LỖI: {x}")
        for x in r["canh_bao"]:
            print(f"    cảnh báo: {x}")
    if len(d["kich_ban"]) >= 5 and not ids:
        print("\n== ĐỘ PHỦ")
        from collections import Counter
        kbs = d["kich_ban"]
        tru = Counter(kb.get("tru") for kb in kbs)
        kenh = Counter(kb.get("kenh_de_xuat") for kb in kbs)
        nhanh = Counter(kb.get("nhanh") for kb in kbs)
        hook_k3 = next((k.get("kieu_hook_uu_tien", []) for k in CFG.get("cac_kenh", []) if k["ma"] == "K3"), [])
        print(f"trụ: {dict(tru)}" + ("  ← quá 3 bài/trụ: " + ", ".join(t for t, n in tru.items() if n > 3) if any(n > 3 for n in tru.values()) else ""))
        print(f"kênh đề xuất: {dict(kenh)} (cần K1≥3, K2≥3, K3≥2) · nhánh: {dict(nhanh)} · "
              f"hook K3: {sum(1 for kb in kbs if kb.get('kieu_hook') in hook_k3[:2])} · "
              f"đúng mùa: {sum(1 for kb in kbs if kb.get('mua_vu') and 'quanh năm' not in kb['mua_vu'].lower())} (cần ≥2)")
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n{'CÓ LỖI: chưa qua cổng, sửa rồi chạy lại' if co_loi else 'QUA_CONG: đọc cảnh báo + 3 câu tự kiểm là sản xuất được'} · đã ghi kiem_may vào {os.path.relpath(path, ROOT) if path.startswith(ROOT) else path}")
    return 1 if co_loi else 0


# ---------- goi-cham ----------
TRUONG_GIAM_KHAO = ["id", "kenh_de_xuat", "tieu_de", "tru", "kieu_hook", "vat_bat_ngo", "loai_payoff", "noi_dau", "cong_thuc",
                    "truoc", "sau", "c1_hanh_dong", "c1_thoai", "c2_hanh_dong", "c2_thoai", "caption", "an_toan", "mua_vu"]


def goi_cham(path, ids=None, out=None):
    d = nap(path)
    rb = nap(P("data/rubric.json"), {})
    luat = doc(P("data/chinh-sach/LUAT-CHINH-SACH.md"))
    ds_kb = [kb for kb in d["kich_ban"] if not ids or kb["id"] in ids]
    thieu = [kb["id"] for kb in ds_kb if not kb.get("kiem_may")]
    if thieu:
        print(f"LỖI: chưa chạy 'kiem' cho {thieu}. Chạy: python3 tools/kb_nhanh.py kiem {path}")
        return 1
    L = []
    w = L.append
    w(f"# GÓI CHẤM · {os.path.basename(path)} · {', '.join(kb['id'] for kb in ds_kb)}")
    w(f"Tạo bằng tools/kb_nhanh.py lúc {datetime.datetime.now():%Y-%m-%d %H:%M} từ rubric {rb.get('phien_ban')}, LUAT-CHINH-SACH, tu-cam.json, playbook, registry, kết quả kiểm máy.")
    w("Gói này KHÔNG chứa lập luận hay tự đánh giá của biên kịch (đã bỏ các trường dang_thu, trung_kenh_tham_chieu, ghi_chu, điểm cũ).\n")
    w("## 1. RUBRIC (thang 100)")
    w(f"**Mốc điểm:** {rb.get('moc_diem', {}).get('giai_thich', '')}")
    for k in ("95-100", "85-94", "70-84", "duoi_70"):
        if k in rb.get("moc_diem", {}):
            w(f"- {k}: {rb['moc_diem'][k]}")
    for k, v in rb.get("moc_diem", {}).items():
        if k.startswith("vi_du"):
            w(f"- **{k}:** " + " | ".join(v if isinstance(v, list) else [str(v)]))
    w("\n**7 tiêu chí:**")
    for t in rb.get("tieu_chi", []):
        w(f"- **{t['ma']}** ({t['diem_toi_da']}đ) {t['ten']}. Căn cứ: {t.get('can_cu', '')}")
        for muc, mo_ta in (t.get("thang") or {}).items():
            w(f"    - {muc}: {mo_ta}")
    w("\n**Loại thẳng về 0:**")
    for x in rb.get("loai_thang_ve_0", []):
        w(f"- {x}")
    w("\n**Cổng bắt buộc (KHÔNG → loại thẳng):**")
    for c in rb.get("cong_bat_buoc", []):
        w(f"- **{c['ma']}** {c['ten']}. {c.get('can_cu', '')} {c.get('yeu_cau', '')} Thang: {json.dumps(c.get('thang_cu', {}), ensure_ascii=False)}")
    w("\n## 2. CHÍNH SÁCH (các mục áp cho kịch bản; bản đầy đủ: data/chinh-sach/LUAT-CHINH-SACH.md)")
    w(muc_con(luat, ["TÓM TẮT", "F1.", "F3.", "F8.", "F9.", "F10.", "K3.", "K4.", "G4.", "A6."]))
    w("\n**Chủ đề cấm (tu-cam.json):** " + " · ".join(TU_CAM.get("chu_de_cam", [])))
    w("\n## 3. PLAYBOOK (trụ, hook, luật ảnh, mùa vụ, tránh)")
    w(muc_markdown(doc(P("data/playbook.md")), ["2.", "3.", "4.", "6.", "8."]))
    w(f"\nHôm nay: {HOM_NAY}. Thoại tối đa {TU_MAX} từ/cảnh.")
    w("\n## 4. KÊNH MÌNH ĐÃ LÀM (registry) + SỔ ĐẶT HÀNG")
    for e in nap(P("data/registry.json"), []):
        w(f"- {e.get('ma')} · {e.get('tieu_de')}")
    for dong in doc(P("data/so-dat-hang.md")).splitlines():
        if dong.startswith("|") and "chờ" in dong:
            w(dong)
    w("\n## 5. CÁC BÀI CẦN CHẤM")
    for kb in ds_kb:
        w(f"\n### {kb['id']} · {kb.get('tieu_de', '')}")
        for t in TRUONG_GIAM_KHAO[2:]:
            v = kb.get(t)
            if v:
                w(f"- **{t}:** {', '.join(v) if isinstance(v, list) else v}")
        km = kb["kiem_may"]
        w(f"- **KIỂM MÁY ({km['ngay_kiem']}, sự thật đo bằng lệnh, không cần đo lại):** thoại C1 {km['so_tu'][0]} từ, C2 {km['so_tu'][1]} từ (tối đa {TU_MAX}).")
        for x in km["loi"]:
            w(f"    - LỖI: {x}")
        for x in km["canh_bao"]:
            w(f"    - cảnh báo: {x}")
        t = km.get("tra_trung")
        if t:
            w(f"    - Tra trùng theo từ khoá {kb.get('tu_khoa_tra')}:")
            w(f"        - cùng vật chính: {t['vat_chinh']['so_video']} video kênh mẫu" + ("; cao nhất: " + " || ".join(t['vat_chinh']['top']) if t['vat_chinh']['top'] else ""))
            if t.get("cung_cong_thuc") is not None:
                w(f"        - cùng vật + cùng công thức: {t['cung_cong_thuc']['so_video']} video" + ("; " + " || ".join(t['cung_cong_thuc']['top']) if t['cung_cong_thuc']['top'] else ""))
            w(f"        - kênh mình: {', '.join(e['ma'] for e in t['kenh_minh']) or 'chưa làm'}")
        else:
            w("    - Tra trùng: CHƯA TRA (thiếu tu_khoa_tra) → giám khảo tự tra 1 lệnh tools/tra_trung.py")
    w("\n## 6. CÁCH TRẢ KẾT QUẢ")
    w("Chấm từng bài theo mục 1–4. Tin phần KIỂM MÁY (số từ, tra trùng); chỉ tự tra thêm khi nghi từ khoá thiếu biến thể quan trọng (tối đa 2 lệnh).")
    w("Ghi điểm bằng ĐÚNG 1 lệnh (dán JSON vào heredoc):")
    w("```")
    w(f"python3 tools/kb_nhanh.py ghi-diem \"{os.path.relpath(path, ROOT) if path.startswith(ROOT) else path}\" - <<'EOF'")
    w('[{"id": "KB01", "tong": 0, "loai_thang": null, "cong": {"kha_thi_ai": "DAT", "vat_ly_an_toan": "DAT"},')
    w(' "chi_tiet": {"tuong_phan": 0, "hook_noi_dau": 0, "tang_ua": 0, "pho_quat_tru": 0, "moi_la": 0, "tiet_kiem": 0, "mua_vu": 0},')
    w(' "diem_tru": ["tuong_phan −3: <chỗ yếu cụ thể> → <sửa thế nào>"], "goi_y_sua": "1–2 câu"}]')
    w("EOF")
    w("```")
    w("Rồi trả về đúng bảng mà lệnh in ra.")
    duoi = f"-{ds_kb[0]['id']}-{ds_kb[-1]['id']}" if ids else ""
    out = out or re.sub(r"\.json$", "", path) + f".goi-cham{duoi}.md"
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"GOI_CHAM {out} ({len(L)} dòng, {len(ds_kb)} bài)")
    return 0


# ---------- ghi-diem ----------
def ghi_diem(path, src):
    """Có khoá file: 2 giám khảo chấm song song cùng 1 file không ghi đè điểm của nhau."""
    import fcntl
    raw = sys.stdin.read() if src == "-" else open(src, encoding="utf-8").read()
    kq = json.loads(raw)
    with open(os.path.join(os.path.dirname(path), "." + os.path.basename(path) + ".lock"), "w") as khoa:
        fcntl.flock(khoa, fcntl.LOCK_EX)
        return _ghi_diem(path, kq)


def _ghi_diem(path, kq):
    d = nap(path)
    rb = nap(P("data/rubric.json"), {})
    if isinstance(kq, dict):
        kq = kq.get("ket_qua") or kq.get("kich_ban") or [kq]
    theo_id = {kb["id"]: kb for kb in d["kich_ban"]}
    print("id | tổng | loại thẳng | cổng | 2 điểm trừ lớn nhất | gợi ý sửa")
    for r in kq:
        kb = theo_id.get(r.get("id"))
        if not kb:
            print(f"{r.get('id')} | KHÔNG CÓ TRONG FILE, bỏ qua")
            continue
        ct = r.get("chi_tiet") or {}
        if not r.get("loai_thang") and ct and sum(ct.values()) != r.get("tong"):
            print(f"   (sửa tổng {r.get('tong')} → {sum(ct.values())} theo tổng chi tiết)")
            r["tong"] = sum(ct.values())
        if r.get("loai_thang"):
            r["tong"] = 0
        r = {"id": r["id"], "ngay_cham": HOM_NAY, "rubric": rb.get("phien_ban"), "che_do": "nhanh", **{k: v for k, v in r.items() if k != "id"}}
        kb.setdefault("lich_su_diem", []).append(r)
        kb["diem"] = r["tong"]

        def so_tru(s):
            m = re.search(r"[−-]\s*(\d+)", s)
            return int(m.group(1)) if m else 0
        top = sorted(r.get("diem_tru", []), key=lambda s: -so_tru(s))[:2]
        cong = "/".join(f"{k}:{v}" for k, v in (r.get("cong") or {}).items())
        print(f"{r['id']} | {r['tong']} | {r.get('loai_thang') or '-'} | {cong} | {' ; '.join(top)} | {r.get('goi_y_sua', '')}")
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"DA_GHI {len(kq)} bài vào {os.path.basename(path)}")
    return 0


# ---------- chon ----------
def chon(path, ngay_dang=None, ghi=False):
    """Chọn bài cho từng kênh sẵn sàng. Không cần điểm (từ 24/11/2026): bài phải qua CỔNG kiểm máy (kiem_may không LỖI).
    Ưu tiên bài có kenh_de_xuat đúng kênh, rồi đúng trụ/hook của kênh. Bài có điểm cũ thì xếp theo điểm như trước."""
    d = nap(path)
    ngay_dang = ngay_dang or d.get("ngay_dang_du_kien") or d.get("ngay") or HOM_NAY
    ss = kenh_san_sang()
    reg = nap(P("data/registry.json"), [])
    da_co = {e.get("kenh") for e in reg if e.get("ngay_dang_goi_y") == ngay_dang}
    chua_kiem = [kb["id"] for kb in d["kich_ban"] if not kb.get("kiem_may") and not kb.get("kenh")]
    if chua_kiem:
        print(f"LỖI: chưa chạy kiem cho {chua_kiem}. Chạy: python3 tools/kb_nhanh.py kiem {path}")
        return 1
    loi = [kb for kb in d["kich_ban"] if kb["kiem_may"].get("loi") and not kb.get("kenh")]
    qua = [kb for kb in d["kich_ban"] if not kb["kiem_may"].get("loi") and not kb.get("kenh")
           and not ((kb.get("lich_su_diem") or [{}])[-1].get("loai_thang"))]
    qua.sort(key=lambda kb: -(diem_cuoi(kb) if diem_cuoi(kb) is not None else 0))
    print(f"Ngày đăng {ngay_dang} · {len(qua)} bài qua cổng chưa gán kênh" + (f" · {len(loi)} bài còn LỖI: " + ", ".join(kb['id'] for kb in loi) if loi else ""))
    chon_ra = {}
    con = list(qua)
    for k in CFG.get("cac_kenh", []):
        ma = k["ma"]
        if ss[ma]:
            print(f"- {ma}: bỏ qua ({', '.join(ss[ma])})")
            continue
        if ma in da_co:
            print(f"- {ma}: đã có video cho {ngay_dang} trong registry")
            continue
        tru = k.get("tru_uu_tien", [])
        hook = k.get("kieu_hook_uu_tien", [])
        dung_tru = lambda kb: "*" in tru or kb.get("tru") in tru
        hop = [kb for kb in con if kb.get("kenh_de_xuat") == ma and dung_tru(kb)] \
            or [kb for kb in con if kb.get("kenh_de_xuat") == ma] \
            or [kb for kb in con if dung_tru(kb) and (not hook or kb.get("kieu_hook") in hook)] \
            or [kb for kb in con if dung_tru(kb)]
        if not hop:
            print(f"- {ma}: không có bài qua cổng hợp kênh → viết thêm 1 bài cho kênh này")
            continue
        kb = hop[0]
        con.remove(kb)
        chon_ra[ma] = kb
        dc = diem_cuoi(kb)
        print(f"- {ma}: {kb['id']} · {kb.get('tru')} · {kb.get('tieu_de')}" + (f" · (điểm cũ {dc})" if dc is not None else ""))
    if ghi and chon_ra:
        d.setdefault("chon", [])
        for ma, kb in chon_ra.items():
            kb["kenh"] = ma
            d["chon"].append({"kenh": ma, "id": kb["id"], "diem": diem_cuoi(kb), "tieu_de": kb.get("tieu_de"), "trang_thai": "cho_san_xuat"})
        json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"DA_GHI chon vào {os.path.basename(path)}")
    return 0


def lay_co(args, ten, mac_dinh=None):
    if ten in args:
        i = args.index(ten)
        v = args[i + 1] if i + 1 < len(args) else mac_dinh
        del args[i:i + 2]
        return v
    return mac_dinh


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return 1
    lenh = a.pop(0)
    ids = lay_co(a, "--id")
    ids = set(ids.split(",")) if ids else None
    kenh = lay_co(a, "--kenh")
    if lenh == "goi-viet":
        goi_viet(kenh)
        return 0
    if lenh == "kho":
        in_kho(kenh)
        return 0
    if lenh == "kiem":
        return kiem(os.path.abspath(a[0]), ids)
    if lenh == "goi-cham":
        out = lay_co(a, "--out")
        return goi_cham(os.path.abspath(a[0]), ids, out)
    if lenh == "ghi-diem":
        return ghi_diem(os.path.abspath(a[0]), a[1] if len(a) > 1 else "-")
    if lenh == "chon":
        nd = lay_co(a, "--ngay-dang")
        ghi = "--ghi" in a
        a = [x for x in a if x != "--ghi"]
        return chon(os.path.abspath(a[0]), nd, ghi)
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
