# BÀN GIAO: làm tiếp trong VS Code (cập nhật 25/11/2026 chiều)

## 1. Mở trong VS Code
1. VS Code → **File → Open Folder** → `/Users/manhan/Documents/FLOW VIDEO`.
2. Mở Claude Code (biểu tượng Claude trên thanh bên). Claude tự đọc `CLAUDE.md` và các skill trong `.claude/skills/`.
3. Câu đầu tiên nên gõ: **"Đọc BAN-GIAO-VSCODE.md"**, rồi nói việc cần làm. Gợi ý làm tiếp ở mục 5.

Trong VS Code không có khung trình duyệt của app Claude. Không sao: mọi việc web đều chạy bằng script trong `tools/`.

## 2. Hiện trạng
**8 video K2 đã xong, đang chờ đăng.** Sổ cái `data/registry.json` ghi `cho_dang`.

| Ngày đăng | Đề tài | Tín dụng Flow |
|---|---|---|
| 23/11 | Lư đồng bàn thờ + tương cà | 200 |
| 24/11 | Bồn cầu ố vàng + giấy vệ sinh, viên C | 220 |
| 25/11 | Ghế nhựa đỏ bạc màu + dầu ăn | 72 |
| 26/11 | Đáy nồi inox cháy + giấy bạc xài rồi | 48 |
| 27/11 | Cổ áo sơ mi ố + phấn viết bảng | 48 |
| 29/11 | Lòng nồi nhôm đen xỉn + khế chua | 96 |
| 30/11 | Quạt bụi đen + vớ cũ | 48 |
| 01/12 | Cửa kính đục mờ + giấy báo cũ, giấm | 48 |

Mỗi video nằm ở `output/<ngày>/<ngày>-K2/`, có: `final.mp4`, `caption.txt`, `ghim.txt`, `capcut.txt`, `BAN-GIAO.md` (kèm CHECKLIST TRƯỚC KHI ĐĂNG). Xem hết trong app, trang Kho video.

**2 bài làm dở** (đã có kịch bản + ảnh, chưa qua Flow):

| Ngày | Đề tài | Ghi chú |
|---|---|---|
| 28/11 | Lòng nồi inox cháy + vỏ chanh (KB28) | Anh đã dừng việc này. Kênh đã có 2 bài nồi (26, 29/11). Vì thư mục còn dở, app đang gợi ý ngày 28/11 làm mặc định |
| 02/12 | Ron gạch đen + bàn chải cũ, kem đánh răng (KB32) | Bài chạy thử cách mới. Ảnh SAU đeo đồng hồ sai tay; câu soi mới đã bắt được lỗi này, chạy thật thì app tự sửa trước khi sang Flow |

- **Chỉ K2 sẵn sàng.** K1 và K3: thẻ nhân vật còn "CHỜ ANH CHỐT", chưa có `flow_project_url` trong `config/kenh.json`.
- **Lịch tự động: đang tắt.** Bật trong app, trang Cài đặt.
- **Facebook trong Chrome agent: chưa đăng nhập.** Làm video không cần, nhưng vòng học quét view thì cần.
- **Đăng nhập (kiểm 25/11):** ChatGPT đạt (cửa sổ riêng của app), Flow đạt (Chrome agent).

## 3. App Xưởng Mẹo (cách dùng chính)
- **Mở:** bấm đúp `Xưởng Mẹo.app` ở gốc dự án. Đây là app Mac thật (Electron, mã ở `app/trinh-duyet/`; sửa `main.js` hoặc `thanh.html` xong thì chạy `app/trinh-duyet/dong-goi.sh`). Giao diện ở `http://localhost:8770`, do `app/server.py` + `app/web/` phục vụ.
- **4 trang:** Làm video · Kho video · Lịch sử · Cài đặt. Giao diện làm lại 25/11 bằng bộ Impeccable, kiểu chuẩn theo app Apple (Ảnh, Ghi chú) và Stripe/Vercel (anh chọn). Hệ thiết kế ghi ở `DESIGN.md`, hiểu biết sản phẩm ở `PRODUCT.md`.
- **Việc "Làm video" giờ chạy liền mạch** bằng `tools/lam-video.sh`, khoảng **7–8 phút**, 48 tín dụng. Trước đây Claude điều phối từng lệnh, mất 21–27 phút và khoảng 5 USD mỗi video. Các bước:
  1. ChatGPT viết kịch bản + 9 khối prompt theo master kênh (`chatgpt-lam-bai.sh --viet-ca`), máy kiểm cổng, ChatGPT vẽ ảnh TRƯỚC/SAU.
  2. Claude soi cặp ảnh bằng 1 lệnh ngắn (Sonnet, khoảng 20 giây). Sai thì sửa ảnh SAU hoặc vẽ lại, tối đa 2 lần.
  3. Flow làm 2 cảnh (`flow-lam-canh.sh`), ghép video.
  4. Claude soi khung hình video. Cảnh hỏng thì render lại; ló đầu ở góc C1 thì phóng nhẹ C1 6%. Tối đa 2 lần.
  5. Bàn giao tự động (`tools/ban_giao.py`): BAN-GIAO.md + checklist, sổ cái, Kho video.
- **Chạy lại cùng ngày thì làm tiếp từ bước còn dở**, không viết lại. Gặp chặn thật (ChatGPT lỗi, Flow hỏi quyền dùng ảnh, giá vượt trần) thì app dừng và ghi lý do ở trang Lịch sử.
- **"Chạy cả ngày" và lịch tự động:** mỗi kênh sẵn sàng 1 video, ngày trống gần nhất. Vòng học là việc riêng, vẫn giao Claude.
- **Trình duyệt:**
  - ChatGPT chạy trong cửa sổ riêng của app: `tools/mo-chatgpt-app.sh`, cổng 9223, đăng nhập lưu ở `~/.xuong-meo-chatgpt`.
  - Flow chạy trong Chrome agent hồ sơ "LÀM VIDEO FLOW" (cổng 9222), chỉ đăng nhập tài khoản Google có tín dụng Flow và Facebook.
  - Chạy Chrome ẩn hoàn toàn (headless) **không dùng được** (thử 25/11: mất phiên đăng nhập, ChatGPT nhận ra trình duyệt ẩn). Nút "Chạy ẩn" ở trang Cài đặt nên bỏ (việc gợi ý ở mục 5).
- **Nhật ký:** từng việc ở `output/_jobs/<id>/`, máy chủ ở `output/_app/server.log`. Sửa code app xong: `app/khoi-dong.sh --lai`.

## 4. Master prompt (khung của mình, anh chốt 25/11)
- Khung gốc: `chatgpt/khuon-master/MASTER.md` + `KHUON-PROMPT.md`, theo bố cục bản 23/11. Có các mục: vai trò, quy trình 3 lượt, định dạng 9 khối, luật kịch bản, luật ảnh TRƯỚC/SAU, luật Flow, CTA, CapCut, caption 6 dòng, an toàn, thẻ nhân vật.
- Dựng bản kênh: `python3 tools/tao_master_kenh.py K2` → `chatgpt/master-K2/MASTER-K2.md` + `KHUON-PROMPT-K2.md`. Mỗi video đính 2 tệp này + 1 câu chủ đề.
- **Muốn sửa thì sửa khung rồi dựng lại, đừng sửa thẳng 2 tệp kênh.** Bản cũ vá từ master của Mẫn cất ở `chatgpt/master-K2/ban-cu-25-11/`.
- Bài học đã đưa vào master:
  - Từ cấm Flow tính cả trong câu phủ định (29/11 bị chặn vì chữ "flame").
  - Không đặt trái nguyên cạnh lát cắt (29/11 mọc thêm trái khế).
  - Ảnh SAU không lùi máy.
  - C1 khoá góc trên phải để khỏi ló đầu (30/11, 01/12).
  - Điểm cắt đã có chớp sáng + "ting".
  - Kiểu hook "nghe lời bà con" chỉ dùng khi đề tài có trong sổ đặt hàng.
- Đo 25/11: ChatGPT viết 1 bài (kịch bản + prompt) khoảng 2 phút 10 giây, qua cổng ngay lần đầu.

## 5. Gợi ý làm tiếp
1. **Chạy thật video 02/12 trong app** (đổi ngày từ 28/11 sang 02/12). Đây là lần đầu chạy thật bằng cách mới, nên ngồi xem trang Làm video.
2. **Quyết bài 28/11:** làm tiếp hay bỏ. Nếu bỏ, cất thư mục `output/2026-11-28/2026-11-28-K2/` đi (đừng xoá hẳn) để app thôi gợi ý ngày đó.
3. **Bỏ nút "Chạy ẩn"** ở trang Cài đặt (headless không dùng được), giữ "Có cửa sổ" và "Ngoài màn hình".
4. **Đăng nhập lại Facebook** trong Chrome agent (`tools/mo-chrome-agent.sh --hien`) để chạy vòng học.
5. **Chốt host K1, K3** và tạo dự án Flow cho 2 kênh này. Lúc đó mới chạy đủ 3 kênh/ngày.
6. **Bật lịch tự động** (app → Cài đặt).
7. (Chưa làm) mở app từ điện thoại trong mạng nhà, có mã PIN cho anh và người phụ.
8. (Tuỳ chọn) cập nhật Impeccable lên v4.10.0: `npx impeccable update`.

## 6. Việc của anh
- [ ] Nghe giọng các video (máy chưa chép được lời): đúng Nam Bộ không, C1 đủ tới "vầy nè", C2 đủ câu cuối.
- [ ] Đăng mỗi video lúc 16:00 đúng ngày, **bật nhãn AI**, làm theo checklist trong `BAN-GIAO.md`.
- [ ] Đăng xong thì mở video trong Kho video và dán link Reel, để vòng học theo dõi view.
- [ ] Đăng nhập lại Facebook trong Chrome agent.
- [ ] Chốt host K1, K3.

## 7. Những gì đã đổi trong 24–25/11 (tóm tắt)
- **Bỏ chấm điểm trước khi làm:** viết 1 bài tốt nhất, qua cổng máy (`kb_nhanh.py kiem`) là làm, đánh giá bằng view thật.
- **ChatGPT viết cả kịch bản lẫn prompt** trong 1 lượt rồi vẽ ảnh (anh chốt 25/11).
- **CTA 4 lệnh của Mẫn ở cuối C2** (anh chốt 25/11, biết rủi ro Meta hạ phân phối): "Thả tim, lưu lại kẻo trôi, theo dõi kênh, chia sẻ cho người nhà nghen." Cổng chỉ cho đúng câu này ở C2.
- **Master prompt theo khung của mình** (mục 4).
- **App:** giao diện mới, ChatGPT chạy trong cửa sổ riêng, video chạy liền mạch (mục 3).
- **Sửa công cụ:**
  - `chatgpt.sh tra-loi` lấy đủ khung code;
  - `chatgpt-lam-bai.sh` gửi kèm nguyên văn khối ANH_TRUOC;
  - `chatgpt.sh cho` thấy lỗi "Không nhận được phản hồi" thì thoát mã 4;
  - chờ ảnh bằng `cho-anh` (không dùng `cho`).

## 8. Lệnh hay dùng

```bash
app/khoi-dong.sh
```

```bash
tools/lam-video.sh K2 2026-12-02
```

```bash
tools/lam-video.sh K2 2026-12-03 "đề tài anh đặt" --thu
```

```bash
python3 tools/tao_master_kenh.py K2
```

```bash
tools/thu-che-do-an.sh
```

Lần lượt các lệnh trên: bật app; làm thật 1 video (chạy tiếp nếu đang dở); chạy thử tới hết ảnh, Flow chỉ đọc giá, 0 tín dụng; dựng lại master sau khi sửa khung; kiểm đăng nhập ChatGPT, Flow, Facebook.

## 9. Luật không được vi phạm
Bản đầy đủ ở `CLAUDE.md`, mục "Luật tối cao". Tóm tắt:
- Không đăng bài, không bình luận, không nhắn tin thay anh (`tu_dang` = false).
- Không bấm xoá, không đổi cài đặt tài khoản, không mua credit.
- Mỗi kênh tối đa 1 video/ngày. Không render lại quá 3 lần mỗi ảnh hoặc mỗi cảnh.
- Bấm bằng toạ độ (chuột thật qua CDP), không dùng `element.click()`.
- ChatGPT viết kịch bản, prompt và vẽ ảnh TRƯỚC/SAU. Flow tạo trực tiếp, tắt tác nhân, x1, 2 video × 8 giây.
- Agent không bao giờ nhập mật khẩu. Đăng nhập là việc của anh.
