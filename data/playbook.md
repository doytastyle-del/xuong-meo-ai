# PLAYBOOK: công thức sống của kênh

> File này được agent tự cập nhật sau mỗi vòng học. Mỗi thay đổi phải ghi vào mục "Lịch sử thay đổi" kèm số liệu chứng minh.
> Phiên bản 1.0 (23/11/2026) được rút từ 759 Reels của 3 kênh tham chiếu (`data/channel_scan/CONG-THUC-KENH.md`). Khi kênh anh có số liệu riêng, số liệu kênh anh được ưu tiên hơn.

## 1. Định dạng bắt buộc
- 9:16, **2 cảnh × 8 giây, tổng khoảng 16–17 giây.** Từ tháng 8, video ≤18s có trung vị 286K, video >25s chỉ 7,3K.
- **C1 (0–8s), chỉ có tay:** ảnh TRƯỚC (trạng thái tệ nhất) và tay pha hoặc làm mẹo. Thoại gồm nỗi đau, công thức, rồi "vầy nè".
- **C2 (8–16s), host lộ mặt:** ảnh SAU (kết quả tuyệt đối đã đặt sẵn). Host khoe, chứng minh bằng 1 cú, rồi kêu gọi tương tác. Thoại mở bằng "Đó thấy chưa…".
- **Điểm cắt C1→C2 là cú lột xác:** chớp sáng 3 khung và tiếng "ting".
- Ảnh host đặt cố định ở một góc dưới suốt video để làm nhận diện kênh. Có che watermark Veo hay không thì làm theo phương án anh chọn (`config.watermark_phuong_an`, chính sách M2).
- **Kết video bằng câu hỏi thật, không xin thả tim/chia sẻ** (chính sách Meta về mồi tương tác, xem `data/chinh-sach/`).
- **Bật nhãn AI khi đăng** (bắt buộc với video chân thực có giọng AI).

## 2. Trụ nội dung (trọng số khai thác)

| Trụ | Trọng số | Căn cứ |
|---|---|---|
| Sửa chữa nhà bằng đồ bỏ đi (xốp+xăng, nắp chai, keo tự chế: ống nứt, dột, thau thủng, ghế lung lay) | 1,30 | trung vị 622K; video 33M, 27M, 9,5M |
| Vệ sinh cứu đồ cháy, ố (nồi cháy, bồn cầu ố, dầu mỡ tường bếp, rỉ sét) | 1,15 | 22M, 4,4M, 5,8M |
| Côn trùng / gặm nhấm, có bằng chứng nhìn thấy (kiến, gián, chuột, mọt, rắn mùa mưa) | 1,10 | 71 video, nhiều video triệu view; phải quay thành cú thấy được |
| Vườn / cây / hoa (cỏ dại, hoa tươi lâu) | 1,00 | 14M, 3,3M |
| Mẹo bếp nấu ăn (luộc, chiên, nấu nhanh) | 0,90 | trung vị 515K nhưng tỷ lệ hit thấp hơn |
| Giặt giũ / cứu áo quần | 0,90 | Shin Su: "giặt giũ = máy comment" |

## 3. Công thức hook và caption
**Thoại C1 (≤32 từ):** [nỗi đau nhìn thấy] + [gạt cách cũ] + [công thức đồ có sẵn] + "vầy nè".
**Thoại C2 (≤32 từ):** "Đó thấy chưa, [kết quả so sánh đời thường: cứng như bê tông, trắng tinh tươm]" + câu kết gắn giá trị + 1 câu hỏi thật ("Nhà mình còn chỗ nào…, kể em nghe").
**Caption (6 nhịp):**
1. Nỗi đau cụ thể kèm hậu quả.
2. "…đúng không bà con?"
3. "Khỏi [tốn tiền thợ / chà mỏi tay / hoá chất]".
4. Công thức + kết quả.
5. Câu hỏi thật: "Nhà mình bị [X] kiểu nào, kể em nghe 👇".
6. Dòng "Video và nhân vật được tạo bằng AI." rồi tối đa 5 hashtag (#meovat #meohay + 2 hashtag chủ đề + hashtag kênh).

**Mẫu hook đã thắng:**
- "Có một nơi trong nhà ngày nào bà con cũng [dùng] nhưng hổng ai ngờ…" (3,5M)
- "Nghe lời bà con chỉ trong phần bình luận…" (4,4M và 3,6M): dùng khi mẹo lấy từ sổ đặt hàng
- "[Vật] ở quê xài vài năm là [hỏng] đúng không bà con?" (27M)
- "[Việc thường ngày] quên lửa/lỡ tay là [hậu quả], lấy [cách cũ] thì [hỏng thêm]" (22M)

## 4. Luật ảnh TRƯỚC / SAU (lõi tạo cảm giác wow)
- **Ảnh SAU luôn tạo bằng cách SỬA ảnh TRƯỚC** trong cùng cuộc chat ChatGPT. Giữ nguyên góc máy, khung, vật, hướng sáng, chỉ đổi trạng thái của vật mục tiêu.
- **Ảnh TRƯỚC, mức tệ 9/10 nhưng vẫn thật:**
  - Màu bẩn tương phản với nền: đen trên inox, vàng nâu trên sứ trắng, xanh rêu trên ron trắng, đỏ rỉ trên kim loại sáng.
  - Vật mục tiêu chiếm 40–60% khung.
  - Bẩn có độ dày và vân (đóng mảng, bong vảy, chảy sọc).
  - Ánh sáng ban ngày hơi xám lạnh.
- **Ảnh SAU, sạch tuyệt đối như mới mua:** có phản chiếu (inox loáng, men sứ bóng, nước trong veo), ánh sáng ấm hơn một chút. Không chia nửa "bên làm/bên không".
- Vết bẩn luôn là họa tiết ngẫu nhiên, không thành hình hay chữ.
- Không chữ, không nhãn, không con vật trong ảnh.
- Ảnh bìa video lấy khung xấu nhất của C1.

## 5. Kho vật liệu bất ngờ (ưu tiên kết hợp mới)
**Đã thắng:** xốp + xăng (thoại đọc "sân"), nắp chai bia + silicon, đá viên, nước ngọt có ga + bột giặt, dây thun, bẹ chuối + muối hột, mủ mít, màng bọc thực phẩm, giấm + muối + nước rửa chén, sả + tỏi + vôi, vỏ trứng, khoai tây, bã cà phê, vỏ chuối.
**Hạn chế (quá quen, kéo view xuống):** muối nở. Caption có muối nở trung vị 121K so với 344K ở bài không có (n=68, đã bỏ bài bán hàng). Kem đánh răng + muối nở cũng bị giám khảo chấm "quá quen". Chỉ dùng muối nở khi nó không phải vật chính.
**Chưa khai thác (để khám phá):** nến, phấn viết bảng, kem đánh răng, giấy bạc, nước vo gạo, vỏ cam, chanh + muối, cát, lon bia, ống hút, kẹp phơi đồ, bao ni lông, dầu ăn, bột mì, đường cát.

## 6. Lịch mùa vụ
| Thời gian | Đề tài đúng mùa |
|---|---|
| Cuối 11 → hết tháng 1 | Dọn nhà Tết: lư đồng bàn thờ đen xỉn, rèm cửa, quạt bám bụi, bếp ga cháy dầu, cửa kính, ron gạch, bồn cầu, nồi xoong cháy đáy, đồ inox |
| Tháng 1 → Tết (Tết Đinh Mùi 06/02/2027) | Đồ đồng, mâm ngũ quả, hoa chưng Tết tươi lâu, bánh chưng, dầu mỡ sau tiệc |
| Tháng 2 → 4 | Nồm ẩm miền Bắc: tường đổ mồ hôi, mốc tủ, quần áo hôi ẩm, sàn trơn |
| Tháng 5 → 10 | Mùa mưa: dột mái tôn, rắn/rết bò vô nhà, ẩm mốc, muỗi |
| Quanh năm | Bếp, bồn cầu, kiến, gián, chuột, rỉ sét |

## 7. Chiến lược chọn đề tài mỗi ngày
- **7/10 kịch bản khai thác:** trụ trọng số cao, mẫu hook đã thắng, biến thể của video thắng ("tập 2": cùng trụ, vật khác).
- **3/10 kịch bản khám phá:** trụ mới, vật liệu chưa khai thác, mẫu hook mới. Có như vậy kênh mới không bị mắc kẹt một kiểu.
- Ưu tiên 1: "tập 2" của video vừa vượt 800K trong 72 giờ (luật kênh bạn: video bùng nổ kéo các video cùng trụ).
- Ưu tiên 2: đề tài trong `so-dat-hang.md`, dùng mẫu hook "nghe lời bà con chỉ". Chỉ dùng khi đúng là có khán giả hỏi thật, không bịa.

## 8. Tránh
- Bán hàng lộ liễu, link, giỏ hàng (×0,22). Nếu sau này cần bán hàng thì làm luồng riêng, đo bằng đơn hàng.
- Video giới thiệu bản thân, kêu gọi theo dõi (11K–25K).
- Đề tài sức khoẻ, chăm con, nấu món ăn chung chung.
- Câu mồi "gõ CÓ/KHÔNG".
- Chữ "theo dõi" trong caption: trung vị 179K so với 302K (n=16, đã bỏ bài bán hàng). Caption chỉ mời bình luận, không xin theo dõi.
- Tương phản "đen trên đen" (mỡ đen trên khay chống dính đen) và "vàng nhạt trên trắng": giám khảo trừ nặng. Vết bẩn phải tương phản màu với nền.
- Mẹo thợ ai cũng biết (búi sắt nhét lỗ chuột, mùn cưa trám gỗ, muối hột ủi bàn ủi): tầng "ủa" thấp.
- Đăng hơn 1 video/khung giờ: ngày đăng 1 video trung vị 849K, 3 video trở lên chỉ 436K. Nếu đăng 3 video/ngày thì phải cách nhau ≥ 5 giờ, và theo dõi xem có tự ăn phân phối của nhau không (giả thuyết H1).

## 9. Giả thuyết đang thử (A/B)
| Mã | Giả thuyết | Cách thử | Trạng thái |
|---|---|---|---|
| H1 | 3 video/ngày cùng 1 page không làm giảm view từng video so với 1–2 video/ngày | So trung vị view 72h tuần đăng 3/ngày và tuần 2/ngày | chờ dữ liệu |
| H2 | Khung 19–20h không tốt hơn 10h/16h | Xoay vòng giờ đăng, so view 72h | chờ dữ liệu |
| H3 | Chớp sáng + "ting" ở điểm cắt tăng thời lượng xem | Một nửa video có, một nửa không | chờ dữ liệu |
| H4 | Host nữ / giọng khác tạo khác biệt so với kênh bạn | Quyết định khi tạo nhân vật | chờ anh chốt |
| H5 | Câu kêu gọi tương tác ở C2 "Nhà ai bị X bình luận cho em biết nghen" tốt hơn "Thả tim, lưu lại, theo dõi kênh" | Xen kẽ 2 kiểu câu, so view và số comment ở mốc 72h | chờ dữ liệu + chờ kết luận chính sách mồi tương tác |

## 10. Lịch sử thay đổi
- 23/11/2026, v1.0: khởi tạo từ dữ liệu 3 kênh tham chiếu.
- 23/11/2026, v1.2: theo chính sách. Bỏ CTA thả tim/chia sẻ, thêm câu hỏi thật, dòng minh bạch AI, nhãn AI, tối đa 5 hashtag, không che watermark khi anh chưa chọn phương án.
- 23/11/2026, v1.1: sau lần chạy thử (10 kịch bản, cao nhất 85 điểm). Thêm "hạn chế muối nở", "caption không xin theo dõi", "tránh tương phản đen trên đen", "tránh mẹo thợ ai cũng biết", giả thuyết H5.
