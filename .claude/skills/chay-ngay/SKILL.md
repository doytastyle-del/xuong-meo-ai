---
name: chay-ngay
description: Chạy trọn quy trình sản xuất 1 ngày của Xưởng Mẹo AI. Gồm vòng học từ số liệu thật (đánh giá video bằng view), viết 1 kịch bản tốt nhất cho mỗi kênh sẵn sàng và qua cổng kiểm máy (không chấm điểm trước, anh chốt 24/11/2026), ChatGPT viết prompt và tạo ảnh TRƯỚC/SAU, Flow làm 2 cảnh video, ghép video và bàn giao báo cáo. Dùng khi anh gõ /chay-ngay, "chạy hôm nay", "làm video hôm nay", "sản xuất ngày", hoặc khi lịch tự động gọi.
---

# /chay-ngay: quy trình 1 ngày

Đọc `CLAUDE.md` (luật tối cao) và `config/kenh.json` trước khi làm. Đặt `NGAY` = ngày hôm nay (YYYY-MM-DD). Mọi file của ngày nằm trong `data/kich-ban/NGAY.json` và `output/NGAY/`.

## Bước 0: Kiểm tra điều kiện (tối đa 2 phút)
1. Với mỗi kênh trong `config.cac_kenh`: nếu thẻ nhân vật còn "CHỜ ANH CHỐT" hoặc chưa có `flow_project_url` thì kênh đó **chưa sẵn sàng sản xuất**. `page_id` chỉ cần khi tự đăng; hiện `tu_dang` = false nên chưa cần. K2 đã sản xuất khi `page_id` còn null. Nếu cả 3 kênh đều chưa sẵn sàng:
   - Vẫn chạy Bước 1–2 (vòng học + kịch bản cho kho).
   - Bỏ Bước 4–5 (sản xuất).
   - Ghi trong báo cáo việc gì còn thiếu.
2. Kiểm tra Chrome agent (hồ sơ Chrome **"LÀM VIDEO FLOW"**): chạy `tools/mo-chrome-agent.sh`. Script tự mở Chrome nếu chưa chạy, in tên hồ sơ, và báo LỖI nếu cổng 9222 đang là một Chrome khác. Không dùng hồ sơ Chrome nào khác của anh.
3. Kiểm tra đăng nhập bằng `agent-browser --cdp 9222 open <url>` rồi `snapshot`, lần lượt chatgpt.com và Flow. Chưa đăng nhập → bỏ phần sản xuất, báo anh đăng nhập.

## Bước 1: Vòng học (bỏ qua nếu registry chưa có video nào đã đăng)
Giao cho agent `phan-tich` (Agent tool, subagent_type `phan-tich`) chạy skill `vong-hoc` ở chế độ hằng ngày. Nhận về:
- Danh sách **"tập 2" ưu tiên** (video vượt 800K trong 72 giờ).
- Đề tài mới trong sổ đặt hàng.
- Thay đổi trọng số playbook.

## Bước 2: Viết kịch bản, qua cổng, chọn (skill `kich-ban-nhanh`, chế độ hằng ngày)
**Không chấm điểm trước khi làm** (anh chốt 24/11/2026; điểm giám khảo chỉ tương quan 0,18 với view thật). Video được đánh giá bằng view thật ở vòng học.
1. `python3 tools/kb_nhanh.py goi-viet` (1 lệnh).
2. Viết **1 bài tốt nhất cho mỗi kênh sẵn sàng**, ghi chung vào `data/kich-ban/NGAY.json`. Ưu tiên theo thứ tự:
   - "tập 2" từ Bước 1;
   - đề tài sổ đặt hàng ≥3 lượt;
   - bài trong kho;
   - bài mới đúng trụ kênh và đúng mùa.
   Trong ngày có 1 bài khám phá (ghi `dang_thu`), còn lại khai thác. Nội dung và chuẩn viết theo `viet-kich-ban` và mục "Cách viết 1 bài tốt nhất" của `kich-ban-nhanh`.
3. **CỔNG:** `kb_nhanh.py kiem` không còn LỖI, đã đọc cảnh báo, trả lời 3 câu tự kiểm (đúng vật lý, kết quả nhìn thấy, ChatGPT/Flow làm được). Không qua cổng thì sửa, hoặc viết bài khác cho kênh đó.
4. `kb_nhanh.py chon data/kich-ban/NGAY.json --ghi`: gán mỗi kênh sẵn sàng 1 bài qua cổng (đúng `kenh_de_xuat`, rồi đúng trụ). Bỏ kênh chưa sẵn sàng (thẻ nhân vật "CHỜ ANH CHỐT" hoặc chưa có `flow_project_url`) và kênh đã có video cho NGAY trong registry.

## Bước 4: Sản xuất (chạy GỐI ĐẦU để nhanh)
**Trước khi chia bài:** kênh nào trong `data/registry.json` đã có video làm sẵn cho NGAY (`ngay_dang_goi_y` = NGAY, ví dụ video anh đặt làm riêng hôm trước) thì KHÔNG sản xuất thêm cho kênh đó (mỗi kênh tối đa 1 video/ngày).
Với mỗi bài được chọn, đặt mã `MA` = `NGAY-<mã kênh>` (ví dụ `2026-11-24-K1`), thư mục `output/NGAY/MA/`. Dùng thẻ nhân vật, giọng, hashtag và avatar **của kênh đó**:
1. Skill `chatgpt-san-xuat`: ChatGPT trả bộ prompt và tạo ảnh `truoc.png`, `sau.png`. Claude soi cặp ảnh, tương phản và độ khớp phải ≥ 8/10.
2. Skill `flow-san-xuat`: chạy `tools/flow-lam-canh.sh output/NGAY/MA`, **chạy nền** (Bash `run_in_background`). Script gửi C1 + C2 song song, chờ, tải về, kiểm lỗi, ghép `final.mp4`.

**Chạy lần lượt** từng bài: ChatGPT → Flow → bài kế. Flow Omni giờ chỉ mất 2–3 phút mỗi bài.
- **Chưa gối đầu:** `chatgpt.sh` đổi tab đang chọn của Chrome agent. Nếu chạy cùng lúc với script Flow, script Flow có thể bấm nhầm sang tab ChatGPT. Chưa kiểm chứng an toàn thì không chạy song song.
- Không chạy 2 lệnh `flow-lam-canh.sh` cùng lúc (cùng 1 tab Flow).
- Thời gian ước tính (đo 24/11): 1 video khoảng 12–14 phút (kịch bản 2, ChatGPT 4, Flow 2–3, soi và bàn giao 3); 3 video khoảng 40 phút.
3. Ghi `caption.txt`, `ghim.txt`, `capcut.txt` (lấy từ bộ prompt ChatGPT) và `bia.jpg` (khung xấu nhất C1).
4. Thêm bản ghi vào `data/registry.json`:
```json
{"ma": "MA", "kenh": "K1", "ngay_tao": "NGAY", "tieu_de": "...", "tru": "...", "kieu_hook": "...", "vat_bat_ngo": ["..."], "loai_payoff": "...", "nhanh": "khai_thac|kham_pha", "diem": 96, "diem_chi_tiet": {}, "caption": "...", "gio_dang_goi_y": "<gio_dang của kênh>", "trang_thai": "cho_dang", "reel_id": null, "ngay_dang": null, "views": {}, "chi_so_tuong_doi": null}
```
Bài nào bị chặn (ảnh lỗi 3 lần, Flow lỗi 3 lần, hết credit) thì `trang_thai` = `loi_san_xuat`, kèm lý do. Chuyển sang bài kế tiếp.

## Bước 5: Bàn giao
Viết `output/NGAY/BAO-CAO.md`:
- Bảng kịch bản trong ngày: kênh, tiêu đề, trụ, nhánh (khai thác/khám phá, `dang_thu`), kết quả cổng (LỖI đã sửa, cảnh báo giữ lại).
- 3 video, mỗi kênh 1 video: kênh, đường dẫn `final.mp4`, giờ đăng của kênh (`cac_kenh[].gio_dang`), caption, ghim.
- Lỗi và việc còn thiếu (cảnh nào render lại, vì sao).
- Từ vòng học: tập 2 đã đưa vào, bài học mới.
- Credit đã dùng ước tính (số lần render ảnh và video).
- **CHECKLIST TRƯỚC KHI ĐĂNG** cho từng video (chép từ `data/chinh-sach/LUAT-CHINH-SACH.md` mục 6). Agent tự đánh dấu những mục kiểm được; những mục anh phải làm lúc đăng (ví dụ bật nhãn AI) thì để trống.

**Hiện video ra đây cho anh bấm xem** (làm theo `flow-san-xuat` mục 8):
1. Chạy `python3 tools/trang_xem.py --ngay NGAY`.
2. Gửi tất cả `final.mp4` của ngày bằng **một** lệnh SendUserFile (`display: "render"`).
3. Mở `http://localhost:8765/XEM-VIDEO.html` trong khung trình duyệt (`preview_start` tên `phong-xem`).

Ngày không có video nào xong thì vẫn dựng trang và mở Phòng xem, để anh thấy ảnh TRƯỚC/SAU và trạng thái từng bài.

Cuối cùng trả lời anh 5–8 dòng: số video đã làm, link bấm xem từng video (`[▶ Xem video K1](output/NGAY/MA/final.mp4)`), việc anh cần làm (đăng theo giờ gợi ý). Nếu `tu_dang` = false, nhắc anh đăng xong thì lần chạy sau agent tự khớp video theo caption.

## Ghi nhớ
- Mỗi lần chạy xong, cập nhật `data/ui-notes.md` nếu học được gì mới về giao diện ChatGPT/Flow.
- Chủ nhật: sau Bước 5, chạy thêm `vong-hoc` chế độ tuần (báo cáo tuần: video nào viral/flop, vì sao, cập nhật playbook).
