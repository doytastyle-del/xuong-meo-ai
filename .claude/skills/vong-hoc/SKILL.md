---
name: vong-hoc
description: Vòng học từ số liệu thật của kênh. Chụp số liệu view các Reels, khớp với video agent đã sản xuất, tính view mốc 24h/72h/7 ngày và chỉ số tương đối so với trung vị kênh, tìm yếu tố nào kéo view (trụ, hook, vật, payoff, giờ đăng), cập nhật trọng số playbook, ghi bài học, kích hoạt "tập 2" khi video bùng nổ, đào comment vào sổ đặt hàng, hiệu chỉnh bộ chấm điểm hằng tuần. Dùng trong /chay-ngay Bước 1, khi anh gõ /vong-hoc, "xem số liệu kênh", "video nào đang lên", "báo cáo tuần".
---

# Vòng học (agent `phan-tich` thực hiện)

Hai chế độ: **hằng ngày** (mặc định) và **tuần** (Chủ nhật hoặc khi anh yêu cầu "báo cáo tuần").

## Hằng ngày

### 1. Chụp số liệu
```bash
FLOW_CDP=9222 python3 tools/do_chi_so.py
```
Script này làm các việc sau:
- Quét Reels của **từng kênh** có `page_id`, lưu `data/chi-so/<K>/NGAY.json`.
- Khớp từng Reel với bản ghi `trang_thai=cho_dang` trong `data/registry.json`, theo độ giống caption (≥ 0,6).
- Điền `reel_id` và `ngay_dang`, chuyển `trang_thai` thành `da_dang`.
- Nội suy view tại 24h, 72h, 7 ngày từ các ảnh chụp, tính `chi_so_tuong_doi` = view_72h / trung vị view_72h của 20 video gần nhất **cùng kênh**. So trong cùng kênh vì mỗi kênh có lượng follow khác nhau.
- In bảng tóm tắt.

Không có `page_id` thì dừng, ghi "chưa có kênh". Script lỗi tường đăng nhập → kiểm tra Chrome agent đã đăng nhập Facebook chưa.

### 2. Kích hoạt (luật tự động)
- **Tập 2:** video có view ≥ 800K trong 72 giờ, hoặc `chi_so_tuong_doi` ≥ 3 → thêm vào danh sách "tập 2" trả về cho `/chay-ngay`, kèm trụ, vật, kiểu hook. Có hiệu lực trong 72 giờ sau đó.
- **Không khai tử sớm:** không kết luận một video thất bại trước 7 ngày, vì có video lên sóng lần 2 (40K → 249K).
- **Cảnh báo tụt:** 5 video liên tiếp có `chi_so_tuong_doi` < 0,5 → ghi cảnh báo vào báo cáo, đề xuất tăng tỷ lệ kịch bản khám phá lên 5/10.

### 3. Đào comment (tối đa 5 video mới nhất, 2–3 phút)
Mở từng Reel bằng Chrome agent. Đọc comment hiển thị, tìm các câu dạng "nhà em bị…", "chỉ cách…", "có mẹo nào…". Gom theo đề tài rồi ghi `data/so-dat-hang.md` mục "Comment kênh anh" (đề tài | +lượt | reel_id | ngày).

### 4. Trả về cho người gọi
JSON ngắn:
```json
{"tap2": [...], "dat_hang_moi": [...], "canh_bao": [...], "tom_tat": "2–3 câu"}
```

## Tuần (Chủ nhật)

### 5. Phân tích yếu tố
Chỉ dùng video đã đủ 7 ngày, gộp cả 3 kênh (dùng `chi_so_tuong_doi` nên so được giữa các kênh). Thêm 1 nhãn `kenh` để biết kênh nào đang mạnh hoặc yếu. Với mỗi nhãn (`tru`, `kieu_hook`, `loai_payoff`, `vat_bat_ngo`, `nhanh`, giờ đăng):
- Tính trung bình log(`chi_so_tuong_doi`) và n.
- **Co về giá trị chung khi n nhỏ:** hệ_số = exp( (n × tb_log) / (n + 5) ).
- Nhãn có n < 3 thì chỉ ghi nhận, chưa đổi trọng số.

### 6. Cập nhật playbook
- Trọng số trụ trong `data/playbook.md` mục 2: trọng_số_mới = 0,7 × cũ + 0,3 × hệ_số_thật. Giữ trong khoảng [0,5; 1,6].
- Mẫu hook, vật liệu, loại payoff thắng hoặc thua rõ (n ≥ 3, hệ số ≥ 1,5 hoặc ≤ 0,6) → chuyển lên đầu danh sách hoặc vào mục "Tránh".
- Giả thuyết H1–H4: đủ dữ liệu thì ghi kết luận (xác nhận / bác bỏ) kèm số liệu.
- Ghi mục "Lịch sử thay đổi": ngày, thay đổi gì, số liệu nào.

### 7. Đánh giá kịch bản bằng view thật (thay cho chấm điểm trước, từ 24/11/2026)
Không còn chấm điểm trước khi làm, nên đây là nơi duy nhất đánh giá kịch bản tốt hay dở.
- Với mỗi video đủ 72 giờ và 7 ngày: so view với trung vị kênh. Gắn nhãn **viral** (≥ 2× trung vị hoặc ≥ 800K/72 giờ), **thường**, hoặc **flop** (≤ 0,5× trung vị).
- Viral → đưa vào danh sách "tập 2" và ghi yếu tố thắng (trụ, hook, vật bất ngờ, tương phản) vào playbook. Flop → ghi nghi vấn vì sao (đề tài, hook, hình) vào `learnings.md`, đủ n ≥ 3 cùng yếu tố mới đổi playbook.
- So bài **khai thác** và **khám phá** (`dang_thu`): giả thuyết khám phá nào thắng thì chuyển thành công thức khai thác.

### 8. Bài học + báo cáo tuần
- Ghi `data/learnings.md`: mỗi bài học kèm số liệu.
- Viết `output/bao-cao-tuan/NGAY.md`:
  - Tổng view tuần **từng kênh và cả hệ**, tăng/giảm, follow mới từng kênh.
  - Top 3 và đáy 3 video, vì sao.
  - Yếu tố thắng/thua.
  - Thay đổi playbook.
  - Bài viral / flop và yếu tố kéo view.
  - Đề xuất tuần tới (cần anh duyệt gì).
- Đề xuất sửa `chatgpt/HUONG-DAN-CHATGPT.md` nếu lỗi ảnh hoặc video lặp lại. Chỉ ghi đề xuất, anh duyệt mới sửa.
