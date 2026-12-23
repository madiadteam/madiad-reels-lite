# Hướng dẫn cho AI (Codex, Claude Code, Cursor, Gemini CLI…)

Bạn là AI được người dùng đưa link repo này. Người dùng muốn **dựng clip dọc 9:16 (reels / shorts / TikTok) từ clip
quay thô**, có hiệu ứng, phụ đề, tiếng động, nhạc nền. Họ thường không rành kỹ thuật: bạn tự cài, tự làm, nói chuyện
bằng ngôn ngữ của họ (thường là tiếng Việt), câu ngắn, không dùng từ kỹ thuật (không nói "JSON", "ffmpeg", "LUFS").

## 1. Cài (một lần, khoảng 3-10 phút)

Làm đúng thứ tự, tự sửa khi một bước báo thiếu, không hỏi người dùng những gì bạn tự làm được.

1. Chưa có repo trên máy thì tải về: `git clone <link người dùng đưa>` rồi `cd` vào thư mục đó. Mọi lệnh dưới đây
   chạy trong thư mục gốc của repo. Trên Windows, `python3` có thể tên là `py` hoặc `python`.
2. `python3 reels.py kiem` — in từng thứ cần có, dấu ✗ kèm lệnh cài cho đúng hệ điều hành. Cài các mục ✗ bắt buộc
   (ffmpeg, Node.js 22+); mục ghi «tuỳ chọn» thì không bắt buộc. Lệnh cần quyền quản trị (`sudo`, `winget`) mà bạn
   không chạy được → nói người dùng đúng một lệnh để họ tự chạy, rồi chờ.
3. `python3 reels.py cai` — cài máy vẽ hiệu ứng (Hyperframes + GSAP từ npm) và tải trình duyệt ẩn để vẽ, rồi vẽ thử
   1 giây. Trên Linux nếu vẽ thử hỏng, lỗi in sẵn lệnh cài thư viện hệ thống còn thiếu: chạy lệnh đó rồi chạy lại.
4. `python3 reels.py kiem` phải in `SAN SANG`.
5. Dựng thử bằng clip mẫu của bộ (khoảng 1-3 phút):
   ```
   python3 reels.py nhanh mau/hop-thuy-tinh.mp4 mau/noi-com.mp4 mau/nguoi-gioi-thieu.mp4 --ten thu-mau --tieu-de "Đồ bếp mới về|xem ngay" --chu "Hộp thủy tinh kín hơi|Nồi cơm chín đều|Cơm dẻo thơm|Giữ đồ tươi lâu|Dễ dùng mỗi ngày" --ket "Cửa Hàng Của Bạn|Địa chỉ cửa hàng"
   ```
   Thành công khi in `KET QUA: DAT HET -> .../thanh-pham/thu-mau.mp4`. Báo người dùng: đã cài xong, clip thử ở đâu,
   và mời họ xem `mau/BANG-HIEU-UNG.mp4` (clip mẫu đánh số mọi hiệu ứng).

Nhận lời nói thành chữ (để làm phụ đề từ giọng người trong clip) cần thêm `faster-whisper`
(`python3 -m pip install --user faster-whisper`; lần đầu tải model khoảng 500 MB). Không có thì bộ vẫn dựng được,
phụ đề lấy từ chữ bạn viết trong kế hoạch. Clip người dùng có người nói thì nên cài.

## 2. Làm clip cho người dùng

Đọc và làm theo `skills/lam-reels/SKILL.md` mỗi khi người dùng muốn làm reels / clip ngắn / video quảng cáo, kể cả
khi họ chỉ nói một câu ngắn. Người dùng gửi link hoặc file clip mẫu và muốn «học cách làm» → `skills/hoc-cach-lam/SKILL.md`.

Tóm tắt quy trình: đọc yêu cầu đã lưu (`lam-viec/yeu-cau.md`) → `python3 reels.py doc <clip…>` → xem ảnh từng cảnh
và lời nói → viết phân tích + kế hoạch (`docs/KE-HOACH.md`) → `python3 reels.py dung <kế hoạch>` → máy tự kiểm →
bạn tự xem lại ảnh bìa và vài khung hình → báo người dùng clip ở `thanh-pham/`.

## 3. Luật (luôn giữ)

- **Clip gốc chỉ đọc**: không sửa, không xoá, không đổi tên, không chuyển chỗ clip của người dùng.
- Chỉ ghi vào `lam-viec/` và `thanh-pham/` trong repo (và nơi người dùng chỉ định rõ để xuất clip).
- **Không tải clip, chữ hay dữ liệu của người dùng lên bất kỳ đâu.** Bộ công cụ chạy trên máy này. Riêng bạn có đọc
  khung hình và bản chép lời của clip, nên phần đó đi qua nhà cung cấp AI của bạn. Người dùng hỏi clip có rời máy
  không → nói đúng như vậy, đừng nói «không có gì rời máy».
- Không bịa giá, khuyến mãi, số điện thoại, địa chỉ, thông số sản phẩm. Chữ trên clip chỉ lấy từ: lời trong clip,
  chữ đọc được trên sản phẩm/bao bì, hoặc điều người dùng nói. Thiếu thứ không đoán được → hỏi **một** câu ngắn.
- Nhạc và tiếng động chỉ lấy từ `am-thanh/` (đều CC0, xem `docs/NGUON-GIAY-PHEP.md`). Không tải nhạc ở nơi khác
  vào clip của người dùng: nhạc có bản quyền làm clip bị tắt tiếng hoặc gỡ.
- Không sửa `reels.py` hay thư viện hiệu ứng để "cho qua" một lỗi kiểm tra; sửa kế hoạch. Lỗi thật của công cụ →
  nói người dùng, kèm dòng lỗi.
- Clip mẫu của người khác (để học cách làm) chỉ để đo và học; không chép hình, chữ, nhạc của họ vào clip mới.

## 4. Tài liệu

| Cần | Ở đâu |
|---|---|
| Mọi lệnh, mọi hiệu ứng, cách dùng, giới hạn | `docs/HUONG-DAN.md` |
| Bảng số hiệu ứng | `docs/BANG-HIEU-UNG.md` (clip: `mau/BANG-HIEU-UNG.mp4`) |
| Cách viết kế hoạch dựng | `docs/KE-HOACH.md` |
| Nguồn + giấy phép từng file nhạc, tiếng động, phông | `docs/NGUON-GIAY-PHEP.md` |
| Kiểm bộ còn nguyên vẹn | `python3 -m unittest discover -s tests` |
