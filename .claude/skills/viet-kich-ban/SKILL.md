---
name: viet-kich-ban
description: Nội dung và chuẩn viết kịch bản video mẹo vặt 2 cảnh × 8 giây theo playbook sống của kênh (khai thác + khám phá, 3 câu tự kiểm, định dạng JSON). Từ 24/11/2026 mỗi kênh sẵn sàng 1 bài/ngày, không chấm điểm trước (quy trình chạy bằng kich-ban-nhanh). Mỗi kịch bản có trạng thái TRƯỚC xấu tột độ, trạng thái SAU wow, thoại C1/C2, caption và nhãn phân tích. Dùng trong /chay-ngay hoặc khi anh nói "viết kịch bản", "nghĩ 10 ý tưởng mẹo", "đề xuất kịch bản hôm nay".
---

# Viết kịch bản (nội dung và chuẩn viết)

> **Từ 24/11/2026:** không chấm điểm trước khi làm, mỗi kênh sẵn sàng 1 bài tốt nhất/ngày, qua cổng `kb_nhanh.py kiem` là sản xuất. Phần "Phân bổ 10 kịch bản" dưới đây giờ áp dụng theo tỷ lệ: trong các bài của ngày có 1 bài khám phá, còn lại khai thác.
> **Chạy nhanh:** quy trình thực tế dùng skill `kich-ban-nhanh`. Đọc 1 lệnh `tools/kb_nhanh.py goi-viet` thay cho mục "Đọc trước"; lấy kho bài cũ trước; viết mẫu gọn có `tu_khoa_tra`; tra trùng, đếm từ và từ cấm bằng 1 lệnh `kb_nhanh.py kiem`. Skill này giữ phần nội dung: phân bổ, 3 câu tự kiểm, chuẩn viết.

## Đọc trước (bắt buộc)
1. `data/playbook.md`: trụ và trọng số, mẫu hook, luật ảnh TRƯỚC/SAU, kho vật liệu, lịch mùa vụ, danh sách tránh.
2. `data/rubric.json`: luật loại thẳng (vẫn là cổng) và các tiêu chí cũ (tham khảo cách viết: tương phản, hook nỗi đau, tầng ủa).
3. `data/so-dat-hang.md` và danh sách "tập 2" (nếu `/chay-ngay` truyền vào).
4. `data/registry.json`: các mẹo kênh đã làm. Không trùng trong 60 ngày.
5. **Tra trùng BẮT BUỘC bằng công cụ, không được đoán.** Mỗi kịch bản chạy `python3 tools/tra_trung.py "<vật>|<biến thể>" "<vật bất ngờ>"`, rồi ghi tóm tắt kết quả thật vào `trung_kenh_tham_chieu`.
   - Lần chạy thử 23/11, biên kịch tự ghi "không trùng" sai 3/10 bài và bị giám khảo bắt lỗi.
   - Kênh tham chiếu đã làm mẹo này → phải đổi **vật chính hoặc công thức**. Chỉ đổi bối cảnh thì vẫn bị tính là trùng y nguyên.
   - Mẹo đó từng đạt trên 1 triệu view → đây là tín hiệu nhu cầu tốt, nên làm biến thể.
6. Đọc lướt `Master prompt meo-v1/skills/master-prompt-meo/references/luat-da-kiem-chung.md` mục 2–3 (luật đề tài và kết quả).
7. `data/chinh-sach/LUAT-CHINH-SACH.md` + `tu-cam.json` (nếu có): chủ đề cấm, câu kêu gọi tương tác rủi ro, từ cấm trong caption. Kịch bản vi phạm chính sách Facebook thì không bao giờ được sản xuất, dù hay đến đâu.

## Phân bổ 10 kịch bản
- **Ưu tiên tuyệt đối:** mỗi mục "tập 2" được truyền vào thành 1 kịch bản (cùng trụ, vật khác).
- **7 kịch bản khai thác:** chọn trụ theo trọng số playbook (trụ trọng số cao có nhiều suất hơn), dùng mẫu hook đã thắng, đúng mùa.
- **3 kịch bản khám phá:** trụ mới, vật liệu "chưa khai thác", hoặc mẫu hook mới. Ghi rõ đang thử điều gì.
- Không quá 3 kịch bản cùng một trụ. Ít nhất 2 kịch bản đúng mùa vụ hiện tại.
- **Phủ đủ 3 kênh** (đọc `config.cac_kenh`):
  - ≥3 kịch bản thuộc trụ của K1 (sửa nhà, côn trùng/gặm nhấm, vườn sân).
  - ≥3 kịch bản thuộc trụ của K2 (cứu đồ, giặt giũ, bếp, đồ điện).
  - ≥2 kịch bản dùng hook của K3 ("Có một nơi trong nhà…", "[Vật] ở quê xài vài năm là…").
  - Ghi `kenh_de_xuat` cho từng kịch bản.

## Tự kiểm 3 câu cho mỗi ý tưởng (trước khi viết)
1. **Kết quả có NHÌN THẤY được trong 1 khung hình không?** Mẹo đuổi, diệt, phòng ngừa vô hình → đổi cách quay sang cú thấy được (vật được nhồi đầy, viền bột kéo dài, nước đục rút cạn lộ đáy sạch, khăn trắng quẹt không dính) hoặc bỏ.
2. **Có đúng bản chất vật lý không? Ảnh TRƯỚC và câu C2 không được hứa quá sức của công thức.** Ví dụ:
   - Keo xốp dán gỗ, giấy, xốp được, nhưng không dán chắc nhựa trơn hay cao su.
   - Bột mì chỉ đánh bóng được inox xỉn, không tẩy được cặn canxi dày. Vòng 2 ngày 23/11, KB14 bị loại vì lỗi này.
   - Bột cà phê khô màu nâu sẫm, không "liền màu" với gỗ sáng.
   Mức bẩn trong ảnh TRƯỚC phải nằm trong khả năng làm sạch thật của công thức.
3. **ChatGPT + Flow làm được không?** Một vùng trong tầm tay, ≤ 4 vật, không con vật, không chữ, không lửa. Ảnh SAU phải sửa được từ ảnh TRƯỚC.

## Định dạng `data/kich-ban/<NGAY>.json`
```json
{
  "ngay": "YYYY-MM-DD",
  "playbook_phien_ban": "1.0",
  "kich_ban": [
    {
      "id": "KB01",
      "nhanh": "khai_thac | kham_pha | tap2 | dat_hang",
      "kenh_de_xuat": "K1 | K2 | K3",
      "dang_thu": "chỉ ghi với kham_pha: đang thử giả thuyết gì",
      "tieu_de": "CHẢO CHỐNG DÍNH CHÁY ĐEN, THẢ ĐÁ LẠNH LÀ BONG",
      "tru": "ve_sinh_cuu_do",
      "kieu_hook": "viec_thuong_ngay_hau_qua | co_mot_noi | nghe_loi_ba_con | o_que_xai_vai_nam | khac",
      "vat_bat_ngo": ["đá viên"],
      "loai_payoff": "ban_sach | duc_trong | thung_kin | lung_lay_chac | vat_thanh_hinh | khac",
      "noi_dau": "1 câu: nỗi đau cụ thể + hậu quả",
      "cong_thuc": "nguyên liệu + tỷ lệ + thời gian (đúng, an toàn)",
      "truoc": "mô tả ảnh TRƯỚC: vật mục tiêu, mức tệ, màu bẩn trên màu nền, bối cảnh, vị trí ≤4 vật, tay đang cầm gì",
      "sau": "mô tả ảnh SAU: cùng khung, vật sạch/kín/chắc tuyệt đối, host đứng đâu, cú chứng minh",
      "c1_hanh_dong": "3 beat 8s: chỉ chỗ hỏng → pha/cho công thức → bắt đầu 1 vệt",
      "c1_thoai": "≤32 từ, có nỗi đau + công thức + 'vầy nè', không gạch ngang, xăng→sân",
      "c2_hanh_dong": "3 beat 8s: chứng minh 1 cú → quay mặt cười → kêu gọi tương tác",
      "c2_thoai": "≤32 từ, mở bằng 'Đó thấy chưa', kết bằng kêu gọi tương tác",
      "caption": "5 nhịp + hashtag",
      "an_toan": "câu an toàn nếu có (hoặc rỗng)",
      "mua_vu": "đúng mùa gì / quanh năm",
      "trung_kenh_tham_chieu": "không | có: <view> <tóm tắt> → biến thể ở đâu",
      "diem": null,
      "lich_su_diem": []
    }
  ],
  "chon": []
}
```

## Chuẩn viết
- **Ảnh TRƯỚC:** đúng luật playbook mục 4. Tả màu bẩn trên màu nền, ví dụ "lớp cháy đen dày bong vảy phủ 70% lòng chảo xám bạc".
- **Thoại:** giọng `config.giong`, xưng hô `config.xung_ho_khan_gia`, tự nhiên như người thật kể.
  - Đếm từ thật (tách theo khoảng trắng), mỗi cảnh ≤ `config.tu_thoai_toi_da_moi_canh`.
- **Caption:** đúng 5 nhịp playbook mục 3, kết bằng hashtag kênh `config.hashtag_kenh`.
- Không bán hàng, không link, không câu mồi "gõ ...".
