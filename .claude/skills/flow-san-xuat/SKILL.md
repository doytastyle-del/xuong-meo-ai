---
name: flow-san-xuat
description: Đưa cặp ảnh TRƯỚC/SAU và prompt C1/C2 (do ChatGPT viết) vào Google Flow (Veo) để render 2 cảnh × 8 giây, kiểm lỗi từng cảnh, render lại cảnh lỗi (tối đa 3 lần), rồi ghép thành video final 9:16 có chớp sáng + tiếng "ting" ở điểm cắt và ảnh host che logo Veo. Dùng trong /chay-ngay Bước 4 sau chatgpt-san-xuat, hoặc khi anh nói "làm video trên Flow", "render cảnh", "ghép video".
---

# Flow: render 2 cảnh + ghép final (chạy bằng script)

Đầu vào: thư mục `D=output/NGAY/MA` đã có `truoc.png`, `sau.png`, prompt C1/C2 (`prompt_flow/video_c1.txt` + `video_c2.txt`, hoặc `prompt/c1.txt` + `c2.txt`).
**Cách tạo (anh chốt 24/11/2026): TẮT tác nhân Flow, tạo trực tiếp.** Mỗi cảnh = 1 lần tạo, cài **x1** (Flow mặc định x2, để nguyên thì mỗi bài ra 4 video, tốn gấp đôi). Video 16 giây = **đúng 2 video** 8 giây (C1, C2) rồi ghép. Không dùng tác nhân để tạo video: tác nhân hay lỗi và mặc định Veo Quality (100 tín dụng/cảnh).
Mô hình và giá trần lấy từ `config/kenh.json`: `flow_mo_hinh` (anh chọn **Omni 1.2 Flash** ngày 24/11/2026, 24 tín dụng/cảnh 8 giây), `flow_gia_toi_da_moi_canh` (30). Omni có thanh trượt **Độ dài** 3–15 giây; script luôn giữ **8 giây** (giá tăng theo độ dài, 6 giây x2 = 36 tín dụng). Không dùng 1 lần 15–16 giây: anh chốt 2 cảnh × 8 giây rồi ghép.
Mọi thao tác đã gói trong `tools/flow.sh` và `tools/flow-lam-canh.sh`. **Không dò giao diện bằng tay** trừ khi script báo lỗi. Chi tiết selector ở `data/ui-notes.md` mục Flow.

## 0. Điều kiện
- Chrome agent hồ sơ "LÀM VIDEO FLOW" đang chạy (`tools/mo-chrome-agent.sh`).
- Kênh đã có `flow_project_url` trong `config/kenh.json`. Chưa có thì tạo dự án:
  - Trang chủ Flow → "Dự án mới" → đặt tên `<ten_kenh>`.
  - Ghi URL vào config (cài đặt tạo video do `tao-thang` tự đặt mỗi lần gửi, không cần cài trước).
- Kênh có ảnh host `avatar_overlay` (vd `characters/K2-avatar.png`). Phương án C dùng ảnh này để che logo Veo.

## 1. Chạy 1 lệnh (khoảng 3–5 phút)
```bash
tools/flow-lam-canh.sh "$D"            # chạy thật: 2 video × 24 tín dụng = 48 (Omni 1.2 Flash, 8 giây, x1)
tools/flow-lam-canh.sh "$D" --thu      # chạy thử: đặt cài đặt + khung đầu + prompt C1, đọc giá rồi xoá, KHÔNG gửi
```
Script tự làm:
1. Mở dự án và tải `MA_truoc.png`, `MA_sau.png` lên (tên riêng theo mã bài để không trùng).
2. Mỗi cảnh chạy `flow.sh tao-thang`, gồm các bước:
   - Tắt tác nhân, xoá câu lệnh cũ.
   - Đặt **Video · Khung hình · 9:16 · 720p · 8 giây · x1** và đúng mô hình.
   - Kiểm chip cài đặt phải ghi `8 giây` và `x1`, giá phải ≤ giá trần (quá thì mã 5, không gửi).
   - Gắn ảnh vào ô **Bắt đầu**, kiểm ảnh trùng ô trong lưới, ô Kết thúc để trống.
   - Dán nguyên văn prompt, bấm gửi bằng toạ độ.
   - Kiểm có đúng 1 ô mới.
   
   C1 gửi xong thì gửi luôn C2, để 2 cảnh **render song song**.
3. Chờ 2 video mới xong rồi tải bản 720p gốc. Nhận video mới theo **mốc**: ô video nằm TRÊN 2 ảnh `MA_truoc.png`/`MA_sau.png` vừa tải lên là video của lượt này (Flow xếp ô mới lên đầu). Không nhận theo tên (Flow đặt tên trùng/đổi tên), không theo link ảnh thu nhỏ (link có chữ ký, đổi theo thời gian; 24/11 đã nhận nhầm video cũ vì vậy).
   - Bước sau lỗi mà 2 video đã render xong: `tools/flow-lam-canh.sh "$D" --tai-lai` (không gửi gì mới, không tốn tín dụng).
4. Nhận cảnh C1/C2 bằng cách so khung đầu với ảnh TRƯỚC/SAU (SSIM).
5. Chạy `qc_video.sh`, ghép `final.mp4` (che logo theo `watermark_phuong_an`), tạo `bia.jpg`, ghi `flow_ket_qua.json`, dựng lại Phòng xem.

Mã lỗi:
- `4` = Flow hiện hộp "Quyền sử dụng hình ảnh này" → hỏi anh, được đồng ý thì chạy lại với `FLOW_DONG_Y=1`.
- `5` = quá giá (mô hình trong config đắt hơn `flow_gia_toi_da_moi_canh`). Không tự nâng trần, hỏi anh.
- `6` = có cảnh hỏng mới (thường do Flow chặn vì nghi mặt giống người nổi tiếng, đã hoàn tín dụng). Cảnh đạt được lưu `_canh_dat_*.mp4`.
- `2` = hết giờ chờ.
- `3` = giao diện đổi hoặc kiểm cài đặt/khung đầu không khớp → đọc dòng lỗi, xem `data/ui-notes.md`, sửa `tools/flow.sh`.

## 2. Kiểm lỗi từng cảnh (Claude soi, bắt buộc)
Đọc `c1_qc.jpg`, `c2_qc.jpg`, `final_qc.jpg`. **Lỗi phải render lại:**
- Không có tiếng, im lặng, nói tiếng Anh hoặc lẫn giọng Bắc.
- **C1:** vật sạch luôn giữa cảnh (mất cú lột xác), mọc thêm tay hoặc vật lạ, đồng hồ đổi tay, lộ mặt.
- **C2:** mặt host méo hoặc đổi mặt, cắt cằm, vật bẩn lại, chữ lạ, con vật.
- Đen hình, giật, méo tay hoặc ngón.
- Logo "Veo" còn lộ ở góc phải dưới (khi phương án C).

**Render lại 1 cảnh** (tối đa `config.render_lai_toi_da` lần):
```bash
MOC='^MA_(truoc|sau)\.png$'                                   # MA = mã bài, vd 2026-11-25-K2
S0=$(tools/flow.sh tren "$MOC"); [ "$S0" = "-" ] && S0=""      # vd "XX" = 2 video cũ trên mốc
tools/flow.sh tao-thang MA_truoc.png "$D/prompt/c1.txt"         # x1, đúng 1 video
tools/flow.sh cho 1 "$MOC" ${#S0} 900 > "$D/_moi.txt"            # in "#0"
tools/flow.sh tai-ve "$(head -1 "$D/_moi.txt")" "$D/c1_lan2.mp4"
```
Sau đó ghép lại bằng `tools/ghep_video.sh`.
- Lỗi lặp lại do prompt → nhờ ChatGPT sửa prompt cảnh đó trong cùng cuộc chat (`chatgpt_url.txt`).
- Âm thanh lỗi 3 lần → lấy hình không tiếng, ghi "cần lồng tiếng CapCut" vào báo cáo.

## 3. Che logo Veo và ảnh host
- `watermark_phuong_an` = C (anh chọn 23/11/2026): ảnh host rộng 270px sát góc phải dưới, trùm kín chữ "Veo" (x 1024–1056, y 1882–1896 trên video 1080×1920).
- Mỗi video che logo **bắt buộc** đi kèm: bật nhãn AI khi đăng, caption có dòng "Video và nhân vật được tạo bằng AI", không nói host là người thật.
- Chữ CapCut (badge giây 0, "CHỜ 10 PHÚT"…): theo `capcut.txt`, anh làm trên CapCut (2–3 phút mỗi video).

## 4. Ghi kết quả
`$D/flow_ket_qua.json` (script ghi sẵn phần máy, Claude bổ sung): `c1_lan_render`, `c2_lan_render`, `tin_dung_flow`, `loi_con_ton`, `can_anh_kiem`.
Giao diện Flow đổi hoặc có cách nhanh hơn → sửa `tools/flow.sh` và ghi vào `data/ui-notes.md`.

## 5. Hiện video ra khung chat cho anh bấm xem (bắt buộc, ngay khi có `final.mp4`)
Anh yêu cầu: làm video xong là phải hiện ngay trong cuộc trò chuyện để anh bấm vào xem, không bắt anh tự mò thư mục.
1. `python3 tools/trang_xem.py --ngay NGAY` (in dòng `FINAL` cho từng video đã xong).
2. **SendUserFile** với `files: ["output/NGAY/MA/final.mp4"]`, `display: "render"`:
   - `caption`: `"<Kênh> · <mã KB> · <điểm> điểm · đăng <giờ>: <tiêu đề ngắn>"`
   - `status`: `"normal"` nếu anh đang chat, `"proactive"` nếu đang chạy một mình.
3. Mở Phòng xem trong khung trình duyệt của app:
   - `preview_start` tên `"phong-xem"`, rồi `navigate` tới `http://localhost:8765/XEM-VIDEO.html`.
   - Không mở bằng `file://`: khung trình duyệt hiện file dạng ảnh tĩnh, video không phát.
4. Câu trả lời cuối ghi link: `[▶ Xem video K2](output/NGAY/MA/final.mp4)` và `[Phòng xem](http://localhost:8765/XEM-VIDEO.html)`.

Đang chạy tự động (`claude -p`, không có SendUserFile hay khung trình duyệt) thì bỏ bước 2–3. `tools/chay-tu-dong.sh` tự dựng trang và hiện thông báo trên Mac; anh mở bằng `tools/xem-video.sh`.
