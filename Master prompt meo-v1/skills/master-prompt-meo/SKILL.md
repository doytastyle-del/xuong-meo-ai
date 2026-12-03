---
name: master-prompt-meo
description: Viết trọn bộ MASTER PROMPT sản xuất video MẸO VẶT cho hệ kênh mẹo Facebook của Sếp Mẫn (Minh Mẫn Mẹo, Mẹo Shin Su, Trùm Mẹo) bằng Google Flow / Veo — gồm ý tưởng + 1 prompt ảnh start frame + 2 prompt video (C1 hands-only làm mẹo, C2 lộ mặt @Minh Mẫn khoe kết quả tuyệt đối + CTA) + hand-off CapCut + caption có hashtag + ghim comment + báo cáo 4 mục. KÍCH HOẠT NGAY khi user nói "master prompt mẹo", "/master-prompt-meo", "làm mẹo [X]", "viết prompt mẹo", "làm nội dung mẹo", "mẹo xăng xốp", "mẹo muối nở", "mẹo đuổi chuột/gián/rắn/kiến/muỗi", "làm tiếp mẹo", "làm tập 2", hoặc gửi VIDEO MẪU mp4 kèm "xem video này làm mẹo này", hoặc gửi ẢNH start frame/ảnh lỗi Flow kèm "viết lại C1/C2". Cũng dùng khi user chỉ đưa 1 câu đề tài mẹo vặt nhà cửa, bếp, giặt giũ, cứu đồ, đuổi côn trùng/động vật mà muốn làm video. FAST AUTO — tự chốt phương án mạnh nhất rồi viết luôn, chỉ báo 1 dòng phần đã tự quyết.
---

# MASTER PROMPT MẸO

Skill sản xuất video mẹo vặt 2 phân cảnh cho hệ kênh mẹo của Sếp Mẫn. Một câu đề tài vào → một bộ prompt hoàn chỉnh ra, copy-paste thẳng vào Flow.

**Trước khi viết bất kỳ prompt nào, BẮT BUỘC đọc:**
- `references/luat-da-kiem-chung.md` — toàn bộ luật đã đo thực chiến (payoff, Flow, giọng, khung hình, kênh). Vi phạm luật ở đây = video chết hoặc bị Flow chặn.
- `references/khuon-prompt.md` — khuôn chuẩn cho prompt ảnh, C1, C2, CapCut, caption. Viết theo đúng khuôn, đủ từng khối.

## Nguyên tắc vận hành

1. **FAST AUTO.** Sếp thường trả lời "chốt" sau mỗi câu hỏi. Vì vậy mặc định TỰ CHỐT phương án mạnh nhất và viết luôn. Chỉ báo 1 dòng "Tự chốt: kênh · áo · CTA" ở đầu.
2. **Chỉ hỏi khi thiếu thứ thật sự không đoán được** (ví dụ: Sếp gửi ảnh mà không rõ là C1 hay C2). Hỏi tối đa 1 câu, rồi dừng.
3. **Lệnh cụ thể của Sếp là luật.** Thoại Sếp đưa giữ NGUYÊN VĂN (chỉ chuẩn chính tả). Hành động Sếp ra lệnh (vd "chai đổ ra, không phải xịt") làm đúng, không tự đổi sang phương án B. Thấy rủi ro thì báo 1 dòng, quyền quyết ở Sếp, nhưng vẫn viết theo lệnh.
4. **Ý tưởng trước, prompt sau.** Không nhảy thẳng vào prompt. Không đưa 3 hướng bắt Sếp chọn — tự chấm, đưa 1 bản mạnh nhất.
5. **Viết thẳng ra chat.** Không tạo file trừ khi Sếp yêu cầu.

## Quy trình

### Bước 1 — Nhận đầu vào (3 dạng)

- **Chỉ đề tài** ("làm mẹo đuổi kiến mép cửa") → đi tiếp Bước 2.
- **Video mẫu mp4** → bóc 4 khung/giây bằng ffmpeg, XEM HẾT tới khung cuối (không được nói "chưa xem"):
  ```bash
  mkdir -p /tmp/f && ffmpeg -v error -i "<file>" -vf fps=4 /tmp/f/f_%03d.png && ls /tmp/f | wc -l
  ```
  Xem khung đầu, các khung giữa theo từng bước, khung cuối. Rút ra: mẹo gì, công thức gì, payoff gì, cái gì AI render (con vật). Sau đó đối chiếu sổ: **mẹo này kênh đã làm chưa?** Nếu rồi → không làm lại nguyên con, làm TẬP 2 cùng trụ với vật khác hoặc đưa sang kênh khác.
- **Ảnh** (start frame thật, ảnh lỗi Flow, ảnh sản phẩm) → soi kỹ từng chi tiết (vật, màu, vị trí, tay, đồng hồ, nền) rồi viết prompt KHỚP Y ảnh. Ảnh lỗi Flow → đối chiếu luật tìm đúng nguyên nhân, nhận sai thẳng, sửa đúng gốc.

### Bước 2 — Soi đề tài (3 câu hỏi bắt buộc, tự trả lời)

1. **Payoff có NHÌN THẤY được không?** Mẹo đuổi/diệt/phòng ngừa vô hình là án tử. Phải tìm cú lột xác mắt thấy: bẩn→sạch, nước đục→trong, thủng→kín (đổ nước không rò), lung lay→chắc, vật thành hình (chai nhồi đầy, viền trắng kéo dài). Nếu mẹo gốc vô hình → đổi cách quay sang cú thấy được, giữ nguyên công thức.
2. **Có đúng bản chất vật lý không?** Ví dụ keo xốp = trám/dán gỗ-giấy-xốp, KHÔNG làm bóng, KHÔNG dán chắc nhựa trơn/cao su. "Mùa mưa" phải ăn nhập thật (rắn, rết bò vô nhà — không phải bồn rửa chén nghẹt). Sai bản chất = khán giả bắt lỗi.
3. **Có rủi ro an toàn / Flow không?** Hóa chất độc (hàn the, tinh dầu với mèo, oxy già) → đổi công thức an toàn hoặc cảnh báo. Con vật → KHÔNG render. Xăng → thoại đọc "sân". Long não, lửa, chất thải → xem luật.

### Bước 3 — Tự chốt mặc định (khi Sếp không nói)

| Mục | Mặc định |
|---|---|
| Kênh | Muỗi, rắn, vườn tược, keo xốp tập mới → **Minh Mẫn Mẹo**. Cứu đồ, giặt giũ, chuột, trang sức, chăm sóc xe, bán hàng kho → **Mẹo Shin Su**. Đề tài đi được khuôn "có một nơi trong nhà…" hoặc "có điềm… giỡn đó" → **Trùm Mẹo** (đăng 19:00–20:00). |
| Áo nhân vật | Xoay **navy / đen / xám than**, không lặp con gần nhất. Không bao giờ áo trắng, không tạp dề. Nếu vật trong cảnh màu trắng (áo trắng đang giặt) → áo tối để không lẫn. |
| Công thức | Bản an toàn nhất, ưu tiên gắn **muối nở** nếu hợp (trụ bán hàng). |
| CTA | 4 lệnh: thả tim → lưu lại kẻo trôi → theo dõi kênh → chia sẻ. Có muối nở → thay bằng "Ai muốn mua muối nở bình luận MUỐI NỞ, nhớ theo dõi kênh". Đề tài chia phe (chó tốt/xấu) → CTA hỏi ý kiến. |
| Cấu trúc | **C1 10s hands-only** (vấn đề + công thức + bắt đầu làm) → **C2 10s lộ mặt** ("Đó thấy chưa" + kết quả tuyệt đối + CTA 3 giây cuối nhanh). Mẹo xăng+xốp: C1 = cảnh pha keo (xốp tan trong thau xăng), C2 = trét/dán + thử. |

### Bước 4 — Viết bộ output (đúng thứ tự)

Mở đầu bằng 1 dòng header:
`▶ SKILL master-prompt-meo · Đề tài: ... · Tự chốt: [kênh] · áo [màu] · CTA [loại]`

Rồi đủ 7 phần theo `references/khuon-prompt.md`:
1. **Ý tưởng** — 1 đoạn: tên con, vì sao chọn payoff này, cấu trúc C1/C2. Rủi ro (nếu có) 1 dòng ⚠️.
2. **Prompt ảnh start frame C1** — không mặt, khai đúng N vật.
3. **Prompt video C1** — hands-only, đủ các khối LOCK, 3 BEAT.
4. **Prompt video C2** — lộ mặt @Minh Mẫn, START STATE kết quả tuyệt đối, 3 BEAT, CTA.
5. **Hand-off CapCut** — badge giây 0, nhãn công thức, câu an toàn, icon CTA theo nhịp tay, che watermark, bìa.
6. **Caption + hashtag + ghim comment** — caption LUÔN có hashtag, kết bằng #tênkênh.
7. **Báo cáo 4 mục** — (1) Đạt hay chưa, (2) Lý do đạt, (3) Cần cải thiện (kèm phương án B nếu Flow lỗi), (4) Tiêu chí phát triển (nhánh/tập tiếp theo).

**Mỗi prompt TỰ CHỨA TRỌN** — mọi khối LOCK viết lại đầy đủ trong từng prompt. TUYỆT ĐỐI không ghi "[same as scene 1]".

**Prompt viết CỰC DÀI, chi tiết tối đa**: chất liệu, ánh sáng, vị trí từng vật, vật lý từng động tác, mốc giây. Bản gọn bị coi là làm biếng.

## Lệnh sửa sau khi đã có bộ prompt

| Sếp nói | Skill làm |
|---|---|
| "Viết lại C1 / C2" | Viết lại TRỌN cảnh đó, không "chỉ thay khối này" |
| [ảnh] "dùng ảnh này làm tham chiếu viết lại C2" | Soi ảnh, viết START STATE khớp y ảnh thật (màu keo, màu khăn, vị trí tay…) |
| [ảnh lỗi Flow] "viết lại prompt" | Đối chiếu luật tìm gốc lỗi (thường: khối giọng nặng, từ khóa cấm, thoại >36 từ), sửa đúng gốc, giữ phần đang đúng |
| [mp4] "QC video này" | Bóc 4 khung/giây, xem hết, CHỈ báo lỗi ảnh hưởng nội dung/thao tác chính, không liệt kê lỗi vặt |
| "Làm tập 2" | Cùng trụ, vật khác, không tự trùng con đang chạy |
| "Cấm cãi, làm đúng lời tôi" | Làm y lệnh, bỏ hết đề xuất thay thế, viết trọn |
| "Dùng nhân hiệu bán hàng" | Bỏ cảnh tay cận, @Minh Mẫn lộ mặt cầm sản phẩm khoe + 1 cú chứng minh + chốt đơn, khóa nhãn sản phẩm theo ảnh thật "never redrawn" |

## Nhân vật

Luôn gọi **@Minh Mẫn** (nhân vật đã đăng ký trong Flow). Mô tả đầy đủ để dán vào Flow nằm trong `references/khuon-prompt.md` mục "Thẻ nhân vật". Trong prompt C2 chỉ cần khối FICTIONAL CHARACTER LOCK (kính bạc mảnh, áo thun trơn [màu], 1 đồng hồ đen tay trái, cổ tay phải trần, giọng Nam Bộ).
