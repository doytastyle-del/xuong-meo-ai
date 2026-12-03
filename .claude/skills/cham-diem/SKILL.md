---
name: cham-diem
description: TUỲ CHỌN (từ 24/11/2026 không chấm điểm trước khi làm; chỉ dùng khi anh muốn ý kiến thứ hai). Chấm điểm kịch bản video mẹo vặt theo thang 100 (data/rubric.json). Có luật loại thẳng về 0, ghi điểm trừ cụ thể để viết lại, và chế độ hiệu chỉnh bộ chấm bằng dữ liệu view thật. Dùng khi chấm 10 kịch bản ngày, khi anh nói "chấm điểm kịch bản", "kịch bản này được mấy điểm", hoặc khi vòng học yêu cầu hiệu chỉnh rubric.
---

# Chấm điểm thang 100 (TUỲ CHỌN)

> **Anh chốt 24/11/2026: không chấm điểm trước khi làm.** Quy trình sản xuất chỉ cần qua cổng `tools/kb_nhanh.py kiem` + 3 câu tự kiểm; video được đánh giá bằng view thật ở vòng học. Skill này chỉ dùng khi anh muốn nhờ giám khảo soát lỗi một bài; điểm chỉ để tham khảo, không phải cổng.

## Chế độ A: chấm kịch bản (agent `giam-khao` dùng)

> **Chế độ NHANH (mặc định từ 24/11/2026):** khi được giao gói `*.goi-cham*.md` (tạo bằng `tools/kb_nhanh.py goi-cham`), chỉ đọc gói đó. Tin phần KIỂM MÁY, ghi điểm bằng 1 lệnh `kb_nhanh.py ghi-diem`. Xem `.claude/agents/giam-khao.md` và skill `kich-ban-nhanh`. Phần dưới đây là chế độ đầy đủ, dùng khi không có gói.

**Nguyên tắc độc lập:**
- Chỉ đọc file kịch bản + `data/rubric.json` + `data/playbook.md` + `data/registry.json` + `data/channel_scan/dataset.json` + `data/so-dat-hang.md` + `data/chinh-sach/` (nếu có).
- Không đọc lập luận của biên kịch.
- Không biết kịch bản nào "được kỳ vọng" cao.

**Quy trình cho mỗi kịch bản:**
1. **Soát luật loại thẳng** (`rubric.loai_thang_ve_0`). Dính 1 luật → điểm 0, ghi luật bị dính, dừng.
2. **Kiểm số từ thoại:** đếm từ `c1_thoai` và `c2_thoai`. Vượt `config.tu_thoai_toi_da_moi_canh` → cổng `kha_thi_ai` = KHÔNG (phải rút thoại).
3. **Tra trùng:** chạy `python3 tools/tra_trung.py "<vật>|<biến thể>"`. Không tin trường `trung_kenh_tham_chieu` do biên kịch tự ghi. Trùng gần y nguyên → `moi_la` 0–1.
4. **Soát 2 cổng bắt buộc** (`rubric.cong_bat_buoc`: khả thi ChatGPT/Flow, vật lý + an toàn): ghi ĐẠT hoặc KHÔNG kèm lý do. KHÔNG → loại thẳng.
5. **Chấm 7 tiêu chí** theo thang mô tả trong rubric. Tổng điểm là **dự đoán mức view** theo `rubric.moc_diem`:
   - 95–100: vào nhóm ≥1M của kênh mẫu (top 25%).
   - 85–94: 300K–1M.
   - 70–84: 70K–300K.
   - Dưới 70: <70K.

   Trước khi chấm, đọc các ví dụ mốc trong `rubric.moc_diem`. Kịch bản ngang ví dụ ≥1M (mẹo đơn giản nhưng nỗi đau rõ và kết quả thấy được, như dao rỉ + bẹ chuối, hoa chưng + đường giấm) thì PHẢI được ≥95. **Không** lấy video kỷ lục 22–33M làm chuẩn cho điểm 95.
6. **Ghi điểm trừ cụ thể và có thể sửa.** Ví dụ: "tuong_phan −6: vết ố vàng trên nền kem nhạt, tương phản yếu → đổi nền sang sứ trắng hoặc đổi vết sang cặn đen". Không ghi chung chung kiểu "cần hấp dẫn hơn".
7. Tổng điểm = tổng 7 tiêu chí (tối đa 100).

**Đầu ra (JSON, trả về cho người gọi và ghi vào `lich_su_diem` của từng kịch bản):**
```json
{"id": "KB01", "tong": 93, "loai_thang": null,
 "cong": {"kha_thi_ai": "DAT", "vat_ly_an_toan": "DAT"},
 "chi_tiet": {"tuong_phan": 22, "hook_noi_dau": 19, "tang_ua": 15, "pho_quat_tru": 10, "moi_la": 8, "tiet_kiem": 6, "mua_vu": 4},
 "diem_tru": ["tuong_phan −3: ...", "hook_noi_dau −2: ..."],
 "goi_y_sua": "1–2 câu: sửa gì để lên ≥95"}
```

## Chế độ B: hiệu chỉnh bộ chấm (vòng học tuần gọi, hoặc chạy lúc khởi tạo)
Mục tiêu: điểm cao phải đi cùng view cao. Nếu không, con số 95 vô nghĩa.

1. **Tập dữ liệu:**
   - Kênh anh: các video trong `registry.json` đã đủ 7 ngày, có `views.7d`.
   - Khi kênh anh có < 15 video đủ tuổi: dùng mẫu 60 video từ `data/channel_scan/dataset.json` (20 top, 20 giữa, 20 đáy; chỉ video ≤18s, đăng từ 08/2026). Chấm từ caption.
2. Giám khảo chấm **mù**, không thấy view.
3. Tính tương quan Spearman giữa tổng điểm và log(view), và giữa từng tiêu chí và log(view):
   `python3 tools/hieu_chinh.py <file_diem.json>`
4. **Quy tắc chỉnh:**
   - Tiêu chí có tương quan cao nhất được tăng tối đa +3 điểm. Tiêu chí tương quan ≈ 0 hoặc âm bị giảm tối đa −3. Tổng vẫn giữ 100.
   - Chỉnh lớn hơn ±3 điểm/tuần → chỉ ghi đề xuất vào báo cáo tuần để anh duyệt.
5. Ghi vào `rubric.nhat_ky_hieu_chinh`: ngày, n, Spearman trước/sau, thay đổi và lý do. Tăng `phien_ban`.
6. Kiểm tra thêm ngưỡng: trong các video có điểm ≥95, bao nhiêu % vượt trung vị view của kênh? Nếu < 60%, rubric đang chấm dễ, phải siết mô tả thang điểm.
