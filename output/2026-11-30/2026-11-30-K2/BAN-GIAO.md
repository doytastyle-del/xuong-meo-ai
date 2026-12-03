# BÀN GIAO VIDEO K2 · đăng 30/11/2026

**KB30 · QUẠT BỤI ĐEN THUI, LẤY VỚ CŨ LAU SẠCH TRẮNG**

| Mục | Giá trị |
|---|---|
| Kênh | K2 · CHÚ TƯ MẸO (tạm đặt) · host @Chu Tu |
| Video | `final.mp4` · 16,1 giây · 1080×1920 · có tiếng |
| Giờ đăng gợi ý | 16:00 ngày 30/11 |
| Cách chọn | Anh không đặt đề tài. Em tránh nồi (26, 28, 29/11 đều là nồi) và chọn **quạt máy cánh đóng bụi đen**: đúng mùa dọn nhà Tết (playbook mục 6), kênh mẫu có bài 2,6 triệu và 856K view, kênh mình chưa làm, trụ `do_dien_nha` lần đầu trên K2. Kênh mẫu dùng **cồn + bọc ni lông** (cồn gần mô-tơ là rủi ro an toàn), bài này đổi sang **vớ cũ lủng lỗ + vài giọt nước xả vải** (tra trùng: 0 video cùng công thức). Bài **khám phá** |
| Viết | ChatGPT viết cả kịch bản + 8 khối prompt theo master K2 (`--viet-ca`) |
| Cổng | `kb_nhanh kiem`: 0 lỗi, 1 cảnh báo là CTA 4 lệnh của Mẫn ở C2 (anh chốt 25/11). `tach_khoi`: đạt đủ 8 khối. 3 câu tự kiểm: đạt (xem dưới) |
| Mô hình Flow | Omni 1.2 Flash, tạo trực tiếp (tắt tác nhân), 9:16, 8 giây, x1 |
| C1 / C2 | C1 đạt ngay lần 1 · C2 lần 1 Flow báo "Đã hết thời gian tạo" (hoàn tín dụng), lần 2 đạt |
| Tín dụng Flow đã dùng | 48 (C1 24 + C2 lần 2 24; lượt C2 hỏng Flow báo hoàn tiền) |
| Ảnh ChatGPT | TRƯỚC 2 lần (lần 1 ChatGPT vẽ bừa phong cảnh ruộng bậc thang, lưu `truoc_lan1_sai_canh.png`) · SAU 1 lần (đính mặt chuẩn chú Tư). Tương phản 9/10, khớp bối cảnh 9/10 |
| Watermark | Ảnh chú Tư góc phải dưới che ngôi sao Omni (phương án C), đã soi cả C1 và C2: không lộ |

**Thoại**
- C1: "Quạt chạy suốt mùa nắng, tới Tết bụi đen thui đúng không bà con? Vớ cũ đừng bỏ, nhúng nước pha vài giọt nước xả, vắt ráo lau vầy nè." (30 từ)
- C2: "Đó thấy chưa, trắng tinh, nước xả giúp giảm tĩnh điện, hạn chế bám bụi. Thả tim, lưu lại kẻo trôi, theo dõi kênh, chia sẻ cho người nhà nghen." (30 từ)

**3 câu tự kiểm**
1. Đúng vật lý: vớ ẩm lau được lớp bụi khô trên cánh nhựa; nước xả vải có chất chống tĩnh điện nên bụi bám lại chậm hơn. Thoại và caption chỉ nói "giảm tĩnh điện, hạn chế bám bụi… phần nào", không hứa không bao giờ bám.
2. Kết quả nhìn thấy trong 1 khung: 3 cánh xám đen → trắng tinh, nước trong chén chuyển xám đục, vớ dính bụi.
3. ChatGPT/Flow làm được: đã ra ảnh và 2 cảnh đạt.

## Em đã sửa gì trong lúc làm
- **C1 phóng to 5,3%** (`c1_lan1_goc.mp4` → `c1.mp4`): giây 1,4–2,4 có một mẩu chóp mũi/đầu người lấp ló ở góc trên phải (nhỏ, không nhận ra mặt). Phóng nhẹ, tâm lệch trái-trên, đẩy góc đó ra khỏi khung mà không tốn tín dụng. Ngôi sao Omni vẫn nằm trong vùng ảnh host che.
- **Caption** gom từ 8 đoạn của ChatGPT xuống đúng 5 dòng theo playbook (checklist mục 5). Bản ChatGPT ở `caption_chatgpt_goc.txt`.
- **Ghim**: bỏ chữ "lưu" ở câu đầu ("cho bà con lưu làm" → "cho bà con làm") để không thành mồi "lưu lại".
- **Sửa công cụ**: `tools/chatgpt.sh tra-loi` trước đây chép bằng `innerText`, nên các khung code ngoài màn hình ra rỗng. Máy tưởng ChatGPT thiếu khối C2/CAPCUT/CAPTION/GHIM và dừng mã 5, dù ChatGPT viết đủ ngay lần đầu. Đã sửa để lấy `textContent` cho khung code. `chatgpt-lam-bai.sh --viet-ca` nay gửi kèm nguyên văn khối ANH_TRUOC thay cho lệnh ngắn. Đã ghi vào `data/ui-notes.md`.

## Anh cần kiểm
- **Nghe giọng:** máy không có mô hình chép lời nên em chưa so được thoại. Thoại cả 2 cảnh tắt trước giây 7,9 (cắt ghép ở 8,0), không mất chữ cuối. Anh nghe xem có đúng giọng Nam Bộ không, C1 có đủ tới "vầy nè" không, C2 có đủ CTA tới "nghen" không.
- **Vớ trông như găng tay:** ở C1, lúc xỏ vào tay chiếc vớ trắng trông giống găng tay vải (có ngón cái). Thoại có nói "vớ cũ" nên người xem vẫn hiểu. Vớ cũng được xỏ vào tay đeo đồng hồ (kịch bản ghi tay phải), nhưng đồng hồ không đổi tay suốt cảnh.
- CTA 4 lệnh ở C2 (anh chốt 25/11): rủi ro Meta hạ phân phối và không cho kiếm tiền. Vòng học sẽ so view với các video 23–29/11 không có CTA.

## Caption
Xem `caption.txt` (5 dòng, 5 hashtag: #meovat #meohay #vesinhquatmay #donnhadontet #chutumeo).

## Comment ghim
Xem `ghim.txt`: 6 bước làm, lưu ý (pha nước xả thật loãng, không để nước lọt vô mô-tơ, nhà sản xuất dặn chỉ lau nước sạch thì làm theo), câu hỏi khán giả.

## Chữ CapCut
Xem `capcut.txt`: badge hook "QUẠT BỤI ĐEN THUI? ĐỪNG VỨT VỚ CŨ!" ở tường trống trên quạt, dòng an toàn "RÚT ĐIỆN TRƯỚC KHI LAU QUẠT" ở giây 0–3, nhãn công thức, nhãn thao tác, icon CTA ở C2.

## CHECKLIST TRƯỚC KHI ĐĂNG
- [x] 1. Watermark che theo phương án C anh đã duyệt (ảnh host góc phải dưới). Anh chốt 27/11/2026: không bật nhãn AI, caption không có dòng AI.
- [x] 2. Thoại chỉ có đúng CTA 4 lệnh của Mẫn ở cuối C2. C1, caption, ghim không có thả tim, like, chia sẻ, tag, gõ chữ, lưu lại, theo dõi, "xem đến hết". Câu kết caption/ghim là câu hỏi thật ("…kể Tư nghe coi").
- [x] 3. Caption 5 dòng, 5 hashtag đúng chủ đề, không link, không viết HOA cả câu.
- [x] 4. Không bán hàng, thương hiệu, SĐT, Zalo, link. Chai nước xả vải trơn không nhãn, quạt không logo.
- [x] 5. Không đề tài sức khoẻ (đã dặn ChatGPT bỏ góc "hít bụi, phổi" mà kênh mẫu dùng). Không bôi, uống, xông hoá chất.
- [x] 6. Đồ điện + nước: câu an toàn "rút điện trước khi lau, không để nước lọt vô mô-tơ, để khô rồi mới lắp lồng" có ở CapCut, caption và ghim. Phích cắm đã rút nằm trong hình. Không lửa, không cồn.
- [x] 7. Không trẻ em, không người thật hoặc người nổi tiếng, không mặt/tên/logo kênh khác. Host là nhân vật hư cấu @Chu Tu.
- [x] 8. Cảnh TRƯỚC là bụi bám cánh quạt, không gây ghê.
- [x] 9. 16,1 giây, 9:16, 1080×1920, không lặp đoạn, không ảnh tĩnh, không chửi thề.
- [x] 10. Video mới hoàn toàn, chỉ đăng lên 1 Trang (K2).
- [x] 11. Nói đúng mức ("hạn chế bụi bám lại phần nào"). Mẹo đúng vật lý.
- [x] 12. Không nói host là người thật.
- [ ] 13. Xem trạng thái Trang tuần này (Support home / Professional Dashboard). *(anh làm)*

## File trong thư mục
`final.mp4` · `bia.jpg` · `c1.mp4` (đã phóng 5,3%) · `c1_lan1_goc.mp4` · `c2.mp4` (= `c2_lan2.mp4`) · `truoc.png` · `sau.png` · `cap_doi.jpg` · `*_qc.jpg` · `caption.txt` · `ghim.txt` · `capcut.txt` · `prompt/` · `chatgpt_*.txt` · `chatgpt_ket_qua.json` · `flow_ket_qua.json` · `kiem_cong.txt` · `flow_chay.txt` · `chatgpt_chay.log`
