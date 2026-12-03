# HƯỚNG DẪN SỬ DỤNG XƯỞNG MẸO AI

## Agent làm gì mỗi ngày (hệ 3 kênh, mỗi kênh 1 video/ngày)
1. **Học:** đọc view các video đã đăng, biết cái gì đang thắng, ghi bài học, cập nhật công thức.
2. **Viết 1 kịch bản tốt nhất cho mỗi kênh sẵn sàng**, theo trụ của kênh và đúng mùa.
3. **Qua cổng kiểm máy** (chính sách, an toàn, từ Flow chặn, mồi tương tác, trùng 60 ngày, số từ thoại) là làm. Không chấm điểm trước (anh chốt 24/11): đánh giá bằng view thật sau khi đăng.
4. **ChatGPT** viết prompt và tạo **ảnh TRƯỚC (xấu tột độ)**, rồi **sửa chính ảnh đó thành ảnh SAU (wow)**.
5. **Flow** làm 2 cảnh × 8 giây. Agent kiểm lỗi, render lại cảnh lỗi, ghép video có chớp sáng, tiếng "ting" và ảnh host góc phải.
6. **Bàn giao** `output/<ngày>/`: video, caption, comment ghim, chữ CapCut, báo cáo.
7. **Xem video:** mở **app Xưởng Mẹo**, trang Kho video (mục dưới). Phòng xem cũ vẫn còn (`tools/xem-video.sh`, `http://localhost:8765/XEM-VIDEO.html`).

## Mở app Xưởng Mẹo (cách dùng chính, từ 24/11/2026)
- **Mở:** bấm đúp **`Xưởng Mẹo.app`** trong thư mục dự án (kéo nó lên Dock cho tiện). App mở thành cửa sổ riêng (giao diện ở `http://localhost:8770`, chỉ máy này vào được).
- **Đăng nhập (1 lần):** Cài đặt → Tài khoản: **Đăng nhập ChatGPT ngay trong app** (ChatGPT chạy ngầm trong app, không dùng Chrome của anh) và **Mở cửa sổ Chrome để đăng nhập Flow** (chỉ đăng nhập tài khoản Google có tín dụng Flow ở cửa sổ đó).
- **Làm video:** chọn kênh, ngày đăng (app tự điền ngày trống gần nhất), đề tài nếu muốn, **ảnh vật dụng** nếu muốn (kéo thả, dán hoặc chọn tối đa 3 ảnh: ChatGPT vẽ đúng vật đó, giữ nguyên nhãn), rồi bấm **Làm video**. Có đề tài hoặc ảnh mới thì app tự chọn ngày trống thật, không đụng bài làm dở. App tự làm hết: kịch bản → ChatGPT → Flow → ghép → bàn giao. Màn hình hiện từng bước và nhật ký trực tiếp; có nút **Dừng**. Khoảng 10–14 phút, 48 tín dụng Flow.
- **Ý tưởng:** bấm **Quét kênh** (và app tự quét mỗi ngày từ 6 giờ sáng khi đang mở): app lấy Reels mới của các kênh mẫu, Claude xem khung hình + caption các video từ 1 triệu view rồi đề xuất mẹo tương tự cho kênh mình (đồ rẻ có sẵn, an toàn, không trùng). Mỗi thẻ có **Duyệt và làm** (xếp video vào ngày trống kế tiếp, 48 tín dụng), **Bỏ qua**, bấm ảnh để xem reel gốc. Thêm/xoá kênh mẫu ở Cài đặt → Kênh mẫu. **Cài đặt → Quét ý tưởng:** chọn ngưỡng view (từ 100 nghìn tới 5 triệu, có số video từng ngưỡng), mỗi lần quét xem hết video đạt ngưỡng hay 30/60/100 video, bật/tắt tự quét mỗi sáng; video đã xem thì không xem lại.
- **Chạy cả ngày:** vòng học + 1 video cho mỗi kênh sẵn sàng (giống `/chay-ngay`).
- **Tốc độ video:** video final tự tăng tốc x1,2 cho giọng nói nhanh hơn (khoảng 13,4 giây). Đổi ở `config/kenh.json` → `toc_do_video` (1 = giữ nguyên).
- **Đừng gập nắp MacBook khi đang làm video** (trừ khi cắm sạc và màn hình ngoài): máy ngủ thì app chỉ chạy vài chục giây mỗi 15 phút, 1 video kéo dài cả tiếng. Để máy mở nắp thì app tự giữ máy thức trong lúc làm.
- **ChatGPT hết lượt vẽ ảnh:** bình thường ChatGPT vẽ ảnh, Flow chỉ làm video. Khi ChatGPT báo hết lượt vẽ ảnh của gói, app tự nhờ Nano Banana trong Flow vẽ thay (0 tín dụng) rồi làm tiếp. Ảnh SAU có mặt host vẫn chờ ChatGPT: nếu ChatGPT có lại lượt trong vòng 1 tiếng thì app tự chờ rồi làm tiếp, anh không cần bấm gì. Tắt ở Cài đặt → Flow → "Hết lượt vẽ ảnh ChatGPT thì vẽ bằng Flow" (tắt thì video dừng, chờ có lượt lại).
- **Flow hết tín dụng:** app dừng và báo "Flow HẾT hoặc KHÔNG ĐỦ TÍN DỤNG". Kịch bản và ảnh đã làm được giữ lại; nạp thêm hoặc chờ Flow đặt lại hằng tháng rồi bấm **Chạy lại**.
- **Ngôn ngữ video:** ở trang **Nhân vật**, mỗi nhân vật chọn Tiếng Việt hoặc Tiếng Mông Cổ. Tiếng Mông Cổ thì lời thoại, caption, ghim, chữ CapCut đều bằng tiếng Mông Cổ; Kho video có thêm "Bản dịch tiếng Việt" để anh đọc. Câu kêu gọi cuối video (CTA) sửa được ngay trong form; bản tiếng Mông Cổ có sẵn là bản dịch nháp, nên nhờ người biết tiếng Mông Cổ đọc lại.
- **Số phân cảnh:** mỗi kênh chọn 2–8 cảnh ở trang **Nhân vật** (mỗi cảnh 8 giây, 24 tín dụng). Đổi số cảnh thì Opus viết lại prompt mẫu của kênh. Cảnh đầu và các cảnh giữa chỉ có tay làm mẹo từng bước, cảnh cuối host khoe kết quả + lời kêu gọi. 2 cảnh là như cũ.
- **Kho video:** xem video, ảnh trước/sau, chép caption và comment ghim, xem checklist. Đăng xong thì dán link Reel vào để vòng học theo dõi view.
- **Lịch sử:** mọi lần chạy (bấm tay hoặc theo lịch) kèm nhật ký.
- **Cài đặt:** **đổi ảnh góc video** từng kênh (ảnh host che watermark Flow; app cắt đúng khung, kéo chỉnh vị trí, ảnh cũ cất ở `characters/_cu/`), bật lịch chạy mỗi ngày, đổi chế độ Chrome agent (có cửa sổ, chạy ẩn, ngoài màn hình), kiểm đăng nhập.
- Việc nào cũng **xếp hàng, chạy lần lượt** (cả quy trình dùng chung 1 Chrome agent). Khi app đang làm video, đừng chạy tay `chatgpt.sh`/`flow.sh`.
- App không tự đăng, không bình luận, không nhắn tin thay anh. Bộ não là Claude Code đã cài trên máy, không cần API key.
- Sửa code app xong: `app/khoi-dong.sh --lai`. Tắt app: `app/khoi-dong.sh --tat`.

## Cài đặt lần đầu (khoảng 15 phút)
1. **Mở Chrome riêng của agent** (hồ sơ Chrome tên **"LÀM VIDEO FLOW"**): trong Claude Code gõ `! tools/mo-chrome-agent.sh` (hoặc chạy trong Terminal).
2. Trong cửa sổ Chrome vừa mở, **anh tự đăng nhập**:
   - chatgpt.com (tài khoản có tạo ảnh)
   - flow.google.com (tài khoản Google có credit Flow)
   - facebook.com (tài khoản quản lý page)

   Từ lần sau Chrome nhớ đăng nhập. Đừng đóng cửa sổ này khi agent đang chạy.
   Muốn Chrome agent chạy ẩn, không hiện cửa sổ: `tools/mo-chrome-agent.sh --an` rồi kiểm bằng `tools/thu-che-do-an.sh` (chi tiết trong `BAN-GIAO-VSCODE.md`). Cần đăng nhập lại thì mở `tools/mo-chrome-agent.sh --hien`.
3. **Chốt 3 host cho 3 kênh:** đọc gợi ý trong `characters/K1-nhan-vat.md`, `K2-…`, `K3-…` rồi nói với agent, ví dụ "K1 host nữ 35 tuổi Miền Tây, K2 chú Tư 45 tuổi, K3 nam 28 tuổi". Agent điền thẻ và nhờ ChatGPT tạo ảnh mặt chuẩn + ảnh khoanh tay cho góc video của từng kênh.
4. **Điền 3 kênh:** gửi agent link 3 page (dạng `facebook.com/profile.php?id=...`) + tên kênh, agent tự điền `config/kenh.json` → `cac_kenh` (K1, K2, K3).

## Khi tạo 3 page Facebook
- Bio mỗi page ghi thêm: "Nhân vật host do AI tạo ra."
- 3 page phải khác nhau rõ ràng về tên, ảnh đại diện, ảnh bìa, host. Không đăng cùng 1 video lên 2 page (Meta giảm phân phối nội dung trùng).

## Mỗi lần đăng video (bắt buộc)
- **Không bật nhãn AI, caption không có dòng AI** (anh chốt 27/11/2026). Rủi ro đã biết: Meta ghi video AI chân thực phải gắn nhãn, không gắn có thể bị phạt; Luật AI 134/2025 yêu cầu dấu hiệu nhận biết (xem `data/chinh-sach/LUAT-CHINH-SACH.md` A1, A5).
- Làm theo **CHECKLIST TRƯỚC KHI ĐĂNG** in trong báo cáo của từng video (13 mục, lấy từ `data/chinh-sach/LUAT-CHINH-SACH.md`).
- Tuần 1 lần: xem trạng thái Trang (Professional Dashboard): có bị hạn chế đề xuất hoặc kiếm tiền không.

## Chạy hằng ngày
- **Chạy tay:** mở Claude Code trong thư mục này, gõ `/chay-ngay`.
- **Chạy tự động** (sau khi đã chạy tay ổn 3–5 ngày): `! tools/cai-lich.sh 06:30`. Máy Mac phải bật và không ngủ lúc 6:30, Chrome agent sẽ tự mở. Gỡ lịch: `! tools/cai-lich.sh go`.
- **Sau khi đăng video:** không cần báo agent. Lần chạy sau agent tự khớp video theo caption. Nếu anh sửa caption nhiều quá, agent có thể không khớp được. Khi đó báo agent "video mã X là reel <link>".

## Các lệnh khác
| Lệnh | Khi nào dùng |
|---|---|
| `/vong-hoc` | Xem số liệu và video đang lên ngay lúc này. Chủ nhật agent tự làm báo cáo tuần. |
| `/viet-kich-ban` | Chỉ cần ý tưởng, chưa sản xuất. |
| `/cham-diem` | Chấm 1 kịch bản anh tự nghĩ. |
| `/quet-kenh` + link | Phân tích một kênh đối thủ mới. |

## Quyền của anh, agent không tự làm
- Đăng bài, bình luận, nhắn tin (mặc định `tu_dang: false`).
- Sửa `chatgpt/HUONG-DAN-CHATGPT.md`, `config/kenh.json`, thẻ nhân vật. Agent chỉ đề xuất.
- Đổi bộ chấm điểm quá ±3 điểm/tiêu chí/tuần.
- Mua credit, đổi cài đặt tài khoản.

## Chi phí cần biết
- **Flow:** khoảng 2–4 lần render video mỗi bài (2 cảnh + render lại), nhân 3 bài/ngày. Xem số credit còn lại trong Flow.
- **ChatGPT:** khoảng 2–6 ảnh mỗi bài. Gói Plus có giới hạn số ảnh theo giờ. Nếu chạm giới hạn, agent dừng bài đó và ghi báo cáo.
