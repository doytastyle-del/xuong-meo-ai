---
name: kich-ban-nhanh
description: Viết 1 kịch bản mẹo vặt TỐT NHẤT cho mỗi kênh sẵn sàng rồi qua cổng kiểm máy (chính sách, an toàn, từ cấm Flow, mồi tương tác, trùng, số từ thoại) là sản xuất, khoảng 2 phút/bài. KHÔNG chấm điểm trước khi làm (anh chốt 24/11/2026): đánh giá bằng view thật sau khi đăng. Dùng khi anh nói "làm 1 video về X", "viết kịch bản", trong /chay-ngay bước 2, hoặc bất cứ khi nào cần kịch bản để sản xuất.
---

# /kich-ban-nhanh: viết 1 bài tốt nhất, qua cổng là làm

**Anh chốt ngày 24/11/2026:** "viết làm sao tốt nhất là được, còn chấm thì phải chờ đăng xong quét có viral không".
- **Số liệu ủng hộ:** chấm mù 40 video kênh mẫu, điểm giám khảo chỉ tương quan 0,18 với view thật. 13 video triệu view thật chỉ được trung vị 68 điểm.
- **Cái giá của việc chấm:** mỗi video tốn thêm 2–4 phút, cộng thời gian viết thêm các bài nháp chỉ để bị loại.
- **Từ nay:**
  - Không gọi giám khảo, không cần ngưỡng điểm.
  - Viết 1 bài tốt nhất cho mỗi kênh.
  - Qua **CỔNG** là sản xuất.
  - Vòng học (`/vong-hoc`) quét view 24 giờ, 72 giờ và 7 ngày: bài viral thì làm tập 2 hoặc biến thể, bài flop thì ghi bài học vào playbook.

Công cụ: `tools/kb_nhanh.py` (chạy dưới 1 giây).

| Lệnh | Việc |
|---|---|
| `goi-viet [--kenh K2]` | Tóm tắt cho biên kịch, đọc 1 lần thay cho 7 file: kênh nào sẵn sàng, playbook, mùa vụ, đề tài đã làm, kho bài, sổ đặt hàng, chủ đề cấm, mẫu JSON |
| `kho [--kenh K2]` | Bài chưa sản xuất đã qua cổng (hoặc có điểm cũ ≥70), kèm góp ý cũ nếu có |
| `kiem <file> [--id ...]` | **CỔNG.** Có LỖI thì thoát mã 1, phải sửa trước khi sản xuất |
| `chon <file> [--ghi]` | Gán mỗi kênh sẵn sàng 1 bài qua cổng (đúng `kenh_de_xuat`, rồi đúng trụ). Bỏ kênh chưa sẵn sàng hoặc đã có video ngày đó |

## CỔNG (không bao giờ nới, đây là luật tối cao số 1)
1. **`kiem` không có LỖI.** Máy kiểm:
   - thiếu trường, thoại vượt số từ;
   - từ Flow dễ chặn (`tu-cam.json`), mồi tương tác (thả tim, like, chia sẻ, tag, gõ chữ, xem đến hết);
   - chất tẩy + axit/giấm trong công thức;
   - caption có từ cấm hoặc quá 5 hashtag;
   - kênh mình đã làm đề tài này trong 60 ngày.
2. **Đọc hết dòng cảnh báo** và tự quyết sửa hay giữ: gạch ngang trong thoại, lưu lại/theo dõi/bình luận, lửa, thuốc hoặc mồi độc, sức khoẻ hoặc trẻ em, con vật trong ảnh, caption thiếu dòng AI, kênh mẫu đã làm cùng vật + cùng công thức.
3. **3 câu tự kiểm** (của `viet-kich-ban`; máy không kiểm được):
   - Đúng vật lý: công thức làm sạch được đúng mức bẩn trong ảnh TRƯỚC, C2 không hứa quá sức.
   - Kết quả nhìn thấy được trong 1 khung hình.
   - ChatGPT và Flow vẽ được: 1 vùng trong tầm tay, ≤4 vật, không con vật, không chữ, không lửa.
4. Luật loại thẳng trong `data/rubric.json` (`loai_thang_ve_0`) vẫn áp dụng.

## Cách viết 1 bài tốt nhất (dùng điều đã học từ giám khảo, khỏi phải gọi lại)
Điểm trừ lặp lại nhiều nhất của giám khảo 23–24/11, viết đúng ngay từ đầu:
- **C1 có nguyên nhân đời thường + hậu quả + gạt cách cũ + "đúng không bà con?"**, rồi công thức + "vầy nè". Ví dụ: "Nấu nồi chè trào ra là đáy nồi cháy đen, chà búi sắt thì trầy hết đúng không bà con? Giấy bạc xài rồi đừng bỏ, vo cục chà vầy nè."
- **Tầng "ủa":** vật quen dùng sai chỗ, ưu tiên đồ bỏ đi (giấy bạc xài rồi, vỏ, bã). Mẹo thợ ai cũng biết (búi sắt, mùn cưa, muối hột ủi bàn ủi) và muối nở làm vật chính thì kéo view xuống.
- **Tương phản màu gắt:** đen trên inox sáng, vàng nâu trên sứ trắng. Tránh đen trên đen, vàng nhạt trên trắng. Vật chiếm 50–55% khung.
- **Không hứa quá cơ chế thật** (5/8 bài ngày 23/11 bị bắt lỗi này). Viết "vết lâu năm thì làm 2 lượt", không viết "khỏi mua nồi mới" khi vết bẩn không làm hỏng đồ.
- **Tra trùng xong mới chọn:** kênh mẫu đã làm cùng vật + cùng công thức mà chỉ được vài chục nghìn view là tín hiệu nhu cầu yếu, đổi vật chính.
- **Đồng bộ:** vật nào có trong công thức thì phải có trong ảnh TRƯỚC và thoại (không để ChatGPT/Flow vẽ lệch).
- **C2:** mở bằng "Đó thấy chưa", có 1 câu tiết kiệm ("khỏi tốn…"), 1 câu an toàn nếu cần, kết bằng câu hỏi thật ("… kể Tư nghe?").
- **Đúng mùa** theo playbook mục 6.

## TỪ 25/11/2026: ChatGPT viết cả kịch bản + prompt (anh chốt)
Làm video bình thường KHÔNG dùng skill này để viết: chạy `tools/chatgpt-lam-bai.sh output/<NGAY>/<NGAY>-<K> --viet-ca ["đề tài"]` — ChatGPT viết kịch bản + 8 khối prompt (câu lệnh gọn có sẵn danh sách đề tài kênh đã làm để tránh trùng), máy tự chạy CỔNG (`kb_nhanh kiem`) + `tach_khoi`, lỗi thì tự nhờ ChatGPT sửa 1 lần, rồi vẽ ảnh. Claude chỉ: chọn đề tài khi cần (theo mục dưới), đọc dòng cảnh báo cổng, 3 câu tự kiểm, soi `cap_doi.jpg`.
Các mục dưới vẫn dùng để **chọn đề tài** (đúng mùa, tầng "ủa", tránh trùng) và khi anh yêu cầu Claude tự viết.

## Chế độ 1 video (anh đặt đề tài, hoặc làm 1 video lẻ cho 1 kênh): khoảng 2 phút
1. `python3 tools/kb_nhanh.py goi-viet --kenh <K>` (1 lệnh).
2. Kho có bài hợp kênh, không có dấu ⚠ "gần đề tài đã làm" → dùng lại, sửa theo góp ý cũ, đặt `viet_lai_tu`. Không có → viết **1 bài tốt nhất** theo mục trên. Nếu anh đặt đề tài thì viết đúng đề tài đó.
3. Ghi `data/kich-ban/<NGAY_DANG>-<K>.json` (đầu file có `ngay`, `ngay_dang_du_kien`, `kenh`), **viết đủ luôn**: hành động 3 nhịp, caption 6 nhịp, `tu_khoa_tra`.
4. `python3 tools/kb_nhanh.py kiem <file>` → sửa hết LỖI, đọc cảnh báo, trả lời 3 câu tự kiểm.
5. `python3 tools/kb_nhanh.py chon <file> --ghi` → sang `/chatgpt-san-xuat`.

## Chế độ hằng ngày (/chay-ngay bước 2): mỗi kênh sẵn sàng 1 bài, khoảng 2 phút/bài
1. `goi-viet` (1 lệnh). Ưu tiên theo thứ tự:
   - "tập 2" của video vừa viral (vòng học truyền vào);
   - đề tài sổ đặt hàng ≥3 lượt;
   - bài trong kho;
   - bài mới đúng trụ và đúng mùa.
2. Mỗi kênh sẵn sàng 1 bài, ghi chung 1 file `data/kich-ban/<NGAY>.json` bằng 1 lệnh Write.
   - **Học được nhanh:** trong các bài của ngày, có 1 bài **khám phá** (vật hoặc hook mới, ghi `dang_thu`), còn lại là **khai thác** (công thức đã thắng). Có ít hơn 3 kênh sẵn sàng thì xen kẽ khai thác/khám phá theo ngày.
3. `kiem <file>` → sửa LỖI → `chon <file> --ghi`.

## Giám khảo: tuỳ chọn, không nằm trong quy trình
Chỉ gọi khi anh muốn ý kiến thứ hai về 1 bài. Cách gọi nhanh: `kb_nhanh.py goi-cham <file> --id <id>` → agent `giam-khao` đọc 1 gói → ghi bằng `ghi-diem`. Điểm chỉ để tham khảo, không phải cổng.

## Ghi nhớ
- Kết quả kiểm máy (`kiem_may`) sinh lại mỗi lần chạy, không sửa tay.
- Sau khi đăng, vòng học ghi view vào `registry.json`. Lúc đó mới biết bài viết tốt hay không. Ghi bài học (có số liệu) vào `data/learnings.md` và playbook.
