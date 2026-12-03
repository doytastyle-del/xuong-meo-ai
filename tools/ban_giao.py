#!/usr/bin/env python3
"""Bàn giao tự động 1 video (dùng sau tools/lam-video.sh, không cần Claude viết tay):
  - caption: bỏ dòng trống (bản ChatGPT giữ ở caption_chatgpt_goc.txt)
  - BAN-GIAO.md: thông tin bài, thời gian từng bước, kết quả máy soi, việc đã sửa, việc anh cần làm, CHECKLIST TRƯỚC KHI ĐĂNG
  - flow_ket_qua.json: số lần render, lỗi còn tồn, việc đã sửa
  - data/registry.json: thêm bài (trạng thái chờ đăng) · data/kich-ban/<MA>.json: ghi mục "chon" đã sản xuất
  - dựng lại Phòng xem (tools/trang_xem.py)
Dùng: python3 tools/ban_giao.py output/NGAY/MA
"""
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ngon_ngu import ho_so, ma_kenh_tu_duong   # 27/11: kênh tiếng Mông Cổ

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)


def nap(p, md=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return md


def doc(p):
    try:
        return open(p, encoding="utf-8").read().strip()
    except Exception:
        return ""


def phut(giay):
    giay = int(giay or 0)
    return f"{giay // 60} phút {giay % 60:02d} giây" if giay >= 60 else f"{giay} giây"


def main(d):
    d = os.path.relpath(os.path.abspath(d), ROOT)
    ma = os.path.basename(d); ngay, k = ma[:10], ma.rsplit("-", 1)[-1]
    cfg = nap(P("config/kenh.json"), {})
    kenh = next((x for x in cfg.get("cac_kenh", []) if x["ma"] == k), {})
    kbf = P("data/kich-ban", f"{ma}.json")
    dkb = nap(kbf, {}) or {}
    kb = (dkb.get("kich_ban") or [{}])[-1]
    tt = nap(P(d, "lam_video.json"), {}) or {}
    fk = nap(P(d, "flow_ket_qua.json"), {}) or {}
    ck = nap(P(d, "chatgpt_ket_qua.json"), {}) or {}
    ten_kenh = kenh.get("ten_kenh", k)
    gio = kenh.get("gio_dang", "16:00")
    host = "host"
    m = re.search(r"CHARACTER NAME:\s*(.+)", doc(P(kenh.get("nhan_vat_file", "")))) if kenh.get("nhan_vat_file") else None
    if m: host = m.group(1).strip()

    # caption: bỏ dòng trống
    cap = doc(P(d, "caption.txt"))
    dong = [l.strip() for l in cap.splitlines() if l.strip() and "được tạo bằng AI" not in l]   # 27/11/2026 anh chốt: bỏ dòng AI
    if cap and len(dong) != len(cap.splitlines()):
        if not os.path.exists(P(d, "caption_chatgpt_goc.txt")):
            open(P(d, "caption_chatgpt_goc.txt"), "w", encoding="utf-8").write(cap + "\n")
        cap = "\n".join(dong)
        open(P(d, "caption.txt"), "w", encoding="utf-8").write(cap + "\n")
    if kb and cap:
        kb["caption"] = cap
    so_hashtag = len(re.findall(r"#\w+", cap))

    # số liệu
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", P(d, "final.mp4")],
                         capture_output=True, text=True).stdout.strip()
    dur = float(dur or 0)
    canh_bao = [l.split("cảnh báo:", 1)[1].strip() for l in doc(P(d, "kiem_cong.txt")).splitlines() if "cảnh báo:" in l]
    loi_cong = (kb.get("kiem_may") or {}).get("loi") or []
    moc = tt.get("moc", {})
    thu_tu = [b for b in ("kich_ban", "anh", "flow", "kiem_tra", "ban_giao") if b in moc]
    ten_b = {"kich_ban": "Kịch bản + prompt (ChatGPT)", "anh": "Ảnh TRƯỚC/SAU + máy soi ảnh", "flow": "Flow 2 cảnh + ghép",
             "kiem_tra": "Máy soi video + sửa", "ban_giao": "Bàn giao"}
    ket_thuc = int(time.time())
    thoi_gian = []
    for i, b in enumerate(thu_tu):
        sau = moc[thu_tu[i + 1]] if i + 1 < len(thu_tu) else ket_thuc
        thoi_gian.append((ten_b[b], sau - moc[b]))
    tong = ket_thuc - (tt.get("bat_dau") or (moc[thu_tu[0]] if thu_tu else ket_thuc))
    tin_dung = fk.get("tin_dung_flow", 0)
    N = max([2] + [i for i in range(1, 9) if kb.get(f"c{i}_thoai")])   # 26/11: 2–8 cảnh
    lan = {i: tt.get(f"c{i}_lan", 1) for i in range(1, N + 1)}
    c1_lan, c2_lan, anh_lan = lan[1], lan[N], tt.get("anh_lan", 1)
    sua, loi_ton = tt.get("sua", []), tt.get("loi_con_ton", [])
    soi_anh = (tt.get("soi_anh") or [{}])[-1]; soi_video = (tt.get("soi_video") or [{}])[-1]
    co_cta = bool(re.search(r"thả tim[,.\s]+lưu lại kẻo trôi", kb.get(f"c{N}_thoai", ""), re.I))
    tu = lambda s: len(re.findall(r"\w+", s or ""))
    td = float(cfg.get("toc_do_video") or 1)
    final_s = N * 8 / td
    # CapCut: ChatGPT viết mốc giây theo video 16 giây → đổi theo tốc độ final (bản gốc giữ ở capcut_goc.txt)
    if abs(td - 1) > 0.001 and os.path.exists(P(d, "capcut.txt")) and not os.path.exists(P(d, "capcut_goc.txt")):
        goc = doc(P(d, "capcut.txt"))
        open(P(d, "capcut_goc.txt"), "w", encoding="utf-8").write(goc + "\n")
        doi = lambda m: (f"{float(m.group(1).replace(',', '.')) / td:.1f}".replace(".", ",")) + m.group(2)
        moi = re.sub(r"(\d+(?:[.,]\d+)?)(\s?(?:s\b|giây|GIÂY))", doi, goc)
        open(P(d, "capcut.txt"), "w", encoding="utf-8").write(f"(Video đã tăng tốc x{td:g}: mốc giây dưới đây đã đổi theo; bản gốc 16 giây ở capcut_goc.txt)\n" + moi + "\n")
    so_vat = len([f for f in os.listdir(P(d, "tham_chieu")) if f.startswith("vat_")]) if os.path.isdir(P(d, "tham_chieu")) else 0

    # flow_ket_qua
    fk.update({"c1_lan_render": c1_lan, "c2_lan_render": c2_lan, **{f"c{i}_lan_render": lan[i] for i in range(1, N + 1)}, "so_canh": N, "loi_con_ton": loi_ton,
               "sua_sau_flow": "; ".join(s for s in sua if s.startswith("C1 phóng")) or fk.get("sua_sau_flow"),
               "can_anh_kiem": [ho_so(ma_kenh_tu_duong(d)).get("nghe_giong")],
               "may_soi_video": soi_video, "chay_bang": "tools/lam-video.sh"})
    if not fk.get("sua_sau_flow"): fk.pop("sua_sau_flow", None)
    THU = bool(os.environ.get("BAN_GIAO_THU"))   # chạy thử: không ghi sổ cái, kịch bản, Phòng xem
    if not THU:
        json.dump(fk, open(P(d, "flow_ket_qua.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    # kịch bản: ghi chon
    if dkb and kb and not THU:
        dkb.setdefault("chon", [])
        dkb["chon"] = [c for c in dkb["chon"] if c.get("id") != kb.get("id")] + [
            {"kenh": k, "id": kb.get("id"), "diem": None, "tieu_de": kb.get("tieu_de"), "trang_thai": f"da_san_xuat (cho_dang): {d}/final.mp4"}]
        json.dump(dkb, open(kbf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # sổ cái
    reg = nap(P("data/registry.json"), []) or []
    reg = [e for e in reg if e.get("ma") != ma]
    reg.append({"ma": ma, "kenh": k, "id": kb.get("id"), "ngay_tao": time.strftime("%Y-%m-%d"), "tieu_de": kb.get("tieu_de"),
                "tru": kb.get("tru"), "kieu_hook": kb.get("kieu_hook"), "vat_bat_ngo": kb.get("vat_bat_ngo"), "loai_payoff": "ban_sach",
                "nhanh": kb.get("nhanh", "chatgpt"), "diem": None,
                "che_do_chon": "qua_cong (không chấm trước) · app chạy liền mạch tools/lam-video.sh · ChatGPT viết kịch bản + prompt theo master kênh",
                "caption": cap, "gio_dang_goi_y": gio, "ngay_dang_goi_y": ngay, "trang_thai": "cho_dang", "reel_id": None, "ngay_dang": None,
                "views": {}, "chi_so_tuong_doi": None, "kich_ban_file": os.path.relpath(kbf, ROOT), "tin_dung_flow": tin_dung,
                "mo_hinh_flow": cfg.get("flow_mo_hinh"), "co_cta_man": co_cta, "loi_con_ton": "; ".join(loi_ton) or None})
    if not THU:
        json.dump(reg, open(P("data/registry.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # BAN-GIAO.md
    x = lambda ok: "x" if ok else " "
    hang_tg = "\n".join(f"| {a} | {phut(b)} |" for a, b in thoi_gian)
    ds_sua = "\n".join(f"- {s}" for s in sua) or "- Không phải sửa gì."
    ds_loi = "\n".join(f"- **{l}**" for l in loi_ton)
    md = f"""# BÀN GIAO VIDEO {k} · đăng {ngay[8:10]}/{ngay[5:7]}/{ngay[:4]}

**{kb.get('id', '')} · {kb.get('tieu_de', '')}**

| Mục | Giá trị |
|---|---|
| Kênh | {k} · {ten_kenh} · host {host} |
| Video | `final.mp4` · {str(round(dur, 1)).replace('.', ',')} giây · 1080×1920 |
| Giờ đăng gợi ý | {gio} ngày {ngay[8:10]}/{ngay[5:7]} |
| Cách làm | App chạy liền mạch (`tools/lam-video.sh`): ChatGPT viết kịch bản + prompt theo master kênh, máy kiểm cổng, ChatGPT vẽ ảnh, Claude soi ảnh và soi video bằng lệnh ngắn, Flow làm 2 cảnh |
| Cổng | `kb_nhanh kiem`: {len(loi_cong)} lỗi{', cảnh báo: ' + '; '.join(canh_bao) if canh_bao else ''} |
| Ảnh ChatGPT | vẽ {anh_lan} lần · máy soi: {soi_anh.get('loi') or ('đạt' if soi_anh.get('dat') else 'chưa soi')} |
{f"| Ảnh vật dụng | {so_vat} ảnh anh gửi (`tham_chieu/`), ChatGPT vẽ đúng vật, giữ nhãn in sẵn |" + chr(10) if so_vat else ""}| Flow | {cfg.get('flow_mo_hinh', '')}, x1, {N} cảnh × 8 giây · {", ".join(f"C{i} {lan[i]} lần" for i in range(1, N + 1))} · **{tin_dung} tín dụng** |
| Máy soi video | {'đạt' if soi_video.get('dat') else (soi_video.get('loi') or 'chưa soi')} |
| Tổng thời gian | **{phut(tong)}** |

| Bước | Thời gian |
|---|---|
{hang_tg}

**Thoại**
{chr(10).join(f'- C{i}: "{kb.get(f"c{i}_thoai", "")}" ({tu(kb.get(f"c{i}_thoai"))} từ)' for i in range(1, N + 1))}

**Công thức:** {kb.get('cong_thuc', '')}

**An toàn:** {kb.get('an_toan', '')}

## Máy đã sửa trong lúc làm
{ds_sua}

## Anh cần kiểm
{ds_loi + chr(10) if ds_loi else ''}{'- **Caption ' + str(len(dong)) + ' dòng** (chuẩn kênh 5 dòng): anh gom bớt trước khi đăng nếu muốn.' + chr(10) if len(dong) != 5 else ''}- **Nghe giọng:** máy chưa chép được lời. {ho_so(ma_kenh_tu_duong(d)).get("nghe_giong")}
{'- CTA 4 lệnh ở C2 (anh chốt 25/11): rủi ro Meta hạ phân phối và không cho kiếm tiền. Vòng học sẽ so view với các video không có CTA.' if co_cta else ''}

## Caption, ghim, CapCut
- `caption.txt`: {len(dong)} dòng, {so_hashtag} hashtag{' (máy đã gom dòng trống và gỡ dòng AI nếu có; bản gốc ChatGPT ở caption_chatgpt_goc.txt)' if os.path.exists(P(d, 'caption_chatgpt_goc.txt')) else ''}.
- `ghim.txt`: công thức chi tiết, lưu ý an toàn, câu hỏi khán giả.{chr(10) + '- `prompt/dich_vi.txt`: bản dịch tiếng Việt của thoại, caption, ghim, CapCut (video ' + ho_so(ma_kenh_tu_duong(d)).get('ten') + ').' if os.path.exists(P(d, 'prompt', 'dich_vi.txt')) else ''}
- `capcut.txt`: chữ chèn từng mốc giây. Video ghép sẵn đã có chớp sáng + tiếng "ting" ở điểm cắt; dòng nào trong capcut.txt bảo bỏ chớp sáng thì bỏ qua.

## CHECKLIST TRƯỚC KHI ĐĂNG
- [x] 1. Ảnh host góc phải dưới che watermark Flow (phương án C). Anh chốt 27/11/2026: không bật nhãn AI, caption không có dòng AI.
- [{x(not loi_cong)}] 2. Thoại{' chỉ có đúng CTA 4 lệnh ở cuối C2;' if co_cta else ''} C1, caption, ghim không có mồi tương tác (cổng máy đã kiểm). Câu kết caption và ghim là câu hỏi thật.
- [{x(len(dong) == 5 and so_hashtag <= 5 and 'http' not in cap)}] 3. Caption {len(dong)} dòng (chuẩn 5), {so_hashtag} hashtag, không link.
- [{x(not loi_cong)}] 4. {"Không bán hàng, SĐT, Zalo, link; thoại và caption không đọc tên hãng. Nhãn in sẵn trên vật dụng trong nhà để nguyên (anh chốt 25/11)" if so_vat else "Không bán hàng, thương hiệu, SĐT, Zalo, link"} (cổng máy đã kiểm từ cấm).
- [{x(not loi_cong)}] 5. Không đề tài sức khoẻ, không bôi/uống/xông hoá chất (cổng máy đã kiểm).
- [{x(bool(kb.get('an_toan')))}] 6. Có câu an toàn khi cần (CapCut, caption, ghim). Không lửa.
- [x] 7. Không trẻ em, không người thật hoặc người nổi tiếng, không mặt/tên/logo kênh khác. Host là nhân vật hư cấu {host}.
- [{x(bool(soi_anh.get('dat')))}] 8. Cảnh TRƯỚC không gây ghê (máy soi ảnh).
- [{x(final_s - 1 <= dur <= final_s + 1.5)}] 9. {str(round(dur, 1)).replace('.', ',')} giây{f" (đã tăng tốc x{td:g})" if abs(td - 1) > 0.001 else ""}, 9:16, 1080×1920.
- [x] 10. Video mới hoàn toàn, chỉ đăng lên 1 Trang ({k}).
- [{x(not loi_cong)}] 11. Nói đúng mức, không "100%", "vĩnh viễn" (cổng máy đã kiểm).
- [x] 12. Không nói host là người thật.
- [ ] 13. Xem trạng thái Trang tuần này (Support home / Professional Dashboard). *(anh làm)*
"""
    md = re.sub(r"\n{3,}", "\n\n", md)
    open(P(d, "BAN-GIAO.md"), "w", encoding="utf-8").write(md)
    if not THU:
        subprocess.run([sys.executable, P("tools/trang_xem.py")], cwd=ROOT, capture_output=True)
    print(f"DA_BAN_GIAO {d}/BAN-GIAO.md · sổ cái {ma} · {tin_dung} tín dụng · {phut(tong)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(1)
    main(sys.argv[1])
