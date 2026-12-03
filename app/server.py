#!/usr/bin/env python3
"""Xưởng Mẹo: app tạo video mẹo vặt tự động, chạy trên máy anh (http://localhost:8770).

- Giao diện: app/web/ (Làm video · Kho video · Lịch sử · Cài đặt).
- Mỗi việc (làm 1 video, chạy cả ngày, vòng học, kiểm đăng nhập, đổi chế độ Chrome) vào HÀNG ĐỢI, chạy LẦN LƯỢT
  vì cả quy trình dùng chung 1 Chrome agent (cổng 9222).
- Việc cần suy nghĩ (viết kịch bản, điều phối ChatGPT/Flow, kiểm lỗi) giao cho Claude Code chạy không người
  (`claude -p … --output-format stream-json`), dùng đúng các skill trong .claude/skills/. App đọc luồng sự kiện để
  hiện tiến độ từng bước theo thời gian thực.
- Nhật ký mỗi việc: output/_jobs/<id>/ (job.json, log.jsonl, raw.jsonl).
- Chỉ nghe trên 127.0.0.1. Mọi lệnh POST cần mã X-Token (sinh mỗi lần bật, ghi ở app/.token cho script trên máy).
Bật: app/khoi-dong.sh (hoặc bấm biểu tượng "Xưởng Mẹo.app").
"""
import datetime
import glob
import json
import mimetypes
import os
import plistlib
import re
import secrets
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from ngon_ngu import HO_SO as NGON_NGU   # 27/11: ngôn ngữ video theo nhân vật (Tiếng Việt / Tiếng Mông Cổ)
WEB = ROOT / "app" / "web"
OUT = ROOT / "output"
JOBS = OUT / "_jobs"
APPDATA = OUT / "_app"
PORT = int(os.environ.get("XUONG_PORT", "8770"))
TOKEN = secrets.token_hex(16)
LICH_PLIST = Path.home() / "Library/LaunchAgents/vn.xuongmeo.chayngay.plist"
THAM_CHIEU = APPDATA / "tham_chieu"   # ảnh vật dụng anh kéo vào khung Video mới (chờ gắn vào việc)
RE_THAM_CHIEU = re.compile(r"[0-9a-f]{12}\.(?:jpg|png)")
DY = ROOT / "data" / "y-tuong"   # ý tưởng từ kênh mẫu (tools/quet_y_tuong.py): kenh-mau.json, reels.json, y-tuong.json
F_Y, F_KENH_MAU, F_REELS, F_CAI_QUET = DY / "y-tuong.json", DY / "kenh-mau.json", DY / "reels.json", DY / "cai-dat.json"
NGUONG_CHON = [100_000, 200_000, 300_000, 500_000, 1_000_000, 2_000_000, 5_000_000]
RE_BAN_HANG = re.compile(r"shopee|lazada|tiktok ?shop|giỏ hàng|đặt hàng|chốt đơn|chốt liền|chốt hơn|mua ngay|bấm vào link|link (ở|dưới|trong)|giảm giá|freeship|có nhiều mức giá", re.I)   # như tools/quet_y_tuong.py


F_CAI_APP = ROOT / "data" / "cai-dat-app.json"


def cai_app():
    c = {"flow_tam_dung_bat_thuong": False, "flow_ve_anh_khi_het_luot": True}   # 27/11: ChatGPT hết lượt vẽ ảnh thì Nano Banana (Flow) vẽ thay
    c.update(doc_json(F_CAI_APP, {}) or {})
    try:
        c["flow_bat_thuong_luc"] = iso(datetime.datetime.fromtimestamp(int((APPDATA / "flow_bat_thuong.txt").read_text().split()[0])).astimezone())
    except Exception:
        c["flow_bat_thuong_luc"] = None
    return c


def cai_quet():
    """Cài đặt quét ý tưởng: nguong_view, so_moi_lan (0 = tất cả video đạt ngưỡng), tu_quet_sang."""
    c = {"nguong_view": 1_000_000, "so_moi_lan": 0, "tu_quet_sang": True}
    c.update(doc_json(F_CAI_QUET, {}) or {})
    return c
SONG_SONG = {"quet", "opus_khuon"}   # việc chạy song song với hàng đợi chính (không dùng ChatGPT/Flow)
MAX_SU_KIEN_BO_NHO = 4000

JOBS.mkdir(parents=True, exist_ok=True)
APPDATA.mkdir(parents=True, exist_ok=True)
THAM_CHIEU.mkdir(parents=True, exist_ok=True)
(ROOT / "app" / ".token").write_text(TOKEN)
os.chmod(ROOT / "app" / ".token", 0o600)
mimetypes.add_type("video/mp4", ".mp4")
mimetypes.add_type("text/markdown; charset=utf-8", ".md")


# ---------------------------------------------------------------- tiện ích
def bay_gio():
    return datetime.datetime.now().astimezone()


def iso(t=None):
    return (t or bay_gio()).isoformat(timespec="seconds")


def doc_json(p, mac_dinh=None):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return mac_dinh


def ghi_json(p, d, indent=1):
    p = Path(p)
    tmp = p.with_name(f".{p.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=indent) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def doc_chu(p):
    try:
        return Path(p).read_text(encoding="utf-8").strip()
    except Exception:
        return ""


def cfg():
    return doc_json(ROOT / "config/kenh.json", {}) or {}


def registry():
    return doc_json(ROOT / "data/registry.json", []) or []


def url_output(p):
    """Đường dẫn file trong output/ → URL app phục vụ (/output/...)."""
    if not p:
        return None
    rel = Path(p).resolve().relative_to(OUT.resolve())
    return "/output/" + "/".join(rel.parts)


def tim_claude():
    p = shutil.which("claude")
    if p:
        return p
    ds = glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude"))
    khoa = lambda s: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s)]
    ds = sorted(ds, key=khoa)
    return ds[-1] if ds else None


def bao_may(tieu_de, noi_dung):
    noi_dung = noi_dung.replace('"', "'")[:180]
    tieu_de = tieu_de.replace('"', "'")[:80]
    subprocess.run(["osascript", "-e", f'display notification "{noi_dung}" with title "{tieu_de}"'],
                   capture_output=True)


# ---------------------------------------------------------------- kênh, video, lịch, Chrome
def bai_do(ngay, ma):
    """Bài làm dở (đã có kịch bản + ảnh, chưa bàn giao) của kênh ma ngày ngay → {kb, tieu_de, de_tai} hoặc None."""
    d = OUT / ngay / f"{ngay}-{ma}"
    if (d / "BAN-GIAO.md").exists() or not all((d / f).exists() for f in ("truoc.png", "sau.png", "prompt/c1.txt")):
        return None
    try:
        kb = json.loads((ROOT / "data" / "kich-ban" / f"{ngay}-{ma}.json").read_text(encoding="utf-8"))["kich_ban"][-1]
    except Exception:
        return None
    try:
        de_tai = json.loads((d / "lam_video.json").read_text(encoding="utf-8")).get("de_tai") or ""
    except Exception:
        de_tai = ""
    return {"kb": kb.get("id", ""), "tieu_de": kb.get("tieu_de", ""), "de_tai": de_tai}


def kenh_trang_thai():
    c = cfg()
    reg = registry()
    kq = []
    for k in c.get("cac_kenh", []):
        ma = k.get("ma")
        the = doc_chu(ROOT / (k.get("nhan_vat_file") or "")) if k.get("nhan_vat_file") else ""
        ly_do = []
        if not the or "CHỜ ANH CHỐT" in the:
            ly_do.append("thẻ nhân vật chờ anh chốt")
        if not k.get("flow_project_url"):
            ly_do.append("chưa có dự án Flow")
        # ngày đã dùng = đã bàn giao (sổ cái hoặc có BAN-GIAO.md); thư mục làm dở vẫn là ngày trống để chạy tiếp
        da_co = sorted({r["ma"][:10] for r in reg if r.get("kenh") == ma and r.get("ma")} |
                       {Path(d).parent.name for d in glob.glob(str(OUT / f"*/*-{ma}")) if (Path(d) / "BAN-GIAO.md").exists()})
        ngay = bay_gio().date()
        while ngay.isoformat() in da_co:
            ngay += datetime.timedelta(days=1)
        do_dang = {}   # ngày → tiêu đề bài dở (chạy ngày đó mà để trống đề tài = làm tiếp bài dở)
        for d in glob.glob(str(OUT / f"*/*-{ma}")):
            n = Path(d).parent.name
            b = bai_do(n, ma) if n >= ngay.isoformat() else None
            if b:
                do_dang[n] = b["tieu_de"]
        with LOCK:   # ngày đã có video đang chờ/đang làm trong hàng đợi
            dang_xep = {v["tham_so"].get("ngay_dang") for v in VIEC.values() if v["loai"] == "video"
                        and v["trang_thai"] in ("cho", "dang_chay") and v["tham_so"].get("kenh") == ma}
        moi = ngay   # ngày trống thật cho đề tài mới (không trùng bài dở, không trùng việc đang xếp)
        while moi.isoformat() in da_co or moi.isoformat() in do_dang or moi.isoformat() in dang_xep:
            moi += datetime.timedelta(days=1)
        kq.append({
            "ma": ma, "ten": k.get("ten_kenh") or ma, "khan_gia": k.get("khan_gia") or "",
            "avatar": (f"/goc/{k['avatar_overlay']}?v={int((ROOT / k['avatar_overlay']).stat().st_mtime)}"
                       if k.get("avatar_overlay") and (ROOT / k["avatar_overlay"]).exists() else None),
            "san_sang": not ly_do, "ly_do": ly_do, "gio_dang": k.get("gio_dang") or "",
            "so_video": sum(1 for r in reg if r.get("kenh") == ma),
            "cho_dang": sum(1 for r in reg if r.get("kenh") == ma and r.get("trang_thai") == "cho_dang"),
            "ngay_trong": ngay.isoformat(), "ngay_moi": moi.isoformat(), "do_dang": do_dang,
            "so_canh": max(2, min(8, int(k.get("so_canh") or 2))),
        })
    return kq


def tep_canh(thu_muc, dau):
    """[(số cảnh, file)] của prompt/<dau><số>.txt theo thứ tự; bỏ bản phụ như c1_lan2.txt, c1_chatgpt_goc.txt."""
    ds = [(int(m[1]), f) for f in thu_muc.glob(f"{dau}[0-9]*.txt") if (m := re.fullmatch(rf"{dau}(\d+)", f.stem))]
    return sorted(ds, key=lambda x: x[0])


def danh_sach_video():
    reg = {r.get("ma"): r for r in registry()}
    c = cfg()
    ten_kenh = {k.get("ma"): k.get("ten_kenh") or k.get("ma") for k in c.get("cac_kenh", [])}
    fb_kenh = {k.get("ma"): k.get("facebook_url") or "" for k in c.get("cac_kenh", [])}
    ds = []
    for d in sorted(glob.glob(str(OUT / "20*/20*-K*")), reverse=True):
        d = Path(d)
        if not d.is_dir():
            continue
        ma = d.name
        r = reg.get(ma, {})
        kenh = ma.rsplit("-", 1)[-1]

        def f(*ten):
            for t in ten:
                if (d / t).exists():
                    return url_output(d / t)
            return None

        ban_giao = doc_chu(d / "BAN-GIAO.md")
        checklist = [{"xong": m.group(1) == "x", "chu": m.group(2)}
                     for m in re.finditer(r"^- \[( |x)\] (.+)$", ban_giao, re.M)]
        kq_flow = doc_json(d / "flow_ket_qua.json", {}) or {}
        final = f("final.mp4")
        if r.get("trang_thai") == "da_dang" or r.get("reel_id"):
            tt = "da_dang"
        elif r.get("trang_thai") == "loi_san_xuat":
            tt = "loi"
        elif final:
            tt = "cho_dang"
        else:
            tt = "dang_lam"
        ds.append({
            "ma": ma, "kenh": kenh, "ten_kenh": ten_kenh.get(kenh, kenh), "facebook_url": fb_kenh.get(kenh, ""),
            "ngay_dang": r.get("ngay_dang_goi_y") or ma[:10], "gio_dang": r.get("gio_dang_goi_y") or "",
            "tieu_de": r.get("tieu_de") or ma, "trang_thai": tt, "reel_id": r.get("reel_id"),
            "views": r.get("views") or {}, "views_hien_tai": r.get("views_hien_tai"), "chi_so": r.get("chi_so_tuong_doi"),
            "tin_dung": r.get("tin_dung_flow"), "thoi_luong": kq_flow.get("thoi_luong"),
            "final": final, "bia": f("bia.jpg", "truoc.png"), "truoc": f("truoc.png"), "sau": f("sau.png"),
            "caption": doc_chu(d / "caption.txt"), "ghim": doc_chu(d / "ghim.txt"),
            "capcut": doc_chu(d / "capcut.txt"), "checklist": checklist,
            "prompt": {k: doc_chu(d / "prompt" / f"{k}.txt") for k in ("anh_truoc", "anh_sau", "c1", "c2")},
            "prompt_ds": ([["Ảnh trước", doc_chu(d / "prompt" / "anh_truoc.txt")]]   # 26/11: 2–8 cảnh, đúng thứ tự
                          + [[f"Ảnh cảnh {n}", doc_chu(f)] for n, f in tep_canh(d / "prompt", "anh_c")]
                          + [["Ảnh sau", doc_chu(d / "prompt" / "anh_sau.txt")]]
                          + [[f"Video C{n}", doc_chu(f)] for n, f in tep_canh(d / "prompt", "c")]),
            "dich_vi": doc_chu(d / "dich_vi.txt") or doc_chu(d / "prompt" / "dich_vi.txt"),   # 27/11: video tiếng Mông Cổ có bản dịch tiếng Việt
            "ban_giao": url_output(d / "BAN-GIAO.md") if ban_giao else None,
        })
    return ds


def danh_dau_da_dang(ma, link):
    m = re.search(r"(?:reel/|videos/|v=|story_fbid=)(\d{6,})", link or "") or re.fullmatch(r"\s*(\d{6,})\s*", link or "")
    if not m:
        return None, "Không đọc được mã Reel trong link (cần dạng facebook.com/reel/123456…)"
    rid = m.group(1)
    reg = registry()
    for r in reg:
        if r.get("ma") == ma:
            r.update(reel_id=rid, trang_thai="da_dang", ngay_dang=iso(), post_ts=int(time.time()),
                     danh_dau_tu="app")
            ghi_json(ROOT / "data/registry.json", reg)
            return rid, None
    return None, f"Không thấy {ma} trong sổ cái"


def lich_trang_thai():
    if not LICH_PLIST.exists():
        return {"bat": False, "gio": "06:30"}
    try:
        d = plistlib.loads(LICH_PLIST.read_bytes())
        t = d.get("StartCalendarInterval") or {}
        return {"bat": True, "gio": f"{int(t.get('Hour', 6)):02d}:{int(t.get('Minute', 30)):02d}"}
    except Exception:
        return {"bat": True, "gio": "?"}


def chatgpt_app_trang_thai():
    try:
        import urllib.request
        with urllib.request.urlopen("http://127.0.0.1:9224/trang-thai", timeout=1) as r:
            d = json.loads(r.read())
        return {"chay": True, "hien": d.get("hien"), "url": d.get("url"), "da_dang_nhap": d.get("da_dang_nhap")}
    except Exception:
        return {"chay": False}


_chrome_cache = {"t": 0, "v": None}


def chrome_trang_thai():
    if time.time() - _chrome_cache["t"] < 5 and _chrome_cache["v"]:
        return _chrome_cache["v"]
    try:
        out = subprocess.run([str(ROOT / "tools/mo-chrome-agent.sh"), "trang-thai"], capture_output=True,
                             text=True, timeout=10).stdout
    except Exception as e:
        out = f"lỗi: {e}"
    m = re.search(r"chế độ ([a-z]+)", out)
    v = {"chay": "đang chạy" in out, "che_do": m.group(1) if m else None, "chu": out.strip().splitlines()[0] if out.strip() else "",
         "che_do_config": (cfg().get("chrome_ho_so") or {}).get("che_do", "hien")}
    _chrome_cache.update(t=time.time(), v=v)
    return v


# ---------------------------------------------------------------- việc (job) + hàng đợi
LOCK = threading.RLock()
CO_VIEC = threading.Condition(LOCK)
VIEC = {}       # id → dict
SU_KIEN = {}    # id → list
TIEN_TRINH = {}  # id → Popen

BUOC = {
    "video": ["kich_ban", "anh", "flow", "kiem_tra", "ban_giao"],   # tools/lam-video.sh in dòng @@BUOC
    "ngay": ["kich_ban", "anh", "flow", "kiem_tra", "ban_giao"],
    "vong_hoc": ["vong_hoc"],
    "kiem": ["kiem"],
    "chrome": ["chrome", "kiem"],
    "quet": ["quet_kenh", "tai_video", "doc_y_tuong"],   # tools/quet_y_tuong.py in dòng @@BUOC
    "flow_du_an": ["flow"],
    "opus_khuon": ["opus_khuon"],
}
TEN_BUOC = {"kich_ban": "Kịch bản", "anh": "Ảnh", "chatgpt": "ChatGPT", "flow": "Flow", "kiem_tra": "Kiểm tra",
            "ban_giao": "Bàn giao", "vong_hoc": "Vòng học", "kiem": "Kiểm đăng nhập", "chrome": "Đổi chế độ Chrome",
            "quet_kenh": "Quét kênh", "tai_video": "Tải video", "doc_y_tuong": "Claude đề xuất", "opus_khuon": "Opus viết prompt mẫu"}
MAU_BUOC = [  # (bước, nguồn, regex) — đoán bước đang làm từ lệnh Claude chạy
    ("vong_hoc", "bash", r"do_chi_so|scan_reels|vong-hoc"),
    ("vong_hoc", "skill", r"vong-hoc"),
    ("kich_ban", "bash", r"kb_nhanh|tra_trung"),
    ("kich_ban", "skill", r"kich-ban|viet-kich-ban"),
    ("kich_ban", "file", r"data/kich-ban/"),
    ("chatgpt", "bash", r"chatgpt\.sh|tach_khoi"),
    ("chatgpt", "skill", r"chatgpt-san-xuat"),
    ("flow", "bash", r"flow-lam-canh|tools/flow\.sh"),
    ("flow", "skill", r"flow-san-xuat"),
    ("kiem_tra", "bash", r"qc_video"),
    ("ban_giao", "bash", r"trang_xem\.py"),
    ("ban_giao", "file", r"BAN-GIAO\.md|data/registry\.json"),
]

DAU_KHONG_NGUOI = (
    "Bạn đang chạy KHÔNG NGƯỜI từ app Xưởng Mẹo: không có ai trả lời câu hỏi, không hỏi lại, không chờ duyệt, "
    "không dùng công cụ hỏi người dùng. Giữ mọi luật tối cao trong CLAUDE.md (không đăng/bình luận/nhắn tin, không bấm "
    "xoá, không đổi cài đặt tài khoản, giới hạn render lại, an toàn, chính sách, bấm bằng toạ độ). Gặp chặn thật "
    "(chưa đăng nhập, hết tín dụng, giao diện đổi không tìm được nút) thì dừng bước đó, ghi rõ lý do vào báo cáo, không đoán bừa. "
    "Không cần gửi file hay mở Phòng xem (app tự hiện video). "
    "Kết thúc câu trả lời bằng đúng 1 dòng cuối: `KET_QUA: XONG <đường dẫn final.mp4, nhiều video thì cách nhau dấu phẩy>` "
    "hoặc `KET_QUA: DUNG <lý do ngắn>`.\n\n"
)


def prompt_cho(v):
    t = v["tham_so"]
    if v["loai"] == "video":
        k, d = t["kenh"], t["ngay_dang"]
        de_tai = (t.get("de_tai") or "").strip()
        return DAU_KHONG_NGUOI + (
            f"Làm đúng 1 video cho kênh {k}, ngày đăng {d}. Thư mục bài: output/{d}/{d}-{k}/.\n"
            f"Đề tài: {de_tai if de_tai else 'anh không đặt, tự chọn bài tốt nhất theo /kich-ban-nhanh (ưu tiên kho bài, sổ đặt hàng, đúng mùa, đúng trụ kênh)'}.\n"
            "Quy trình (anh chốt 25/11: ChatGPT viết CẢ kịch bản + prompt rồi vẽ ảnh): chạy "
            f"tools/chatgpt-lam-bai.sh output/{d}/{d}-{k} --viet-ca \"<đề tài trên, bỏ trống nếu không có>\" (máy tự kiểm CỔNG, lỗi tự nhờ ChatGPT sửa 1 lần) "
            "→ đọc kiem_cong.txt + soi cap_doi.jpg (skill chatgpt-san-xuat) → flow-san-xuat → bàn giao: BAN-GIAO.md có CHECKLIST "
            "TRƯỚC KHI ĐĂNG, ghi data/registry.json, chạy python3 tools/trang_xem.py. "
            "Không chạy lại bước đã xong nếu thư mục bài đã có sẵn file của bước đó."
        )
    if v["loai"] == "ngay":
        return DAU_KHONG_NGUOI + "Chạy trọn quy trình 1 ngày: gọi skill chay-ngay bằng công cụ Skill rồi làm đúng theo skill đó."
    if v["loai"] == "vong_hoc":
        return DAU_KHONG_NGUOI + "Chạy vòng học: gọi skill vong-hoc bằng công cụ Skill rồi làm đúng theo skill đó."
    raise ValueError(v["loai"])


def tieu_de_cho(loai, t):
    if loai == "video":
        return (f"Video {t['kenh']} · đăng {t['ngay_dang'][8:10]}/{t['ngay_dang'][5:7]}" + (f" · {t['de_tai'][:40]}" if t.get("de_tai") else "")
                + (f" · {len(t['tham_chieu'])} ảnh vật dụng" if t.get("tham_chieu") else ""))
    return {"ngay": "Chạy cả ngày (1 video mỗi kênh sẵn sàng)", "vong_hoc": "Vòng học (/vong-hoc)", "kiem": "Kiểm đăng nhập Chrome agent",
            "quet": "Quét kênh mẫu, đề xuất ý tưởng", "flow_du_an": f"Tạo dự án Flow cho kênh {t.get('kenh')}",
            "opus_khuon": f"Opus viết prompt mẫu theo nhân vật kênh {t.get('kenh')}",
            "chrome": f"Đổi Chrome agent sang chế độ {t.get('che_do')}"}.get(loai, loai)


def luu_viec(v):
    d = JOBS / v["id"]
    d.mkdir(parents=True, exist_ok=True)
    ghi_json(d / "job.json", v, indent=1)


def them_su_kien(v, kieu, chu, **them):
    e = {"t": iso(), "kieu": kieu, "chu": chu}
    e.update({k: x for k, x in them.items() if x})
    with LOCK:
        ds = SU_KIEN.setdefault(v["id"], [])
        ds.append(e)
        if len(ds) > MAX_SU_KIEN_BO_NHO:
            del ds[: len(ds) - MAX_SU_KIEN_BO_NHO]
            v["so_su_kien_bo"] = v.get("so_su_kien_bo", 0) + 1
        v["so_su_kien"] = v.get("so_su_kien", 0) + 1
    with open(JOBS / v["id"] / "log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(e, ensure_ascii=False) + "\n")


def dat_buoc(v, buoc):
    """Đặt bước đang làm, ghi mốc bắt đầu bước và 1 dòng nhật ký."""
    v["buoc"] = buoc
    v.setdefault("moc_buoc", {})[buoc] = iso()
    them_su_kien(v, "buoc", f"Sang bước: {TEN_BUOC.get(buoc, buoc)}", buoc=buoc)
    luu_viec(v)


def doan_buoc(v, nguon, chu):
    ds = BUOC.get(v["loai"], [])
    for buoc, ng, mau in MAU_BUOC:
        if ng == nguon and buoc in ds and re.search(mau, chu or ""):
            cu = v.get("buoc")
            if cu is None or ds.index(buoc) > ds.index(cu):
                dat_buoc(v, buoc)
            return


def rel(p):
    try:
        return str(Path(p).resolve().relative_to(ROOT))
    except Exception:
        return str(p or "")


def xu_ly_dong_claude(v, dong):
    with open(JOBS / v["id"] / "raw.jsonl", "a", encoding="utf-8") as f:
        f.write(dong if dong.endswith("\n") else dong + "\n")
    try:
        ev = json.loads(dong)
    except Exception:
        if dong.strip():
            them_su_kien(v, "phu", dong.strip()[:500])
        return
    t = ev.get("type")
    if t == "system" and ev.get("subtype") == "init":
        them_su_kien(v, "he_thong", f"Claude Code đã khởi động (mô hình {ev.get('model', '?')})")
    elif t == "assistant":
        for c in (ev.get("message") or {}).get("content") or []:
            if c.get("type") == "text" and c.get("text", "").strip():
                them_su_kien(v, "chu", c["text"].strip()[:4000])
            elif c.get("type") == "tool_use":
                ten, inp = c.get("name"), c.get("input") or {}
                if ten == "Bash":
                    cmd = inp.get("command", "")
                    them_su_kien(v, "lenh", inp.get("description") or cmd[:160], chi_tiet=cmd[:600])
                    doan_buoc(v, "bash", cmd)
                elif ten == "Skill":
                    them_su_kien(v, "lenh", f"Dùng skill /{inp.get('skill')}")
                    doan_buoc(v, "skill", str(inp.get("skill")))
                elif ten in ("Write", "Edit"):
                    them_su_kien(v, "lenh", f"{'Ghi' if ten == 'Write' else 'Sửa'} {rel(inp.get('file_path'))}")
                    doan_buoc(v, "file", rel(inp.get("file_path")))
                elif ten in ("Agent", "Task"):
                    them_su_kien(v, "lenh", f"Giao việc cho agent phụ: {inp.get('description', '')}")
                elif ten == "Read":
                    them_su_kien(v, "phu", f"Đọc {rel(inp.get('file_path'))}")
                else:
                    them_su_kien(v, "phu", f"Công cụ {ten}")
    elif t == "user":
        for c in (ev.get("message") or {}).get("content") or []:
            if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("is_error"):
                nd = c.get("content")
                if isinstance(nd, list):
                    nd = " ".join(x.get("text", "") for x in nd if isinstance(x, dict))
                them_su_kien(v, "phu", f"Lệnh báo lỗi: {str(nd)[:300]}")
    elif t == "result":
        txt = ev.get("result") or ""
        v["tra_loi_cuoi"] = txt[-3000:]
        v["chi_phi_usd"] = ev.get("total_cost_usd")
        m = re.findall(r"KET_QUA:\s*(XONG|DUNG)\s*(.*)", txt)
        if m:
            v["ket_luan"], v["ket_luan_chu"] = m[-1][0], m[-1][1].strip().strip("`")[:500]


def chay_lenh(v, argv, la_claude=False, ten=None, env_them=None):
    """Chạy 1 lệnh trong việc v, đẩy từng dòng ra nhật ký. Trả về mã thoát (hoặc None nếu bị dừng)."""
    if ten:
        them_su_kien(v, "he_thong", ten)
    env = dict(os.environ)
    env.update(env_them or {})
    duong = ROOT / "app/.path"
    if duong.exists():
        env["PATH"] = duong.read_text().strip() + ":" + env.get("PATH", "")
    p = subprocess.Popen(argv, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL, text=True, bufsize=1, start_new_session=True)
    with LOCK:
        TIEN_TRINH[v["id"]] = p
    for dong in p.stdout:
        if la_claude:
            xu_ly_dong_claude(v, dong)
        else:
            dong = dong.rstrip("\n")
            if dong.startswith("@@BUOC "):   # tools/lam-video.sh báo bước
                b = dong[7:].strip()
                if b in BUOC.get(v["loai"], []):
                    dat_buoc(v, b)
            elif dong.startswith("@@KET_QUA "):
                phan = dong[10:].strip().split(" ", 1)
                v["ket_luan"], v["ket_luan_chu"] = phan[0], (phan[1] if len(phan) > 1 else "")[:500]
                them_su_kien(v, "loi" if phan[0] == "DUNG" else "he_thong", ("Dừng: " if phan[0] == "DUNG" else "Xong: ") + v["ket_luan_chu"])
            elif dong.startswith("@@TIN_DUNG "):
                try:
                    v["tin_dung"] = int(dong[11:].strip())
                except ValueError:
                    pass
            elif dong.startswith("KQ_JSON:"):
                v.setdefault("kiem", json.loads(dong[8:]))
                ghi_json(APPDATA / "kiem_gan_nhat.json", {"thoi_gian": iso(), "muc": json.loads(dong[8:])})
            elif dong.strip():
                them_su_kien(v, "chu", dong[:1000])
    rc = p.wait()
    with LOCK:
        TIEN_TRINH.pop(v["id"], None)
    return rc


def chay_viec(v):
    v.update(trang_thai="dang_chay", bat_dau=iso())
    luu_viec(v)
    them_su_kien(v, "he_thong", f"Bắt đầu: {v['tieu_de']}")
    loai, t = v["loai"], v["tham_so"]
    rc = 0
    try:
        if loai == "kiem":
            dat_buoc(v, "kiem")
            rc = chay_lenh(v, ["tools/thu-che-do-an.sh"], ten="Kiểm đăng nhập ChatGPT · Flow · Facebook")
        elif loai == "chrome":
            dat_buoc(v, "chrome")
            rc = chay_lenh(v, ["tools/mo-chrome-agent.sh", f"--{t['che_do']}"], ten=f"Đổi Chrome agent sang --{t['che_do']}")
            _chrome_cache["t"] = 0
            if rc == 0 and not v.get("da_huy"):
                dat_buoc(v, "kiem")
                rc = chay_lenh(v, ["tools/thu-che-do-an.sh"], ten="Kiểm lại đăng nhập sau khi đổi chế độ")
        elif loai == "video":
            # Chạy liền mạch bằng script (anh chốt 25/11/2026): Claude chỉ được gọi ngắn để soi ảnh và soi video
            tc = [str(THAM_CHIEU / x) for x in t.get("tham_chieu") or [] if (THAM_CHIEU / x).is_file()]
            rc = chay_lenh(v, ["tools/lam-video.sh", t["kenh"], t["ngay_dang"], t.get("de_tai") or ""],
                           ten="Làm video liền mạch: ChatGPT → soi ảnh → Flow → soi video → bàn giao",
                           env_them={"THAM_CHIEU": "|".join(tc)} if tc else None)
        elif loai == "flow_du_an":   # 26/11: tạo dự án Flow mới cho kênh (dùng Chrome agent nên chạy trong hàng đợi chính)
            dat_buoc(v, "flow")
            rc = chay_lenh(v, ["tools/flow-tao-du-an.sh", t["kenh"], t.get("ten") or f"Xưởng Mẹo {t['kenh']}"],
                           ten=f"Tạo dự án Flow cho kênh {t['kenh']}")
        elif loai == "opus_khuon":   # 26/11: chạy nền sau khi lưu nhân vật (không dùng ChatGPT/Flow)
            dat_buoc(v, "opus_khuon")
            rc = chay_lenh(v, [sys.executable, "tools/nhan_vat.py", "viet-khuon", t["kenh"]], ten=f"Opus viết lại prompt mẫu theo nhân vật kênh {t['kenh']}")
        elif loai == "quet":
            rc = chay_lenh(v, [sys.executable, "tools/quet_y_tuong.py", "--so", str(int(t.get("so") or 0))],
                           ten="Quét kênh mẫu: Claude xem video triệu view, đề xuất ý tưởng tương tự")
        elif loai == "ngay":
            ket = []
            for k in [x for x in kenh_trang_thai() if x["san_sang"]]:
                if v.get("da_huy"):
                    break
                v.pop("ket_luan", None); v.pop("ket_luan_chu", None)
                r = chay_lenh(v, ["tools/lam-video.sh", k["ma"], k["ngay_trong"], ""], ten=f"Kênh {k['ma']}: video đăng {k['ngay_trong']}")
                d = OUT / k["ngay_trong"] / f"{k['ngay_trong']}-{k['ma']}"
                ok = r == 0 and (d / "final.mp4").exists()
                if ok:
                    v["video"] = url_output(d / "final.mp4")
                ket.append(f"{k['ma']} {k['ngay_trong'][8:10]}/{k['ngay_trong'][5:7]}: " + ("xong" if ok else (v.get("ket_luan_chu") or "dừng")))
            v["ket_qua_ngay"] = ket
            v["ket_luan"] = "XONG" if ket and all(": xong" in x for x in ket) else "DUNG"
            v["ket_luan_chu"] = " · ".join(ket) or "Không có kênh nào sẵn sàng"
            rc = 0
        else:
            claude = tim_claude()
            if not claude:
                raise RuntimeError("Không tìm thấy Claude Code (lệnh claude) trên máy")
            chay_lenh(v, ["tools/mo-chatgpt-app.sh"], ten="Kiểm tra cửa sổ ChatGPT trong app")
            rc0 = chay_lenh(v, ["tools/mo-chrome-agent.sh"], ten="Kiểm tra Chrome agent (Flow)")
            if rc0 not in (0, None):
                raise RuntimeError("Chrome agent không mở được (xem nhật ký)")
            if not v.get("da_huy"):
                rc = chay_lenh(v, [claude, "-p", prompt_cho(v), "--permission-mode", "bypassPermissions",
                                   "--output-format", "stream-json", "--verbose"], la_claude=True,
                               ten="Giao cho Claude Code chạy quy trình")
    except Exception as e:
        rc = -1
        them_su_kien(v, "loi", str(e))
    # Kết luận
    if v.get("da_huy"):
        v["trang_thai"] = "da_dung"
    elif loai == "video":
        d = OUT / t["ngay_dang"] / f"{t['ngay_dang']}-{t['kenh']}"
        if (d / "final.mp4").exists() and v.get("ket_luan") != "DUNG":
            v["trang_thai"] = "xong"
            v["video"] = url_output(d / "final.mp4")
            ma = f"{t['ngay_dang']}-{t['kenh']}"
            r = next((x for x in registry() if x.get("ma") == ma), {})
            if r.get("tin_dung_flow") and not v.get("tin_dung"):
                v["tin_dung"] = r["tin_dung_flow"]
        else:
            v["trang_thai"] = "dung" if v.get("ket_luan") == "DUNG" or rc == 0 else "loi"
    elif loai in ("kiem", "chrome"):
        v["trang_thai"] = "xong" if rc == 0 else "loi"
    else:
        v["trang_thai"] = "dung" if v.get("ket_luan") == "DUNG" else ("xong" if rc == 0 else "loi")
    v["ma_thoat"] = rc
    v["ket_thuc"] = iso()
    them_su_kien(v, "he_thong", f"Kết thúc: {TRANG_THAI_CHU.get(v['trang_thai'], v['trang_thai'])}"
                 + (f" · {v['ket_luan_chu']}" if v.get("ket_luan_chu") else ""))
    luu_viec(v)
    if loai in ("video", "ngay", "vong_hoc"):
        subprocess.run([sys.executable, str(ROOT / "tools/trang_xem.py")], cwd=ROOT, capture_output=True)
        bao_may("Xưởng Mẹo", f"{v['tieu_de']}: {TRANG_THAI_CHU.get(v['trang_thai'])}")
    elif loai == "opus_khuon":
        bao_may("Xưởng Mẹo: nhân vật", f"Kênh {t['kenh']}: " + (v.get("ket_luan_chu") or TRANG_THAI_CHU.get(v["trang_thai"], "")))
    elif loai == "quet" and v["trang_thai"] == "xong":
        bao_may("Xưởng Mẹo: ý tưởng mới", v.get("ket_luan_chu") or "Quét xong")


TRANG_THAI_CHU = {"cho": "Đang chờ", "dang_chay": "Đang chạy", "xong": "Xong", "dung": "Dừng (gặp chặn)",
                  "loi": "Lỗi", "da_dung": "Anh đã dừng", "bi_ngat": "Bị ngắt (app tắt giữa chừng)"}


def tho_lam(song_song=False):
    """Thợ làm việc lần lượt. song_song=True: thợ riêng cho việc quét kênh mẫu (không dùng ChatGPT/Flow nên chạy cùng lúc làm video)."""
    while True:
        with CO_VIEC:
            while True:
                cho = sorted((v for v in VIEC.values() if v["trang_thai"] == "cho" and (v["loai"] in SONG_SONG) == song_song),
                             key=lambda v: v["tao_luc"])
                if cho:
                    v = cho[0]
                    break
                CO_VIEC.wait()
        try:
            chay_viec(v)
        except Exception as e:  # không để luồng chết
            v.update(trang_thai="loi", ket_thuc=iso())
            them_su_kien(v, "loi", f"Lỗi app: {e}")
            luu_viec(v)


def tu_quet_sang():
    """Mỗi ngày quét kênh mẫu 1 lần từ 6 giờ sáng (khi app đang mở), để anh mở app là có ý tưởng mới để duyệt."""
    time.sleep(60)
    while True:
        try:
            now = bay_gio()
            if now.hour >= 6 and tim_claude() and cai_quet().get("tu_quet_sang"):
                hom_nay = now.date().isoformat()
                with LOCK:
                    co = any(v["loai"] == "quet" and (v.get("tao_luc") or "")[:10] == hom_nay for v in VIEC.values())
                if not co:
                    tao_viec("quet", {"so": int(cai_quet().get("so_moi_lan") or 0)}, "lich")
        except Exception:
            pass
        time.sleep(300)


# ---------------------------------------------------------------- nhân vật (host) từng kênh, anh tạo trong app (26/11)
DNV = ROOT / "data" / "nhan-vat"
GIONG_CHON = ["Miền Tây", "Sài Gòn", "Sài Gòn – Miền Tây"]
KIEU_AO_CHON = ["ao_thun", "ao_ba_ba", "ao_so_mi", "ao_deel"]
RE_FLOW_URL = re.compile(r"https://(flow\.google\.com/project/[\w-]+|labs\.google/fx/[\w/.\-]*project/[\w-]+)/?")


def xep_tao_flow(ma, ten):
    """Xếp việc tạo dự án Flow cho kênh ma (nếu chưa có link và chưa có việc đang chờ). Trả về việc hoặc None."""
    k = next((x for x in cfg().get("cac_kenh", []) if x.get("ma") == ma), None)
    if not k or k.get("flow_project_url"):
        return None
    with LOCK:
        if any(v["loai"] == "flow_du_an" and v["trang_thai"] in ("cho", "dang_chay") and v["tham_so"].get("kenh") == ma for v in VIEC.values()):
            return None
    return tao_viec("flow_du_an", {"kenh": ma, "ten": ten[:80]}, "app")


def nhan_vat_ds():
    c = cfg()
    ks = {k["ma"]: k for k in kenh_trang_thai()}
    ds = []
    for k in c.get("cac_kenh", []):
        ma = k["ma"]
        nv = doc_json(DNV / f"{ma}.json", {}) or {}
        the = doc_chu(ROOT / (k.get("nhan_vat_file") or f"characters/{ma}-nhan-vat.md"))
        m = re.search(r"```\n(.*?)```", the, re.S)
        da_chot = bool(the) and "CHỜ ANH CHỐT" not in the
        mat, mat_nguon = None, ""
        p = ROOT / "characters" / f"{ma}-mat-chuan.png"
        if p.exists():
            mat, mat_nguon = f"/goc/characters/{ma}-mat-chuan.png?v={int(p.stat().st_mtime)}", "anh"
        else:
            ref = sorted(glob.glob(str(OUT / f"*/*-{ma}/ref_mat_*.png")), key=os.path.getmtime)[-1:]
            if ref:
                mat, mat_nguon = url_output(ref[0]), "bai"
        kt = ks.get(ma, {})
        ds.append({"ma": ma, "ten_kenh": k.get("ten_kenh") or ma, "nv": nv, "da_chot": da_chot, "so_canh": max(2, min(8, int(k.get("so_canh") or 2))),
                   "the_en": m.group(1).strip() if (m and da_chot) else "", "mat": mat, "mat_nguon": mat_nguon,
                   "avatar": kt.get("avatar"), "flow_project_url": k.get("flow_project_url") or "", "facebook_url": k.get("facebook_url") or "",
                   "ngon_ngu": k.get("ngon_ngu") or "vi", "cta": (k.get("cta") or "").strip() or NGON_NGU.get(k.get("ngon_ngu") or "vi", NGON_NGU["vi"])["cta"],
                   "san_sang": kt.get("san_sang", False), "ly_do": kt.get("ly_do", [])})
    return ds


# ---------------------------------------------------------------- ý tưởng từ kênh mẫu
Y_LOCK = threading.Lock()


def doc_link_fb(link):
    """Link trang Facebook → (mã trang, link gọn). Mã là số (profile.php?id=…) hoặc tên trang. Sai dạng thì ValueError (chữ báo cho anh)."""
    link = (link or "").strip()
    u = urlparse(link if "://" in link else "https://" + link)
    if not re.fullmatch(r"(www\.|m\.|web\.)?(facebook|fb)\.com", u.netloc.lower()):
        raise ValueError("Link phải là trang Facebook (facebook.com/…)")
    qs = parse_qs(u.query)
    if u.path.rstrip("/") == "/profile.php" and qs.get("id", [""])[0].isdigit():
        kid = qs["id"][0]
        return kid, f"https://www.facebook.com/profile.php?id={kid}"
    kid = u.path.strip("/").split("/")[0]
    if not re.fullmatch(r"[A-Za-z0-9.\-]{3,80}", kid) or kid.lower() in ("reel", "watch", "groups", "share", "p", "story.php", "profile.php", "people"):
        raise ValueError("Không đọc được trang trong link. Dán link trang, dạng facebook.com/tentrang hoặc facebook.com/profile.php?id=…")
    return kid, f"https://www.facebook.com/{kid}"


def kenh_mau_ds():
    ds = doc_json(F_KENH_MAU, None)
    if ds is None:
        ds = [{"id": x["page_id"], "ten": x.get("ten") or x["page_id"], "link": f"https://www.facebook.com/profile.php?id={x['page_id']}"}
              for x in cfg().get("kenh_tham_chieu", []) if x.get("page_id")]
    return ds


def y_tuong_tong():
    ds = doc_json(F_Y, []) or []
    with LOCK:
        for y in ds:
            v = VIEC.get(y.get("viec_id") or "")
            if v:
                y["viec"] = {"trang_thai": v["trang_thai"], "trang_thai_chu": TRANG_THAI_CHU.get(v["trang_thai"], v["trang_thai"]),
                             "video": v.get("video")}
        q = sorted((v for v in VIEC.values() if v["loai"] == "quet"), key=lambda v: v["tao_luc"], reverse=True)[:1]
    reels = doc_json(F_REELS, {}) or {}
    km = kenh_mau_ds()
    for k in km:
        rk = [r for r in reels.values() if r.get("kenh_id") == k["id"]]
        k.update(so_reel=len(rk), so_trieu=sum(1 for r in rk if (r.get("views") or 0) >= 1_000_000), da_xem=sum(1 for r in rk if r.get("da_xem")))
    cq = cai_quet()
    nguong = int(cq.get("nguong_view") or 1_000_000)
    dung_duoc = [r for r in reels.values() if not RE_BAN_HANG.search(r.get("caption") or "")]
    con = sum(1 for r in dung_duoc if (r.get("views") or 0) >= nguong and not r.get("da_xem") and not r.get("bo_qua"))
    dem_nguong = [{"nguong": n, "tong": sum(1 for r in dung_duoc if (r.get("views") or 0) >= n),
                   "chua_xem": sum(1 for r in dung_duoc if (r.get("views") or 0) >= n and not r.get("da_xem") and not r.get("bo_qua"))}
                  for n in sorted(set(NGUONG_CHON + [nguong]))]
    ks = [{"ma": k["ma"], "ten": k["ten"], "ngay_moi": k["ngay_moi"]} for k in kenh_trang_thai() if k["san_sang"]]
    return {"y_tuong": ds, "kenh_mau": km, "quet": viec_cong_khai(q[0]) if q else None, "kenh": ks, "con_chua_xem": con,
            "cai_dat": cq, "dem_nguong": dem_nguong}


def sua_y_tuong(yid, **thay):
    with Y_LOCK:
        ds = doc_json(F_Y, []) or []
        y = next((x for x in ds if x.get("id") == yid), None)
        if y:
            y.update(thay)
            ghi_json(F_Y, ds)
        return y


def tao_viec(loai, tham_so, nguon="app"):
    v = {"id": bay_gio().strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:4], "loai": loai, "tham_so": tham_so,
         "tieu_de": tieu_de_cho(loai, tham_so), "trang_thai": "cho", "tao_luc": iso(), "nguon": nguon,
         "buoc_ds": BUOC.get(loai, []), "buoc": None}
    with CO_VIEC:
        VIEC[v["id"]] = v
        SU_KIEN[v["id"]] = []
        luu_viec(v)
        them_su_kien(v, "he_thong", f"Đã xếp hàng ({nguon})")
        CO_VIEC.notify_all()
    return v


def dung_viec(vid):
    with LOCK:
        v = VIEC.get(vid)
        if not v:
            return False
        v["da_huy"] = True
        if v["trang_thai"] == "cho":
            v.update(trang_thai="da_dung", ket_thuc=iso())
            luu_viec(v)
            return True
        p = TIEN_TRINH.get(vid)
    if p:
        them_su_kien(v, "he_thong", "Anh bấm Dừng: đang dừng…")
        try:
            os.killpg(p.pid, signal.SIGTERM)
        except Exception:
            pass

        def giet_han():
            time.sleep(8)
            if p.poll() is None:
                try:
                    os.killpg(p.pid, signal.SIGKILL)
                except Exception:
                    pass
        threading.Thread(target=giet_han, daemon=True).start()
    return True


def nap_viec_cu():
    for f in sorted(JOBS.glob("*/job.json")):
        v = doc_json(f)
        if not v:
            continue
        if v.get("trang_thai") in ("cho", "dang_chay"):
            v.update(trang_thai="bi_ngat", ket_thuc=v.get("ket_thuc") or iso())
            ghi_json(f, v)
        VIEC[v["id"]] = v


def su_kien_cua(vid, tu=0):
    with LOCK:
        if vid in SU_KIEN:
            ds = SU_KIEN[vid]
            bo = VIEC[vid].get("so_su_kien", len(ds)) - len(ds)
            return ds[max(0, tu - bo):], VIEC[vid].get("so_su_kien", len(ds))
    # việc cũ: đọc file
    p = JOBS / vid / "log.jsonl"
    ds = []
    if p.exists():
        for dong in p.read_text(encoding="utf-8").splitlines():
            try:
                ds.append(json.loads(dong))
            except Exception:
                pass
    return ds[tu:], len(ds)


def viec_cong_khai(v):
    return {k: v.get(k) for k in ("id", "loai", "tieu_de", "tham_so", "trang_thai", "tao_luc", "bat_dau", "ket_thuc",
                                  "buoc", "buoc_ds", "video", "ket_luan", "ket_luan_chu", "chi_phi_usd", "nguon",
                                  "kiem", "tra_loi_cuoi", "moc_buoc", "tin_dung")} | {"trang_thai_chu": TRANG_THAI_CHU.get(v.get("trang_thai"), v.get("trang_thai")),
                                                            "ten_buoc": {b: TEN_BUOC.get(b, b) for b in v.get("buoc_ds") or []}}


# ---------------------------------------------------------------- HTTP
class XuLy(BaseHTTPRequestHandler):
    server_version = "XuongMeo/1"

    def log_message(self, fmt, *args):  # im lặng, trừ lỗi
        pass

    # --- trả về
    def json(self, d, ma=200):
        b = json.dumps(d, ensure_ascii=False).encode()
        self.send_response(ma)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def loi(self, ma, chu):
        self.json({"loi": chu}, ma)

    def gui_file(self, p, thay=None):
        if thay is not None:
            b = thay.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b)
            return
        size = p.stat().st_size
        ctype = mimetypes.guess_type(str(p))[0] or "application/octet-stream"
        if ctype.startswith("text/") and "charset" not in ctype:
            ctype += "; charset=utf-8"
        bat_dau, ket_thuc = 0, size - 1
        rng = self.headers.get("Range")
        m = re.match(r"bytes=(\d*)-(\d*)$", rng or "")
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                bat_dau = int(m.group(1))
                if m.group(2):
                    ket_thuc = min(int(m.group(2)), size - 1)
            else:
                bat_dau = max(0, size - int(m.group(2)))
            if bat_dau > ket_thuc:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {bat_dau}-{ket_thuc}/{size}")
        else:
            self.send_response(200)
        dai = ket_thuc - bat_dau + 1
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(dai))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if self.command == "HEAD":
            return
        with open(p, "rb") as f:
            f.seek(bat_dau)
            con = dai
            while con > 0:
                khoi = f.read(min(256 * 1024, con))
                if not khoi:
                    break
                self.wfile.write(khoi)
                con -= len(khoi)

    # --- kiểm an toàn
    def host_dung(self):
        h = (self.headers.get("Host") or "").split(":")[0]
        return h in ("localhost", "127.0.0.1")

    def doc_anh(self, toi_da):
        """Đọc thân yêu cầu là 1 ảnh PNG/JPG → (bytes, đuôi) hoặc (None, lỗi)."""
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > toi_da:
            return None, f"ảnh rỗng hoặc lớn quá {toi_da // 1_000_000} MB"
        b = self.rfile.read(n)
        if b[:8] == b"\x89PNG\r\n\x1a\n":
            return b, "png"
        if b[:3] == b"\xff\xd8\xff":
            return b, "jpg"
        return None, "chỉ nhận ảnh PNG hoặc JPG"

    def nhan_anh_goc(self, ma):
        """Đổi ảnh host ở góc video của kênh ma (giao diện đã cắt sẵn khung 270×328, bo góc, viền trắng). Ảnh cũ cất vào characters/_cu/."""
        k = next((x for x in cfg().get("cac_kenh", []) if x.get("ma") == ma), None)
        if not k:
            return self.loi(404, "kênh không có")
        if not k.get("avatar_overlay"):
            return self.loi(400, f"config/kenh.json chưa có avatar_overlay cho {ma}")
        b, duoi = self.doc_anh(5_000_000)
        if b is None:
            return self.loi(400, duoi)
        if duoi != "png":
            return self.loi(400, "ảnh góc phải là PNG")
        w, h = int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")
        if not (200 <= w <= 1200 and 0.7 <= w / max(h, 1) <= 0.95):
            return self.loi(400, f"ảnh góc phải khổ dọc như khung 270×328 (ảnh gửi lên {w}×{h})")
        dich = (ROOT / k["avatar_overlay"]).resolve()
        if not str(dich).startswith(str((ROOT / "characters").resolve()) + os.sep):
            return self.loi(400, "avatar_overlay phải nằm trong characters/")
        if dich.exists():
            cu = ROOT / "characters" / "_cu"
            cu.mkdir(exist_ok=True)
            shutil.copy2(dich, cu / f"{dich.stem}-{bay_gio().strftime('%Y%m%d-%H%M%S')}.png")
        tmp = dich.with_name(f".{dich.name}.tmp")
        tmp.write_bytes(b)
        os.replace(tmp, dich)
        return self.json({"ok": True, "avatar": f"/goc/{k['avatar_overlay']}?v={int(dich.stat().st_mtime)}"})

    def nhan_anh_nhan_vat(self, ma):
        """Ảnh mặt chuẩn của host kênh ma (anh thêm trong mục Nhân vật; giao diện đã đổi sang PNG ≤1536px). Ảnh cũ cất characters/_cu/."""
        if not any(k.get("ma") == ma for k in cfg().get("cac_kenh", [])):
            return self.loi(404, "kênh không có")
        if parse_qs(urlparse(self.path).query).get("ai", [""])[0] != "1":
            return self.loi(400, "Anh tích ô xác nhận ảnh do AI tạo (nhân vật hư cấu) trước khi thêm ảnh")
        b, duoi = self.doc_anh(15_000_000)
        if b is None:
            return self.loi(400, duoi)
        if duoi != "png":
            return self.loi(400, "ảnh nhân vật phải gửi dạng PNG (tải lại trang)")
        dich = ROOT / "characters" / f"{ma}-mat-chuan.png"
        if dich.exists():
            (ROOT / "characters" / "_cu").mkdir(exist_ok=True)
            shutil.copy2(dich, ROOT / "characters" / "_cu" / f"{ma}-mat-chuan-{bay_gio().strftime('%Y%m%d-%H%M%S')}.png")
        tmp = dich.with_name(f".{dich.name}.tmp")
        tmp.write_bytes(b)
        os.replace(tmp, dich)
        return self.json({"ok": True, "mat": f"/goc/characters/{ma}-mat-chuan.png?v={int(dich.stat().st_mtime)}"})

    def nhan_tham_chieu(self):
        """Nhận 1 ảnh vật dụng (giao diện đã thu về JPG ≤1600px) → mã để gắn vào việc làm video."""
        b, duoi = self.doc_anh(12_000_000)
        if b is None:
            return self.loi(400, duoi)
        han = time.time() - 7 * 86400   # dọn ảnh tạm quá 7 ngày
        for f in THAM_CHIEU.glob("*.*"):
            if f.stat().st_mtime < han:
                f.unlink(missing_ok=True)
        ten = f"{secrets.token_hex(6)}.{duoi}"
        (THAM_CHIEU / ten).write_bytes(b)
        return self.json({"id": ten, "url": url_output(THAM_CHIEU / ten)})

    def doc_body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 1_000_000:
            return None
        try:
            return json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            return None

    # --- GET
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        if not self.host_dung():
            return self.loi(403, "host")
        u = urlparse(self.path)
        duong = unquote(u.path)
        q = parse_qs(u.query)
        try:
            if duong in ("/", "/index.html"):
                html = (WEB / "index.html").read_text(encoding="utf-8").replace("__TOKEN__", TOKEN)
                return self.gui_file(None, thay=html)
            if duong.startswith("/goc/characters/") and re.search(r"\.(png|jpe?g|webp)$", duong, re.I):
                p = (ROOT / duong[len("/goc/"):]).resolve()
                if str(p).startswith(str((ROOT / "characters").resolve()) + os.sep) and p.is_file():
                    return self.gui_file(p)
                return self.loi(404, "không có file")
            if duong.startswith("/web/") or duong.startswith("/output/"):
                goc = WEB if duong.startswith("/web/") else OUT
                p = (goc / duong.split("/", 2)[2]).resolve()
                if not str(p).startswith(str(goc.resolve()) + os.sep) or not p.is_file():
                    return self.loi(404, "không có file")
                return self.gui_file(p)
            if duong == "/api/ping":
                return self.json({"app": "xuong-meo", "port": PORT})
            if duong == "/api/tong-quan":
                with LOCK:
                    dang = [viec_cong_khai(v) for v in VIEC.values() if v["trang_thai"] == "dang_chay" and v["loai"] not in SONG_SONG]
                    cho = [viec_cong_khai(v) for v in sorted(VIEC.values(), key=lambda v: v["tao_luc"]) if v["trang_thai"] == "cho" and v["loai"] not in SONG_SONG]
                    gan = sorted((v for v in VIEC.values() if v["loai"] not in SONG_SONG), key=lambda v: v["tao_luc"], reverse=True)[:1]
                    theo_kenh = {}   # 26/11: bấm kênh nào xem tiến độ kênh đó
                    for v in sorted(VIEC.values(), key=lambda v: (v["trang_thai"] in ("dang_chay", "cho"), v["tao_luc"]), reverse=True):
                        kk = (v.get("tham_so") or {}).get("kenh")
                        if kk and v["loai"] in ("video", "flow_du_an", "opus_khuon") and kk not in theo_kenh:
                            theo_kenh[kk] = viec_cong_khai(v)
                    dang_quet = any(v["loai"] == "quet" and v["trang_thai"] in ("cho", "dang_chay") for v in VIEC.values())
                c = cfg()
                return self.json({
                    "kenh": kenh_trang_thai(), "chrome": chrome_trang_thai(), "lich": lich_trang_thai(),
                    "chatgpt_app": chatgpt_app_trang_thai(),
                    "dang_chay": dang[0] if dang else None, "hang_doi": cho,
                    "viec_gan_nhat": viec_cong_khai(gan[0]) if gan else None,
                    "viec_theo_kenh": theo_kenh,
                    "kiem_gan_nhat": doc_json(APPDATA / "kiem_gan_nhat.json"),
                    "claude": bool(tim_claude()),
                    "flow": {"mo_hinh": c.get("flow_mo_hinh"), "gia_toi_da": c.get("flow_gia_toi_da_moi_canh")},
                    "tu_dang": c.get("tu_dang", False),
                    "dang_quet": dang_quet,
                    "cai_app": cai_app(),
                    "y_tuong_moi": (lambda ds: (lambda rd: sum(1 for y in ds if y.get("trang_thai") == "moi" and y.get("reel_id") not in rd))(
                        {y.get("reel_id") for y in ds if y.get("trang_thai") == "da_duyet"}))(doc_json(F_Y, []) or []),   # không đếm ý tưởng cùng video gốc với bài đã duyệt
                })
            if duong == "/api/video":
                return self.json({"video": danh_sach_video()})
            if duong == "/api/y-tuong":
                return self.json(y_tuong_tong())
            if duong == "/api/nhan-vat":
                return self.json({"nhan_vat": nhan_vat_ds(),
                                  "ngon_ngu": {m: {"ten": h["ten"], "giong": list(h["giong"]), "cta": h["cta"]} for m, h in NGON_NGU.items()}})
            if duong == "/api/viec":
                with LOCK:
                    ds = sorted(VIEC.values(), key=lambda v: v["tao_luc"], reverse=True)[: int(q.get("n", ["60"])[0])]
                    return self.json({"viec": [viec_cong_khai(v) for v in ds]})
            m = re.fullmatch(r"/api/viec/([\w-]+)", duong)
            if m:
                vid = m.group(1)
                with LOCK:
                    v = VIEC.get(vid)
                if not v:
                    return self.loi(404, "không có việc này")
                ds, tong = su_kien_cua(vid, int(q.get("tu", ["0"])[0]))
                return self.json({"viec": viec_cong_khai(v), "su_kien": ds, "tong": tong})
            return self.loi(404, "không có")
        except (BrokenPipeError, ConnectionResetError):
            pass

    # --- POST
    def do_POST(self):
        if not self.host_dung():
            return self.loi(403, "host")
        if self.headers.get("X-Token") != TOKEN:
            return self.loi(403, "thiếu mã app (tải lại trang)")
        try:   # 2 đường nhận ảnh: thân yêu cầu là ảnh, không phải JSON
            m = re.fullmatch(r"/api/anh-goc/(K\d+)", urlparse(self.path).path)
            if m:
                return self.nhan_anh_goc(m.group(1))
            if urlparse(self.path).path == "/api/tham-chieu":
                return self.nhan_tham_chieu()
            m = re.fullmatch(r"/api/nhan-vat/(K\d+)/anh", urlparse(self.path).path)
            if m:
                return self.nhan_anh_nhan_vat(m.group(1))
        except (BrokenPipeError, ConnectionResetError):
            return
        b = self.doc_body()
        if b is None:
            return self.loi(400, "dữ liệu không đọc được")
        duong = urlparse(self.path).path
        try:
            if duong == "/api/viec":
                loai = b.get("loai")
                if loai == "video":
                    k, d = b.get("kenh"), (b.get("ngay_dang") or "").strip()
                    ks = {x["ma"]: x for x in kenh_trang_thai()}
                    if k not in ks:
                        return self.loi(400, "kênh không có")
                    if not ks[k]["san_sang"]:
                        return self.loi(400, f"Kênh {k} chưa sẵn sàng: {', '.join(ks[k]['ly_do'])}")
                    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
                        return self.loi(400, "ngày đăng phải dạng YYYY-MM-DD")
                    if (OUT / d / f"{d}-{k}" / "BAN-GIAO.md").exists() or any(r.get("ma") == f"{d}-{k}" for r in registry()):
                        return self.loi(400, f"Kênh {k} đã có video ngày {d} (mỗi kênh tối đa 1 video/ngày)")
                    with LOCK:
                        trung = [v for v in VIEC.values() if v["loai"] == "video" and v["trang_thai"] in ("cho", "dang_chay")
                                 and v["tham_so"].get("kenh") == k and v["tham_so"].get("ngay_dang") == d]
                    if trung:
                        return self.loi(400, "Video này đang chờ hoặc đang làm rồi")
                    tc = b.get("tham_chieu") or []
                    if not isinstance(tc, list) or len(tc) > 3 or not all(isinstance(x, str) and RE_THAM_CHIEU.fullmatch(x) and (THAM_CHIEU / x).is_file() for x in tc):
                        return self.loi(400, "ảnh vật dụng không hợp lệ (tối đa 3 ảnh, kéo lại ảnh)")
                    ts = {"kenh": k, "ngay_dang": d, "de_tai": (b.get("de_tai") or "").strip()[:500]}
                    if tc:
                        ts["tham_chieu"] = tc
                    v = tao_viec("video", ts, b.get("nguon") or "app")
                elif loai in ("ngay", "vong_hoc", "kiem"):
                    v = tao_viec(loai, {}, b.get("nguon") or "app")
                elif loai == "quet":
                    with LOCK:
                        if any(x["loai"] == "quet" and x["trang_thai"] in ("cho", "dang_chay") for x in VIEC.values()):
                            return self.loi(400, "Đang quét rồi, chờ xong nhé")
                    if not tim_claude():
                        return self.loi(400, "Không tìm thấy Claude Code trên máy")
                    so = b.get("so")
                    so = int(cai_quet().get("so_moi_lan") or 0) if so is None else max(0, min(2000, int(so)))
                    v = tao_viec("quet", {"so": so}, b.get("nguon") or "app")
                elif loai == "chrome":
                    if b.get("che_do") not in ("hien", "an", "ngoai"):
                        return self.loi(400, "chế độ không hợp lệ")
                    v = tao_viec("chrome", {"che_do": b["che_do"]}, b.get("nguon") or "app")
                else:
                    return self.loi(400, "loại việc không có")
                return self.json({"viec": viec_cong_khai(v)})
            m = re.fullmatch(r"/api/viec/([\w-]+)/dung", duong)
            if m:
                return self.json({"ok": dung_viec(m.group(1))})
            m = re.fullmatch(r"/api/viec/([\w-]+)/chay-lai", duong)
            if m:   # 26/11: chạy lại video bị dừng, cùng kênh + ngày + đề tài → lam-video.sh làm tiếp từ bước còn thiếu
                with LOCK:
                    v0 = VIEC.get(m.group(1))
                if not v0 or v0["loai"] != "video":
                    return self.loi(404, "không có việc video này")
                if v0["trang_thai"] not in ("dung", "loi", "bi_ngat", "da_dung"):
                    return self.loi(400, "Việc này chưa dừng")
                t = dict(v0["tham_so"])
                k, d = t["kenh"], t["ngay_dang"]
                thu_muc = OUT / d / f"{d}-{k}"
                if (thu_muc / "BAN-GIAO.md").exists():
                    return self.loi(400, f"Kênh {k} đã có video ngày {d} rồi")
                with LOCK:
                    if any(x["loai"] == "video" and x["trang_thai"] in ("cho", "dang_chay") and x["tham_so"].get("kenh") == k
                           and x["tham_so"].get("ngay_dang") == d for x in VIEC.values()):
                        return self.loi(400, "Video này đang chờ hoặc đang làm rồi")
                if (thu_muc / "tham_chieu").is_dir():   # ảnh vật dụng đã chép vào bài: không truyền lại (truyền lại sẽ cất bài dở, làm từ đầu)
                    t.pop("tham_chieu", None)
                v = tao_viec("video", t, "chay_lai")
                if t.get("y_tuong"):
                    sua_y_tuong(t["y_tuong"], viec_id=v["id"])
                return self.json({"viec": viec_cong_khai(v)})
            m = re.fullmatch(r"/api/y-tuong/([0-9a-f]{6,16})/(duyet|bo-qua|dua-lai)", duong)
            if m:
                yid, lam = m.groups()
                y = next((x for x in doc_json(F_Y, []) or [] if x.get("id") == yid), None)
                if not y:
                    return self.loi(404, "không có ý tưởng này")
                if lam == "bo-qua":
                    return self.json({"y_tuong": sua_y_tuong(yid, trang_thai="bo_qua", bo_qua_luc=iso())})
                if lam == "dua-lai":
                    return self.json({"y_tuong": sua_y_tuong(yid, trang_thai="moi")})
                with Y_LOCK:   # duyệt lần lượt: mỗi video 1 ngày trống khác nhau
                    if y.get("trang_thai") == "da_duyet":
                        return self.loi(400, "Ý tưởng này đã duyệt rồi")
                    ks = [x for x in kenh_trang_thai() if x["san_sang"]]
                    k = next((x for x in ks if x["ma"] == b.get("kenh")), ks[0] if ks else None)
                    if not k:
                        return self.loi(400, "Chưa có kênh nào sẵn sàng")
                    d = k["ngay_moi"]
                    de_tai = (y["de_tai"] + (f". Vật dụng: {y['vat_dung']}" if y.get("vat_dung") else "")).strip()[:500]
                    v = tao_viec("video", {"kenh": k["ma"], "ngay_dang": d, "de_tai": de_tai, "y_tuong": yid}, "y_tuong")
                    ds = doc_json(F_Y, []) or []
                    for x in ds:
                        if x.get("id") == yid:
                            x.update(trang_thai="da_duyet", viec_id=v["id"], kenh=k["ma"], ngay_dang=d, duyet_luc=iso())
                    ghi_json(F_Y, ds)
                return self.json({"viec": viec_cong_khai(v), "ngay_dang": d, "kenh": k["ma"]})
            m = re.fullmatch(r"/api/nhan-vat/(K\d+)", duong)
            if m:   # lưu nhân vật + viết thẻ tiếng Anh (Claude dịch, ~20–40 giây) + dựng lại master kênh
                ma = m.group(1)
                c = cfg()
                k = next((x for x in c.get("cac_kenh", []) if x.get("ma") == ma), None)
                if not k:
                    return self.loi(404, "kênh không có")
                chu = lambda f, n=400: (str(b.get(f) or "")).strip()[:n]
                nv = {"ten_nv": chu("ten_nv", 40), "xung": chu("xung", 20), "gioi_tinh": chu("gioi_tinh", 3), "que": chu("que", 80),
                      "giong": chu("giong", 30), "mat": chu("mat"), "dau_hieu": chu("dau_hieu"), "than_hinh": chu("than_hinh"),
                      "kieu_ao": chu("kieu_ao", 20), "tinh_cach": chu("tinh_cach"), "anh_ai": bool(b.get("anh_ai")),
                      "chu_de": chu("chu_de", 300), "ngon_ngu": b.get("ngon_ngu") if b.get("ngon_ngu") in NGON_NGU else "vi"}
                try:
                    so_canh = max(2, min(8, int(b.get("so_canh") or k.get("so_canh") or 2)))   # 26/11: số phân cảnh của kênh
                except ValueError:
                    so_canh = 2
                doi_canh = so_canh != max(2, min(8, int(k.get("so_canh") or 2)))
                try:
                    nv["tuoi"] = int(b.get("tuoi") or 0)
                except ValueError:
                    nv["tuoi"] = 0
                if not nv["ten_nv"]:
                    return self.loi(400, "Anh nhập tên nhân vật")
                co_anh = (ROOT / "characters" / f"{ma}-mat-chuan.png").exists()   # có ảnh: Claude tự tả những ô anh để trống
                if nv["gioi_tinh"] not in ("nam", "nu"):
                    if not co_anh:
                        return self.loi(400, "Anh chọn giới tính (hoặc thêm ảnh nhân vật để máy tự nhận)")
                    nv["gioi_tinh"] = ""
                if nv["tuoi"] and not 18 <= nv["tuoi"] <= 90:
                    return self.loi(400, "Tuổi phải từ 18 tới 90")
                if not nv["tuoi"] and not co_anh:
                    return self.loi(400, "Anh nhập tuổi (hoặc thêm ảnh nhân vật để máy tự đoán)")
                hs = NGON_NGU[nv["ngon_ngu"]]
                if nv["giong"] not in hs["giong"] or nv["kieu_ao"] not in KIEU_AO_CHON:
                    return self.loi(400, f"Giọng hoặc kiểu áo không hợp lệ (giọng của {hs['ten']}: {', '.join(hs['giong'])})")
                cta = chu("cta", 240) or hs["cta"]   # 27/11: câu CTA đọc nguyên văn cuối video, theo ngôn ngữ kênh
                if nv["ngon_ngu"] == "mn" and not re.search(r"[А-Яа-яЁёӨөҮү]", cta):
                    return self.loi(400, "Câu CTA của video tiếng Mông Cổ phải viết bằng tiếng Mông Cổ (chữ Kirin)")
                if (not nv["mat"] or not nv["dau_hieu"]) and not co_anh:
                    return self.loi(400, "Anh thêm ảnh nhân vật (máy tự tả), hoặc tự tả khuôn mặt và dấu hiệu nhận diện")
                url = chu("flow_project_url", 300)
                if url and not RE_FLOW_URL.fullmatch(url):
                    return self.loi(400, "Link dự án Flow phải dạng https://flow.google.com/project/… hoặc https://labs.google/fx/…/project/…")
                fb_id, fb_url = None, None   # 27/11: mỗi nhân vật có link kênh Facebook; page_id dùng cho tools/do_chi_so.py đo view thật
                if chu("facebook_url", 300):
                    try:
                        fb_id, fb_url = doc_link_fb(chu("facebook_url", 300))
                    except ValueError as e:
                        return self.loi(400, "Link kênh Facebook: " + str(e))
                # cảnh báo nếu giống host kênh khác (3 kênh phải khác nhau rõ)
                canh_bao = []
                for f in DNV.glob("K*.json"):
                    if f.stem == ma:
                        continue
                    o = doc_json(f, {}) or {}
                    if o.get("gioi_tinh") == nv["gioi_tinh"] and abs(int(o.get("tuoi") or 0) - nv["tuoi"]) < 10:
                        canh_bao.append(f"Cùng giới và gần tuổi với host {f.stem} ({o.get('ten_nv')}): nên khác rõ để Facebook không coi là kênh nhân bản")
                # 26/11: so với lần lưu trước, chỉ gọi Claude khi cần (anh: đổi tên kênh mà cũng quét lại)
                cu_nv = doc_json(DNV / f"{ma}.json", {}) or {}
                doi = [f for f in ("ten_nv", "xung", "gioi_tinh", "tuoi", "que", "giong", "mat", "dau_hieu", "than_hinh", "kieu_ao", "tinh_cach", "chu_de")
                       if str(cu_nv.get(f) or "").strip() != str(nv.get(f) or "").strip()]
                if (cu_nv.get("ngon_ngu") or "vi") != nv["ngon_ngu"]:
                    doi.append("ngon_ngu")
                the_p, anh_p = ROOT / "characters" / f"{ma}-nhan-vat.md", ROOT / "characters" / f"{ma}-mat-chuan.png"
                da_chot = the_p.exists() and "CHỜ ANH CHỐT" not in doc_chu(the_p)
                anh_moi = anh_p.exists() and (not the_p.exists() or anh_p.stat().st_mtime > the_p.stat().st_mtime)
                can_the = anh_moi or bool(doi) or not da_chot or doi_canh
                can_opus = anh_moi or not da_chot or doi_canh or any(f in doi for f in ("gioi_tinh", "dau_hieu", "kieu_ao", "ngon_ngu"))   # đổi ngôn ngữ: Opus viết lại prompt mẫu (giọng, bối cảnh)   # đổi số cảnh: Opus viết lại prompt mẫu đủ N cảnh
                if doi_canh:
                    doi.append("so_canh")
                DNV.mkdir(parents=True, exist_ok=True)
                if can_the:
                    ghi_json(DNV / f"{ma}.json", nv)
                ten_kenh = chu("ten_kenh", 80)
                if ten_kenh:
                    k["ten_kenh"] = ten_kenh
                k["flow_project_url"] = url or None
                k["facebook_url"], k["page_id"] = fb_url, fb_id
                k["so_canh"] = so_canh
                k["ngon_ngu"] = nv["ngon_ngu"]
                k["cta"] = cta
                if nv["giong"] not in (k.get("giong") or "") or not (k.get("giong") or "").startswith(hs["giong_cfg"]):   # config.giong dạng "Nam Bộ (…)" / "Mông Cổ (…)"
                    k["giong"] = f"{hs['giong_cfg']} ({nv['giong']})"
                if (k.get("xung_ho_khan_gia") or "") in ("", *(h["xung_ho"] for h in NGON_NGU.values())):   # cách gọi khán giả mặc định theo ngôn ngữ
                    k["xung_ho_khan_gia"] = hs["xung_ho"]
                k.setdefault("nhan_vat_file", f"characters/{ma}-nhan-vat.md")
                k.setdefault("avatar_overlay", f"characters/{ma}-avatar.png")
                ghi_json(ROOT / "config" / "kenh.json", c, indent=2)
                if not can_the:   # chỉ đổi tên kênh / link Flow / link Facebook: dựng lại master (tên kênh nằm trong master), không gọi Claude
                    r = subprocess.run([sys.executable, str(ROOT / "tools" / "tao_master_kenh.py"), ma], cwd=ROOT, capture_output=True, text=True, timeout=60)
                    lam = "kenh"
                else:
                    lenh = [sys.executable, str(ROOT / "tools" / "nhan_vat.py"), "lam-the", ma, "--khong-opus"]
                    if not anh_moi and da_chot:
                        lenh.append("--khong-nhin-anh")
                    if can_opus:
                        lenh.append("--bo-khuon-opus")
                    r = subprocess.run(lenh, cwd=ROOT, capture_output=True, text=True, timeout=240)
                    if r.returncode != 0:
                        return self.loi(500, "Không viết được thẻ: " + (r.stdout + r.stderr).strip()[-300:])
                    lam = "the"
                    if can_opus:
                        lam = "the_opus"
                        with LOCK:   # Opus viết prompt mẫu chạy nền (vài phút); việc cũ của kênh này còn chờ thì thôi
                            co_opus = any(x["loai"] == "opus_khuon" and x["trang_thai"] == "cho" and x["tham_so"].get("kenh") == ma for x in VIEC.values())
                        if not co_opus:
                            tao_viec("opus_khuon", {"kenh": ma}, "app")
                vf = None if url else xep_tao_flow(ma, f"{re.sub(r'[(].*?[)]', '', k.get('ten_kenh') or ma).strip()} · {nv['ten_nv']}")
                return self.json({"ok": True, "lam": lam, "doi": doi, "ket_qua": r.stdout.strip(), "canh_bao": canh_bao, "tao_flow": bool(vf),
                                  "nhan_vat": next((x for x in nhan_vat_ds() if x["ma"] == ma), None)})
            m = re.fullmatch(r"/api/nhan-vat/(K\d+)/tao-flow", duong)
            if m:
                k = next((x for x in cfg().get("cac_kenh", []) if x.get("ma") == m.group(1)), None)
                if not k:
                    return self.loi(404, "kênh không có")
                if k.get("flow_project_url"):
                    return self.loi(400, "Kênh này đã có dự án Flow")
                v = xep_tao_flow(m.group(1), (b.get("ten") or k.get("ten_kenh") or m.group(1)).strip())
                if not v:
                    return self.loi(400, "Đang tạo dự án Flow cho kênh này rồi")
                return self.json({"viec": viec_cong_khai(v)})
            if duong == "/api/cai-dat":
                c = {k: v for k, v in cai_app().items() if k != "flow_bat_thuong_luc"}
                if "flow_tam_dung_bat_thuong" in b:
                    c["flow_tam_dung_bat_thuong"] = bool(b["flow_tam_dung_bat_thuong"])
                if "flow_ve_anh_khi_het_luot" in b:
                    c["flow_ve_anh_khi_het_luot"] = bool(b["flow_ve_anh_khi_het_luot"])
                ghi_json(F_CAI_APP, c)
                return self.json({"ok": True, "cai_app": cai_app()})
            if duong == "/api/y-tuong/cai-dat":
                c = cai_quet()
                if "nguong_view" in b:
                    n = int(b["nguong_view"])
                    if not 10_000 <= n <= 100_000_000:
                        return self.loi(400, "Ngưỡng view phải từ 10 nghìn tới 100 triệu")
                    c["nguong_view"] = n
                if "so_moi_lan" in b:
                    c["so_moi_lan"] = max(0, min(2000, int(b["so_moi_lan"])))
                if "tu_quet_sang" in b:
                    c["tu_quet_sang"] = bool(b["tu_quet_sang"])
                DY.mkdir(parents=True, exist_ok=True)
                ghi_json(F_CAI_QUET, c)
                return self.json({"ok": True, "cai_dat": c})
            if duong == "/api/kenh-mau":
                try:
                    kid, link2 = doc_link_fb(b.get("link"))
                except ValueError as e:
                    return self.loi(400, str(e))
                with Y_LOCK:
                    ds = kenh_mau_ds()
                    if any(x["id"] == kid for x in ds):
                        return self.loi(400, "Kênh này có trong danh sách rồi")
                    ds.append({"id": kid, "ten": kid, "link": link2, "them_luc": iso()})
                    DY.mkdir(parents=True, exist_ok=True)
                    ghi_json(F_KENH_MAU, ds)
                return self.json({"ok": True, "kenh_mau": ds})
            m = re.fullmatch(r"/api/kenh-mau/([A-Za-z0-9.\-]{3,80})/xoa", duong)
            if m:
                with Y_LOCK:
                    ds = [x for x in kenh_mau_ds() if x["id"] != m.group(1)]
                    DY.mkdir(parents=True, exist_ok=True)
                    ghi_json(F_KENH_MAU, ds)
                return self.json({"ok": True})
            m = re.fullmatch(r"/api/video/([\w-]+)/da-dang", duong)
            if m:
                rid, loi = danh_dau_da_dang(m.group(1), b.get("link", ""))
                return self.loi(400, loi) if loi else self.json({"reel_id": rid})
            if duong == "/api/lich":
                if b.get("bat"):
                    gio = b.get("gio") or "06:30"
                    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", gio):
                        return self.loi(400, "giờ phải dạng HH:MM")
                    r = subprocess.run([str(ROOT / "tools/cai-lich.sh"), gio], capture_output=True, text=True)
                else:
                    r = subprocess.run([str(ROOT / "tools/cai-lich.sh"), "go"], capture_output=True, text=True)
                return self.json({"ok": r.returncode == 0, "chu": (r.stdout + r.stderr).strip(), "lich": lich_trang_thai()})
            if duong == "/api/chatgpt":
                co = "--hien" if b.get("hien") else "--an"
                r = subprocess.run([str(ROOT / "tools/mo-chatgpt-app.sh"), co], capture_output=True, text=True, timeout=30)
                return self.json({"ok": r.returncode == 0, "chu": (r.stdout + r.stderr).strip(), "chatgpt_app": chatgpt_app_trang_thai()})
            if duong == "/api/flow-dang-nhap":
                # Hiện cửa sổ Chrome agent ở tab Flow để anh đăng nhập tài khoản Google có tín dụng (lúc này được phép đưa cửa sổ lên)
                subprocess.run([str(ROOT / "tools/mo-chrome-agent.sh"), "--hien"], capture_output=True, text=True, timeout=60)
                url = next((k.get("flow_project_url") for k in cfg().get("cac_kenh", []) if k.get("flow_project_url")), "https://flow.google.com")
                ab = ["agent-browser", "--cdp", "9222", "--session", "flow"]
                env = dict(os.environ); duongp = ROOT / "app/.path"
                if duongp.exists(): env["PATH"] = duongp.read_text().strip() + ":" + env.get("PATH", "")
                ds = subprocess.run(ab + ["tab", "list"], capture_output=True, text=True, env=env).stdout
                m = re.search(r"\[(t\d+)\][^\n]*flow\.google", ds)
                if m: subprocess.run(ab + ["tab", m.group(1)], capture_output=True, env=env)
                subprocess.run(ab + ["open", url], capture_output=True, env=env, timeout=30)
                _chrome_cache["t"] = 0
                return self.json({"ok": True})
            if duong == "/api/mo-thu-muc":
                rel_p = (b.get("duong") or "").lstrip("/")
                p = (ROOT / rel_p).resolve()
                if not str(p).startswith(str(ROOT)) or not p.exists():
                    return self.loi(400, "không có thư mục")
                subprocess.run(["open", "-R", str(p)] if p.is_file() else ["open", str(p)])
                return self.json({"ok": True})
            return self.loi(404, "không có")
        except (BrokenPipeError, ConnectionResetError):
            pass


def main():
    nap_viec_cu()
    threading.Thread(target=tho_lam, daemon=True).start()
    threading.Thread(target=tho_lam, args=(True,), daemon=True).start()   # thợ riêng cho việc quét kênh mẫu
    threading.Thread(target=tu_quet_sang, daemon=True).start()
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), XuLy)
    srv.daemon_threads = True
    print(f"{iso()} Xưởng Mẹo chạy ở http://localhost:{PORT}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
