# NHẬT KÝ BÀI HỌC

> Mỗi bài học = 1 mục: ngày · quan sát (có số liệu) · kết luận · hành động đã làm (sửa playbook/rubric/hướng dẫn ChatGPT).
> Không ghi cảm tính. Không có số liệu thì không ghi.

## 23/11/2026: Bài học khởi tạo từ 3 kênh tham chiếu
- **Định dạng:** Minh Mẫn Mẹo đăng 149 video dài khoảng 40 giây (tháng 4–7) được 0,5K–5K view. Chuyển sang 2 cảnh khoảng 16 giây (05/08) thì ngay hôm đó đạt 70K–842K. Kết luận: độ dài 2 cảnh khoảng 16 giây là điều kiện bắt buộc.
- **Bán hàng:** bài có link/giỏ hàng trung vị 113K, so với khoảng 510K của bài thường (Trùm Mẹo). Kết luận: luật loại thẳng.
- **Hook:** caption có "đúng không bà con" trung vị 854K, không có thì 507K. Kết luận: đưa vào mẫu caption.
- **Mật độ đăng:** ngày đăng 1 video trung vị 849K, ngày đăng 3 video trở lên 436K (Trùm Mẹo). Kết luận: giả thuyết H1, cần kiểm chứng trên kênh anh.
- **Rủi ro:** cả 3 kênh tham chiếu giảm 3–6 lần trong tháng 11/2026. Kết luận: kênh anh phải có điểm khác biệt (nhân vật, giọng, góc đề tài), không sao chép y nguyên.

## 23/11/2026: Lần chạy thử đầu tiên (10 kịch bản, giám khảo độc lập)
- **Kết quả:** 0/10 bài đạt 95. Cao nhất KB03 lư đồng tương cà 85, còn lại 65–75. Không bài nào bị loại thẳng.
- **Biên kịch tự tra trùng sai 3/10 bài** (ron tủ lạnh, nồi chiên, rêu sân đều đã có ở kênh tham chiếu). Hành động: tạo `tools/tra_trung.py`, bắt buộc chạy cho mỗi kịch bản; giám khảo không tin phần biên kịch tự khai.
- **Lỗi chung khiến điểm thấp:**
  - Tầng "ủa" yếu: mẹo thợ ai cũng biết, kem đánh răng + muối nở.
  - Tương phản yếu: đen trên đen, ố vàng nhạt trên nền trắng, vật quá nhỏ.
  - Kết quả vô hình: van cao su chống côn trùng.
  Hành động: thêm vào mục "Tránh" của playbook v1.1, thêm vòng ý tưởng bổ sung khi có ít hơn 3 bài ≥85.
- **Muối nở:** caption có muối nở trung vị 121K, không có 344K (n=68, đã bỏ bài bán hàng). Hành động: đưa vào nhóm hạn chế.
- **"theo dõi" trong caption:** trung vị 179K so với 302K (n=16). Mẫu nhỏ nên chỉ áp cho caption, câu nói trong video để thử A/B (H5).
- **Bộ chấm có thể đang quá chặt:** giám khảo tự nhận các video mốc ~70 (17K, 27K) nếu chấm theo cách của mình chỉ được 62–66. Theo giám khảo, kể cả sửa hết điểm trừ thì trần của từng bài vẫn dưới 95. Hành động: chạy hiệu chỉnh chế độ B trên dữ liệu cũ để kiểm tra video 22–33M có đạt ≥95 dưới bộ chấm này không.

## 23/11/2026: Hiệu chỉnh mù bộ chấm (40 caption kênh mẫu, giấu view)
- **Kết quả:** Spearman tổng điểm ↔ log(view) = 0,18. Phần đầu thang đáng tin: 2/2 bài ≥95 thật sự nổ (920K, 22M), bài 91 điểm đạt 2,3M. Phần giữa phân biệt kém: nhóm <80 và nhóm 80–89 đều có trung vị khoảng 500K.
- **Tiêu chí:** hook nỗi đau dự đoán tốt nhất (+0,38), sau đó tiết kiệm (+0,18), tầng ủa (+0,16). Khả thi AI và vật lý gần 0 vì đây là điều kiện sản xuất, không quyết định view. Hành động: rubric v1.2 tách 2 tiêu chí này thành cổng ĐẠT/KHÔNG, tăng trọng số hook lên 22.
- **Loại thẳng:** bán hàng có thương hiệu/link 10K–29K (đúng là tụt view). Nhưng câu "bình luận MUỐI NỞ" vẫn đạt 499K–814K, và 1 video sức khoẻ (rụng tóc) đạt 2,3M. Hành động: vẫn loại khỏi luồng kéo view (bán hàng làm luồng riêng; sức khoẻ có rủi ro chính sách), nhưng ghi rõ căn cứ.
- **Hạn chế:** chấm từ caption, không có hình nên tiêu chí tương phản chưa đo được. Hiệu chỉnh thật phải đợi ≥15 video của chính 3 kênh đủ 7 ngày.

## 23/11/2026: Vòng 2 (rubric 1.3 + luật chính sách)
- **Kết quả:** 1/8 đạt 95 (KB11 lư đồng bàn thờ + tương cà, đúng mùa Tết, cho K2). Các bài khác: KB18 tường sáp màu + máy sấy 89, KB15 ghế nhựa dầu ăn 83, KB12 81, KB13 81, KB17 78, KB16 71. KB14 bột mì bị loại vì không qua cổng vật lý.
- **Lỗi lặp lại nhiều nhất:** ảnh TRƯỚC hoặc câu C2 hứa quá cơ chế thật (5/8 bài). Hành động: thêm bước soát "không hứa quá sức của công thức" vào viet-kich-ban.
- **Đề tài từng flop ở kênh mẫu** (tường vẽ bậy 58K) kéo điểm phổ quát xuống dù hình mạnh. Hành động: khi tra trùng thấy bài cùng đề tài <100K thì coi đó là tín hiệu nhu cầu yếu.
- **Mẫu thắng:** đồ thờ cúng hoặc đồ Tết + vật quen dùng sai chỗ (tương cà) + lột xác màu cực gắt (đen xỉn → vàng óng). Kênh mẫu có các bài đánh bóng bạc/đồng xỉn 1,3–4,5M.

## 24/11/2026: Bỏ chấm điểm trước khi làm (anh chốt)
- **Quyết định:** không dùng giám khảo và ngưỡng điểm để chọn bài. Mỗi kênh sẵn sàng viết 1 bài tốt nhất. Qua cổng `tools/kb_nhanh.py kiem` (chính sách, an toàn, từ cấm Flow, mồi tương tác, trùng kênh mình, số từ) cộng 3 câu tự kiểm là sản xuất. Đánh giá bằng view thật ở vòng học (vong-hoc mục 7: viral/thường/flop so trung vị kênh).
- **Số liệu:** chấm mù 40 caption kênh mẫu 23/11 cho Spearman điểm↔log(view) = 0,18. 13 video ≥1 triệu view thật chỉ được trung vị 68 điểm, 1/13 đạt 95. Chấm tốn 2–4 phút mỗi video, cộng thêm thời gian viết bài nháp để loại.
- **Điều giám khảo dạy được, đã đưa vào mục "Cách viết 1 bài tốt nhất" của kich-ban-nhanh:** C1 có nguyên nhân + hậu quả + gạt cách cũ + "đúng không bà con"; đồ bỏ đi dùng sai chỗ; tương phản màu gắt; không hứa quá cơ chế; đồng bộ vật giữa công thức, ảnh và thoại; tra trùng thấy bài cũ flop thì đổi vật.
