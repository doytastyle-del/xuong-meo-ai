#!/usr/bin/env python3
"""Dựng "Phòng xem" output/XEM-VIDEO.html: mọi video đã làm, theo ngày, theo kênh.

Mỗi thẻ hiện video final (bấm phát được), hoặc cảnh C1/C2 nếu chưa ghép, hoặc cặp ảnh
TRƯỚC/SAU nếu chưa render; kèm điểm, trạng thái, caption, comment ghim (có nút chép).

Cách dùng:
  python3 tools/trang_xem.py                 # dựng trang, in đường dẫn trang
  python3 tools/trang_xem.py --ngay 2026-11-24   # in thêm danh sách final.mp4 của ngày đó
Trang dùng đường dẫn tương đối nên mở thẳng file là xem được (không cần mạng).
"""
import html
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

GOC = Path(__file__).resolve().parent.parent
OUT = GOC / "output"
TRANG = OUT / "XEM-VIDEO.html"
MAU_NGAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def doc_json(p, mac_dinh):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return mac_dinh


def doc_chu(thu_muc, ten, cac_nhanh=("", "master", "prompt_v2", "prompt")):
    """Lấy bản mới nhất của 1 file chữ: gốc thư mục > master > prompt_v2 > prompt."""
    for nhanh in cac_nhanh:
        p = thu_muc / nhanh / ten if nhanh else thu_muc / ten
        if p.is_file():
            t = p.read_text(encoding="utf-8", errors="replace").strip()
            if t:
                return t
    return ""


def duong(p):
    return "/".join(quote(x) for x in p.relative_to(OUT).parts)


def e(s):
    return html.escape(str(s), quote=True)


def tim(thu_muc, *ten):
    for t in ten:
        if (thu_muc / t).is_file():
            return thu_muc / t
    return None


def mot_bai(thu_muc, ngay, cau_hinh, kb_ngay, so_cai):
    ma = thu_muc.name
    kenh = ma.rsplit("-", 1)[-1]
    kenh_cfg = next((k for k in cau_hinh.get("cac_kenh", []) if k.get("ma") == kenh), {})
    chon = next((c for c in kb_ngay.get("chon", []) if c.get("kenh") == kenh), {})
    ban_ghi = next((r for r in so_cai if r.get("ma") == ma), {})

    final = tim(thu_muc, "final.mp4")
    c1, c2 = tim(thu_muc, "c1.mp4"), tim(thu_muc, "c2.mp4")
    truoc = tim(thu_muc, "truoc.png", "truoc.jpg", "truoc_a.png")
    sau = tim(thu_muc, "sau.png", "sau.jpg", "sau_a.png")
    bia = tim(thu_muc, "bia.jpg") or truoc
    kq_flow = doc_json(thu_muc / "flow_ket_qua.json", {})

    if ban_ghi.get("trang_thai") == "loi_san_xuat":
        trang_thai, loai = "Lỗi sản xuất", "loi"
    elif ban_ghi.get("reel_id"):
        trang_thai, loai = "Đã đăng", "xong"
    elif final:
        trang_thai, loai = "Xong · chờ anh đăng", "xong"
    elif c1 or c2:
        trang_thai, loai = "Đang làm trên Flow", "dang"
    elif truoc and sau:
        trang_thai, loai = "Có ảnh, chờ Flow", "dang"
    elif truoc:
        trang_thai, loai = "Có ảnh TRƯỚC, chờ ảnh SAU", "dang"
    else:
        trang_thai, loai = "Chưa bắt đầu", "cho"

    return {
        "ngay": ngay, "ma": ma, "kenh": kenh,
        "ten_kenh": kenh_cfg.get("ten_kenh", kenh),
        "gio_dang": kenh_cfg.get("gio_dang", ""),
        "id": chon.get("id") or ban_ghi.get("id", ""),
        "diem": chon.get("diem") or ban_ghi.get("diem") or "",
        "tieu_de": chon.get("tieu_de") or ban_ghi.get("tieu_de", ma),
        "trang_thai": trang_thai, "loai": loai,
        "final": final, "c1": c1, "c2": c2, "truoc": truoc, "sau": sau, "bia": bia,
        "thoi_luong": kq_flow.get("thoi_luong"),
        "loi_con_ton": kq_flow.get("loi_con_ton") or [],
        "caption": doc_chu(thu_muc, "caption.txt"),
        "ghim": doc_chu(thu_muc, "ghim.txt"),
        "views": ban_ghi.get("views") or {},
    }


def the_media(b):
    if b["final"]:
        poster = f' poster="{duong(b["bia"])}"' if b["bia"] else ""
        return (f'<video class="vid" controls playsinline preload="metadata"{poster} '
                f'src="{duong(b["final"])}"></video>')
    o = []
    for nhan, f in (("C1", b["c1"]), ("C2", b["c2"])):
        if f:
            o.append(f'<figure><video class="vid" controls playsinline preload="metadata" '
                     f'src="{duong(f)}"></video><figcaption>{nhan}</figcaption></figure>')
    if o:
        return f'<div class="doi">{"".join(o)}</div>'
    o = []
    for nhan, f in (("TRƯỚC", b["truoc"]), ("SAU", b["sau"])):
        if f:
            o.append(f'<figure><a href="{duong(f)}" target="_blank"><img src="{duong(f)}" '
                     f'alt="Ảnh {nhan}" loading="lazy"></a><figcaption>{nhan}</figcaption></figure>')
        else:
            o.append(f'<figure class="trong"><div>chưa có</div><figcaption>{nhan}</figcaption></figure>')
    return f'<div class="doi">{"".join(o)}</div>'


def khoi_chu(nhan, chu, khoa):
    if not chu:
        return ""
    return (f'<div class="chu"><div class="chu-dau"><span>{nhan}</span>'
            f'<button type="button" class="chep" data-khoa="{khoa}">Chép</button></div>'
            f'<pre id="{khoa}">{e(chu)}</pre></div>')


def the_bai(b, i):
    chip = [f'<span class="chip kenh">{e(b["kenh"])}</span>']
    if b["diem"] != "":
        chip.append(f'<span class="chip">{e(b["diem"])} điểm</span>')
    chip.append(f'<span class="chip tt {b["loai"]}">{e(b["trang_thai"])}</span>')
    phu = [e(b["ten_kenh"])]
    if b["gio_dang"]:
        phu.append(f"đăng {e(b['gio_dang'])}")
    if b["thoi_luong"]:
        phu.append(f"{b['thoi_luong']} giây")
    if b["views"]:
        moc = list(b["views"].items())[-1]
        phu.append(f"{moc[1]:,} view ({e(moc[0])})".replace(",", "."))
    nut = []
    if b["final"]:
        nut.append(f'<a class="nut chinh" href="{duong(b["final"])}" target="_blank">Mở video</a>')
    for nhan, f in (("Ảnh TRƯỚC", b["truoc"]), ("Ảnh SAU", b["sau"])):
        if f and b["final"]:
            nut.append(f'<a class="nut" href="{duong(f)}" target="_blank">{nhan}</a>')
    loi = ""
    if b["loi_con_ton"]:
        loi = '<p class="loi-ton">Còn lỗi: ' + e("; ".join(map(str, b["loi_con_ton"]))) + "</p>"
    return f"""
<article class="the">
  <div class="media">{the_media(b)}</div>
  <div class="than">
    <div class="chips">{''.join(chip)}</div>
    <h3>{e(b["tieu_de"])}</h3>
    <p class="phu">{' · '.join(phu)}{(' · ' + e(b['id'])) if b['id'] else ''}</p>
    {loi}
    <div class="nuts">{''.join(nut)}</div>
    {khoi_chu("Caption", b["caption"], f"cap{i}")}
    {khoi_chu("Comment ghim", b["ghim"], f"ghim{i}")}
  </div>
</article>"""


CSS = """
:root{--nen:#f6f4ef;--mat:#fff;--chu:#1d1b17;--phu:#6b665c;--vien:#e3ded3;--nhan:#b4471f;--nhan-nen:#fbe9e1;
--xong:#1f7a4d;--xong-nen:#e2f3ea;--dang:#8a5a00;--dang-nen:#fdf1d6;--loi:#a3262a;--loi-nen:#fbe3e3;--o:#efebe3}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--nen:#151412;--mat:#1f1d1a;--chu:#f1ede5;--phu:#a39d92;
--vien:#34312c;--nhan:#f08a5d;--nhan-nen:#3a2419;--xong:#6fd19f;--xong-nen:#17301f;--dang:#f0c25e;--dang-nen:#352a12;
--loi:#f08a8a;--loi-nen:#3a1a1a;--o:#2a2724}}
:root[data-theme="dark"]{--nen:#151412;--mat:#1f1d1a;--chu:#f1ede5;--phu:#a39d92;--vien:#34312c;--nhan:#f08a5d;--nhan-nen:#3a2419;
--xong:#6fd19f;--xong-nen:#17301f;--dang:#f0c25e;--dang-nen:#352a12;--loi:#f08a8a;--loi-nen:#3a1a1a;--o:#2a2724}
*{box-sizing:border-box}
body{margin:0;background:var(--nen);color:var(--chu);font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
.khung{max-width:1180px;margin:0 auto;padding:28px 16px 64px}
header h1{font-size:26px;margin:0 0 4px;letter-spacing:-.01em}
header p{margin:0;color:var(--phu)}
.tong{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0 8px}
.tong div{background:var(--mat);border:1px solid var(--vien);border-radius:10px;padding:8px 14px}
.tong b{font-size:20px;margin-right:6px}
section{margin-top:34px}
section>h2{font-size:18px;margin:0 0 14px;display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}
section>h2 a{font-size:14px;font-weight:500;color:var(--nhan)}
.luoi{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:18px}
.the{background:var(--mat);border:1px solid var(--vien);border-radius:14px;overflow:hidden;display:flex;flex-direction:column}
.media{background:#000}
.vid{display:block;width:100%;aspect-ratio:9/16;max-height:min(620px,72vh);background:#000;object-fit:contain}
.doi{display:grid;grid-template-columns:1fr 1fr;gap:2px}
.doi figure{margin:0;position:relative}
.doi img,.doi .vid{display:block;width:100%;aspect-ratio:9/16;object-fit:cover;max-height:none}
.doi figcaption{position:absolute;left:8px;top:8px;background:rgba(0,0,0,.65);color:#fff;font-size:12px;font-weight:600;padding:2px 8px;border-radius:6px}
.doi .trong div{aspect-ratio:9/16;display:flex;align-items:center;justify-content:center;color:#8a857b;background:#26241f;font-size:13px}
.than{padding:14px 16px 16px}
.chips{display:flex;gap:6px;flex-wrap:wrap}
.chip{font-size:12px;font-weight:600;padding:2px 9px;border-radius:999px;background:var(--o);color:var(--phu)}
.chip.kenh{background:var(--nhan-nen);color:var(--nhan)}
.chip.xong{background:var(--xong-nen);color:var(--xong)}.chip.dang{background:var(--dang-nen);color:var(--dang)}
.chip.loi{background:var(--loi-nen);color:var(--loi)}
.than h3{font-size:16px;line-height:1.35;margin:10px 0 4px}
.phu{color:var(--phu);font-size:13px;margin:0}
.loi-ton{color:var(--loi);font-size:13px;margin:8px 0 0}
.nuts{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.nuts:empty{display:none}
.nut{font-size:13px;font-weight:600;text-decoration:none;color:var(--chu);border:1px solid var(--vien);border-radius:8px;padding:6px 12px}
.nut.chinh{background:var(--nhan);border-color:var(--nhan);color:#fff}
.chu{margin-top:12px;border:1px solid var(--vien);border-radius:10px;overflow:hidden}
.chu-dau{display:flex;justify-content:space-between;align-items:center;padding:6px 10px;background:var(--o);font-size:12px;font-weight:600;color:var(--phu)}
.chep{font:inherit;font-size:12px;border:1px solid var(--vien);background:var(--mat);color:var(--chu);border-radius:6px;padding:2px 10px;cursor:pointer}
pre{margin:0;padding:10px;white-space:pre-wrap;word-break:break-word;font-family:inherit;font-size:13px;line-height:1.5;max-height:180px;overflow:auto}
.rong{color:var(--phu);background:var(--mat);border:1px dashed var(--vien);border-radius:12px;padding:24px;text-align:center}
@media (max-width:420px){.luoi{grid-template-columns:1fr}}
"""

JS = """
document.addEventListener('click',function(ev){
  var b=ev.target.closest('.chep'); if(!b) return;
  var t=document.getElementById(b.dataset.khoa).innerText;
  function xong(){b.textContent='Đã chép';setTimeout(function(){b.textContent='Chép'},1500)}
  function cu(){var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();
    try{document.execCommand('copy');xong()}catch(e){}document.body.removeChild(a)}
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(xong,cu)}else{cu()}
});
"""


def main():
    cau_hinh = doc_json(GOC / "config/kenh.json", {})
    so_cai = doc_json(GOC / "data/registry.json", [])
    if not isinstance(so_cai, list):
        so_cai = so_cai.get("videos", []) if isinstance(so_cai, dict) else []

    cac_ngay = sorted([p for p in OUT.iterdir() if p.is_dir() and MAU_NGAY.match(p.name)],
                      key=lambda p: p.name, reverse=True) if OUT.is_dir() else []
    tat_ca, phan = [], []
    for nd in cac_ngay:
        kb = doc_json(GOC / f"data/kich-ban/{nd.name}.json", {})
        bai = [mot_bai(d, nd.name, cau_hinh, kb, so_cai)
               for d in sorted(nd.iterdir()) if d.is_dir() and d.name.startswith(nd.name)]
        tat_ca += bai
        ngay_dep = datetime.strptime(nd.name, "%Y-%m-%d").strftime("%d/%m/%Y")
        bc = (f'<a href="{quote(nd.name)}/BAO-CAO.md" target="_blank">Báo cáo ngày</a>'
              if (nd / "BAO-CAO.md").is_file() else "")
        if bai:
            the = "".join(the_bai(b, len(tat_ca) - len(bai) + i) for i, b in enumerate(bai))
            noi_dung = f'<div class="luoi">{the}</div>'
        else:
            noi_dung = '<p class="rong">Hôm nay chưa có bài nào được sản xuất.</p>'
        phan.append(f'<section><h2>Ngày {ngay_dep} {bc}</h2>{noi_dung}</section>')

    so_xong = sum(1 for b in tat_ca if b["final"])
    so_cho_dang = sum(1 for b in tat_ca if b["final"] and b["trang_thai"].startswith("Xong"))
    so_dang = sum(1 for b in tat_ca if b["loai"] == "dang")
    if not phan:
        phan.append('<p class="rong">Chưa có video nào. Chạy /chay-ngay để agent làm video đầu tiên.</p>')

    trang = f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Phòng xem video</title>
<style>{CSS}</style></head>
<body><div class="khung">
<header><h1>Phòng xem video</h1>
<p>Xưởng Mẹo AI · cập nhật {datetime.now().strftime("%H:%M %d/%m/%Y")}</p></header>
<div class="tong"><div><b>{so_xong}</b>video xong</div><div><b>{so_cho_dang}</b>chờ anh đăng</div><div><b>{so_dang}</b>đang làm</div></div>
{''.join(phan)}
</div><script>{JS}</script></body></html>"""
    TRANG.write_text(trang, encoding="utf-8")
    print(f"TRANG\t{TRANG}")

    if "--ngay" in sys.argv:
        ngay = sys.argv[sys.argv.index("--ngay") + 1]
        for b in tat_ca:
            if b["ngay"] == ngay and b["final"]:
                print(f"FINAL\t{b['kenh']}\t{b['diem']}\t{b['final']}")


if __name__ == "__main__":
    main()
