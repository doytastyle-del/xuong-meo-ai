# Xưởng Mẹo AI

App chạy trên máy Mac, tự làm video Reels mẹo vặt cho Facebook từ đầu tới cuối:

1. **ChatGPT** (bản web, chạy trong cửa sổ riêng của app) viết kịch bản, viết prompt và vẽ ảnh TRƯỚC/SAU.
2. **Claude Code** soi ảnh và soi video, bắt lỗi trước khi dùng.
3. **Google Flow** làm các cảnh video 8 giây từ ảnh.
4. **ffmpeg** ghép video, chèn ảnh host ở góc, rồi bàn giao: video, caption, bình luận ghim, chữ CapCut.

App không tự đăng bài. Người dùng tự xem lại rồi đăng.

## Cần có
- Máy Mac, đã cài: Python 3, Node.js, ffmpeg, `agent-browser`, Claude Code (đăng nhập bằng gói Claude, không cần API key).
- Tài khoản ChatGPT có vẽ ảnh, tài khoản Google có tín dụng Flow.

## Cài
```bash
cd app/trinh-duyet && npm install && ./dong-goi.sh   # đóng gói app "Xưởng Mẹo.app" (cài vào /Applications)
```
Mở app, vào **Cài đặt → Tài khoản** để đăng nhập ChatGPT và Flow. Sau đó vào trang **Nhân vật** để tạo host và kênh của mình.

## Đọc thêm
- [HUONG-DAN-SU-DUNG.md](HUONG-DAN-SU-DUNG.md): cách dùng hằng ngày.
- [CLAUDE.md](CLAUDE.md): toàn bộ luật, quy trình và các lỗi đã gặp (Claude Code đọc file này mỗi lần làm việc).
- [BAN-GIAO-VSCODE.md](BAN-GIAO-VSCODE.md): ghi chú bàn giao kỹ thuật.

## Lưu ý
- `config/kenh.json`, `characters/`, `data/` và `output/` là dữ liệu thật của kênh **Chú Tư Mẹo**. Người khác dùng thì thay bằng kênh và nhân vật của mình.
- Host là nhân vật do AI tạo, không phải người thật.
