# Kế hoạch dựng (`lam-viec/ke-hoach/<tên>.json`)

AI viết file này sau khi đã xem clip (`python3 reels.py doc …`), rồi chạy `python3 reels.py dung <file>`.
Mọi chỗ chọn hiệu ứng nhận **số** trong `docs/BANG-HIEU-UNG.md` (hoặc mã `id` ở cột cuối bảng đó).

## Ví dụ đầy đủ

```json
{
  "ten": "noi-com-thang-12",
  "yeu_cau_rieng": [],
  "tieu_de": ["Cơm dẻo, chín đều", "nồi rửa rất dễ"],
  "phu": "Dùng thử tại cửa hàng",
  "nhan_tieu_de": "Mới về",
  "mo_dau": 2,
  "diem_nhan_mo_dau": 1,
  "phong_chu": 5,
  "anh_chon": ["phong_chu"],
  "nhac": "nhac-vui-ve",
  "toc_do": 1.0,
  "doan": [
    { "clip": "clip-cua-toi/noi-com/mo-nap.mp4", "tu": 0.6, "den": 3.0, "zoom": "vao", "chu": "Mở nắp là có cơm nóng" },
    { "clip": "gioi-thieu.3fa91c02", "tu": 2.5, "den": 4.8, "chuyen": 7, "nhan": ["nồi cơm điện"],
      "hieu_ung": { "so": 7, "text": "Nồi cơm điện", "sub": "nắp gài, chín đều" } },
    { "clip": "gioi-thieu.3fa91c02", "tu": 4.7, "den": 7.6, "zoom": "dam", "nhan": ["dẻo"],
      "chen": { "clip": "clip-cua-toi/noi-com/mo-nap.mp4", "tu": 3.6, "dai": 2.0 } },
    { "clip": "clip-cua-toi/noi-com/long-noi.mp4", "tu": 2.4, "den": 4.9, "chuyen": 6, "tieng": 1.0,
      "hieu_ung": { "so": 12, "items": ["Chín đều", "Giữ ấm", "Dễ rửa"] } },
    { "clip": "clip-cua-toi/noi-com/long-noi.mp4", "tu": 4.8, "den": 6.6, "zoom": "dam", "nhan": ["ai cũng thích"] }
  ],
  "ket": 1,
  "ket_chu": ["Cửa Hàng Của Bạn", "12 Đường Hoa Hồng"],
  "theo_doi": "Theo dõi để xem mẫu mới",
  "diem_nhan_ket": 3,
  "logo": "clip-cua-toi/logo.png"
}
```

## Từng trường

| Trường | Bắt buộc | Ý nghĩa |
|---|---|---|
| `ten` | có | tên clip ra (chữ không dấu, số, gạch ngang): `thanh-pham/<ten>.mp4` |
| `tieu_de` | có | câu mở đầu, 1–2 dòng, 3–8 chữ; hiện trên ảnh bìa và màn mở đầu |
| `phu`, `nhan_tieu_de` | không | dòng phụ dưới tiêu đề; nhãn nhỏ phía trên («Mới về», «Review») |
| `bia_chu` | không | chữ riêng cho ảnh bìa: `{"lines": [...], "sub": "...", "kicker": "..."}` (mặc định = tiêu đề) |
| `anh_bia` | không | khung làm ảnh bìa: `{"clip": "...", "giay": 2.3}` (mặc định: đầu đoạn 1) |
| `mo_dau` | không | số mở đầu 1–4 (mặc định: máy chọn kiểu khác 4 clip gần nhất) |
| `diem_nhan_mo_dau` | không | 1 vệt sáng · 2 lấp lánh |
| `phong_chu` | không | số kiểu chữ 1–6 (mặc định: máy chọn kiểu khác 4 clip gần nhất) |
| `co_chu` | không | cỡ chữ phụ đề 72–140 (mỗi kiểu chữ có cỡ riêng, thường 92–100) |
| `anh_chon` | không | `["phong_chu"]`, `["mo_dau"]`: người dùng tự chọn → máy không tự đổi để «khác clip trước» |
| `nhac` | không | tên một file trong `am-thanh/nhac-nen/` (không đuôi), hoặc `"khong"`; mặc định: máy chọn bản khác clip trước |
| `toc_do` | không | 1.0–1.6: tăng tốc cả hình và tiếng, giữ giọng |
| `doan` | có | 2–20 đoạn, theo thứ tự xuất hiện (bảng dưới) |
| `ket` | không | 1 thẻ cửa hàng (cần `ket_chu`) · 2 nút theo dõi (mặc định khi không có `ket_chu`) |
| `ket_chu` | khi `ket` = 1 | 1–3 dòng: tên cửa hàng, địa chỉ… — **chỉ điều người dùng đã cho** |
| `theo_doi` | không | chữ trên nút theo dõi (mặc định «Theo dõi để xem thêm») |
| `diem_nhan_ket` | không | 2 lấp lánh · 3 pháo giấy · 4 tia sáng |
| `logo` | không | file `.png` (nền trong): trên thẻ cửa hàng (kết 1), hoặc góc phải suốt clip |
| `yeu_cau_rieng` | khi có `lam-viec/yeu-cau.md` | danh sách điều đã dặn được áp dụng (`[]` nếu không có điều nào hợp) |
| `cach_lam` | không | tên «cách làm» đã dùng (chỉ để ghi lại) |

### Một đoạn (`doan[]`)

| Trường | Ý nghĩa |
|---|---|
| `clip` | đường dẫn file, hoặc khoá do `reels.py doc` in ra (`ten-file.1a2b3c4d`). Dùng `/` trong đường dẫn, kể cả Windows |
| `tu`, `den` | giây bắt đầu – kết thúc trong clip gốc (ít nhất 0.5 giây) |
| `zoom` | `vao` (zoom chậm vào) · `ra` · `dam` (cắt sát hơn) · `dung` (giữ nguyên) |
| `chuyen` | số chuyển cảnh 1–8 vào đoạn này (bỏ trống = cắt thẳng). Dùng 2–3 lần mỗi clip, ở chỗ sang ý mới |
| `chu` | chữ hiện trên cảnh khi đoạn không có lời nói (phụ đề tự chia thẻ 2–3 chữ) |
| `nhan` | cụm chữ được nhấn (to, đổi màu theo kiểu chữ), phải có trong lời hoặc trong `chu` |
| `tieng` | âm lượng tiếng gốc 0–1 (mặc định 1.0 khi có người nói, 0.4 khi không) |
| `khung` | `mo`: giữ cả hình ngang trên nền mờ · `day`: cắt đầy khung dọc (mặc định: clip ngang → `mo`) |
| `lech` | -0.9…0.9: dịch khung cắt sang trái/phải khi người/sản phẩm không ở giữa |
| `hieu_ung` | một hiệu ứng trong đoạn: `{"so": N, …}` (bảng dưới) |
| `chen` | khung nhỏ cảnh cận ở góc (hiệu ứng số 14): `{"clip": "...", "tu": 3.6, "dai": 2.0, "ben": "right"}` |

### Hiệu ứng trong clip (`hieu_ung`)

| Số | Cần | Ví dụ |
|---:|---|---|
| 1 Chữ thật to | `text` (1–2 từ) | `{"so": 1, "text": "CHÍN ĐỀU"}` |
| 2 Thẻ tên phần | `text`, tuỳ chọn `kicker` | `{"so": 2, "kicker": "PHẦN 2", "text": "Cách dùng"}` |
| 3 Bảng lợi ích | `items` (2–4), tuỳ chọn `head` | `{"so": 3, "items": ["Chín đều", "Giữ ấm"]}` |
| 4 Câu lợi ích, nền mờ | `text`, tuỳ chọn `kicker` | `{"so": 4, "text": "Cơm dẻo, chín đều"}` |
| 5 Xé giấy sang ý mới | `text` (1–2 từ), tuỳ chọn `kicker` | `{"so": 5, "text": "giữ ấm"}` |
| 6 Nhát cắt nhấn mạnh | không cần chữ | `{"so": 6}` |
| 7 Tên sản phẩm to | `text`, tuỳ chọn `sub` | `{"so": 7, "text": "Nồi cơm điện", "sub": "nắp gài"}` |
| 8 Mũi tên chỉ tính năng | `text`, tuỳ chọn `x`, `y` (điểm cần chỉ, khung 1080×1920) | `{"so": 8, "text": "Lòng nồi chống dính", "x": 560, "y": 980}` |
| 9 Ghim nhãn thông số | `text`, tuỳ chọn `y` | `{"so": 9, "text": "Dung tích 1,8 lít"}` |
| 10 Thẻ tính năng lướt qua | `items` (2–4) | `{"so": 10, "items": ["Nấu cơm", "Hấp", "Giữ ấm"]}` |
| 11 Nhãn dán ngôi sao | `text` (ngắn) | `{"so": 11, "text": "Mới về"}` |
| 12 Thẻ tích từng điểm | `items` (2–4) | `{"so": 12, "items": ["Chín đều", "Giữ ấm", "Dễ rửa"]}` |
| 13 Lấp lánh | không cần chữ | `{"so": 13}` |
| 14 Khung nhỏ cảnh cận | ghi ở `chen` của đoạn, không ở `hieu_ung` | |
| 15 Tuyết rơi | không cần chữ | `{"so": 15}` |

Mọi hiệu ứng nhận thêm `luc` (giây sau đầu đoạn, mặc định 0.15) và `dai` (thời lượng). Chữ tối đa 30–40 ký tự, không
dùng các ký tự `< > " ' \` { } \`. Khi một đoạn có hiệu ứng chữ, phụ đề của lúc đó tự ẩn (một khối chữ lớn mỗi lúc).

## Máy tự làm, không cần ghi

Ảnh bìa 1 giây đầu (và file `<tên>-thumbnail.jpg` riêng) · khung dọc 1080×1920, 30 hình/giây · chỉnh màu nhẹ, lọc ồn
tiếng gốc · phụ đề động không tách số khỏi đơn vị (2m3, 500ml), không để một chữ lẻ một mình · tiếng động đặt đúng
điểm cắt và lúc hiệu ứng hiện (đổi tiếng mỗi lần, không lặp liền nhau) · nhạc nền thấp hơn giọng ~16 dB (không có
giọng: ~9 dB) · độ to chuẩn mạng xã hội -14 LUFS, đỉnh không vượt -1 dBTP · cảnh kết 2.8 giây · kiểm chất lượng.
