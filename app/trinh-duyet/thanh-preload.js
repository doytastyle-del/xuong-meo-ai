// Cầu nối tối thiểu cho thanh đăng nhập: chỉ 1 việc là báo "Xong".
const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("xuongMeo", { xong: () => ipcRenderer.send("xong-dang-nhap") });
