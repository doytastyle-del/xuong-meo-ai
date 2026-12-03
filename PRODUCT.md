# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
- **Anh (chủ hệ kênh):** vận hành 3 kênh Facebook Reels mẹo vặt nhà cửa (K1, K2, K3, mỗi kênh 1 host AI riêng, 1 video/ngày). Bấm làm video, theo dõi tiến độ, duyệt kết quả, đăng bài, xem view.
- **Người phụ (nhân viên hoặc người nhà):** vào lấy video, caption, comment ghim để đăng lên Facebook, đánh dấu đã đăng, theo dõi view. Không cần hiểu quy trình bên trong.
- Dùng ngang nhau trên máy Mac (bàn làm việc, màn hình lớn) và điện thoại (xem video, chép caption để đăng Facebook ngay trên máy).

## Product Purpose
Xưởng Mẹo biến 1 cú bấm thành 1 video Reels 16 giây hoàn chỉnh: viết kịch bản theo playbook, ChatGPT làm prompt và ảnh TRƯỚC/SAU, Google Flow (Veo) làm 2 cảnh 8 giây, ghép, kiểm lỗi, bàn giao kèm caption, comment ghim và checklist chính sách. Thành công là: mỗi kênh sẵn sàng có 1 video đạt chuẩn mỗi ngày, người đăng lấy đủ thứ cần trong vài giây, và view thật sau khi đăng quay về dạy cho lần viết sau.

## Positioning
Không phải trình dựng video hay kho template: đây là xưởng sản xuất nội dung chạy tự động bằng các công cụ AI anh đã có tài khoản (Claude Code, ChatGPT, Google Flow), điều khiển một Chrome riêng, theo playbook rút từ 759 Reels kênh mẫu và số liệu view của chính kênh mình. Đánh giá bằng view thật, không chấm điểm trước.

## Operating Context
- Chạy trên máy Mac của anh: app web ở `localhost:8770`, máy chủ Python (`app/server.py`), Chrome agent riêng (hồ sơ "LÀM VIDEO FLOW", cổng 9222).
- Một video mất khoảng 10–14 phút, tốn khoảng 48 tín dụng Flow. Việc chạy lần lượt theo hàng đợi (dùng chung 1 Chrome agent). Có lịch tự động chạy mỗi ngày.
- Đăng bài làm tay trên Facebook (`tu_dang` = false): dán caption (anh chốt 27/11/2026 không bật nhãn AI), ghim comment, theo checklist trước khi đăng; rồi dán link Reel vào app để vòng học theo dõi view 24 giờ, 72 giờ, 7 ngày.
- Vật liệu thật mỗi video: `final.mp4` (9:16, 16 giây), ảnh bìa, ảnh TRƯỚC/SAU, caption, comment ghim, chữ CapCut, BAN-GIAO.md có checklist.

## Capabilities and Constraints
- Làm 1 video (chọn kênh, ngày đăng, đề tài tuỳ chọn); chạy cả ngày; vòng học; kiểm đăng nhập; đổi chế độ Chrome agent; lịch tự động; kho video; lịch sử chạy với nhật ký từng bước; đánh dấu đã đăng.
- Chỉ kênh "sẵn sàng" (đã chốt host + có dự án Flow) mới làm được; hiện chỉ K2. Mỗi kênh tối đa 1 video/ngày.
- Bước sản xuất: Kịch bản → ChatGPT → Flow → Kiểm tra → Bàn giao (chạy cả ngày có thêm Vòng học ở đầu).
- App không tự đăng, không bình luận, không nhắn tin thay anh.
- **Chưa quyết:** mở app từ điện thoại trong mạng nhà và tài khoản/mã PIN cho người phụ. Hiện máy chủ chỉ nghe `127.0.0.1` (chỉ máy Mac vào được).
- Ngôn ngữ giao diện: tiếng Việt, xưng hô thân mật (app gọi người dùng là "anh", tự xưng "em" trong thông báo).

## Brand Commitments
- Tên: **Xưởng Mẹo**. Kênh K2 hiện là "CHÚ TƯ MẸO (tạm đặt)" với host chú Tư (`characters/K2-avatar.png`). Tên K1, K3 chưa đặt.
- Không dùng mặt, tên, logo kênh khác (kể cả kênh tham chiếu).
- **Giao diện app theo kiểu chuẩn, không làm theme riêng** (anh chọn 24/11/2026, sau khi xem 3 hướng dựng thử: biển hiệu kẻ tay, tờ lịch, bảng giờ xe). Chuẩn mực độ kỹ: app của Apple (Ảnh, Ghi chú) và bảng điều khiển Stripe / Vercel.

## Evidence on Hand
- 5 video K2 thật (23–27/11/2026) trong `output/2026-11-2*/…-K2/`: final.mp4, bia.jpg, truoc.png, sau.png, caption.txt, ghim.txt, BAN-GIAO.md.
- Ảnh host K2: `characters/K2-avatar.png`. K1, K3 chưa có ảnh.
- Chưa có số view thật nào (chưa video nào được đánh dấu đã đăng). Không bịa số view, tên kênh, hay số liệu hiệu quả.

## Product Principles
1. Một cú bấm phải ra video; mọi lựa chọn khác có giá trị mặc định đúng.
2. Luôn nói rõ máy đang làm gì, đang kẹt ở đâu, tốn bao nhiêu tín dụng.
3. Người đăng lấy được video + caption + ghim + checklist trong vài giây, trên cả điện thoại.
4. View thật là thước đo; giao diện không chấm điểm hay hứa trước.
5. An toàn trước tốc độ: không tự đăng, không bỏ qua checklist chính sách.

## Accessibility & Inclusion
Người phụ có thể không rành công nghệ: chữ đủ lớn, nhãn tiếng Việt rõ nghĩa, thao tác chính bấm được bằng ngón tay trên điện thoại.
