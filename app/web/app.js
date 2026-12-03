"use strict";
// Xưởng Mẹo: giao diện app (không build, không thư viện ngoài). Gọi API của app/server.py.
const TOKEN = window.XUONG_TOKEN;
const $ = (s, g = document) => g.querySelector(s);
const $$ = (s, g = document) => [...g.querySelectorAll(s)];
const S = {
  tq: null, kenhChon: null, ngayTay: false, video: null, loc: "tat-ca",
  nk: {}, viecTheLam: null, viecChon: null, caiDatNap: false, vat: [],
  yt: null, ytLoc: "moi", ytKhoa: "", nv: null,
};
const TEN_CHE_DO = { hien: "Có cửa sổ", an: "Chạy ẩn", ngoai: "Ngoài màn hình" };
const TEN_NGUON = { app: "Bấm tay", lich: "Theo lịch", y_tuong: "Từ ý tưởng", chay_lai: "Chạy lại" };
const VIEN_TT = { cho: "xam", dang_chay: "nhan", xong: "tot", dung: "vua", loi: "xau", da_dung: "xam", bi_ngat: "vua" };
const DU_KIEN = { kich_ban: 150, anh: 150, chatgpt: 240, flow: 150, kiem_tra: 45, ban_giao: 10, vong_hoc: 300, kiem: 30, chrome: 45 }; // giây, để lấp thanh tiến độ
const VIEN_VIDEO = { cho_dang: ["vua", "Chờ đăng"], da_dang: ["tot", "Đã đăng"], dang_lam: ["nhan", "Đang làm"], loi: ["xau", "Lỗi"] };

// ---------------------------------------------------------------- tiện ích
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const ic = (ten, cls = "ic") => `<svg class="${cls}" aria-hidden="true"><use href="#i-${ten}"/></svg>`;
async function api(duong, du_lieu) {
  const opt = du_lieu === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json", "X-Token": TOKEN }, body: JSON.stringify(du_lieu) };
  const r = await fetch(duong, opt);
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.loi || `Lỗi máy chủ (${r.status})`);
  return d;
}
function bao(chu, loi = false) {
  const e = document.createElement("div");
  e.className = "tb" + (loi ? " loi" : "");
  e.textContent = chu;
  $("#thong-bao").append(e);
  setTimeout(() => e.remove(), loi ? 6000 : 3200);
}
const gio = t => t ? new Date(t).toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit" }) : "";
const ngayGio = t => { if (!t) return ""; const d = new Date(t); return `${String(d.getDate()).padStart(2, "0")}/${String(d.getMonth() + 1).padStart(2, "0")} ${gio(t)}`; };
const ngayNgan = iso => iso ? `${iso.slice(8, 10)}/${iso.slice(5, 7)}` : "";
function thoiLuong(bd, kt) {
  if (!bd) return "–";
  const s = Math.max(0, Math.round(((kt ? new Date(kt) : new Date()) - new Date(bd)) / 1000));
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60;
  return (h ? `${h}:${String(m).padStart(2, "0")}` : `${m}`) + `:${String(x).padStart(2, "0")}`;
}
// Tiêu đề lưu dạng IN HOA (chữ trên bìa video); trong app hiện dạng câu cho dễ đọc
const tieuDe = s => { s = String(s || ""); if (s !== s.toLocaleUpperCase("vi")) return s; const t = s.toLocaleLowerCase("vi"); return t.replace(/(^|[:.!?]\s+)(\p{L})/gu, (m, a, b) => a + b.toLocaleUpperCase("vi")); };
function soGon(n) {
  n = Number(n) || 0;
  const g = (x, d) => x.toFixed(1).replace(".0", "").replace(".", ",") + d;
  return n >= 1e6 ? g(n / 1e6, " triệu") : n >= 1e3 ? g(n / 1e3, " nghìn") : String(n);
}
function chuView(v) {
  const vw = v.views || {}, nhan = { "7d": "7 ngày", "72h": "72 giờ", "24h": "24 giờ" };
  const k = ["7d", "72h", "24h"].find(x => vw[x] != null);
  if (k) return `${soGon(vw[k])} view · ${nhan[k]}`;
  if (v.views_hien_tai != null) return `${soGon(v.views_hien_tai)} view`;
  return "";
}
function chuTinDung(v) {
  if (v.tin_dung) return `${v.tin_dung} tín dụng Flow`;
  if (v.loai === "video" && ["cho", "dang_chay"].includes(v.trang_thai)) return "dự kiến ≈48 tín dụng";
  if (v.loai === "ngay" && ["cho", "dang_chay"].includes(v.trang_thai)) return "≈48 tín dụng mỗi video";
  return "";
}
// Hộp hỏi kiểu Apple, thay hộp xác nhận mặc định của trình duyệt
function hoi(td, nd, chuNut, nguy = false) {
  return new Promise(res => {
    const d = $("#hop-hoi");
    $("#hoi-td").textContent = td; $("#hoi-nd").textContent = nd;
    const ok = $("#hoi-ok"); ok.textContent = chuNut; ok.className = "nut " + (nguy ? "nut-xau" : "nut-chinh");
    d.returnValue = "";
    d.onclose = () => res(d.returnValue === "ok");
    d.showModal();
  });
}
const vien = (loai, chu, icon) => `<span class="vien ${loai}">${icon ? ic(icon) : ""}${esc(chu)}</span>`;

// ---------------------------------------------------------------- điều hướng
function moTrang() {
  const ten = (location.hash || "#lam").slice(1);
  $$(".trang").forEach(t => { t.hidden = t.id !== `trang-${ten}`; });
  $$("[data-trang]").forEach(a => { const d = a.dataset.trang === ten; a.classList.toggle("dang", d); d ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"); });
  if (ten === "kho") napVideo();
  if (ten === "lich-su") napLichSu();
  if (ten === "cai-dat") { veCaiDat(); napKenhMau(); }
  if (ten === "y-tuong") { S.ytKhoa = ""; napYTuong(); }
  if (ten === "nhan-vat") napNhanVat();
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", moTrang);

// ---------------------------------------------------------------- tổng quan (3 giây/lần)
async function napTongQuan() {
  try { S.tq = await api("/api/tong-quan"); }
  catch { $("#suc-khoe").innerHTML = `<span class="vien-tt"><i class="cham xau"></i>Mất kết nối với máy chủ app</span>`; return; }
  veSucKhoe(); veTinhTrang(); veKenh(); veViecTrangLam();
  if (!$("#trang-cai-dat").hidden) veCaiDat();
}

function mucKiem(ten) {
  const k = S.tq.kiem_gan_nhat;
  return k && k.muc ? k.muc.find(m => m.ten.startsWith(ten)) : null;
}
const loaiKiem = kq => kq === "ĐẠT" ? "tot" : kq === "CẢNH BÁO" ? "vua" : "xau";

function veSucKhoe() {
  const k = S.tq.kiem_gan_nhat;
  const ds = ["ChatGPT", "Flow", "Facebook"].map(t => {
    const m = mucKiem(t);
    const cham = m ? loaiKiem(m.kq) : "";
    const tip = m ? `${m.ten}: ${m.ghi_chu} (kiểm ${ngayGio(k.thoi_gian)})` : "Chưa kiểm";
    return `<span class="vien-tt" title="${esc(tip)}"><i class="cham ${cham}"></i>${t}</span>`;
  });
  ds.push(`<button type="button" class="vien-tt" id="nut-kiem-nhanh" title="Kiểm đăng nhập ChatGPT, Flow, Facebook" aria-label="Kiểm tra đăng nhập">${ic("kiem")}<span class="chu-nut">Kiểm tra</span></button>`);
  $("#suc-khoe").innerHTML = ds.join("");
  $("#nut-kiem-nhanh").onclick = xepKiem;
}

function veTinhTrang() {
  const c = S.tq.chrome || {}, l = S.tq.lich, d = S.tq.dang_chay;
  $("#tinh-trang").innerHTML = `
    <div><dt>Chrome agent</dt><dd><i class="cham ${c.chay ? "tot" : "vua"}"></i>${c.chay ? esc(TEN_CHE_DO[c.che_do] || c.che_do) : "Đang tắt"}</dd></div>
    <div><dt>Lịch tự động</dt><dd>${l.bat ? esc(l.gio) + " mỗi ngày" : "Tắt"}</dd></div>
    <div><dt>Hàng đợi</dt><dd>${d ? "1 đang chạy" : "Trống"}${S.tq.hang_doi.length ? ` · ${S.tq.hang_doi.length} chờ` : ""}</dd></div>`;
  $("#nhan-chay").hidden = !d;
  const cho = (S.tq.kenh || []).reduce((a, x) => a + (x.cho_dang || 0), 0);
  $("#dem-kho").textContent = cho ? `${cho} chờ đăng` : "";
  $("#dem-yt").textContent = S.tq.dang_quet ? "Đang quét" : (S.tq.y_tuong_moi ? `${S.tq.y_tuong_moi} mới` : "");
}

function veKenh() {
  const ds = S.tq.kenh || [];
  if (!S.kenhChon || !ds.find(k => k.ma === S.kenhChon)) {
    const dau = ds.find(k => k.san_sang);
    S.kenhChon = dau ? dau.ma : null;
    S.ngayTay = false;
  }
  const vk = S.tq.viec_theo_kenh || {};
  const dangKenh = ma => ["dang_chay", "cho"].includes(vk[ma]?.trang_thai) ? vk[ma].trang_thai : "";
  const chuoi = ds.map(k => `${k.ma}${k.san_sang}${k.ngay_trong}${k.ma === S.kenhChon}${dangKenh(k.ma)}`).join("|");
  const hop = $("#chon-kenh");
  if (hop.dataset.v !== chuoi) {
    hop.dataset.v = chuoi;
    hop.innerHTML = `<legend class="an">Kênh</legend>` + ds.map(k => `
      <label class="dong dong-kenh ${k.ma === S.kenhChon ? "chon" : ""} ${k.san_sang ? "" : "khoa"}">
        <input type="radio" name="kenh" value="${esc(k.ma)}" ${k.ma === S.kenhChon ? "checked" : ""}>
        ${k.avatar ? `<img class="anh" src="${esc(k.avatar)}" alt="">` : `<span class="anh">${esc(k.ma)}</span>`}
        <span><b>${esc(k.ma)} · ${esc(k.ten.replace(/\s*\(.*?\)\s*/g, " ").trim())}</b>
          <small>${k.san_sang ? `Sẵn sàng · ngày trống ${ngayNgan(k.ngay_trong)} · đăng ${esc(k.gio_dang)}` : esc(k.ly_do.join(", ").replace(/^./, c => c.toUpperCase()))}</small></span>
        ${dangKenh(k.ma) ? vien("nhan", dangKenh(k.ma) === "dang_chay" ? "Đang làm" : "Chờ") : ""}${ic("check", "ic dau-chon")}
      </label>`).join("");
  }
  const k = ds.find(x => x.ma === S.kenhChon);
  // đề tài mới hoặc ảnh vật dụng → ngày trống thật (không đụng bài dở); để trống cả hai → ngày gần nhất (làm tiếp bài dở nếu có)
  if (k && !S.ngayTay) $("#ngay-dang").value = ($("#de-tai").value.trim() || S.vat.length) ? (k.ngay_moi || k.ngay_trong) : k.ngay_trong;
  const doDang = k && (k.do_dang || {})[$("#ngay-dang").value];
  $("#nut-lam").disabled = !k || !k.san_sang || !S.tq.claude;
  const goiY = $("#goi-y-lam");
  goiY.classList.toggle("loi", !S.tq.claude || !k || !k.san_sang);
  goiY.textContent = !S.tq.claude ? "Không tìm thấy Claude Code trên máy, chưa làm video được."
    : !k ? "Chưa có kênh nào sẵn sàng: chốt host và tạo dự án Flow trước."
    : !k.san_sang ? `Kênh ${k.ma} chưa sẵn sàng: ${k.ly_do.join(", ")}. Vào mục Nhân vật để tạo host.`
    : doDang ? `Ngày ${ngayNgan($("#ngay-dang").value)} có bài làm dở «${doDang.slice(0, 70)}». Để trống đề tài và ảnh: làm tiếp bài này. Có đề tài hoặc ảnh vật dụng mới: bài dở được cất sang thư mục riêng, làm bài mới.`
    : S.tq.dang_chay ? `Đang có việc chạy: video này sẽ xếp hàng, làm sau. ${thoiGianVideo()}, ${(k.so_canh || 2) * 24} tín dụng Flow.`
    : `${thoiGianVideo()} · khoảng ${(k.so_canh || 2) * 24} tín dụng Flow`;
}

const thoiGianVideo = () => { const k = (S.tq?.kenh || []).find(x => x.ma === S.kenhChon), n = k?.so_canh || 2; return `${n} cảnh · khoảng ${8 + (n - 2) * 3}–${10 + (n - 2) * 3} phút`; };
$("#chon-kenh").addEventListener("change", e => {
  if (e.target.name !== "kenh") return;
  S.kenhChon = e.target.value; S.ngayTay = false; veKenh(); veViecTrangLam();
});
$("#ngay-dang").addEventListener("input", () => { S.ngayTay = true; veKenh(); });
$("#de-tai").addEventListener("input", () => { if (S.tq) veKenh(); });

$("#form-lam").addEventListener("submit", async e => {
  e.preventDefault();
  const nut = $("#nut-lam");
  nut.disabled = true;
  try {
    for (const x of S.vat) if (!x.id) x.id = (await taiAnh("/api/tham-chieu", x.blob)).id;
    const d = await api("/api/viec", { loai: "video", kenh: S.kenhChon, ngay_dang: $("#ngay-dang").value, de_tai: $("#de-tai").value, tham_chieu: S.vat.map(x => x.id) });
    bao(`Đã xếp hàng: ${d.viec.tieu_de}`);
    $("#de-tai").value = ""; S.ngayTay = false; S.viecTheLam = d.viec.id;
    S.vat.forEach(x => URL.revokeObjectURL(x.url)); S.vat = []; veVat();
    await napTongQuan();
    if (matchMedia("(max-width: 1080px)").matches) $("#khoi-viec").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (err) { bao(err.message, true); }
  nut.disabled = false;
});

// ---------------------------------------------------------------- ảnh vật dụng tham chiếu (tối đa 3)
async function taiAnh(duong, blob) {   // gửi 1 ảnh (thân yêu cầu là ảnh) lên máy chủ
  const r = await fetch(duong, { method: "POST", headers: { "Content-Type": blob.type || "application/octet-stream", "X-Token": TOKEN }, body: blob });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.loi || `Lỗi máy chủ (${r.status})`);
  return d;
}
async function thuNhoAnh(f, canh) {   // đọc ảnh, thu cạnh dài về ≤ canh px, xuất JPG (ảnh iPhone HEIC không đọc được)
  const bm = await createImageBitmap(f);
  const r = Math.min(1, canh / Math.max(bm.width, bm.height));
  const c = document.createElement("canvas");
  c.width = Math.round(bm.width * r); c.height = Math.round(bm.height * r);
  const g = c.getContext("2d");
  g.fillStyle = "#fff"; g.fillRect(0, 0, c.width, c.height); g.drawImage(bm, 0, 0, c.width, c.height);
  bm.close?.();
  return new Promise((ok, loi) => c.toBlob(b => b ? ok(b) : loi(new Error("không xuất được ảnh")), "image/jpeg", 0.9));
}
async function themVat(files) {
  for (const f of files) {
    if (S.vat.length >= 3) { bao("Tối đa 3 ảnh vật dụng", true); break; }
    if (!/^image\//.test(f.type) && !/\.(jpe?g|png|webp|heic)$/i.test(f.name || "")) { bao(`${f.name || "Tệp"}: không phải ảnh`, true); continue; }
    try { const blob = await thuNhoAnh(f, 1600); S.vat.push({ blob, url: URL.createObjectURL(blob), ten: f.name || "ảnh dán" }); }
    catch { bao(`${f.name || "Ảnh"}: không đọc được. Ảnh HEIC của iPhone thì đổi sang JPG rồi thêm lại.`, true); }
  }
  veVat();
  if (S.tq) veKenh();
}
function veVat() {
  $("#ds-vat").innerHTML = S.vat.map((x, i) => `<div class="vat"><img src="${esc(x.url)}" alt="Ảnh vật dụng ${i + 1}"><button type="button" data-bo-vat="${i}" aria-label="Bỏ ảnh ${i + 1}">${ic("x")}</button></div>`).join("");
  $("#nut-them-vat").hidden = S.vat.length >= 3;
  $("#goi-tha").textContent = S.vat.length ? `${S.vat.length} ảnh: ChatGPT nhận kèm khi viết kịch bản và khi vẽ ảnh TRƯỚC, giữ nguyên nhãn.` : "Kéo thả, dán hoặc chọn ảnh chai, bàn chải, vỏ chanh… ChatGPT vẽ đúng vật đó, giữ nguyên nhãn.";
}
$("#ds-vat").addEventListener("click", e => {
  const b = e.target.closest("[data-bo-vat]"); if (!b) return;
  const [x] = S.vat.splice(+b.dataset.boVat, 1); URL.revokeObjectURL(x.url); veVat(); if (S.tq) veKenh();
});
$("#nut-them-vat").addEventListener("click", () => $("#chon-vat").click());
$("#chon-vat").addEventListener("change", e => { themVat([...e.target.files]); e.target.value = ""; });
const coTep = e => [...(e.dataTransfer?.types || [])].includes("Files");
$("#o-tha").addEventListener("dragover", e => { if (!coTep(e)) return; e.preventDefault(); $("#o-tha").classList.add("keo"); });
$("#o-tha").addEventListener("dragleave", e => { if (!$("#o-tha").contains(e.relatedTarget)) $("#o-tha").classList.remove("keo"); });
$("#o-tha").addEventListener("drop", e => { if (!coTep(e)) return; e.preventDefault(); $("#o-tha").classList.remove("keo"); themVat([...e.dataTransfer.files]); });
window.addEventListener("dragover", e => { if (coTep(e)) e.preventDefault(); });   // thả lệch ra ngoài ô: không mở ảnh thay trang app
window.addEventListener("drop", e => { if (coTep(e)) e.preventDefault(); });
$("#form-lam").addEventListener("paste", e => {
  const fs = [...(e.clipboardData?.files || [])].filter(f => f.type.startsWith("image/"));
  if (fs.length) { e.preventDefault(); themVat(fs); }
});

$("#nut-ca-ngay").addEventListener("click", async () => {
  const ss = (S.tq?.kenh || []).filter(k => k.san_sang).map(k => k.ma);
  if (!await hoi("Chạy cả ngày?", `1 video cho mỗi kênh sẵn sàng (${ss.join(", ") || "chưa có"}), mỗi kênh ngày trống gần nhất. Mỗi video khoảng 48 tín dụng Flow, khoảng 8–10 phút.`, "Chạy cả ngày")) return;
  try { const d = await api("/api/viec", { loai: "ngay" }); bao(`Đã xếp hàng: ${d.viec.tieu_de}`); S.viecTheLam = d.viec.id; napTongQuan(); }
  catch (err) { bao(err.message, true); }
});

async function xepKiem() {
  try { const d = await api("/api/viec", { loai: "kiem" }); bao(`Đã xếp hàng: ${d.viec.tieu_de}`); if (location.hash !== "#lam") location.hash = "#lam"; napTongQuan(); }
  catch (e) { bao(e.message, true); }
}

// nút "Chạy lại" (việc video bị dừng, ở trang Làm video, Lịch sử, Ý tưởng): cùng kênh + ngày + đề tài, làm tiếp từ bước còn thiếu
document.addEventListener("click", async e => {
  const b = e.target.closest("[data-chay-lai]");
  if (!b) return;
  b.disabled = true;
  try {
    const d = await api(`/api/viec/${encodeURIComponent(b.dataset.chayLai)}/chay-lai`, {});
    bao(`Đã xếp hàng lại: ${d.viec.tieu_de}. Phần đã làm xong được giữ, máy làm tiếp từ bước còn thiếu.`);
    S.viecTheLam = d.viec.id; napTongQuan();
    if (S.yt) { S.ytKhoa = ""; napYTuong(); }
  } catch (err) { bao(err.message, true); b.disabled = false; }
});

// ---------------------------------------------------------------- khối việc (Làm video + Lịch sử)
function trangThaiBuoc(v, j) {
  const ds = v.buoc_ds || [], i = ds.indexOf(v.buoc);
  if (v.trang_thai === "xong") return "xong";
  if (j < i) return "xong";
  if (j === i) return v.trang_thai === "dang_chay" ? "dang" : (["loi", "dung", "da_dung", "bi_ngat"].includes(v.trang_thai) ? "hong" : "dang");
  return "";
}
function veBuoc(v) {
  const ds = v.buoc_ds || [];
  if (!ds.length) return "";
  const tt = ds.map((_, j) => trangThaiBuoc(v, j));
  const moc = v.moc_buoc || {};
  const icon = { xong: ic("check"), dang: ic("quay"), hong: ic("canh-bao") };
  const tg = ds.map((b, j) => {
    const bd = moc[b];
    if (!bd || !tt[j]) return { bd: "", kt: "" };
    const sau = ds.slice(j + 1).map(x => moc[x]).find(Boolean);
    return { bd, kt: sau || (tt[j] === "dang" ? "" : (v.ket_thuc || "")) };
  });
  return `<div class="tien-do" aria-hidden="true">${tt.map((t, j) => `<div class="vach ${t}"${t === "dang" && tg[j].bd ? ` data-bd="${esc(tg[j].bd)}" data-du="${DU_KIEN[ds[j]] || 120}"` : ""}><i${t === "dang" && tg[j].bd ? ` style="width:${phanTram(tg[j].bd, DU_KIEN[ds[j]] || 120)}%"` : ""}></i></div>`).join("")}</div>
    <div class="ten-buoc">${ds.map((b, j) => `<span class="${tt[j]}"><i>${icon[tt[j]] || ""}${esc(v.ten_buoc?.[b] || b)}</i><em class="so tg-buoc"${tg[j].bd ? ` data-bd="${esc(tg[j].bd)}" data-kt="${esc(tg[j].kt)}"` : ""}>${tg[j].bd ? thoiLuong(tg[j].bd, tg[j].kt || null) : (tt[j] ? "–" : "")}</em></span>`).join("")}</div>`;
}
const phanTram = (bd, du) => Math.min(95, Math.max(4, (Date.now() - new Date(bd)) / 10 / du));
const kieuSk = e => (e.kieu === "chu" && (/^\s*[{\[]/.test(e.chu) || e.chu.includes('{"') || e.chu.length > 160)) ? "phu" : e.kieu;
const dongSuKien = e => `<div class="sk ${esc(kieuSk(e))}"${e.chi_tiet ? ` title="${esc(e.chi_tiet)}"` : ""}><span class="gio">${gio(e.t)}</span><span class="chu">${esc(e.chu)}</span></div>`;

function veKetQua(v) {
  if (v.video) return `<div class="ket-qua">
      <video src="${esc(v.video)}" poster="${esc(v.video.replace(/final\.mp4$/, "bia.jpg"))}" controls preload="metadata" playsinline></video>
      <div><h3>Video xong</h3><p>Nghe lại giọng, xem checklist rồi đăng.</p>
        <a class="nut nut-phu" href="#kho">Mở trong Kho video</a></div></div>`;
  if (v.kiem && v.kiem.length && !["cho", "dang_chay"].includes(v.trang_thai)) return `<div class="tom-kiem">${v.kiem.map(m => vien(loaiKiem(m.kq), `${m.ten}: ${m.kq === "ĐẠT" ? "đạt" : m.kq === "CẢNH BÁO" ? "cảnh báo" : "không đạt"}`)).join("")}</div>`;
  const nutLai = v.loai === "video" ? `<button type="button" class="nut nut-phu nut-nho" data-chay-lai="${esc(v.id)}">Chạy lại</button>` : "";
  if (["dung", "loi", "bi_ngat"].includes(v.trang_thai)) return `<div class="bao-loi">${ic("canh-bao")}<span>${esc(v.ket_luan_chu || (v.trang_thai === "bi_ngat" ? "App tắt giữa chừng nên việc này bị ngắt." : "Việc dừng giữa chừng. Mở chi tiết để xem nhật ký."))}</span>${nutLai}</div>`;
  if (v.trang_thai === "da_dung" && nutLai) return `<div class="bao-loi xam">${ic("dung")}<span>Anh đã dừng việc này.</span>${nutLai}</div>`;
  return "";
}

function veKhungViec(hop, v, ds, laMoi) {
  const chay = ["dang_chay", "cho"].includes(v.trang_thai);
  if (laMoi || !hop.querySelector(".nhat-ky")) {
    hop.innerHTML = `
      <div class="dau-viec">
        <div><h2>${esc(v.tieu_de)}</h2>
          <div class="meta-viec"><span class="o-tt">${vien(VIEN_TT[v.trang_thai] || "xam", v.trang_thai_chu)}</span>
            <span>${esc(TEN_NGUON[v.nguon] || v.nguon || "")} · ${ngayGio(v.tao_luc)}</span>
            <span>Đã chạy <span class="so dong-ho" data-bd="${esc(v.bat_dau || "")}" data-kt="${esc(v.ket_thuc || "")}">${thoiLuong(v.bat_dau, v.ket_thuc)}</span></span>
            <span class="o-td so">${esc(chuTinDung(v))}</span></div></div>
        <div class="hanh-dong-viec"><button type="button" class="nut nut-huy nut-nho nut-dung" aria-label="Dừng việc" ${chay ? "" : "hidden"}>${ic("dung")}<span class="chu-nut">Dừng</span></button></div>
      </div>
      <div class="o-buoc">${veBuoc(v)}</div>
      <div class="thanh-nk"><b>Nhật ký</b><button type="button" class="nut nut-chu nut-nho nut-nk"></button></div>
      <div class="nhat-ky ${chay ? "" : "gon"}" role="log"></div>
      <div class="o-ket-qua">${veKetQua(v)}</div>`;
    hop.querySelector(".nut-dung").onclick = async () => {
      if (!await hoi("Dừng việc này?", "Nếu Flow đã nhận lệnh thì tín dụng đã tính, video đang render vẫn nằm trong dự án Flow.", "Dừng", true)) return;
      try { await api(`/api/viec/${v.id}/dung`, {}); bao("Đang dừng…"); } catch (err) { bao(err.message, true); }
    };
    const nk0 = hop.querySelector(".nhat-ky");
    hop.querySelector(".nut-nk").onclick = () => { nk0.classList.toggle("day-du"); nhanNutNk(hop); if (nk0.classList.contains("day-du")) nk0.scrollTop = nk0.scrollHeight; };
    nk0.addEventListener("scroll", () => nk0.classList.toggle("cuon", nk0.scrollTop > 4), { passive: true });
    nhanNutNk(hop);
  } else {
    hop.querySelector(".o-tt").innerHTML = vien(VIEN_TT[v.trang_thai] || "xam", v.trang_thai_chu);
    hop.querySelector(".o-td").textContent = chuTinDung(v);
    const nkc = hop.querySelector(".nhat-ky");
    if (!chay && !nkc.classList.contains("gon")) { nkc.classList.add("gon"); nhanNutNk(hop); }
    hop.querySelector(".nut-dung").hidden = !chay;
    hop.querySelector(".o-buoc").innerHTML = veBuoc(v);
    const dh = hop.querySelector(".dong-ho"); dh.dataset.bd = v.bat_dau || ""; dh.dataset.kt = v.ket_thuc || "";
    const kq = hop.querySelector(".o-ket-qua"), khoa = `${v.trang_thai}${v.video || ""}`;
    if (kq.dataset.k !== khoa) { kq.innerHTML = veKetQua(v); kq.dataset.k = khoa; }
  }
  const nk = hop.querySelector(".nhat-ky");
  if (ds && ds.length) {
    nk.querySelector(".nk-rong")?.remove();
    const gan = nk.scrollHeight - nk.scrollTop - nk.clientHeight < 60;
    nk.insertAdjacentHTML("beforeend", ds.map(dongSuKien).join(""));
    if (gan || laMoi) nk.scrollTop = nk.scrollHeight;
  } else if (!nk.children.length) {
    nk.innerHTML = `<div class="nk-rong">Chưa có dòng nào. Việc đang chờ tới lượt.</div>`;
  }
}

function nhanNutNk(hop) {
  const nk = hop.querySelector(".nhat-ky"), b = hop.querySelector(".nut-nk");
  b.textContent = nk.classList.contains("day-du") ? (nk.classList.contains("gon") ? "Thu gọn" : "Ẩn chi tiết") : (nk.classList.contains("gon") ? "Xem toàn bộ nhật ký" : "Hiện chi tiết");
}

async function napSuKien(khoa, id) {
  const st = S.nk[khoa] || (S.nk[khoa] = { tong: 0 });
  const d = await api(`/api/viec/${id}?tu=${st.tong}`);
  st.tong = d.tong; st.chay = ["dang_chay", "cho"].includes(d.viec.trang_thai);
  return d;
}

let dangNapLam = false;
async function veViecTrangLam() {
  if (dangNapLam) return;
  const tq = S.tq, kc = S.kenhChon;
  const cua = x => !!x && (x.tham_so || {}).kenh === kc;   // 26/11: bấm kênh nào xem tiến độ kênh đó
  const v = (cua(tq.dang_chay) && tq.dang_chay) || (S.viecTheLam && tq.hang_doi.find(x => x.id === S.viecTheLam && cua(x)))
    || tq.hang_doi.find(cua) || (tq.viec_theo_kenh || {})[kc] || (!kc ? tq.dang_chay || tq.viec_gan_nhat : null);
  const tm = $("#tt-may"), dk = tq.dang_chay && !cua(tq.dang_chay) ? tq.dang_chay : null;
  tm.hidden = !dk;
  if (dk) {
    const kk = (dk.tham_so || {}).kenh;
    tm.innerHTML = `${ic("quay", "ic quay")}<span>Máy đang chạy: ${esc(dk.tieu_de)}.</span>${kk ? `<button type="button" data-xem-kenh="${esc(kk)}">Xem kênh ${esc(kk)}</button>` : ""}`;
  }
  const hd = tq.hang_doi.filter(x => !v || x.id !== v.id);
  $("#khoi-hang-doi").hidden = !hd.length;
  $("#ds-hang-doi").innerHTML = hd.map(x => `<li class="dong"><span>${esc(x.tieu_de)}</span>${vien("xam", "Chờ")}</li>`).join("");
  $(".hai-cot").classList.toggle("co-viec", !!tq.dang_chay);
  const hop = $("#khoi-viec");
  if (!v) {
    hop.dataset.id = "";
    const k = (tq.kenh || []).find(x => x.ma === kc);
    hop.innerHTML = k && !k.san_sang
      ? `<div class="trong">${ic("nhan-vat")}<h2>Kênh ${esc(kc)} chưa có video</h2><p>Kênh chưa sẵn sàng: ${esc(k.ly_do.join(", "))}.</p><a class="nut nut-phu" href="#nhan-vat" style="margin-top:14px">Tạo nhân vật cho kênh ${esc(kc)}</a></div>`
      : `<div class="trong">${ic("lam")}<h2>Kênh ${esc(kc || "")} chưa có việc nào</h2><p>Bấm Làm video ở khung bên phải. Em làm từ kịch bản tới video hoàn chỉnh, khoảng 8–10 phút.</p></div>`;
    return;
  }
  const laMoi = hop.dataset.id !== v.id;
  if (laMoi) { hop.dataset.id = v.id; S.nk["lam-" + v.id] = { tong: 0 }; }
  dangNapLam = true;
  try { const d = await napSuKien("lam-" + v.id, v.id); veKhungViec(hop, d.viec, d.su_kien, laMoi); } catch { /* lần sau */ }
  dangNapLam = false;
}
setInterval(() => { if (S.tq?.dang_chay && !$("#trang-lam").hidden) veViecTrangLam(); }, 1500);
document.addEventListener("click", e => {   // "Xem kênh K2" ở dòng báo máy đang chạy kênh khác
  const b = e.target.closest("[data-xem-kenh]");
  if (!b) return;
  S.kenhChon = b.dataset.xemKenh; S.ngayTay = false; veKenh(); veViecTrangLam();
});
setInterval(() => {
  $$(".dong-ho, .tg-buoc").forEach(e => { if (e.dataset.bd && (!e.dataset.kt || e.classList.contains("dong-ho"))) e.textContent = thoiLuong(e.dataset.bd, e.dataset.kt || null); });
  $$(".vach.dang[data-bd] i").forEach(i => { const d = i.parentElement.dataset; i.style.width = phanTram(d.bd, +d.du) + "%"; });
}, 1000);

// ---------------------------------------------------------------- kho video
async function napVideo() {
  if (!S.video) veKho();
  try { S.video = (await api("/api/video")).video; } catch (e) { bao(e.message, true); return; }
  veKho();
}
function veKho() {
  const loc = $("#loc-kho"), luoi = $("#luoi-video");
  if (!S.video) {
    luoi.innerHTML = Array.from({ length: 8 }, () => `<div class="o-video" aria-hidden="true"><div class="anh xuong"></div><div class="td xuong" style="height:14px;margin-top:12px;width:80%"></div></div>`).join("");
    return;
  }
  const dem = k => S.video.filter(v => k === "tat-ca" || v.trang_thai === k || (k === "dang_lam" && v.trang_thai === "loi")).length;
  const muc = [["tat-ca", "Tất cả"], ["cho_dang", "Chờ đăng"], ["da_dang", "Đã đăng"], ["dang_lam", "Đang làm"]];
  loc.innerHTML = muc.map(([k, t]) => `<button type="button" role="tab" aria-selected="${S.loc === k}" data-loc="${k}">${t}<span>${dem(k)}</span></button>`).join("");
  const ds = S.video.filter(v => S.loc === "tat-ca" || v.trang_thai === S.loc || (S.loc === "dang_lam" && v.trang_thai === "loi"));
  if (!ds.length) {
    const goi = { cho_dang: "Không có video nào chờ đăng.", da_dang: "Chưa đánh dấu video nào là đã đăng. Đăng xong, mở video và dán link Reel.", dang_lam: "Không có video nào đang làm dở." }[S.loc] || "Chưa có video. Sang Làm video để làm video đầu tiên.";
    luoi.innerHTML = `<div class="trong" style="grid-column:1/-1">${ic("kho")}<h2>Trống</h2><p>${esc(goi)}</p></div>`;
    return;
  }
  luoi.innerHTML = ds.map(v => {
    const [lv, cv] = VIEN_VIDEO[v.trang_thai] || ["xam", v.trang_thai];
    return `<button type="button" class="o-video" data-ma="${esc(v.ma)}" aria-label="${esc(tieuDe(v.tieu_de))}">
      <div class="anh">${v.bia ? `<img src="${esc(v.bia)}" alt="" loading="lazy">` : ""}${v.thoi_luong ? `<span class="thoi-luong">${Math.round(v.thoi_luong)} giây</span>` : ""}</div>
      <div class="td">${esc(tieuDe(v.tieu_de))}</div>
      <div class="meta">${v.trang_thai === "da_dang" ? (chuView(v) ? `<span class="view">${esc(chuView(v))}</span>` : `<span class="view chua">Chưa có view</span>`) : vien(lv, cv)}<span>${esc(v.kenh)} · ${ngayNgan(v.ngay_dang)} ${esc(v.gio_dang)}</span></div>
    </button>`;
  }).join("");
}
$("#loc-kho").addEventListener("click", e => { const b = e.target.closest("[data-loc]"); if (b) { S.loc = b.dataset.loc; veKho(); } });
$("#luoi-video").addEventListener("click", e => { const b = e.target.closest(".o-video[data-ma]"); if (b) moVideo(S.video.find(v => v.ma === b.dataset.ma)); });

const khoiChu = (nhan, chu) => chu ? `<div class="khoi-chu"><div class="dau"><b>${esc(nhan)}</b><button type="button" class="nut nut-phu nut-nho nut-chep">${ic("copy")}Chép</button></div><pre>${esc(chu)}</pre></div>` : "";
function moVideo(v) {
  if (!v) return;
  const hop = $("#hop-video");
  const chua = v.checklist.filter(c => !c.xong).length;
  $("#noi-hop").innerHTML = `
    <div class="noi-hop">
      <div class="ben-video">${v.final ? `<video src="${esc(v.final)}"${v.bia ? ` poster="${esc(v.bia)}"` : ""} controls autoplay playsinline></video>` : `<div class="trong" style="color:#aaa">Chưa có video</div>`}</div>
      <div class="ben-chu">
        <div class="dau-hop"><h2 id="hop-td">${esc(tieuDe(v.tieu_de))}</h2><button type="button" class="dong-x" aria-label="Đóng" autofocus>${ic("x")}</button></div>
        ${v.caption || v.ghim ? `<h3 class="td-nhom">Đăng bài</h3><div class="nhom">${khoiChu("Caption", v.caption)}${khoiChu("Comment ghim", v.ghim)}${khoiChu("Chữ CapCut", v.capcut)}${v.dich_vi ? khoiChu("Bản dịch tiếng Việt", v.dich_vi) : ""}</div>` : ""}
        ${(v.prompt_ds || []).some(x => x[1]) ? `<h3 class="td-nhom">Prompt</h3><div class="nhom">${v.prompt_ds.map(x => khoiChu(x[0], x[1])).join("")}</div>` : ""}
        ${v.checklist.length ? `<h3 class="td-nhom">Checklist trước khi đăng${chua ? ` · ${chua} việc của anh` : ""}</h3>
          <ul class="nhom checklist">${v.checklist.map(c => `<li class="${c.xong ? "xong" : "chua"}">${ic(c.xong ? "check" : "canh-bao")}<span>${esc(c.chu.replace(/\*\*/g, "").replace(/\*(.*?)\*/g, "$1"))}</span></li>`).join("")}</ul>` : ""}
        ${v.trang_thai !== "da_dang" && v.final ? `<h3 class="td-nhom">Đã đăng lên Facebook?</h3>
          <div class="nhom"><form class="dang-form"><input type="url" class="o-link" placeholder="Dán link Reel: https://www.facebook.com/reel/…" aria-label="Link Reel" required><button class="nut nut-chinh nut-nho">Đánh dấu đã đăng</button></form></div>
          <p class="chu-nhom">Vòng học sẽ theo dõi view 24 giờ, 72 giờ và 7 ngày của Reel này.</p>` : ""}
        <h3 class="td-nhom">Thông tin</h3>
        <dl class="nhom">
          <div><dt>Kênh</dt><dd>${esc(v.kenh)} · ${esc(v.ten_kenh.replace(/\s*\(.*?\)\s*/g, " ").trim())}${v.facebook_url ? ` · <a href="${esc(v.facebook_url)}" target="_blank" rel="noopener">Mở kênh</a>` : ""}</dd></div>
          <div><dt>Giờ đăng gợi ý</dt><dd class="so">${ngayNgan(v.ngay_dang)} · ${esc(v.gio_dang || "?")}</dd></div>
          <div><dt>Trạng thái</dt><dd>${vien(...(VIEN_VIDEO[v.trang_thai] || ["xam", v.trang_thai]))}</dd></div>
          ${v.thoi_luong ? `<div><dt>Thời lượng</dt><dd class="so">${esc(v.thoi_luong)} giây</dd></div>` : ""}
          ${v.tin_dung ? `<div><dt>Tín dụng Flow</dt><dd class="so">${esc(v.tin_dung)}</dd></div>` : ""}
          ${v.reel_id ? `<div><dt>Reel</dt><dd><a href="https://www.facebook.com/reel/${esc(v.reel_id)}/" target="_blank" rel="noopener">Mở trên Facebook</a></dd></div>` : ""}
          ${v.trang_thai === "da_dang" ? `<div><dt>View</dt><dd class="so">${esc(chuView(v) || "Chưa có số liệu")}</dd></div>` : ""}
        </dl>
        ${v.truoc && v.sau ? `<h3 class="td-nhom">Ảnh trước và sau</h3><div class="nhom anh-doi"><figure><img src="${esc(v.truoc)}" alt="Ảnh trước"><figcaption>Trước</figcaption></figure><figure><img src="${esc(v.sau)}" alt="Ảnh sau"><figcaption>Sau</figcaption></figure></div>` : ""}
      </div>
    </div>`;
  $(".dong-x", hop).onclick = () => hop.close();
  $$(".nut-chep", hop).forEach(b => b.onclick = async () => {
    try { await navigator.clipboard.writeText(b.closest(".khoi-chu").querySelector("pre").textContent); bao("Đã chép"); }
    catch { bao("Không chép được. Anh bôi đen rồi bấm Cmd+C.", true); }
  });
  const f = $(".dang-form", hop);
  if (f) f.onsubmit = async ev => {
    ev.preventDefault();
    try {
      const d = await api(`/api/video/${encodeURIComponent(v.ma)}/da-dang`, { link: $(".o-link", hop).value });
      bao(`Đã ghi Reel ${d.reel_id}`); hop.close(); napVideo(); napTongQuan();
    } catch (err) { bao(err.message, true); }
  };
  hop.showModal();
  $(".ben-chu", hop).scrollTop = 0; $(".noi-hop", hop).scrollTop = 0;
}
$("#hop-video").addEventListener("close", () => $("#hop-video video")?.pause());
$("#hop-video").addEventListener("click", e => { if (e.target.id === "hop-video") e.target.close(); });

// ---------------------------------------------------------------- ý tưởng từ kênh mẫu
async function napYTuong() {
  try { S.yt = await api("/api/y-tuong"); } catch { return; }
  veYTuong();
}
function theY(y) {
  const ngay = y.ngay_goc ? `${String(y.ngay_goc).slice(6, 8)}/${String(y.ngay_goc).slice(4, 6)}` : "";
  const cungGoc = y.trang_thai === "moi" && S.ytLoc === "da_duyet";
  const nut = y.trang_thai === "moi"
    ? `${cungGoc ? `<span class="y-ngay">Cùng video gốc với bài đã làm, chưa làm</span>` : ""}<button type="button" class="nut ${cungGoc ? "nut-phu" : "nut-chinh"} nut-nho" data-duyet="${esc(y.id)}">Duyệt và làm</button><button type="button" class="nut nut-phu nut-nho" data-bo="${esc(y.id)}">Bỏ qua</button>`
    : y.trang_thai === "bo_qua"
      ? `<button type="button" class="nut nut-chu nut-nho" data-dua-lai="${esc(y.id)}">Đưa lại</button>`
      : `${vien(VIEN_TT[y.viec?.trang_thai] || "xam", y.viec ? y.viec.trang_thai_chu : "Đã duyệt")}<span class="y-ngay">${esc(y.kenh || "")} · đăng ${ngayNgan(y.ngay_dang)}</span>${y.viec?.video ? `<a class="nut nut-chu nut-nho" href="#kho">Xem video</a>` : ""}${["dung", "loi", "bi_ngat", "da_dung"].includes(y.viec?.trang_thai) ? `<button type="button" class="nut nut-phu nut-nho" data-chay-lai="${esc(y.viec_id)}">Chạy lại</button>` : ""}`;
  return `<article class="y${cungGoc ? " y-cung-goc" : ""}">
    <a class="y-anh" href="${esc(y.url)}" target="_blank" rel="noopener" aria-label="Xem reel gốc trên Facebook"><img src="${esc(y.bia)}" alt="" loading="lazy"><span>${esc(soGon(y.views))}</span></a>
    <div class="y-noi">
      <h3>${esc(y.de_tai)}</h3>
      <p class="y-meta">Từ bài ${esc(soGon(y.views))} view · ${esc(y.kenh_mau || "")}${ngay ? " · " + ngay : ""}</p>
      ${y.vat_dung ? `<p class="y-vat"><b>Vật dụng:</b> ${esc(y.vat_dung)}</p>` : ""}
      ${y.vi_sao ? `<p class="y-phu">${esc(y.vi_sao)}</p>` : ""}
      ${y.an_toan ? `<p class="y-an-toan">${ic("canh-bao")}<span>${esc(y.an_toan)}</span></p>` : ""}
      ${y.meo_goc ? `<details class="y-goc"><summary>Mẹo gốc và khung hình</summary><p>${esc(y.meo_goc)}</p><img src="${esc(y.khung)}" alt="8 khung hình của video gốc" loading="lazy"></details>` : ""}
      <div class="y-nut">${nut}</div>
    </div>
  </article>`;
}
function veYTuong() {
  const d = S.yt;
  if (!d) return;
  const q = d.quet, dang = !!q && ["cho", "dang_chay"].includes(q.trang_thai);
  const nq = $("#nut-quet");
  nq.disabled = dang;
  nq.innerHTML = dang ? `${ic("quay", "ic quay")}Đang quét…` : "Quét kênh";
  const ng = soGon(d.cai_dat?.nguong_view || 1e6);
  let tt = dang ? `Đang quét: ${q.ten_buoc?.[q.buoc] || "chuẩn bị"} · ${thoiLuong(q.bat_dau, null)}. Ý tưởng hiện dần ở dưới trong lúc quét.`
    : q ? `Quét lần cuối ${ngayGio(q.ket_thuc || q.tao_luc)}${q.ket_luan_chu ? " · " + q.ket_luan_chu : ""}.` : "Chưa quét lần nào.";
  tt += ` Đang lấy video từ ${ng} view (đổi ở Cài đặt → Quét ý tưởng).`;
  if (d.con_chua_xem && !dang) tt += ` Còn ${d.con_chua_xem} video chưa xem: bấm Quét kênh, khoảng ${phutQuet(d.con_chua_xem, d.cai_dat)} phút.`;
  $("#tt-quet").textContent = tt;
  $("#khoi-kenh-yt").hidden = d.kenh.length < 2;
  if (d.kenh.length >= 2 && $("#yt-kenh").options.length !== d.kenh.length) $("#yt-kenh").innerHTML = d.kenh.map(k => `<option value="${esc(k.ma)}">${esc(k.ma)} · ${esc(k.ten.replace(/\s*\(.*?\)\s*/g, " ").trim())}</option>`).join("");
  // 26/11: duyệt 1 ý tưởng thì các ý tưởng cùng video gốc rời mục Mới, nằm dưới bài đã duyệt (cùng ảnh bìa, dễ tưởng bài đã làm còn đó)
  const reelDuyet = new Set(d.y_tuong.filter(y => y.trang_thai === "da_duyet").map(y => y.reel_id));
  const nhom = y => y.trang_thai === "moi" && reelDuyet.has(y.reel_id) ? "da_duyet" : y.trang_thai;
  const dem = t => d.y_tuong.filter(y => nhom(y) === t).length;
  $("#loc-yt").innerHTML = [["moi", "Mới"], ["da_duyet", "Đã duyệt"], ["bo_qua", "Bỏ qua"]].map(([k, t]) => `<button type="button" role="tab" aria-selected="${S.ytLoc === k}" data-loc="${k}">${t}<span>${dem(k)}</span></button>`).join("");
  let ds = d.y_tuong.filter(y => nhom(y) === S.ytLoc);
  if (S.ytLoc === "da_duyet") {   // mỗi bài đã duyệt, kèm các ý tưởng cùng video gốc chưa làm ngay bên dưới
    const da = ds.filter(y => y.trang_thai === "da_duyet").sort((a, b) => String(b.duyet_luc || "").localeCompare(String(a.duyet_luc || "")));
    const them = ds.filter(y => y.trang_thai === "moi");
    ds = da.flatMap(y => [y, ...them.filter(x => x.reel_id === y.reel_id && !da.slice(0, da.indexOf(y)).some(z => z.reel_id === y.reel_id))]);
  }
  const khoa = S.ytLoc + "|" + ds.map(y => y.id + (y.viec?.trang_thai || "") + (y.viec?.video || "")).join(",");
  if (khoa === S.ytKhoa) return;
  S.ytKhoa = khoa;
  if (!ds.length) {
    const goi = { moi: ["Chưa có ý tưởng mới", "Bấm Quét kênh: Claude xem các video nhiều view của kênh mẫu (ngưỡng đặt ở Cài đặt) và đề xuất mẹo tương tự."],
      da_duyet: ["Chưa duyệt ý tưởng nào", "Duyệt ở mục Mới: app xếp video vào ngày trống kế tiếp và làm luôn."],
      bo_qua: ["Không có ý tưởng bị bỏ qua", ""] }[S.ytLoc];
    $("#ds-y").innerHTML = `<div class="trong">${ic("y-tuong")}<h2>${goi[0]}</h2>${goi[1] ? `<p>${goi[1]}</p>` : ""}</div>`;
    return;
  }
  $("#ds-y").innerHTML = ds.map(theY).join("");
}
$("#ds-y").addEventListener("click", async e => {
  const b = e.target.closest("[data-duyet],[data-bo],[data-dua-lai]");
  if (!b) return;
  const id = b.dataset.duyet || b.dataset.bo || b.dataset.duaLai;
  const y = S.yt?.y_tuong.find(x => x.id === id);
  if (!y) return;
  try {
    if (b.dataset.duyet) {
      const kenh = $("#khoi-kenh-yt").hidden ? S.yt.kenh[0]?.ma : $("#yt-kenh").value;
      const k = S.yt.kenh.find(x => x.ma === kenh);
      if (!k) return bao("Chưa có kênh nào sẵn sàng: chốt host và tạo dự án Flow trước.", true);
      if (!await hoi("Làm video này?", `${y.de_tai}\n\nKênh ${k.ma} · đăng ${ngayNgan(k.ngay_moi)} · khoảng 8 phút · 48 tín dụng Flow.`, "Duyệt và làm")) return;
      b.disabled = true;
      const d = await api(`/api/y-tuong/${id}/duyet`, { kenh });
      bao(`Đã xếp hàng: ${d.viec.tieu_de}`);
      napTongQuan();
    } else {
      await api(`/api/y-tuong/${id}/${b.dataset.bo ? "bo-qua" : "dua-lai"}`, {});
    }
    S.ytKhoa = "";
    await napYTuong();
  } catch (err) { bao(err.message, true); b.disabled = false; }
});
$("#loc-yt").addEventListener("click", e => { const b = e.target.closest("[data-loc]"); if (b) { S.ytLoc = b.dataset.loc; S.ytKhoa = ""; veYTuong(); } });
$("#nut-quet").addEventListener("click", async () => {
  try { await api("/api/viec", { loai: "quet" }); bao("Đang quét kênh mẫu. Ý tưởng hiện dần ở trang này."); await napYTuong(); napTongQuan(); }
  catch (err) { bao(err.message, true); }
});
setInterval(() => { if (!$("#trang-y-tuong").hidden) napYTuong(); }, 4000);

// ước thời gian quét: ~4 giây/video (tải 4 luồng + Claude 4 lô song song) + 1 phút quét Facebook
const phutQuet = (con, c) => { const n = c && +c.so_moi_lan ? Math.min(+c.so_moi_lan, con) : con; return Math.max(1, Math.round(1 + n * 4 / 60)); };
function veCaiQuet(d) {
  const c = d.cai_dat || {}, s = $("#cd-nguong");
  if (document.activeElement !== s) s.innerHTML = d.dem_nguong.map(x => `<option value="${x.nguong}" ${x.nguong === +c.nguong_view ? "selected" : ""}>${soGon(x.nguong)} view trở lên · ${x.tong} video, ${x.chua_xem} chưa xem</option>`).join("");
  if (document.activeElement !== $("#cd-so")) $("#cd-so").value = String(c.so_moi_lan ?? 0);
  $("#cd-tu-quet").checked = !!c.tu_quet_sang;
  const x = d.dem_nguong.find(z => z.nguong === +c.nguong_view) || { chua_xem: d.con_chua_xem };
  $("#cd-uoc").textContent = x.chua_xem
    ? `Còn ${x.chua_xem} video từ ${soGon(c.nguong_view)} view chưa xem. Lần quét tới xem ${+c.so_moi_lan ? Math.min(+c.so_moi_lan, x.chua_xem) : "hết"}, khoảng ${phutQuet(x.chua_xem, c)} phút, chạy song song với làm video; ý tưởng hiện dần trong lúc quét. Video đã xem rồi thì không xem lại.`
    : `Đã xem hết video từ ${soGon(c.nguong_view)} view. Hạ ngưỡng để có thêm ý tưởng, hoặc chờ kênh mẫu đăng video mới.`;
}
async function luuCaiQuet(than, chu) {
  try { await api("/api/y-tuong/cai-dat", than); bao(chu); napKenhMau(); if (S.yt) { S.ytKhoa = ""; napYTuong(); } }
  catch (err) { bao(err.message, true); napKenhMau(); }
}
$("#cd-nguong").addEventListener("change", e => luuCaiQuet({ nguong_view: +e.target.value }, `Lấy video từ ${soGon(+e.target.value)} view trở lên`));
$("#cd-so").addEventListener("change", e => luuCaiQuet({ so_moi_lan: +e.target.value }, +e.target.value ? `Mỗi lần quét xem ${e.target.value} video` : "Mỗi lần quét xem hết video đạt ngưỡng"));
$("#cd-tu-quet").addEventListener("change", e => luuCaiQuet({ tu_quet_sang: e.target.checked }, e.target.checked ? "Tự quét mỗi sáng: bật" : "Tự quét mỗi sáng: tắt"));

async function napKenhMau() {
  let d;
  try { d = await api("/api/y-tuong"); } catch { return; }
  veCaiQuet(d);
  $("#ds-kenh-mau").innerHTML = d.kenh_mau.length ? d.kenh_mau.map(k => `<div class="dong">
      <span><b>${esc(k.ten)}</b><small>${k.so_reel ? `${k.so_reel} Reels · ${k.so_trieu} bài triệu view · Claude đã xem ${k.da_xem}` : "Chưa quét"} · <a href="${esc(k.link)}" target="_blank" rel="noopener">Mở trang</a></small></span>
      <button type="button" class="nut nut-huy nut-nho" data-xoa-km="${esc(k.id)}" data-ten="${esc(k.ten)}">Xoá</button></div>`).join("")
    : `<div class="dong"><span>Chưa có kênh mẫu nào</span></div>`;
}
$("#ds-kenh-mau").addEventListener("click", async e => {
  const b = e.target.closest("[data-xoa-km]");
  if (!b) return;
  if (!await hoi("Xoá kênh mẫu?", `${b.dataset.ten}: app thôi quét kênh này. Ý tưởng đã có vẫn giữ.`, "Xoá", true)) return;
  try { await api(`/api/kenh-mau/${encodeURIComponent(b.dataset.xoaKm)}/xoa`, {}); bao("Đã xoá kênh mẫu"); napKenhMau(); }
  catch (err) { bao(err.message, true); }
});
$("#form-kenh-mau").addEventListener("submit", async e => {
  e.preventDefault();
  try { await api("/api/kenh-mau", { link: $("#o-kenh-mau").value }); $("#o-kenh-mau").value = ""; bao("Đã thêm kênh mẫu. Lần quét tới sẽ quét cả kênh này."); napKenhMau(); }
  catch (err) { bao(err.message, true); }
});

// ---------------------------------------------------------------- lịch sử
async function napLichSu() {
  let ds;
  try { ds = (await api("/api/viec")).viec; } catch (e) { bao(e.message, true); return; }
  const than = $("#bang-viec tbody");
  than.innerHTML = ds.length ? ds.map(v => `
    <tr tabindex="0" data-id="${esc(v.id)}" class="${v.id === S.viecChon ? "chon" : ""}">
      <td class="so">${ngayGio(v.tao_luc)}</td>
      <td class="td-viec">${esc(v.tieu_de)}</td>
      <td class="phu">${esc(TEN_NGUON[v.nguon] || v.nguon || "")}</td>
      <td>${vien(VIEN_TT[v.trang_thai] || "xam", v.trang_thai_chu)}</td>
      <td class="phai so">${v.tin_dung ? esc(v.tin_dung) : (["video", "ngay"].includes(v.loai) && ["cho", "dang_chay"].includes(v.trang_thai) ? "≈48" : "–")}</td>
      <td class="phai so">${thoiLuong(v.bat_dau, v.ket_thuc)}</td>
    </tr>`).join("") : `<tr><td colspan="6"><div class="trong">${ic("lich-su")}<h2>Chưa chạy việc nào</h2><p>Việc bấm tay hoặc chạy theo lịch sẽ hiện ở đây kèm nhật ký.</p></div></td></tr>`;
}
async function chonViec(id) {
  S.viecChon = id; S.nk["ls-" + id] = undefined;
  $$("#bang-viec tbody tr").forEach(r => r.classList.toggle("chon", r.dataset.id === id));
  await veChiTietViec(true);
  $("#chi-tiet-viec").scrollIntoView({ behavior: "smooth", block: "start" });
}
$("#bang-viec").addEventListener("click", e => { const r = e.target.closest("tr[data-id]"); if (r) chonViec(r.dataset.id); });
$("#bang-viec").addEventListener("keydown", e => { const r = e.target.closest("tr[data-id]"); if (r && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); chonViec(r.dataset.id); } });
async function veChiTietViec(laMoi) {
  if (!S.viecChon) return;
  try {
    const d = await napSuKien("ls-" + S.viecChon, S.viecChon);
    $("#chi-tiet-viec").hidden = false;
    veKhungViec($("#chi-tiet-viec"), d.viec, d.su_kien, laMoi);
  } catch (e) { bao(e.message, true); }
}
setInterval(() => { if (!$("#trang-lich-su").hidden && S.viecChon && S.nk["ls-" + S.viecChon]?.chay) veChiTietViec(false); }, 2000);
setInterval(() => { if (!$("#trang-lich-su").hidden) napLichSu(); }, 8000);

// ---------------------------------------------------------------- cài đặt
function veCaiDat() {
  const tq = S.tq;
  if (!tq) return;
  if (!S.caiDatNap) { $("#lich-bat").checked = tq.lich.bat; $("#lich-gio").value = tq.lich.gio && tq.lich.gio !== "?" ? tq.lich.gio : "06:30"; S.caiDatNap = true; }
  const c = tq.chrome || {};
  $$(".dong-chon").forEach(b => { const ch = c.chay && b.dataset.cheDo === c.che_do; b.classList.toggle("chon", ch); b.setAttribute("aria-pressed", ch); });
  $("#chrome-chu").textContent = c.chay ? `Đang chạy chế độ ${TEN_CHE_DO[c.che_do] || c.che_do}. Mặc định trong config: ${TEN_CHE_DO[c.che_do_config] || c.che_do_config}.` : "Chrome agent đang tắt. App tự mở khi làm video.";
  const cg = tq.chatgpt_app || {};
  $("#cg-chu").textContent = !cg.chay ? "Đang tắt. App tự mở khi làm video." : cg.hien ? "Màn đăng nhập đang mở trong cửa sổ app." : cg.da_dang_nhap ? "Đã đăng nhập, chạy ngầm trong app." : "Chưa đăng nhập.";
  $("#cg-vien").innerHTML = !cg.chay ? vien("xam", "Tắt") : cg.da_dang_nhap ? vien("tot", "Đã đăng nhập") : cg.hien ? vien("nhan", "Đang đăng nhập") : vien("vua", "Chưa đăng nhập");
  const mf = (tq.kiem_gan_nhat?.muc || []).find(m => m.ten.startsWith("Flow"));
  $("#flow-chu").textContent = mf ? `${mf.ghi_chu} · kiểm ${ngayGio(tq.kiem_gan_nhat.thoi_gian)}` : "Chưa kiểm.";
  $("#flow-vien").innerHTML = mf ? vien(loaiKiem(mf.kq), mf.kq === "ĐẠT" ? "Đã đăng nhập" : "Chưa đăng nhập") : vien("xam", "Chưa kiểm");
  const k = tq.kiem_gan_nhat;
  $("#ds-kiem").innerHTML = (k && k.muc ? k.muc.map(m => `<div class="dong"><span><b>${esc(m.ten)}</b><small>${esc(m.ghi_chu)}</small></span>${vien(loaiKiem(m.kq), m.kq === "ĐẠT" ? "Đạt" : m.kq === "CẢNH BÁO" ? "Cảnh báo" : "Không đạt")}</div>`).join("")
    : `<div class="dong"><span>Chưa kiểm lần nào</span></div>`) + `<button type="button" class="dong dong-nut" id="nut-kiem"><span>Kiểm tra lại</span>${ic("sang")}</button>`;
  $("#nut-kiem").onclick = xepKiem;
  $("#kiem-luc").textContent = k ? `Kiểm lúc ${ngayGio(k.thoi_gian)}.` : "";
  $("#tt-flow").innerHTML = `<div><dt>Mô hình</dt><dd>${esc(tq.flow.mo_hinh || "?")}</dd></div><div><dt>Giá trần mỗi cảnh</dt><dd class="so">${esc(tq.flow.gia_toi_da ?? "?")} tín dụng</dd></div><div><dt>Mỗi video</dt><dd>2 cảnh × 8 giây, khoảng 48 tín dụng</dd></div><div><dt>Tự đăng</dt><dd>${tq.tu_dang ? "Bật" : "Tắt, anh đăng tay"}</dd></div>`;
  const chuoiGoc = (tq.kenh || []).map(k => `${k.ma}${k.avatar}`).join("|");
  if ($("#ds-anh-goc").dataset.v !== chuoiGoc) {
    $("#ds-anh-goc").dataset.v = chuoiGoc;
    $("#ds-anh-goc").innerHTML = (tq.kenh || []).map(k => `
      <div class="dong dong-goc">
        ${k.avatar ? `<img class="anh-goc" src="${esc(k.avatar)}" alt="">` : `<span class="anh-goc">${esc(k.ma)}</span>`}
        <span><b>${esc(k.ma)} · ${esc(k.ten.replace(/\s*\(.*?\)\s*/g, " ").trim())}</b><small>${k.avatar ? "Đang dùng ảnh này" : "Chưa có ảnh góc"}</small></span>
        <button type="button" class="nut nut-phu nut-nho" data-doi-goc="${esc(k.ma)}">${k.avatar ? "Đổi ảnh" : "Thêm ảnh"}</button>
      </div>`).join("");
  }
  const ca = tq.cai_app || {};
  if (document.activeElement !== $("#cd-bt")) $("#cd-bt").checked = !!ca.flow_tam_dung_bat_thuong;
  $("#bt-chu").textContent = (ca.flow_tam_dung_bat_thuong ? "Bật: Flow báo lỗi này thì app ngừng làm video 2 giờ cho tài khoản nghỉ." : "Tắt: Flow báo lỗi này thì app vẫn làm tiếp, chỉ dừng video bị lỗi.")
    + (ca.flow_bat_thuong_luc ? ` Lần báo gần nhất: ${ngayGio(ca.flow_bat_thuong_luc)}.` : "");
  const nano = ca.flow_ve_anh_khi_het_luot !== false;
  if (document.activeElement !== $("#cd-nano")) $("#cd-nano").checked = nano;
  $("#nano-chu").textContent = nano ? "Bật: bình thường ChatGPT vẫn vẽ ảnh, Flow chỉ làm video. Khi ChatGPT báo hết lượt vẽ ảnh thì Nano Banana trong Flow vẽ thay (0 tín dụng), video làm tiếp."
    : "Tắt: ChatGPT hết lượt vẽ ảnh thì video dừng, chờ có lượt lại rồi bấm Chạy lại.";
  $("#tt-claude").textContent = tq.claude ? "Claude Code: đã tìm thấy trên máy." : "Không tìm thấy Claude Code: cài Claude Code (VS Code hoặc lệnh claude) để app làm video được.";
}
async function luuLich() {
  try {
    const d = await api("/api/lich", { bat: $("#lich-bat").checked, gio: $("#lich-gio").value });
    bao(d.ok ? (d.lich.bat ? `Lịch chạy lúc ${d.lich.gio} mỗi ngày` : "Đã tắt lịch") : "Không lưu được: " + d.chu, !d.ok);
    S.caiDatNap = false; napTongQuan();
  } catch (e) { bao(e.message, true); }
}
$("#lich-bat").addEventListener("change", luuLich);
$("#cd-bt").addEventListener("change", async e => {
  try { await api("/api/cai-dat", { flow_tam_dung_bat_thuong: e.target.checked }); bao(e.target.checked ? "Bật tạm dừng khi Flow báo bất thường" : "Tắt tạm dừng: app làm tiếp kể cả khi Flow báo bất thường"); napTongQuan(); }
  catch (err) { bao(err.message, true); e.target.checked = !e.target.checked; }
});
$("#cd-nano").addEventListener("change", async e => {
  try { await api("/api/cai-dat", { flow_ve_anh_khi_het_luot: e.target.checked }); bao(e.target.checked ? "ChatGPT hết lượt vẽ ảnh thì Flow vẽ thay" : "ChatGPT hết lượt vẽ ảnh thì video dừng chờ"); napTongQuan(); }
  catch (err) { bao(err.message, true); e.target.checked = !e.target.checked; }
});
$("#lich-gio").addEventListener("change", () => { if ($("#lich-bat").checked) luuLich(); });
$$(".dong-chon").forEach(b => b.addEventListener("click", async () => {
  const cd = b.dataset.cheDo, ten = TEN_CHE_DO[cd];
  if (S.tq?.chrome?.chay && S.tq.chrome.che_do === cd) return bao(`Đang ở chế độ ${ten} rồi`);
  const ghi = cd === "an" ? "\n\nChạy ẩn chưa kiểm: app sao lưu hồ sơ trước, đổi xong tự kiểm đăng nhập. Không đạt thì quay về Có cửa sổ." : "";
  if (!await hoi(`Đổi sang chế độ ${ten}?`, `Chrome agent có thể tắt rồi mở lại (khoảng 30 giây), xếp sau việc đang chạy.${ghi}`, "Đổi chế độ")) return;
  try { const d = await api("/api/viec", { loai: "chrome", che_do: cd }); bao(`Đã xếp hàng: ${d.viec.tieu_de}`); location.hash = "#lam"; }
  catch (e) { bao(e.message, true); }
}));
// ---------------------------------------------------------------- ảnh góc video (cắt khung 270×328, bo góc, viền trắng như ảnh cũ)
const AG = { ma: null, bm: null, zoom: 1, x: 0, y: 0, kieu: "khung" };
const AG_KHUNG = { x: 9, y: 9, w: 252, h: 310 };   // phần ảnh bên trong viền trắng
const AG_TACH = { x: 0, y: 0, w: 270, h: 328 };    // 30/11: ảnh đã tách nền → giữ nền trong suốt, không khung, không viền
const agTrong = () => AG.kieu === "tach" ? AG_TACH : AG_KHUNG;
function agCo() { const T = agTrong(), s = Math.max(T.w / AG.bm.width, T.h / AG.bm.height) * AG.zoom; return { s, w: AG.bm.width * s, h: AG.bm.height * s }; }
function agKep() { const T = agTrong(), c = agCo(); AG.x = Math.min(0, Math.max(T.w - c.w, AG.x)); AG.y = Math.min(0, Math.max(T.h - c.h, AG.y)); }
function agGiua() { const T = agTrong(), c = agCo(); AG.x = (T.w - c.w) / 2; AG.y = (T.h - c.h) * 0.3; agKep(); }   // mặt thường ở nửa trên
function agCoNenTrong(bm) {   // ảnh có vùng trong suốt ở mép (đã tách nền) không
  const c = document.createElement("canvas"); c.width = 64; c.height = 64; const g = c.getContext("2d"); g.drawImage(bm, 0, 0, 64, 64);
  const d = g.getImageData(0, 0, 64, 64).data; let n = 0;
  for (let i = 0; i < 64; i++) for (const [x, y] of [[i, 0], [0, i], [63, i]]) if (d[(y * 64 + x) * 4 + 3] < 200) n++;
  return n > 20;
}
function agChonKieu(k) {
  AG.kieu = k; $$("[data-ag-kieu]").forEach(b => b.setAttribute("aria-selected", String(b.dataset.agKieu === k)));
  if (AG.bm) { AG.zoom = 1; $("#ag-zoom").value = 1; agGiua(); agVe(); }
}
$$("[data-ag-kieu]").forEach(b => b.addEventListener("click", () => agChonKieu(b.dataset.agKieu)));
function agVe() {
  const cv = $("#ag-canvas"), g = cv.getContext("2d"), c = agCo();
  g.clearRect(0, 0, cv.width, cv.height);
  if (AG.kieu === "tach") {   // không nền, không viền; bóng mờ quanh người cho nổi trên nền video
    g.save(); g.shadowColor = "rgba(0,0,0,.35)"; g.shadowBlur = 10; g.shadowOffsetY = 2;
    g.drawImage(AG.bm, AG.x, AG.y, c.w, c.h); g.restore(); return;
  }
  g.save(); g.shadowColor = "rgba(0,0,0,.28)"; g.shadowBlur = 6; g.shadowOffsetY = 1;
  g.fillStyle = "#fff"; g.beginPath(); g.roundRect(4, 4, 262, 320, 16); g.fill(); g.restore();
  g.save(); g.beginPath(); g.roundRect(AG_KHUNG.x, AG_KHUNG.y, AG_KHUNG.w, AG_KHUNG.h, 12); g.clip();
  g.drawImage(AG.bm, AG_KHUNG.x + AG.x, AG_KHUNG.y + AG.y, c.w, c.h); g.restore();
}
$("#ds-anh-goc").addEventListener("click", e => { const b = e.target.closest("[data-doi-goc]"); if (b) { AG.ma = b.dataset.doiGoc; $("#chon-anh-goc").click(); } });
$("#chon-anh-goc").addEventListener("change", async e => {
  const f = e.target.files[0]; e.target.value = "";
  if (f && AG.ma) moCatAnhGoc(AG.ma, f);
});
async function moCatAnhGoc(ma, f) {
  AG.ma = ma;
  try { AG.bm = await createImageBitmap(f); } catch { return bao("Không đọc được ảnh. Ảnh HEIC của iPhone thì đổi sang JPG.", true); }
  AG.zoom = 1; $("#ag-zoom").value = 1;
  agChonKieu(agCoNenTrong(AG.bm) ? "tach" : "khung");   // ảnh đã tách nền → tự chọn "không khung"
  $("#ag-td").textContent = `Ảnh góc video · ${AG.ma}`;
  const hop = $("#hop-anh-goc"); hop.returnValue = ""; hop.showModal();
}
$("#ag-zoom").addEventListener("input", e => {
  const T = agTrong(), c0 = agCo(), tx = (T.w / 2 - AG.x) / c0.w, ty = (T.h / 2 - AG.y) / c0.h;   // giữ tâm khung khi phóng
  AG.zoom = +e.target.value; const c = agCo();
  AG.x = T.w / 2 - tx * c.w; AG.y = T.h / 2 - ty * c.h; agKep(); agVe();
});
(() => {
  const cv = $("#ag-canvas"); let keo = null;
  cv.addEventListener("pointerdown", e => { if (!AG.bm) return; keo = { px: e.clientX, py: e.clientY, x: AG.x, y: AG.y, k: cv.width / cv.clientWidth }; cv.setPointerCapture(e.pointerId); });
  cv.addEventListener("pointermove", e => { if (!keo) return; AG.x = keo.x + (e.clientX - keo.px) * keo.k; AG.y = keo.y + (e.clientY - keo.py) * keo.k; agKep(); agVe(); });
  const tha = () => { keo = null; }; cv.addEventListener("pointerup", tha); cv.addEventListener("pointercancel", tha);
})();
$("#hop-anh-goc").addEventListener("close", async () => {
  const hop = $("#hop-anh-goc");
  if (hop.returnValue !== "ok" || !AG.bm) return;
  try {
    const blob = await new Promise((ok, loi) => $("#ag-canvas").toBlob(b => b ? ok(b) : loi(new Error("không xuất được ảnh")), "image/png"));
    await taiAnh(`/api/anh-goc/${encodeURIComponent(AG.ma)}`, blob);
    bao(`Đã đổi ảnh góc ${AG.ma}. Áp dụng cho video làm sau.`);
    await napTongQuan();
  } catch (err) { bao(err.message, true); }
});

// ---------------------------------------------------------------- nhân vật (host) từng kênh
const NV = { ma: null, file: null, url: null };
const tenKenh = s => String(s || "").replace(/\s*\(.*?\)\s*/g, " ").trim();
async function napNhanVat() {
  try { const d = await api("/api/nhan-vat"); S.nv = d.nhan_vat; S.ngonNgu = d.ngon_ngu || {}; } catch (err) { return bao(err.message, true); }
  veNhanVat();
}
function veNhanVat() {
  $("#ds-nv").innerHTML = S.nv.map(k => {
    const nv = k.nv || {}, co = !!nv.ten_nv;
    const thieu = (k.ly_do || []).map(x => /thẻ nhân vật/.test(x) ? "chưa tạo nhân vật" : x).concat(k.mat ? [] : ["chưa có ảnh nhân vật"]);
    const tt = k.san_sang && k.mat ? vien("tot", "Sẵn sàng làm video") : vien("vua", "Thiếu: " + [...new Set(thieu)].join(", "));
    return `<article class="nv-the">
      ${k.mat ? `<img class="anh" src="${esc(k.mat)}" alt="">` : `<span class="anh">${esc(k.ma)}</span>`}
      <div>
        <h3>${esc(k.ma)} · ${esc(co ? nv.ten_nv : "Chưa có nhân vật")}</h3>
        <p>${esc(tenKenh(k.ten_kenh))}${co ? ` · ${nv.gioi_tinh === "nu" ? "nữ" : "nam"} ${esc(nv.tuoi)} tuổi${nv.que ? " · " + esc(nv.que) : ""}` : ""} · ${k.so_canh || 2} cảnh${k.ngon_ngu && k.ngon_ngu !== "vi" ? " · " + esc(S.ngonNgu?.[k.ngon_ngu]?.ten || k.ngon_ngu) : ""}</p>
        ${k.mat_nguon === "bai" ? `<p class="chu-phu">Đang dùng ảnh mặt lấy từ bài đã làm. Thêm ảnh nhân vật để cố định.</p>` : ""}
        <div class="nut-hang">${tt}<button type="button" class="nut nut-phu nut-nho" data-sua-nv="${esc(k.ma)}">${co ? "Sửa" : "Tạo nhân vật"}</button>${k.facebook_url ? `<a class="nut nut-chu nut-nho" href="${esc(k.facebook_url)}" target="_blank" rel="noopener">Mở kênh Facebook</a>` : `<span class="chu-phu">Chưa có link kênh Facebook</span>`}</div>
        ${k.the_en ? `<details><summary>Thẻ tiếng Anh gửi ChatGPT và Flow</summary><pre>${esc(k.the_en)}</pre></details>` : ""}
      </div>
    </article>`;
  }).join("");
}
// 27/11: giọng đổi theo ngôn ngữ video (Tiếng Việt: giọng Nam Bộ; Tiếng Mông Cổ: Khalkha)
function veGiongNv(ma, chon) {
  const ds = S.ngonNgu?.[ma]?.giong || ["Miền Tây", "Sài Gòn", "Sài Gòn – Miền Tây"];
  $("#nv-giong").innerHTML = ds.map(g => `<option>${esc(g)}</option>`).join("");
  $("#nv-giong").value = ds.includes(chon) ? chon : ds[0];
}
$("#nv-ngon-ngu").addEventListener("change", e => {
  const ma = e.target.value, cta = $("#nv-cta").value.trim();
  veGiongNv(ma, $("#nv-giong").value);
  if (!cta || Object.values(S.ngonNgu || {}).some(h => h.cta === cta)) $("#nv-cta").value = S.ngonNgu?.[ma]?.cta || "";   // CTA đang là mặc định → đổi theo ngôn ngữ
  if (ma === "mn") bao("Tiếng Mông Cổ: câu CTA là bản em dịch nháp, anh nhờ người biết tiếng Mông Cổ đọc lại trước khi làm video");
});
function veAnhNv(url) {
  $("#nv-xem-anh").innerHTML = url ? `<img src="${esc(url)}" alt="Ảnh nhân vật">` : `<span>Chưa có ảnh</span>`;
  $("#nv-lam-goc").hidden = !url;
}
function moSuaNv(ma) {
  const k = S.nv.find(x => x.ma === ma);
  if (!k) return;
  const nv = k.nv || {};
  NV.ma = ma; NV.file = null; NV.daTaiAnh = false;
  $("#nv-td").textContent = `Nhân vật kênh ${ma}`;
  $("#nv-ten-kenh").value = k.ten_kenh || ""; $("#nv-fb").value = k.facebook_url || ""; $("#nv-flow").value = k.flow_project_url || ""; $("#nv-chu-de").value = nv.chu_de || ""; $("#nv-so-canh").value = String(k.so_canh || 2);
  $("#nv-ten").value = nv.ten_nv || ""; $("#nv-xung").value = nv.xung || "";
  $$('input[name="nv-gt"]').forEach(r => { r.checked = r.value === (nv.gioi_tinh || ""); });
  $("#nv-ngon-ngu").value = k.ngon_ngu || "vi"; veGiongNv(k.ngon_ngu || "vi", nv.giong); $("#nv-cta").value = k.cta || "";
  $("#nv-tuoi").value = nv.tuoi || ""; $("#nv-que").value = nv.que || "";
  $("#nv-mat").value = nv.mat || ""; $("#nv-dau-hieu").value = nv.dau_hieu || ""; $("#nv-dang").value = nv.than_hinh || "";
  $("#nv-ao").value = nv.kieu_ao || "ao_thun"; $("#nv-tinh-cach").value = nv.tinh_cach || "";
  $("#nv-ai").checked = !!nv.anh_ai;
  veAnhNv(k.mat);
  $("#nv-tao-flow").hidden = !!k.flow_project_url;
  $("#hop-nv").showModal();
  $(".nv-luoi").scrollTop = 0;
}
$("#ds-nv").addEventListener("click", e => { const b = e.target.closest("[data-sua-nv]"); if (b) moSuaNv(b.dataset.suaNv); });
$("#nv-chon-anh").addEventListener("click", () => $("#nv-file").click());
$("#nv-file").addEventListener("change", e => {
  const f = e.target.files[0]; e.target.value = "";
  if (!f) return;
  NV.file = f;
  if (NV.url) URL.revokeObjectURL(NV.url);
  NV.url = URL.createObjectURL(f);
  veAnhNv(NV.url);
});
// chờ việc tạo dự án Flow xong rồi điền link vào ô (nếu form còn mở) và cập nhật thẻ
function choDuAnFlow(ma) {
  let lan = 0;
  const t = setInterval(async () => {
    lan++;
    try {
      const ds = (await api("/api/nhan-vat")).nhan_vat, k = ds.find(x => x.ma === ma);
      if (k?.flow_project_url) {
        clearInterval(t); S.nv = ds;
        if (!$("#trang-nhan-vat").hidden) veNhanVat();
        if ($("#hop-nv").open && NV.ma === ma) { $("#nv-flow").value = k.flow_project_url; $("#nv-tao-flow").hidden = true; }
        bao(`Đã tạo dự án Flow cho kênh ${ma}`); napTongQuan();
      }
    } catch { /* thử lần sau */ }
    if (lan > 100) clearInterval(t);
  }, 3000);
}
$("#nv-tao-flow").addEventListener("click", async () => {
  const b = $("#nv-tao-flow"); b.disabled = true;
  try {
    await api(`/api/nhan-vat/${NV.ma}/tao-flow`, { ten: tenKenh($("#nv-ten-kenh").value) + ($("#nv-ten").value ? " · " + $("#nv-ten").value : "") });
    bao("Đang tạo dự án Flow trong Chrome (xếp sau việc đang chạy, khoảng 15 giây)…"); choDuAnFlow(NV.ma);
  } catch (err) { bao(err.message, true); }
  b.disabled = false;
});
$("#nv-dong").addEventListener("click", () => $("#hop-nv").close());
$("#nv-huy").addEventListener("click", () => $("#hop-nv").close());
$("#nv-lam-goc").addEventListener("click", async () => {
  let nguon = NV.file;
  if (!nguon) { const k = S.nv.find(x => x.ma === NV.ma); if (!k?.mat) return; nguon = await (await fetch(k.mat)).blob(); }
  moCatAnhGoc(NV.ma, nguon);
});
async function thanhPng(f, canh) {   // ảnh bất kỳ → PNG cạnh dài ≤ canh px
  const bm = await createImageBitmap(f);
  const r = Math.min(1, canh / Math.max(bm.width, bm.height));
  const c = document.createElement("canvas");
  c.width = Math.round(bm.width * r); c.height = Math.round(bm.height * r);
  c.getContext("2d").drawImage(bm, 0, 0, c.width, c.height);
  return new Promise((ok, loi) => c.toBlob(b => b ? ok(b) : loi(new Error("không đổi được ảnh")), "image/png"));
}
$("#form-nv").addEventListener("submit", async e => {
  e.preventDefault();
  const nut = $("#nv-luu"), chuCu = nut.textContent;
  const gt = ($('input[name="nv-gt"]:checked') || {}).value || "";
  const coAnh = !!NV.file || !!S.nv.find(x => x.ma === NV.ma && x.mat_nguon === "anh");
  if (!coAnh && !gt) return bao("Anh thêm ảnh nhân vật (máy tự tả), hoặc chọn giới tính và tả nhân vật", true);
  if (NV.file && !$("#nv-ai").checked) return bao("Anh tích ô xác nhận ảnh do AI tạo (nhân vật hư cấu) trước khi thêm ảnh", true);
  nut.disabled = true;
  const anhMoi = NV.file;   // 26/11: thêm ảnh nhân vật mới thì mở luôn khung cắt ảnh góc video từ chính ảnh này
  try {
    if (NV.file) {
      nut.textContent = "Đang tải ảnh…";
      try { await taiAnh(`/api/nhan-vat/${NV.ma}/anh?ai=1`, await thanhPng(NV.file, 1536)); }
      catch (err) { throw new Error(/HEIC|decode|đọc/i.test(err.message) ? "Không đọc được ảnh. Ảnh HEIC của iPhone thì đổi sang JPG." : err.message); }
      NV.file = null; NV.daTaiAnh = true;
    }
    nut.innerHTML = `${ic("quay", "ic quay")}${NV.daTaiAnh ? "Claude đang xem ảnh, viết thẻ…" : "Đang lưu…"}`;
    const d = await api(`/api/nhan-vat/${NV.ma}`, {
      ten_kenh: $("#nv-ten-kenh").value, facebook_url: $("#nv-fb").value.trim(), flow_project_url: $("#nv-flow").value.trim(),
      ngon_ngu: $("#nv-ngon-ngu").value, cta: $("#nv-cta").value.trim(), ten_nv: $("#nv-ten").value, xung: $("#nv-xung").value,
      gioi_tinh: gt, tuoi: +$("#nv-tuoi").value, que: $("#nv-que").value, giong: $("#nv-giong").value, mat: $("#nv-mat").value,
      dau_hieu: $("#nv-dau-hieu").value, than_hinh: $("#nv-dang").value, kieu_ao: $("#nv-ao").value, tinh_cach: $("#nv-tinh-cach").value,
      anh_ai: $("#nv-ai").checked, chu_de: $("#nv-chu-de").value, so_canh: +$("#nv-so-canh").value });
    bao(d.lam === "kenh" ? `Đã lưu thông tin kênh ${NV.ma} (không cần Claude)`
      : d.lam === "the" ? `Đã cập nhật thẻ nhân vật ${d.nhan_vat?.nv?.ten_nv || ""} (không quét lại ảnh, giữ prompt mẫu Opus)`
      : `Đã lưu nhân vật ${d.nhan_vat?.nv?.ten_nv || ""} kênh ${NV.ma}. Opus đang viết lại prompt mẫu ở chế độ nền (khoảng 3–4 phút), xong máy sẽ báo; anh cứ làm việc khác.`);
    (d.canh_bao || []).forEach(c => bao(c, true));
    if (d.tao_flow) { bao("Kênh chưa có dự án Flow: máy đang tự tạo trong Chrome, khoảng 15 giây…"); choDuAnFlow(NV.ma); }
    $("#hop-nv").close();
    if (anhMoi) { bao("Ảnh nhân vật mới: chỉnh khung rồi bấm Lưu ảnh để đổi luôn ảnh góc video (Huỷ thì giữ ảnh góc cũ)"); moCatAnhGoc(NV.ma, anhMoi); }
    await napNhanVat(); napTongQuan();
  } catch (err) { bao(err.message, true); }
  nut.disabled = false; nut.textContent = chuCu;
});

async function cuaSoChatGPT(hien) {
  try { const d = await api("/api/chatgpt", { hien }); bao(d.ok ? (hien ? "Đã mở màn đăng nhập ChatGPT trong cửa sổ app" : "Đã đóng màn đăng nhập") : d.chu, !d.ok); napTongQuan(); }
  catch (e) { bao(e.message, true); }
}
$("#nut-cg-hien").addEventListener("click", () => cuaSoChatGPT(true));
$("#nut-flow-dn").addEventListener("click", async () => {
  try { await api("/api/flow-dang-nhap", {}); bao("Đã mở cửa sổ Chrome ở trang Flow. Anh đăng nhập tài khoản Google có tín dụng, xong bấm Kiểm tra lại."); }
  catch (e) { bao(e.message, true); }
});
$$("[data-mo]").forEach(b => b.addEventListener("click", () => api("/api/mo-thu-muc", { duong: b.dataset.mo }).catch(e => bao(e.message, true))));

// ---------------------------------------------------------------- khởi động
moTrang();
napTongQuan();
setInterval(napTongQuan, 3000);
