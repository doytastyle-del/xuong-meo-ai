#!/usr/bin/env python3
"""Quét kênh mẫu → Claude xem video triệu view → đề xuất ý tưởng tương tự cho kênh mình (anh chốt 25/11/2026).
  1) Lấy Reels mới nhất của từng kênh mẫu: agent-browser phiên riêng chạy nền, không đăng nhập (~10 Reels/kênh, có số view trên ô).
     Lần đầu lấy sẵn kho 759 Reels đã quét 23/11 (data/channel_scan/dataset.json).
  2) Chọn video ≥ 1 triệu view chưa xem, bài mới đăng trước rồi tới bài nhiều view; bỏ bài bán hàng.
     Tải bản nhẹ (yt-dlp, ~1 MB), cắt 8 khung hình theo thời gian + 1 ảnh bìa, xoá video.
  3) Claude (Sonnet, chỉ được đọc file) xem khung hình + caption → mẹo gốc + 1–2 ý tưởng TƯƠNG TỰ cho kênh mình
     (vật dụng rẻ có sẵn, payoff thấy được, đúng trụ, không trùng, an toàn). Mẹo nguy hiểm/bán hàng thì bỏ.
  4) Ghi data/y-tuong/y-tuong.json (trạng thái "moi") → anh duyệt ở trang Ý tưởng trong app là app xếp video làm luôn.
Cài đặt (app → Cài đặt → Quét ý tưởng, lưu ở data/y-tuong/cai-dat.json): nguong_view (mặc định 1 triệu), so_moi_lan (0 = tất cả), tu_quet_sang.
Dùng: python3 tools/quet_y_tuong.py [--so N] [--khong-quet-moi]
  --so N            xem tối đa N video lần này (0 = hết mọi video đạt ngưỡng; không ghi thì theo cài đặt). Tải 4 luồng, Claude 4 lô song song.
  --khong-quet-moi  không mở Facebook, chỉ xem tiếp các video triệu view đã biết
Dòng máy đọc cho app: @@BUOC quet_kenh|tai_video|doc_y_tuong · @@KET_QUA XONG <chữ> · @@KET_QUA DUNG <lý do>
"""
import datetime, glob, json, os, re, shutil, subprocess, sys, tempfile, time, uuid
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DY = os.path.join(ROOT, "data", "y-tuong")
F_KENH, F_REELS, F_Y = (os.path.join(DY, f) for f in ("kenh-mau.json", "reels.json", "y-tuong.json"))
ANH = os.path.join(ROOT, "output", "_app", "y_tuong")
F_CAI = os.path.join(DY, "cai-dat.json")
CAI = {"nguong_view": 1_000_000, "so_moi_lan": 0, "tu_quet_sang": True}
try:
    CAI.update(json.load(open(F_CAI, encoding="utf-8")))
except Exception:
    pass
NGUONG = int(CAI.get("nguong_view") or 1_000_000)
LO = 5   # số video mỗi lần hỏi Claude
BAN_HANG = re.compile(r"shopee|lazada|tiktok ?shop|giỏ hàng|đặt hàng|chốt đơn|chốt liền|chốt hơn|mua ngay|bấm vào link|link (ở|dưới|trong)|giảm giá|freeship|có nhiều mức giá", re.I)
T0 = time.time()
duong = os.path.join(ROOT, "app", ".path")
if os.path.exists(duong):
    os.environ["PATH"] = open(duong).read().strip() + ":" + os.environ.get("PATH", "")


def moc(s):
    print(f"[{int(time.time() - T0)}s] {s}", flush=True)


def nap(p, md):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return md


def ghi(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    t = f"{p}.{os.getpid()}.tmp"
    json.dump(d, open(t, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(t, p)


def dung(ly_do):
    moc(f"DỪNG: {ly_do}")
    print(f"@@KET_QUA DUNG {ly_do}", flush=True)
    sys.exit(1)


# ---------------------------------------------------------------- kênh mẫu
def kenh_mau():
    ds = nap(F_KENH, None)
    if ds is None:   # lần đầu: lấy 3 kênh mẫu trong config
        cfg = nap(os.path.join(ROOT, "config", "kenh.json"), {}) or {}
        ds = [{"id": x["page_id"], "ten": x.get("ten") or x["page_id"], "link": f"https://www.facebook.com/profile.php?id={x['page_id']}"}
              for x in cfg.get("kenh_tham_chieu", []) if x.get("page_id")]
        ghi(F_KENH, ds)
    return ds


def url_reels(k):
    m = re.search(r"profile\.php\?id=(\d+)", k["link"])
    if m:
        return f"https://www.facebook.com/profile.php?id={m.group(1)}&sk=reels_tab"
    return k["link"].split("?")[0].rstrip("/") + "/reels/"


def so_view(t):
    """'6,5K' '607K' '1,2 Tr' '2,6 triệu' '1.2M' '3,4 N' → số."""
    t = (t or "").strip().lower().replace(" ", " ")
    m = re.search(r"(\d[\d.,]*)\s*(triệu|tr|nghìn|n|k|m|tỷ|b)?\b", t)
    if not m:
        return None
    s, dv = m.group(1), m.group(2) or ""
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    elif not dv:
        s = s.replace(".", "")
    try:
        x = float(s)
    except ValueError:
        return None
    return int(x * {"k": 1e3, "n": 1e3, "nghìn": 1e3, "m": 1e6, "tr": 1e6, "triệu": 1e6, "b": 1e9, "tỷ": 1e9}.get(dv, 1))


JS_LAY = r'''(async () => {
  const ngu = ms => new Promise(r => setTimeout(r, ms));
  let cu = 0, yen = 0;
  for (let i = 0; i < 12 && yen < 3; i++) {
    const x = document.querySelector('[role=dialog] [aria-label="Đóng"], [role=dialog] [aria-label="Close"]'); if (x) { x.click(); await ngu(700); }
    window.scrollTo(0, document.body.scrollHeight); await ngu(1800);
    const n = new Set([...document.querySelectorAll('a[href*="/reel/"]')].map(a => a.href.split("?")[0])).size;
    if (n === cu) yen++; else { yen = 0; cu = n; }
  }
  const da = new Set(), ra = [];
  document.querySelectorAll('a[href*="/reel/"]').forEach(a => { const h = a.href.split("?")[0]; if (da.has(h)) return; da.add(h); ra.push([h.split("/reel/")[1].replace(/\//g, ""), (a.innerText || "").trim()]); });
  return JSON.stringify({ ten: (document.querySelector("h1") || {}).innerText || "", reels: ra });
})()'''


def ab(*a, timeout=90):
    try:
        return subprocess.run(["agent-browser", "--session", "quet-kenh-mau", *a], capture_output=True, text=True, timeout=timeout).stdout
    except Exception as e:
        return f"LOI {e}"


def quet_kenh(ds_kenh, reels):
    moi = 0
    for k in ds_kenh:
        ab("open", url_reels(k), timeout=90)
        ab("wait", "3500")
        raw = ab("eval", JS_LAY, timeout=150).strip()
        try:
            d = json.loads(raw)
            d = json.loads(d) if isinstance(d, str) else d
        except Exception:
            moc(f"  {k['ten']}: không đọc được trang Reels (bỏ qua kênh này lần này)")
            continue
        n_moi = 0
        for rid, chu in d.get("reels", []):
            if not rid.isdigit():
                continue
            r = reels.setdefault(rid, {"kenh_id": k["id"], "kenh_ten": k["ten"], "tim_luc": datetime.date.today().isoformat()})
            if "views" not in r or r.get("views_luc") != datetime.date.today().isoformat():
                v = so_view(chu)
                if v is not None:
                    r["views"], r["views_luc"] = v, datetime.date.today().isoformat()
            if r.get("tim_luc") == datetime.date.today().isoformat() and not r.get("da_xem"):
                n_moi += 1
        moi += n_moi
        if d.get("ten") and k["ten"] in (k["id"], ""):
            k["ten"] = d["ten"].strip()
        moc(f"  {k['ten']}: {len(d.get('reels', []))} Reels mới nhất")
    ab("close", timeout=30)
    return moi


# ---------------------------------------------------------------- tải + cắt khung
def tai_va_cat(rid, r):
    """Tải bản nhẹ, cắt 8 khung (4×2) + ảnh bìa. Trả về True nếu dùng được."""
    os.makedirs(os.path.join(ANH, "khung"), exist_ok=True)
    os.makedirs(os.path.join(ANH, "bia"), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="yt_")
    try:
        p = subprocess.run(["yt-dlp", "-q", "--no-warnings", "--no-update", "-f", "worst[ext=mp4]/worst", "--write-info-json",
                            "-o", os.path.join(tmp, "v.%(ext)s"), f"https://www.facebook.com/reel/{rid}/"],
                           capture_output=True, text=True, timeout=120)
        vid = next(iter(glob.glob(os.path.join(tmp, "v.mp4")) + glob.glob(os.path.join(tmp, "v.*[!n]"))), None)
        info = nap(os.path.join(tmp, "v.info.json"), {}) or {}
        if info:
            r.update(caption=info.get("description") or r.get("caption", ""), views=info.get("view_count") or r.get("views"),
                     views_luc=datetime.date.today().isoformat(), ngay=info.get("upload_date") or r.get("ngay"),
                     thoi_luong=info.get("duration") or r.get("thoi_luong"))
        if not vid or not os.path.getsize(vid):
            r["bo_qua"] = "không tải được video" + (f" ({p.stderr.strip()[:80]})" if p.stderr.strip() else "")
            return False
        if BAN_HANG.search(r.get("caption") or ""):
            r["bo_qua"] = "bài bán hàng"
            return False
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid],
                                   capture_output=True, text=True).stdout.strip() or 0) or 16
        khung = os.path.join(ANH, "khung", f"{rid}.jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-vf", f"fps=8/{dur:.2f},scale=240:-2,tile=4x2", "-frames:v", "1", khung], timeout=60)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * 0.15:.2f}", "-i", vid, "-frames:v", "1", "-vf", "scale=270:-2",
                        os.path.join(ANH, "bia", f"{rid}.jpg")], timeout=60)
        if not os.path.exists(khung):
            r["bo_qua"] = "không cắt được khung hình"
            return False
        return True
    except Exception as e:
        r["bo_qua"] = f"lỗi tải: {str(e)[:80]}"
        return False
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- Claude đề xuất
def tim_claude():
    p = shutil.which("claude")
    if p:
        return p
    ds = sorted(glob.glob(os.path.expanduser("~/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude")),
                key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s)])
    return ds[-1] if ds else None


def boi_canh():
    cfg = nap(os.path.join(ROOT, "config", "kenh.json"), {}) or {}
    k = next((x for x in cfg.get("cac_kenh", []) if x.get("flow_project_url")), (cfg.get("cac_kenh") or [{}])[0])
    reg = nap(os.path.join(ROOT, "data", "registry.json"), []) or []
    da_lam = [r.get("tieu_de", "") for r in reg if r.get("tieu_de")][-40:]
    da_de_xuat = [y.get("de_tai", "") for y in (nap(F_Y, []) or []) if y.get("trang_thai") in ("moi", "da_duyet")][-60:]
    return k, da_lam, da_de_xuat


def hoi_claude(lo, reels, claude):
    k, da_lam, da_de_xuat = boi_canh()
    ten = re.sub(r"\s*\(.*?\)", "", k.get("ten_kenh", "")).strip()
    phan = []
    for rid in lo:
        r = reels[rid]
        phan.append(f'- reel_id {rid} · kênh {r.get("kenh_ten")} · {r.get("views", 0):,} view · đăng {r.get("ngay", "?")}\n'
                    f'  ảnh khung hình: {os.path.join(ANH, "khung", rid + ".jpg")}\n'
                    f'  caption: {(r.get("caption") or "").replace(chr(10), " ")[:700]}')
    cau = f"""Bạn là biên tập viên kênh Facebook Reels mẹo vặt nhà cửa "{ten}" (khán giả: {k.get('khan_gia', '')}; trụ ưu tiên: {', '.join(k.get('tru_uu_tien', []))}).
Dưới đây là {len(lo)} video nhiều view (từ {NGUONG:,} view) của các kênh mẫu. Với MỖI video: dùng công cụ Read đọc ảnh khung hình (8 khung theo thời gian: trái sang phải, hàng trên rồi hàng dưới; nửa đầu thường là cảnh bẩn/hỏng + tay làm mẹo, nửa sau là kết quả) và đọc caption, rồi:
1. "meo_goc": tóm mẹo gốc 1 câu tiếng Việt: vật/vấn đề, cách làm, vật dụng, kết quả nhìn thấy.
2. "y_tuong": 2 hoặc 3 ý tưởng TƯƠNG TỰ cho kênh mình, mỗi ý tưởng một vật mục tiêu hoặc vật dụng khác nhau: cùng kiểu cú lột xác "xấu tột độ → wow" nhưng khác vật mục tiêu HOẶC khác vật dụng, không chép y. Luật:
   - Vật dụng đơn giản, siêu rẻ, nhà nào cũng có sẵn (đồ bỏ đi, đồ bếp, đồ vệ sinh thường dùng). Không đồ chuyên dụng đắt tiền, không máy móc.
   - Kết quả NHÌN THẤY trong 1 khung hình (bẩn → sạch, đục → trong, hở → kín, lỏng → chắc). Có KHOẢNH KHẮC WOW mạnh như video gốc ngay trên hình.
   - Mẹo côn trùng (kiến, gián, ruồi, muỗi, mối…) ĐƯỢC: cho thấy đàn côn trùng bu đông rồi tản ra chạy hết hoặc chui hết vào bẫy ngay sau thao tác (đó là cú wow). Không thuốc diệt, không bẫy keo dính, không cận cảnh xác. Mẹo vô hình khác (khử mùi, phòng ngừa) thì đổi sang cú thấy được hoặc bỏ.
   - An toàn: không xăng, dầu hoả, cồn gần lửa, không lửa/đốt; không trộn Javel/thuốc tẩy với giấm, axit, amoniac; không bôi/uống/xông hoá chất lên người; không đề tài sức khoẻ; không trẻ em; không mồi độc; không hại con vật. Mẹo gốc nguy hiểm thì đổi sang cách an toàn, không có thì bỏ.
   - Không trùng đề tài kênh mình đã làm: {'; '.join(da_lam) or 'chưa có'}.
   - Không trùng ý tưởng đã đề xuất trước: {'; '.join(da_de_xuat) or 'chưa có'}.
3. Video bán hàng, không phải mẹo nhà cửa, hoặc không có cách an toàn → "bo_qua": lý do ngắn, "y_tuong": [].
Mỗi ý tưởng gồm: "de_tai" (1 dòng như tiêu đề, nêu nỗi khổ + cách làm, vd "Ron gạch đen thui: chà bằng bàn chải cũ + kem đánh răng"), "vat_dung" (liệt kê), "vi_sao" (1 câu: vì sao dễ viral), "an_toan" (câu an toàn nếu có hoá chất, rỗng nếu không).

Các video:
{chr(10).join(phan)}

Trả lời ĐÚNG 1 khối JSON, không thêm chữ nào khác:
{{"ket_qua": [{{"reel_id": "...", "meo_goc": "...", "bo_qua": "", "y_tuong": [{{"de_tai": "...", "vat_dung": "...", "vi_sao": "...", "an_toan": ""}}]}}]}}"""
    r = subprocess.run([claude, "-p", cau, "--model", os.environ.get("SOI_MO_HINH", "sonnet"), "--allowedTools", "Read", "--output-format", "text"],
                       capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL, cwd=ROOT)
    t = r.stdout
    i, j = t.find("{"), t.rfind("}")
    if i < 0 or j <= i:
        raise ValueError(f"Claude không trả JSON: {t.strip()[:200] or r.stderr.strip()[:200]}")
    return json.loads(t[i:j + 1]).get("ket_qua", [])


# ---------------------------------------------------------------- chạy
def main():
    a = sys.argv[1:]
    so = int(a[a.index("--so") + 1]) if "--so" in a else int(CAI.get("so_moi_lan") or 0)
    nhan = f"từ {NGUONG:,} view".replace(",", ".")
    claude = tim_claude()
    if not claude:
        dung("không tìm thấy Claude Code trên máy")
    ds_kenh = kenh_mau()
    if not ds_kenh:
        dung("chưa có kênh mẫu nào (Cài đặt → Kênh mẫu)")
    reels = nap(F_REELS, None)
    if reels is None:   # lần đầu: kho đã quét 23/11
        reels = {}
        for x in nap(os.path.join(ROOT, "data", "channel_scan", "dataset.json"), []) or []:
            reels[x["id"]] = {"kenh_id": x.get("page_id"), "kenh_ten": x.get("channel"), "views": x.get("views"), "views_luc": "2026-11-23",
                              "caption": x.get("caption", ""), "ngay": x.get("date"), "thoi_luong": x.get("duration"), "tim_luc": "2026-11-23"}
        moc(f"Lần đầu: lấy kho {len(reels)} Reels đã quét 23/11")

    print("@@BUOC quet_kenh", flush=True)
    if "--khong-quet-moi" not in a:
        moc(f"Quét Reels mới của {len(ds_kenh)} kênh mẫu (trình duyệt chạy nền, không đăng nhập)")
        quet_kenh(ds_kenh, reels)
        ghi(F_KENH, ds_kenh)
        ghi(F_REELS, reels)

    # ứng viên: đạt ngưỡng view, chưa xem, chưa bỏ; bài 14 ngày gần đây trước, rồi nhiều view
    han = (datetime.date.today() - datetime.timedelta(days=14)).strftime("%Y%m%d")
    ung = [rid for rid, r in reels.items() if (r.get("views") or 0) >= NGUONG and not r.get("da_xem") and not r.get("bo_qua")
           and not BAN_HANG.search(r.get("caption") or "")]
    ung.sort(key=lambda rid: (str(reels[rid].get("ngay") or "") >= han, reels[rid].get("views") or 0), reverse=True)
    con = len(ung)
    if so <= 0:
        so = con
    moc(f"Còn {con} video {nhan} chưa xem · lần này xem {min(so, con)}")
    if not ung:
        print(f"@@KET_QUA XONG Không còn video {nhan} nào chưa xem", flush=True)
        return

    print("@@BUOC tai_video", flush=True)
    dung_duoc = []
    thu = ung[: so + max(5, so // 4)]   # tải dư 1 chút phòng video hỏng/bán hàng
    moc(f"Tải {len(thu)} video (4 luồng, khoảng {max(1, len(thu) // 2 // 60)} phút)")
    with ThreadPoolExecutor(4) as ex:
        kq_tai = list(ex.map(lambda rid: tai_va_cat(rid, reels[rid]), thu))
    for rid, ok in zip(thu, kq_tai):
        r = reels[rid]
        if ok and len(dung_duoc) < so:
            dung_duoc.append(rid)
            moc(f"  {rid}: {r.get('views', 0):,} view · {r.get('kenh_ten')} · đã cắt khung")
        elif not ok:
            moc(f"  {rid}: bỏ qua ({r.get('bo_qua')})")
    ghi(F_REELS, reels)
    if not dung_duoc:
        print("@@KET_QUA XONG Không tải được video nào để xem (xem nhật ký)", flush=True)
        return

    print("@@BUOC doc_y_tuong", flush=True)
    them, xem = [], 0
    cac_lo = [dung_duoc[i:i + LO] for i in range(0, len(dung_duoc), LO)]
    moc(f"Claude xem {len(dung_duoc)} video ({len(cac_lo)} lô × {LO}, 4 lô song song; ý tưởng hiện dần trong app)")
    chuan = lambda t: re.sub(r"[^\w]+", " ", (t or "").split(":")[0].lower()).strip()
    da_co = {chuan(y.get("de_tai")) for y in nap(F_Y, []) or []}   # lọc trùng giữa các lô chạy song song

    def mot_lo(lo):
        try:
            return lo, hoi_claude(lo, reels, claude), None
        except Exception as e:
            return lo, [], e
    ex = ThreadPoolExecutor(4)
    for fut in as_completed([ex.submit(mot_lo, lo) for lo in cac_lo]):
        lo, kq, loi = fut.result()
        moi_lo = []
        if loi:
            moc(f"  Claude lỗi ở lô {lo[0]}…: {str(loi)[:200]} (để lần sau xem lại)")
            continue
        for x in kq:
            rid = str(x.get("reel_id", ""))
            if rid not in reels:
                continue
            r = reels[rid]
            r.update(da_xem=datetime.datetime.now().isoformat(timespec="seconds"), meo_goc=x.get("meo_goc", ""))
            xem += 1
            if x.get("bo_qua") and not x.get("y_tuong"):
                r["bo_qua"] = x["bo_qua"]
                moc(f"  {rid}: bỏ ({x['bo_qua']})")
                continue
            for y in x.get("y_tuong") or []:
                if not (y.get("de_tai") or "").strip() or chuan(y["de_tai"]) in da_co:
                    continue
                da_co.add(chuan(y["de_tai"]))
                moi_lo.append({"id": uuid.uuid4().hex[:10], "reel_id": rid, "url": f"https://www.facebook.com/reel/{rid}/",
                             "kenh_mau": r.get("kenh_ten"), "views": r.get("views"), "ngay_goc": r.get("ngay"),
                             "bia": f"/output/_app/y_tuong/bia/{rid}.jpg", "khung": f"/output/_app/y_tuong/khung/{rid}.jpg",
                             "meo_goc": x.get("meo_goc", ""), "de_tai": y["de_tai"].strip(), "vat_dung": y.get("vat_dung", ""),
                             "vi_sao": y.get("vi_sao", ""), "an_toan": y.get("an_toan", ""), "trang_thai": "moi",
                             "tao_luc": datetime.datetime.now().astimezone().isoformat(timespec="seconds")})
                moc(f"  + {y['de_tai']}")
        ghi(F_REELS, reels)
        if moi_lo:   # ghi ngay sau mỗi lô (đọc lại trước khi ghi: app có thể vừa duyệt/bỏ)
            ghi(F_Y, moi_lo + (nap(F_Y, []) or []))
            them += moi_lo
    ex.shutdown()
    moc(f"Xong: {len(them)} ý tưởng mới từ {xem} video · còn {max(0, con - xem)} video {nhan} chưa xem")
    print(f"@@KET_QUA XONG {len(them)} ý tưởng mới từ {xem} video {nhan}", flush=True)


if __name__ == "__main__":
    main()
