---
version: 1
slug: "app-web-index-html"
primary_target: "app/web/index.html"
related_targets: ["app/web/app.css","app/web/app.js"]
---

# Surface: app Xưởng Mẹo (app/web/)

Scope: toàn bộ app web trên máy (Làm video · Kho video · Lịch sử · Cài đặt). Mode: Operate. Người dùng: anh + người phụ, trên Mac và điện thoại ngang nhau. Việc chính: bấm làm video, xem tiến độ, lấy video + caption để đăng, theo dõi view. Ràng buộc: giữ nguyên API với app/server.py; tiếng Việt; không tự đăng.

## Direction contract
THESIS: Kiểu chuẩn, làm thật kỹ: một app quen tay như app của Apple, chính xác như bảng điều khiển Stripe/Vercel. Từ chối bản "dashboard AI" kem + cam đất, thẻ đều nhau, chữ dán nhãn.
OWN-WORLD: Nền xám Apple, bề mặt trắng, thanh bên là lớp xám thứ hai; một màu nhấn xanh hệ thống cho hành động chính và lựa chọn; xanh lá, cam, đỏ chỉ cho trạng thái. Font hệ thống SF, số dạng bảng. Danh sách nhóm bo góc kiểu Cài đặt iOS, nút phân đoạn, công tắc iOS, bảng kiểu Stripe, lưới ảnh dọc 9:16 kiểu Ảnh. Biểu tượng SVG một nét. Sáng/tối theo máy.
STORY: Mở app là biết máy đang làm gì, kẹt ở đâu, tốn bao nhiêu; một nút làm video; người phụ vào Kho lấy video, chép caption, ghim, xem checklist, đánh dấu đã đăng trong vài giây, kể cả trên điện thoại.
FIRST VIEWPORT: Desktop: thanh bên trái (tên app, 4 mục có biểu tượng và số đếm, dưới cùng là tình trạng Chrome và lịch). Vùng chính: tiêu đề lớn "Làm video" + dải tình trạng ChatGPT/Flow/Facebook bên phải; khối "Đang chạy" kiểu Vercel (tên việc, trạng thái, đồng hồ, 5 bước có thời lượng, nhật ký); bên phải là biểu mẫu "Video mới" (chọn kênh dạng danh sách có ảnh host, ngày, đề tài, nút xanh "Làm video" là hành động chính duy nhất). Điện thoại: tiêu đề lớn, thanh tab dưới đáy kiểu iOS.
FORM: canon (lối ra tiêu chuẩn, anh chọn sau khi xem 3 hướng); chuẩn mực Apple Ảnh/Ghi chú + Stripe/Vercel. seed:433d265b7d234584. Chuyển động trạng thái: bước đang chạy và thanh tiến độ lấp dần 200 ms; không chuyển động trang trí.
FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
