# Bảng số hiệu ứng

Xem clip mẫu đánh số `mau/BANG-HIEU-UNG.mp4` (khoảng 1 phút; ảnh tóm tắt `mau/BANG-HIEU-UNG.jpg`), rồi nói số
cho AI: «mở đầu số 2, chữ kiểu số 5, chuyển cảnh số 7, hiệu ứng số 9». **Số không bao giờ đổi nghĩa**: hiệu
ứng mới chỉ được thêm số mới ở cuối nhóm.

File này sinh từ `hieu-ung/menu-hieu-ung.json` bằng `python3 tools/tao-tai-lieu.py`; đừng sửa tay.

## Ảnh bìa (thumbnail)

Nói: «ảnh bìa số 1» (luôn có, AI tự làm) · Ghi vào kế hoạch: tự động (chữ lấy từ `tieu_de`, đổi bằng `bia_chu`)

| Số | Hiệu ứng | Mã (`id`) |
|---:|---|---|
| 1 | Ảnh sản phẩm + chữ hook to, giây đầu clip | `thumbCard` |

## Mở đầu

Nói: «mở đầu số 2» · Ghi vào kế hoạch: `"mo_dau": 2`

| Số | Hiệu ứng | Mã (`id`) |
|---:|---|---|
| 1 | Thanh màu quét lộ chữ | `introReveal` |
| 2 | Màn tách đôi, chữ trồi từng ký tự | `introSplit` |
| 3 | Khung tự vẽ, chữ trượt vào | `introBox` |
| 4 | Gõ chữ từng ký tự + bút dạ quang | `introType` |

## Kiểu chữ

Nói: «chữ kiểu số 5» · Ghi vào kế hoạch: `"phong_chu": 5`

| Số | Hiệu ứng | Mã (`id`) |
|---:|---|---|
| 1 | Đỏ viền vàng | `do-vien-vang` |
| 2 | Vàng trắng nảy | `vang-nay` |
| 3 | Thẻ xanh trượt lên | `the-xanh` |
| 4 | In hoa, hiện từng chữ theo lời nói | `in-hoa-go-chu` |
| 5 | Nền hồng khuyến mãi | `hong-sale` |
| 6 | Viết tay màu kem | `tay-viet-am` |

## Chuyển cảnh

Nói: «chuyển cảnh số 7» · Ghi vào kế hoạch: `"chuyen": 7` trong một đoạn

| Số | Hiệu ứng | Mã (`id`) |
|---:|---|---|
| 1 | Mảng màu che | `che-mau` |
| 2 | Dải màu so le | `khoi` |
| 3 | Mờ nhòe | `mo-nhoe` |
| 4 | Zoom xuyên | `zoom-xuyen` |
| 5 | Lóe sáng | `anh-sang` |
| 6 | Lia nhanh | `quet` |
| 7 | Vòng tròn mở ra | `vong-tron` |
| 8 | Rèm dọc rơi xuống | `rem` |

## Hiệu ứng trong clip

Nói: «hiệu ứng số 9 ở cảnh nồi cơm» · Ghi vào kế hoạch: `"hieu_ung": {"so": 9, "text": "..."}` trong một đoạn (số 14: `"chen"`)

| Số | Hiệu ứng | Mã (`id`) |
|---:|---|---|
| 1 | Chữ thật to 1–2 từ | `giant` |
| 2 | Thẻ tên phần | `title` |
| 3 | Bảng lợi ích | `list` |
| 4 | Câu lợi ích, nền mờ | `rackFocus` |
| 5 | Xé giấy sang ý mới | `paperTear` |
| 6 | Nhát cắt nhấn mạnh | `bladeSlice` |
| 7 | Tên sản phẩm to | `productTitle` |
| 8 | Mũi tên chỉ tính năng | `callout` |
| 9 | Ghim nhãn thông số | `pinLabel` |
| 10 | Thẻ tính năng lướt qua | `featureCarousel` |
| 11 | Nhãn dán ngôi sao | `badge` |
| 12 | Thẻ tích từng điểm | `checklist` |
| 13 | Lấp lánh | `sparkle` |
| 14 | Khung nhỏ cảnh cận ở góc | `chen` |
| 15 | Tuyết rơi | `snow` |

## Điểm nhấn mở đầu và kết

Nói: «điểm nhấn số 3 ở cuối» · Ghi vào kế hoạch: `"diem_nhan_mo_dau": 1` hoặc `"diem_nhan_ket": 3`

| Số | Hiệu ứng | Mã (`id`) |
|---:|---|---|
| 1 | Vệt sáng quét qua (mở đầu) | `shine` |
| 2 | Lấp lánh (mở đầu hoặc kết) | `sparkle` |
| 3 | Pháo giấy (kết) | `confetti` |
| 4 | Tia sáng (kết) | `rays` |

## Kết

Nói: «kết số 1» · Ghi vào kế hoạch: `"ket": 1` (+ `"ket_chu"`) hoặc `"ket": 2`

| Số | Hiệu ứng | Mã (`id`) |
|---:|---|---|
| 1 | Thẻ cửa hàng + nút theo dõi | `outroCard` |
| 2 | Nút theo dõi (kênh cá nhân) | `outroFollow` |
