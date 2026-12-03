// App Xưởng Mẹo (Electron), từ 25/11/2026:
// - Cửa sổ chính: giao diện app (http://localhost:8770), biểu tượng riêng trên Dock.
// - ChatGPT chạy TRONG app (WebContentsView, dữ liệu đăng nhập ~/.xuong-meo-chatgpt), không dùng Chrome của anh,
//   không lẫn tài khoản Google của Flow. Script điều khiển qua cổng CDP 9223 (tools/chatgpt.sh).
// - Bình thường ChatGPT nằm trong 1 cửa sổ nền trong suốt, không nhận bàn phím, không giành quyền máy.
// - "Đăng nhập ChatGPT": chuyển chính trang ChatGPT đó vào cửa sổ chính, có thanh trên cùng; đăng nhập xong app tự đóng.
// - Điều khiển: http://127.0.0.1:9224/dang-nhap · /an · /mo-app · /trang-thai (chỉ máy này).
// - Mở bằng script: --an (chỉ chạy ChatGPT ngầm, không cửa sổ, không Dock). Không đổi user-agent, không nguỵ trang.
const { app, BrowserWindow, WebContentsView, Menu, shell, ipcMain, Notification, nativeImage, session, screen } = require("electron");
const http = require("node:http");
const os = require("node:os");
const path = require("node:path");
const fs = require("node:fs");
const { spawn } = require("node:child_process");

const CDP = process.env.XUONG_CHATGPT_CDP || "9223";
const DIEU_KHIEN = Number(process.env.XUONG_CHATGPT_DK || 9224);
const APP_URL = "http://localhost:8770/";
// Thư mục dự án: gói "Xưởng Mẹo.app" nằm ở gốc dự án → đi lên từ .../Xưởng Mẹo.app/Contents/MacOS/Electron
function thuMucDuAn() {
  const tuGoi = path.resolve(process.execPath, "../../../..");
  if (fs.existsSync(path.join(tuGoi, "app", "khoi-dong.sh"))) return tuGoi;
  const tuMa = path.resolve(__dirname, "../..");
  if (fs.existsSync(path.join(tuMa, "app", "khoi-dong.sh"))) return tuMa;
  try {   // 27/11: bản cài trong /Applications: dong-goi.sh ghi đường dẫn dự án vào du-an.txt
    const ghiSan = fs.readFileSync(path.join(__dirname, "du-an.txt"), "utf8").trim();
    if (ghiSan && fs.existsSync(path.join(ghiSan, "app", "khoi-dong.sh"))) return ghiSan;
  } catch {}
  return null;
}
const ROOT = thuMucDuAn();
const NHAT_KY = ROOT ? path.join(ROOT, "output", "_app", "electron-cua-so.log") : path.join(os.homedir(), ".xuong-meo-chatgpt", "cua-so.log");
function ghi(...a) {
  const t = new Date(); const g = t.toTimeString().slice(0, 8) + "." + String(t.getMilliseconds()).padStart(3, "0");
  try { fs.appendFileSync(NHAT_KY, `${g} ${a.join(" ")}\n`); } catch {}
}

app.setName("Xưởng Mẹo");
app.setPath("userData", path.join(os.homedir(), ".xuong-meo-chatgpt"));
app.commandLine.appendSwitch("remote-debugging-port", CDP);
app.commandLine.appendSwitch("remote-debugging-address", "127.0.0.1");
app.commandLine.appendSwitch("disable-renderer-backgrounding");
app.commandLine.appendSwitch("disable-background-timer-throttling");
app.commandLine.appendSwitch("disable-backgrounding-occluded-windows");

const CHI_NGAM = process.argv.includes("--an");
if (!app.requestSingleInstanceLock()) app.quit();

let chinh = null;   // cửa sổ giao diện app
let nen = null;     // cửa sổ nền trong suốt giữ trang ChatGPT
let cg = null;      // trang ChatGPT (WebContentsView)
let thanh = null;   // thanh trên cùng lúc đăng nhập
let dangNhapMo = false;
let daDangNhap = null;
let thoat = false;
const CAO_THANH = 56;
const ICON = path.join(__dirname, "icon.png");

// ---------------- trang ChatGPT
function taoChatGPT() {
  cg = new WebContentsView({ webPreferences: { partition: "persist:chatgpt", backgroundThrottling: false, contextIsolation: true, sandbox: true } });
  cg.webContents.setWindowOpenHandler(({ url }) => {
    ghi("CHATGPT_MO_CUA_SO", url.slice(0, 120), dangNhapMo ? "(đang đăng nhập: cho)" : "(chạy ngầm: CHẶN)");
    if (!dangNhapMo) return { action: "deny" };
    if (/^https:\/\/([a-z0-9-]+\.)*(chatgpt\.com|openai\.com|google\.com|apple\.com|microsoft\.com|live\.com)\//i.test(url)) {
      return { action: "allow", overrideBrowserWindowOptions: { width: 520, height: 720, webPreferences: { partition: "persist:chatgpt" } } };
    }
    shell.openExternal(url);
    return { action: "deny" };
  });
  cg.webContents.on("focus", () => ghi("CHATGPT_NHAN_FOCUS", dangNhapMo ? "(đăng nhập)" : "(ngầm)"));
  cg.webContents.loadURL("https://chatgpt.com/");
  nen = new BrowserWindow({
    width: 1300, height: 950, show: false, focusable: false, opacity: 0, skipTaskbar: true, hasShadow: false,
    title: "ChatGPT (chạy nền) · Xưởng Mẹo",
  });
  nen.setIgnoreMouseEvents(true);
  nen.contentView.addChildView(cg);
  cg.setBounds({ x: 0, y: 0, width: 1300, height: 950 });
  nen.on("close", (e) => { if (!thoat) e.preventDefault(); });
  nen.showInactive();
}

async function kiemDangNhap() {
  if (!cg) return null;
  try {
    daDangNhap = await cg.webContents.executeJavaScript(
      `location.hostname.endsWith("chatgpt.com") && !!document.querySelector("#prompt-textarea, form div.ProseMirror[role=textbox]") && !document.querySelector("[data-testid=login-button]") && !/Đăng nhập để nhận|Log in to get/i.test(document.body.innerText.slice(0, 3000))`, true);
  } catch { daDangNhap = null; }
  return daDangNhap;
}

// ---------------- cửa sổ chính
function damBaoMayChu(xong) {
  const thu = (n) => http.get(APP_URL + "api/ping", (r) => { r.resume(); xong(); }).on("error", () => {
    if (n === 0 && ROOT) spawn("/bin/bash", [path.join(ROOT, "app", "khoi-dong.sh"), "--khong-mo"], { detached: true, stdio: "ignore" }).unref();
    if (n < 40) setTimeout(() => thu(n + 1), 300); else xong();
  });
  thu(0);
}

function moChinh(lyDo = "?") {
  ghi("MO_CUA_SO_CHINH", lyDo);
  if (process.platform === "darwin") { app.dock.show(); if (fs.existsSync(ICON)) app.dock.setIcon(nativeImage.createFromPath(ICON)); }
  if (chinh) { chinh.show(); chinh.focus(); return; }
  chinh = new BrowserWindow({
    width: 1320, height: 900, minWidth: 900, minHeight: 620, show: false, title: "Xưởng Mẹo", backgroundColor: "#f5f5f7",
    webPreferences: { contextIsolation: true, sandbox: true },
  });
  chinh.on("close", (e) => {
    if (thoat) return;
    e.preventDefault();               // đóng cửa sổ = ẩn; ChatGPT vẫn chạy ngầm để làm video
    if (dangNhapMo) dongDangNhap();
    chinh.hide();
    if (process.platform === "darwin") app.dock.hide();
  });
  chinh.on("resize", xepDangNhap);
  chinh.webContents.setWindowOpenHandler(({ url }) => { shell.openExternal(url); return { action: "deny" }; });
  damBaoMayChu(() => { chinh.loadURL(APP_URL); chinh.once("ready-to-show", () => { ghi("CUA_SO_CHINH_HIEN_LAN_DAU"); chinh.show(); chinh.focus(); }); });
}

// ---------------- đăng nhập ChatGPT ngay trong cửa sổ chính
function xepDangNhap() {
  if (!dangNhapMo || !chinh) return;
  const [w, h] = chinh.getContentSize();
  thanh.setBounds({ x: 0, y: 0, width: w, height: CAO_THANH });
  cg.setBounds({ x: 0, y: CAO_THANH, width: w, height: h - CAO_THANH });
}

let henKiem = null;
function moDangNhap(lyDo = "?") {
  ghi("MO_DANG_NHAP", lyDo);
  moChinh("dang-nhap");
  if (dangNhapMo) { chinh.focus(); return; }
  const lam = () => {
    if (!thanh) {
      thanh = new WebContentsView({ webPreferences: { preload: path.join(__dirname, "thanh-preload.js"), contextIsolation: true, sandbox: true } });
      thanh.webContents.loadFile(path.join(__dirname, "thanh.html"));
    }
    nen.contentView.removeChildView(cg);
    chinh.contentView.addChildView(thanh);
    chinh.contentView.addChildView(cg);
    dangNhapMo = true;
    xepDangNhap();
    cg.webContents.focus();
    let lienTiep = 0;
    clearInterval(henKiem);
    henKiem = setInterval(async () => {
      const ok = await kiemDangNhap();
      lienTiep = ok ? lienTiep + 1 : 0;
      if (lienTiep >= 2) {
        dongDangNhap();
        if (Notification.isSupported()) new Notification({ title: "Xưởng Mẹo", body: "Đã đăng nhập ChatGPT. ChatGPT chạy ngầm trong app." }).show();
      }
    }, 2000);
  };
  if (chinh.isVisible()) lam(); else chinh.once("show", lam);
}

function dongDangNhap() {
  clearInterval(henKiem);
  if (!dangNhapMo) return;
  if (chinh) { chinh.contentView.removeChildView(cg); chinh.contentView.removeChildView(thanh); }
  nen.contentView.addChildView(cg);
  cg.setBounds({ x: 0, y: 0, width: 1300, height: 950 });
  dangNhapMo = false;
  if (chinh) chinh.webContents.executeJavaScript("window.napTongQuan && napTongQuan()").catch(() => {});
}
ipcMain.on("xong-dang-nhap", () => dongDangNhap());

// ---------------- khởi động
app.whenReady().then(() => {
  if (process.platform === "darwin") app.dock.hide();
  Menu.setApplicationMenu(Menu.buildFromTemplate([
    { label: "Xưởng Mẹo", submenu: [
      { label: "Mở cửa sổ Xưởng Mẹo", accelerator: "CmdOrCtrl+0", click: () => moChinh("menu") },
      { label: "Đăng nhập ChatGPT", accelerator: "CmdOrCtrl+1", click: () => moDangNhap("menu") },
      { label: "Đóng màn đăng nhập", accelerator: "CmdOrCtrl+2", click: dongDangNhap },
      { type: "separator" },
      { label: "Thoát hẳn (ChatGPT ngừng chạy ngầm)", accelerator: "CmdOrCtrl+Q", click: () => { thoat = true; app.quit(); } },
    ] },
    { role: "editMenu", label: "Sửa" },
    { label: "Xem", submenu: [{ role: "reload", label: "Tải lại" }, { role: "togglefullscreen", label: "Toàn màn hình" }] },
  ]));
  // trang ChatGPT không được xin quyền thông báo (bấm thông báo sẽ kéo app lên)
  session.fromPartition("persist:chatgpt").setPermissionRequestHandler((_wc, quyen, cb) => cb(quyen !== "notifications"));
  ghi("KHOI_DONG", process.argv.slice(1).join(" "));
  taoChatGPT();
  setInterval(kiemDangNhap, 15000); setTimeout(kiemDangNhap, 6000);
  http.createServer(async (req, res) => {
    const u = req.url || "/";
    const tra = (o) => { res.writeHead(200, { "Content-Type": "application/json; charset=utf-8" }); res.end(JSON.stringify(o)); };
    if (u.startsWith("/dang-nhap") || u.startsWith("/hien")) { moDangNhap("cong-9224" + u); return tra({ ok: true }); }
    if (u.startsWith("/an")) { dongDangNhap(); return tra({ ok: true }); }
    if (u.startsWith("/mo-app")) { moChinh("cong-9224/mo-app"); return tra({ ok: true }); }
    if (u.startsWith("/trang-thai")) {
      await kiemDangNhap();
      return tra({ app: "xuong-meo-chatgpt", cdp: CDP, url: cg && cg.webContents.getURL(), hien: dangNhapMo, da_dang_nhap: daDangNhap, cua_so_chinh: !!(chinh && chinh.isVisible()) });
    }
    res.writeHead(404); res.end();
  }).listen(DIEU_KHIEN, "127.0.0.1");
  if (process.argv.includes("--hien")) moDangNhap("khoi-dong --hien");
  else if (!CHI_NGAM) moChinh("khoi-dong");
});
app.on("second-instance", (_e, argv) => {
  ghi("LAN_MO_THU_HAI", argv.slice(1).join(" "));
  if (argv.includes("--hien")) moDangNhap("lan-mo-thu-hai --hien"); else if (!argv.includes("--an")) moChinh("lan-mo-thu-hai");
});
app.on("activate", (_e, coCuaSo) => { ghi("ACTIVATE (bấm Dock / mở lại app)", "co_cua_so=" + coCuaSo); moChinh("activate"); });
// ghi mọi lần app được đưa lên trước / cửa sổ nhận focus, kèm vị trí chuột (bấm vào cửa sổ hay bị kéo lên)
const viTri = () => { try { const c = screen.getCursorScreenPoint(); return `chuot=${c.x},${c.y}`; } catch { return ""; } };
app.on("did-become-active", () => ghi("APP_LEN_TRUOC", viTri(), "cua_so_chinh=" + (chinh && chinh.isVisible() ? "hien" : "an")));
app.on("did-resign-active", () => ghi("APP_RA_SAU"));
app.on("browser-window-focus", (_e, w) => ghi("CUA_SO_NHAN_FOCUS", JSON.stringify(w.getTitle()), viTri()));
app.on("browser-window-created", (_e, w) => ghi("CUA_SO_MOI", JSON.stringify(w.getTitle())));
app.on("before-quit", () => { thoat = true; });
app.on("window-all-closed", () => {});
