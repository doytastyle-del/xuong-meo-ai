Làm cho tôi một app chạy trên máy Mac, tự sản xuất video mẹo vặt ngắn (dọc 9:16, khoảng 16 giây) để tôi đăng Facebook Reels. Tôi không rành code, hãy giải thích bằng tiếng Việt dễ hiểu.

App làm 1 video theo các bước:
1. Tôi nhập đề tài.
2. ChatGPT (bản web, tài khoản của tôi) viết kịch bản, lời thoại, prompt từng cảnh, caption; rồi vẽ ảnh TRƯỚC (cảnh bẩn, hỏng) và ảnh SAU (kết quả, cùng khung).
3. Máy kiểm: đủ phần, lời thoại ngắn, không từ cấm. Sai thì nhờ ChatGPT sửa.
4. Google Flow (tài khoản của tôi) làm video từng cảnh 8 giây từ 2 ảnh đó.
5. ffmpeg ghép thành 1 video, chèn ảnh nhỏ của nhân vật ở góc.
6. Lưu vào Kho video kèm caption. Tôi tự đăng.

Các trang: Làm video (nhập đề tài, xem tiến độ), Nhân vật (nhân vật dẫn hư cấu do AI tạo, có ảnh mặt để mọi video giữ đúng mặt), Kho video, Cài đặt.

Kỹ thuật: máy chủ Python chạy ở localhost + giao diện HTML; điều khiển Chrome (hồ sơ riêng, tôi tự đăng nhập) bằng agent-browser hoặc Playwright; ffmpeg; đóng gói thành app Mac.

Lưu ý:
- Bấm chuột bằng toạ độ thật, chờ trang tải xong. Tải tệp lên bằng cách gán thẳng vào ô input, không mở hộp chọn tệp.
- Không nhập mật khẩu, không né chống bot. Bị chặn hay hết tín dụng thì dừng và báo tôi.
- Không tự đăng bài. Nhân vật là người hư cấu, không dùng mặt người thật hay kênh khác. Có tuỳ chọn nhắc gắn nhãn AI khi đăng.
- Nếu có thư mục giao-dien-mau/ thì làm giao diện theo đó.

Làm từng bước nhỏ, bước nào xong cũng chạy thử thật. Trước tiên hỏi tôi: tên app, chủ đề kênh, nhân vật dẫn.
