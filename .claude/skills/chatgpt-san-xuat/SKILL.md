---
name: chatgpt-san-xuat
description: Đưa 1 kịch bản đã duyệt sang ChatGPT (web, điều khiển qua Chrome agent) để ChatGPT viết bộ prompt sản xuất 8 khối và tạo cặp ảnh tham chiếu TRƯỚC (xấu tột độ) / SAU (wow, sửa từ chính ảnh trước). Claude kiểm lỗi prompt và soi cặp ảnh trước khi chuyển sang Flow. Dùng trong /chay-ngay Bước 4, hoặc khi anh nói "đưa kịch bản này cho ChatGPT", "tạo ảnh trước sau", "làm ảnh tham chiếu".
---

# ChatGPT: bộ prompt + cặp ảnh TRƯỚC/SAU

Đầu vào: `NGAY`, `KB_id` (vd KB03), `MA` (vd 2026-11-24-01). Thư mục làm việc: `D=output/NGAY/MA`.
Công cụ: `tools/chatgpt.sh`, `tools/tao_tin_nhan_chatgpt.py`, `tools/tach_khoi.py`. Đọc `data/ui-notes.md` mục ChatGPT trước.

## 0a. MẶC ĐỊNH (anh chốt 25/11/2026): ChatGPT viết CẢ kịch bản + prompt rồi vẽ ảnh, 1 lệnh
```bash
tools/chatgpt-lam-bai.sh output/NGAY/MA --viet-ca "đề tài anh đặt (bỏ trống = ChatGPT tự chọn đúng mùa)"
```
- Kéo 2 tệp master prompt của kênh (`chatgpt/master-<K>/MASTER-<K>.md` + `KHUON-PROMPT-<K>.md`) + 1 câu chủ đề (kèm đề tài đã làm). ChatGPT trả 9 khối, mỗi khối 1 ô copy (KICH_BAN là JSON). Master dựng từ khung của mình `chatgpt/khuon-master/` (bố cục bản 23/11, anh chốt 25/11). Sửa khung, thẻ nhân vật, từ cấm hay có video mẫu tốt hơn thì `python3 tools/tao_master_kenh.py <K>`.
- Máy: lưu kịch bản vào `data/kich-ban/<MA>.json` (id KB mới) → CỔNG `kb_nhanh kiem` + `tach_khoi` → lỗi thì tự nhờ ChatGPT sửa 1 lần (mã 5 nếu vẫn lỗi) → `kb_nhanh chon --ghi` → TẠO ẢNH TRƯỚC (dọc 9:16, tự kiểm khổ) → TẠO ẢNH SAU (đính kèm ảnh TRƯỚC + mặt chuẩn host) → `cap_doi.jpg`.
- Claude: đọc `kiem_cong.txt` (dòng cảnh báo), 3 câu tự kiểm, soi `cap_doi.jpg` 1 lần → sang Flow.
- `--chi-anh` (Claude viết prompt, ChatGPT chỉ vẽ) chỉ dùng khi anh yêu cầu.

## 0. Cách cũ (ChatGPT viết cả prompt): 1 lệnh chạy liền mạch, không chờ Claude xen giữa
Anh phàn nàn ChatGPT vẽ xong mà lâu mới có lệnh tiếp. Nguyên nhân: mỗi bước phải chờ Claude nghĩ, cộng các lệnh chờ cứng (kiểm ảnh 8 giây/lần + chờ thêm 5 giây, đính kèm chờ cứng 5 giây). Giờ chạy:
```bash
tools/chatgpt-lam-bai.sh "$D" data/kich-ban/<file>.json KB_id     # chạy nền nếu được; in [Ns] từng bước
```
Script tự làm: chat mới → gửi kịch bản → chờ 8 khối → tách khối (lỗi thì tự nhờ sửa 1 lần) → tự kiểm C1/C2 (thoại nguyên văn, PREPARATION SCENE, START STATE, OBJECT COUNT) → TẠO ẢNH TRƯỚC → tải → đính kèm truoc.png + mặt chuẩn host (tự tìm `characters/<K>-mat-chuan.png` hoặc `output/*/*-<K>/ref_mat_*.png`) → TẠO ẢNH SAU theo khối ANH_SAU → tải → `cap_doi.jpg`, chép caption/ghim/capcut, ghi `chatgpt_ket_qua.json` (có `giay_tung_buoc`).
- Mã 0: Claude **soi `cap_doi.jpg` 1 lần** theo mục 3–4 dưới đây và đọc `canh_bao_prompt.txt`. Đạt thì sang Flow; không đạt thì sửa bằng các lệnh tay ở mục 3–4 (SỬA ẢNH TRƯỚC/SAU).
- Mã 3 lỗi giao diện/gửi · 4 ChatGPT báo lỗi/giới hạn (mở chat mới chạy lại; quá giới hạn thì dừng bài) · 5 prompt còn lỗi sau 1 lần sửa (xử lý tay mục 2) · 2 hết giờ.
- Các mục 1–4 dưới đây là cách làm tay, chỉ dùng khi cần sửa.

## 1. Mở cuộc chat mới (mỗi kịch bản 1 cuộc chat)
```bash
mkdir -p "$D"
python3 tools/tao_tin_nhan_chatgpt.py data/kich-ban/NGAY.json KB_id "$D/chatgpt_tin1.txt"
tools/chatgpt.sh moi            # phải in OK
```
- In ra "KHONG_THAY_O_NHAP" → chạy `agent-browser --cdp 9222 snapshot`, tìm ô nhập.
  - Nếu là trang đăng nhập: dừng, báo anh đăng nhập.
  - Nếu giao diện đổi: tìm selector mới, sửa `tools/chatgpt.sh`, ghi lại vào `data/ui-notes.md`.

## 2. Lượt 1: lấy bộ prompt
```bash
tools/chatgpt.sh gui "$D/chatgpt_tin1.txt"
tools/chatgpt.sh cho 240
tools/chatgpt.sh tra-loi "$D/chatgpt_tra_loi_1.txt"
tools/chatgpt.sh url > "$D/chatgpt_url.txt"
python3 tools/tach_khoi.py "$D/chatgpt_tra_loi_1.txt" "$D/prompt"
```
- `tach_khoi.py` báo LOI → gửi ChatGPT đúng danh sách lỗi:
  `tools/chatgpt.sh gui-chu "Sửa các lỗi sau rồi trả lại ĐỦ 8 khối: <dán lỗi>"`
  Sau đó chờ, lưu `chatgpt_tra_loi_2.txt`, tách lại. Tối đa 2 lần sửa.
- Claude đọc nhanh `prompt/c1.txt` và `prompt/c2.txt`, đối chiếu kịch bản:
  - Thoại giữ nguyên văn.
  - C1 có "PREPARATION SCENE ONLY" (vật vẫn bẩn ở giây cuối).
  - C2 có START STATE là kết quả đã xong.
  - Có OBJECT COUNT LOCK.
  Thiếu thì yêu cầu ChatGPT sửa.

## 3. Lượt 2: ảnh TRƯỚC
```bash
N0=$(tools/chatgpt.sh dem-anh | tr -d '"')
tools/chatgpt.sh gui-chu "TẠO ẢNH TRƯỚC"
tools/chatgpt.sh cho-anh "$N0" 300      # ảnh: dùng cho-anh, KHÔNG dùng cho (tin nhắn ảnh không có chữ nên cho luôn hết giờ, 24/11)
tools/chatgpt.sh tai-anh "$D/truoc.png"
```
**Claude soi `truoc.png` (Read) theo danh sách sau, chấm "độ tệ" /10:**
- Vật mục tiêu chiếm 40–60% khung, bẩn hoặc hỏng ở mức 9/10, màu bẩn tương phản mạnh với nền.
- Đúng số vật như khối ANH_TRUOC, không có vật lạ.
- 2 tay vào từ mép phải, đồng hồ đen ở tay TRÁI, cổ tay phải trần, không mặt.
- Không chữ, không nhãn, không logo, không con vật. Vết bẩn không thành hình hay chữ.
- Nhìn như ảnh chụp điện thoại thật (không kiểu 3D, không bóng loáng giả).

Không đạt → `tools/chatgpt.sh gui-chu "SỬA ẢNH TRƯỚC: <lỗi cụ thể, ví dụ: vết cháy quá mờ, phải đen dày bong vảy phủ 70% lòng chảo; bỏ cái muỗng thừa>"`. Tối đa 3 lần. Mỗi lần đạt mới thì ghi đè `truoc.png`.

## 4. Lượt 3: ảnh SAU (sửa từ ảnh TRƯỚC)
```bash
# Cách đã chạy đạt ngay lần 1 (25/11, 26/11): đính kèm ảnh TRƯỚC + mặt chuẩn chú Tư rồi ra lệnh sửa
cp output/2026-11-24/2026-11-24-K2/ref_mat_chu_tu.png "$D/"      # mặt chuẩn host K2 (đã qua Flow, không bị chặn "giống người nổi tiếng")
tools/chatgpt.sh tai-anh-len "$D/truoc.png"; tools/chatgpt.sh tai-anh-len "$D/ref_mat_chu_tu.png"
N0=$(tools/chatgpt.sh dem-anh | tr -d '"')
tools/chatgpt.sh gui-chu "TẠO ẢNH SAU. Ảnh thứ nhất đính kèm là ảnh TRƯỚC vừa tạo. Edit this exact image: giữ NGUYÊN <liệt kê vật/khung>. CHỈ đổi: (1) <vật sạch> (2) <vật phụ> (3) bỏ cả 2 bàn tay (4) thêm chú Tư bên PHẢI... Mặt, tóc, kính ĐÚNG như người trong ảnh thứ hai (nhân vật hư cấu @Chu Tu)..."
tools/chatgpt.sh cho-anh "$N0" 360
tools/chatgpt.sh tai-anh "$D/sau.png"
ffmpeg -v error -y -i "$D/truoc.png" -i "$D/sau.png" -filter_complex "[0]scale=540:960[a];[1]scale=540:960[b];[a][b]hstack" "$D/cap_doi.jpg"   # cỡ cố định: 2 ảnh lệch 1px là hstack lỗi
```
**Claude soi `cap_doi.jpg` (trái TRƯỚC, phải SAU), chấm 2 điểm /10:**
- **Tương phản:** nhìn một lần là thấy lột xác, vật sạch, kín hoặc chắc TUYỆT ĐỐI, không còn vệt sót, không chia nửa.
- **Khớp bối cảnh:** cùng góc máy, khung, nền, vật phụ, hướng sáng. Chỉ vật mục tiêu đổi trạng thái (và tay được thay bằng host).
- Host (nếu có): đúng thẻ nhân vật (mặt, áo trơn, đồng hồ tay trái), mặt 3/4 trong khung, không che vật.

Cả 2 điểm phải ≥ 8. Không đạt → `SỬA ẢNH SAU: <lỗi>`, tối đa 3 lần.
- ChatGPT vẽ lệch bối cảnh nhiều lần → tự đính kèm ảnh trước để ép sửa đúng ảnh đó:
  `tools/chatgpt.sh tai-anh-len "$D/truoc.png"`, rồi `gui-chu "Sửa CHÍNH ảnh này: <lệnh ANH_SAU>"`.
- Host làm hỏng ảnh → yêu cầu ảnh SAU không có người. Host sẽ được thêm ở Flow.

## 5. Kết thúc
- Ghi `$D/chatgpt_ket_qua.json`:
  `{"prompt_dat": true, "lan_sua_prompt": n, "anh_truoc_lan": n, "anh_sau_lan": n, "tuong_phan": 9, "khop": 8, "co_host_trong_anh_sau": true, "chat_url": "..."}`
- Sao `prompt/capcut.txt`, `prompt/caption.txt`, `prompt/ghim.txt` ra `$D/` (đổi tên `capcut.txt`, `caption.txt`, `ghim.txt`).
- Học được gì về giao diện (selector mới, thời gian tạo ảnh, lỗi lạ) → ghi `data/ui-notes.md`.
- Hết lượt tạo ảnh hoặc bị giới hạn → dừng bài này, `trang_thai` = `loi_san_xuat`, lý do "ChatGPT giới hạn tạo ảnh".
