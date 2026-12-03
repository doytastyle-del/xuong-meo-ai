---
name: quet-kenh
description: Quét toàn bộ Reels công khai của 1 hoặc nhiều trang Facebook (kênh tham chiếu, đối thủ, hoặc kênh mới), lấy view + caption + thời lượng + ngày đăng, gộp dataset rồi tìm công thức thành công (yếu tố nào kéo view) và cập nhật CONG-THUC-KENH.md + đề xuất sửa playbook. Dùng khi anh gửi link kênh mới và nói "quét kênh này", "phân tích kênh", "tìm công thức kênh", hoặc định kỳ 2 tuần/lần để cập nhật xu hướng.
---

# Quét kênh và tìm công thức

## 1. Lấy danh sách Reels
Với mỗi `page_id` (link dạng `facebook.com/profile.php?id=<page_id>`):
```bash
FLOW_CDP=9222 tools/scan_reels.sh <page_id> data/channel_scan/kenh_<page_id>.json
```
- Không đặt `FLOW_CDP` thì script dùng trình duyệt ẩn danh, một số page sẽ bị tường đăng nhập và chỉ lấy được khoảng 20 video. Đặt `FLOW_CDP=9222` để dùng Chrome agent đã đăng nhập Facebook.
- Dự phòng: dùng Scrapling MCP (`browser_open` → `browser_fetch` trang `?sk=reels_tab` → `browser_evaluate` cuộn và đóng popup → `browser_evaluate` trả danh sách kèm ảnh bìa). Kết quả lớn sẽ được lưu ra file, đọc bằng python.

## 2. Lấy metadata từng Reel (song song 8 luồng)
```bash
cd data/channel_scan && python3 -c "import json;[print(r['id'] if isinstance(r,dict) else r[0]) for r in json.load(open('kenh_<page_id>.json'))['reels']]" > ids_<page_id>.txt
cat ids_<page_id>.txt | xargs -P 8 -I{} sh -c 'test -s meta/{}.json || yt-dlp --no-update --socket-timeout 30 --skip-download --dump-json "https://www.facebook.com/reel/{}/" > meta/{}.json 2>/dev/null'
cd ../.. && python3 tools/build_dataset.py data/channel_scan
```

## 3. Phân tích (in số liệu, không đoán)
Viết script python ngắn đọc `dataset.json`, lọc theo kênh, tính các chỉ số sau:
- Tổng view, trung vị, số video ≥1M / ≥5M, xu hướng theo nửa tháng.
- View theo thời lượng (≤18s / 19–25s / >25s).
- Top 20 và đáy 15 caption (bỏ video < 4 ngày tuổi). **Đọc kỹ từng caption** để rút ra nỗi đau, vật bất ngờ, kiểu kết quả.
- Phân loại theo trụ (từ khoá), so trung vị.
- Mẫu câu: "đúng không bà con", "khỏi/không cần", "nghe lời bà con", bán hàng (link/giỏ hàng/sỉ), câu mồi "gõ…": có so với không.
- Số bài/ngày so với view, giờ đăng so với view.
- Tải 4 video top (`yt-dlp -f "best[height<=1280]"`), trích khung đầu, giữa, cuối thành lưới. Xem để hiểu ảnh TRƯỚC/SAU, góc máy, nhân vật, lớp phủ.

## 4. Ghi kết quả
- Cập nhật `data/channel_scan/CONG-THUC-KENH.md` (thêm mục mới có ngày).
- Phát hiện mâu thuẫn với `data/playbook.md` → ghi đề xuất kèm số liệu vào cuối báo cáo, không tự sửa trọng số playbook (chỉ vòng học trên số liệu kênh anh mới được sửa).
- Mẹo đang lên ở đối thủ (≥1M trong 14 ngày gần nhất) → thêm vào `data/so-dat-hang.md` mục "Tín hiệu đối thủ" để biên kịch làm biến thể.
