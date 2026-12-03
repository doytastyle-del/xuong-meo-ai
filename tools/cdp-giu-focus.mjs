// Giữ tab Flow trong Chrome agent ở trạng thái "đang được focus + đang hiện" trong lúc script điều khiển.
// Lý do (kiểm chứng 23/11/2026): cửa sổ Chrome agent luôn bị app khác che → trang Flow coi là ẩn/không focus:
//   - ô chat tác nhân KHÔNG gửi lệnh (Enter hay nút gửi đều không ăn);
//   - hiệu ứng trượt/mờ đứng hình → toạ độ phần tử lệch, bấm trượt.
// Cách sửa: CDP Emulation.setFocusEmulationEnabled + vá document.hidden/visibilityState/requestAnimationFrame
// (áp cả cho các lần tải lại trang nhờ Page.addScriptToEvaluateOnNewDocument). Giữ kết nối mở tới khi hết giờ.
// Dùng: node tools/cdp-giu-focus.mjs [giây=1800] [mẫu_url=flow.google.com] &
const PORT = process.env.FLOW_CDP || 9222;
const GIAY = Number(process.argv[2] || 1800);
const MAU = process.argv[3] || "flow.google.com";
const VA = `(() => { if (window.__vaAn) return; window.__vaAn = 1;
  const st = window.setTimeout.bind(window);
  window.requestAnimationFrame = cb => st(() => cb(performance.now()), 16);
  window.cancelAnimationFrame = id => clearTimeout(id);
  try { Object.defineProperty(document, "hidden", { configurable: true, get: () => false });
        Object.defineProperty(document, "visibilityState", { configurable: true, get: () => "visible" }); } catch (e) {}
})();`;
const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
const t = list.find(x => x.type === "page" && x.url.includes(MAU));
if (!t) { console.log(`KHONG_THAY_TAB ${MAU}`); process.exit(3); }
const ws = new WebSocket(t.webSocketDebuggerUrl);
let id = 0; const p = new Map();
const send = (m, pa = {}) => new Promise((res, rej) => { const i = ++id; p.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method: m, params: pa })); });
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && p.has(m.id)) { const q = p.get(m.id); p.delete(m.id); m.error ? q.rej(m.error) : q.res(m.result); } };
ws.onclose = () => process.exit(0);
await new Promise(r => (ws.onopen = r));
await send("Page.enable");
await send("Emulation.setFocusEmulationEnabled", { enabled: true });
await send("Page.addScriptToEvaluateOnNewDocument", { source: VA });
await send("Runtime.evaluate", { expression: VA });
console.log(`GIU_FOCUS ${MAU} trong ${GIAY}s (pid ${process.pid})`);
setTimeout(() => { ws.close(); process.exit(0); }, GIAY * 1000);
