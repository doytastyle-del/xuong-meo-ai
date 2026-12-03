// Ẩn / hiện cửa sổ Chrome agent (qua CDP), để anh khỏi bấm nhầm khi agent đang làm việc.
// Dùng: node tools/an-chrome.mjs an      # đẩy cửa sổ ra ngoài màn hình (vẫn chạy bình thường, không bị Chrome giảm tốc)
//       node tools/an-chrome.mjs thu-nho  # thu nhỏ xuống Dock (có thể chậm hơn vì Chrome giảm tốc tab ẩn)
//       node tools/an-chrome.mjs hien     # đưa cửa sổ về lại màn hình để anh xem / đăng nhập
const PORT = process.env.FLOW_CDP || 9222;
const mode = process.argv[2] || "an";
const ver = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json();
const ws = new WebSocket(ver.webSocketDebuggerUrl);
let id = 0; const pending = new Map();
const send = (method, params = {}) => new Promise((res, rej) => {
  const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params }));
});
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(m.error) : p.res(m.result); } };
await new Promise((r) => (ws.onopen = r));
const { targetInfos } = await send("Target.getTargets");
const pages = targetInfos.filter((t) => t.type === "page");
const seen = new Set();
for (const t of pages) {
  const { windowId } = await send("Browser.getWindowForTarget", { targetId: t.targetId });
  if (seen.has(windowId)) continue; seen.add(windowId);
  if (mode === "hien") {
    await send("Browser.setWindowBounds", { windowId, bounds: { windowState: "normal" } });
    await send("Browser.setWindowBounds", { windowId, bounds: { left: 80, top: 60, width: 1400, height: 1000 } });
  } else if (mode === "thu-nho") {
    await send("Browser.setWindowBounds", { windowId, bounds: { windowState: "minimized" } });
  } else {
    await send("Browser.setWindowBounds", { windowId, bounds: { windowState: "normal" } });
    await send("Browser.setWindowBounds", { windowId, bounds: { left: -3000, top: 0, width: 1400, height: 1000 } });
  }
}
console.log(`${mode.toUpperCase()}: ${seen.size} cửa sổ Chrome agent`);
ws.close();
