# Bộ mẫu giao diện (kiểu app Mac + bảng điều khiển gọn)

Phong cách: giống app Apple có sẵn trên máy Mac (Ảnh, Ghi chú, Cài đặt), thêm độ gọn của bảng điều khiển kiểu Stripe/Vercel. Dùng font hệ thống, nền xám nhạt, thẻ trắng viền mảnh. Màu xanh chỉ dùng cho việc chính, còn xanh lá, cam, đỏ chỉ dùng cho trạng thái. Tự đổi sáng/tối theo máy.

Bộ mẫu chỉ có HTML + CSS thuần, không cần cài thư viện nào.

## Trong thư mục có gì

| File | Dùng để làm gì |
|---|---|
| `mau.html` | Trang mẫu có đủ thành phần với nội dung giả. Mở bằng trình duyệt để xem trước. |
| `style.css` | Toàn bộ CSS thật: biến màu sáng/tối, khung, nút, danh sách, bảng, hộp thoại… |
| `DESIGN.md` | Hệ thống thiết kế viết cho AI và lập trình viên (tiếng Anh): bảng màu, cỡ chữ, khoảng cách, từng thành phần, nên và không nên. |
| `anh/` | Ảnh chụp trang mẫu: sáng, tối, điện thoại. |

## Cách dùng trong VS Code

1. Chép cả thư mục `giao-dien-mau` vào dự án của bạn.
2. Mở `mau.html` bằng trình duyệt để xem kiểu giao diện.
3. Mở trợ lý AI trong VS Code (Claude Code, Copilot, Cursor…) và dán câu lệnh dưới đây:

```text
Làm lại giao diện app của tôi theo đúng phong cách trong thư mục giao-dien-mau/.
- Đọc giao-dien-mau/DESIGN.md trước (bảng màu, chữ, khoảng cách, thành phần, nên/không nên).
- Xem giao-dien-mau/mau.html và style.css để biết cách dựng từng thành phần; xem ảnh trong giao-dien-mau/anh/.
- Dùng đúng biến màu ở :root (có chế độ tối), font hệ thống, bộ biểu tượng nét đơn.
- Dùng các thành phần: thanh bên, danh sách nhóm kiểu Cài đặt iOS, nút, viên trạng thái, công tắc, phân đoạn, bảng, lưới thẻ, hộp thoại, thông báo nổi.
- Giữ nguyên chức năng, dữ liệu và chữ của app tôi; chỉ đổi giao diện.
- Được đổi tên class sang tiếng Anh cho hợp code của tôi.
- Không dùng tên app hay nội dung trong mẫu (phần nói về video, Reels là của app gốc).
Làm xong thì mở app, chụp màn hình sáng, tối và bề ngang điện thoại để kiểm tra.
```

## Tên class (tiếng Việt) nghĩa là gì

Class trong `style.css` đặt bằng tiếng Việt không dấu. AI có thể đổi sang tên tiếng Anh theo bảng này:

| Class | Nghĩa |
|---|---|
| `khung`, `ben`, `dieu-huong`, `tinh-trang` | khung trang 2 cột, thanh bên, menu, ô trạng thái cuối thanh bên |
| `dau-trang`, `mo-ta`, `suc-khoe`, `vien-tt` | đầu trang, dòng mô tả, nhóm chip trạng thái, chip |
| `hai-cot`, `cot-chinh`, `cot-phu` | bố cục 2 cột: cột chính và cột phụ bên phải |
| `khoi` | thẻ (card) trắng có viền |
| `td-nhom`, `nhom`, `dong`, `chu-nhom` | tiêu đề nhóm, danh sách nhóm kiểu iOS, một dòng trong nhóm, chú thích dưới nhóm |
| `dong-o`, `dong-cot`, `dong-chon`, `dong-nut`, `dau-chon` | dòng có ô nhập bên phải, dòng xếp dọc, dòng lựa chọn có dấu tích, dòng bấm được có mũi tên, dấu tích |
| `cong-tac` | công tắc bật/tắt kiểu iOS |
| `nut`, `nut-chinh`, `nut-phu`, `nut-chu`, `nut-xau`, `nut-huy`, `nut-nho`, `nut-rong` | nút: chính, phụ, dạng chữ, nguy hiểm, dừng, nhỏ, rộng hết hàng |
| `vien` + `tot`, `vua`, `xau`, `nhan`, `xam` | viên trạng thái: tốt (xanh lá), cảnh báo (cam), lỗi (đỏ), đang chạy (xanh), trung tính (xám) |
| `cham` | chấm màu trạng thái |
| `dau-viec`, `meta-viec`, `tien-do`, `vach`, `ten-buoc` | đầu khối việc, dòng thông tin, thanh tiến độ nhiều bước, một vạch, tên bước |
| `nhat-ky`, `sk`, `gio` | khung nhật ký, một sự kiện, cột giờ |
| `phan-doan` | nút phân đoạn (segmented control) |
| `luoi-video`, `o-video`, `thoi-luong` | lưới thẻ dọc 9:16, một ô, nhãn thời lượng |
| `y`, `nv-the` | thẻ đề xuất có ảnh nhỏ, thẻ hồ sơ |
| `bang-khung`, `bang` | khung bảng, bảng (tự gập thành danh sách trên điện thoại) |
| `hop`, `hoi`, `hang-hoi`, `dong-x` | hộp thoại, hộp hỏi xác nhận, hàng nút của hộp, nút đóng tròn |
| `tb` | thông báo nổi ở đáy màn hình |
| `bao-loi`, `trong` | dải báo lỗi trong khối, trạng thái trống |
| `tab-duoi` | thanh tab dưới cùng, chỉ hiện trên điện thoại |
| `an`, `so`, `ic` | ẩn khỏi mắt (vẫn đọc được bằng trình đọc màn hình), chữ số đều nhau, biểu tượng |

Tên biến màu: `--nen` nền trang, `--mat` mặt thẻ, `--ben` thanh bên, `--vien` đường viền, `--chu`/`--chu-2`/`--chu-3` chữ đậm/vừa/nhạt, `--nhan` màu nhấn xanh, `--nut` màu nút chính, `--tot`/`--vua`/`--xau` trạng thái.

## Lưu ý

- Font là font hệ thống: Mac hiện SF Pro, Windows hiện Segoe UI, nên nhìn hơi khác nhau. Đó là chủ ý, không cần tải font.
- Sáng/tối tự theo máy. Muốn ép thì đặt `data-theme="light"` hoặc `data-theme="dark"` trên thẻ `<html>`.
- Màu chữ đã kiểm đủ độ tương phản (chuẩn WCAG AA) ở cả 2 chế độ. Đổi màu thì nên kiểm lại.
