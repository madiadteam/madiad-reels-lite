# Hướng dẫn đầy đủ — bộ làm reels bằng AI

Bộ này biến AI trên máy bạn (Codex, Claude Code hoặc AI lập trình tương tự) thành người dựng clip: bạn bỏ clip quay
thô vào một thư mục, nói một câu, AI tự xem clip, viết kịch bản, dựng clip dọc 9:16 có hiệu ứng, phụ đề, tiếng động,
nhạc nền, tự kiểm chất lượng rồi đưa clip xong ra thư mục `thanh-pham/`. Clip được dựng ngay trên máy bạn, không ai
dựng hộ; bộ công cụ không tải clip lên đâu cả. AI bạn dùng có đọc ảnh chụp từng cảnh và bản chép lời nói trong clip
để lên kịch bản, nên phần đó đi qua nhà cung cấp AI ấy, theo điều khoản của họ.

Mục lục: 1 Cách làm việc · 2 AI xem và hiểu clip trước khi dựng · 3 Hiệu ứng có sẵn · 4 Phụ đề và kiểu chữ ·
5 Âm thanh · 6 AI ghi nhớ khẩu vị của bạn · 7 Kiểm chất lượng tự động · 8 Chọn hiệu ứng theo số · 9 Học cách làm từ
clip mẫu · 10 Logo · 11 Cài đặt · 12 Mọi công cụ · 13 Câu mẫu để nói với AI · 14 Giới hạn · 15 Khi có lỗi.

---

## 1. Cách làm việc

1. Bạn đưa AI link repo này (một lần). AI tự cài (mục 11).
2. Mỗi lần làm clip: chép clip quay thô vào một thư mục bất kỳ trên máy, nói với AI một câu, ví dụ
   «Làm reels từ mấy clip trong thư mục Videos/noi-com cho chị».
3. AI tự xem clip, lên kịch bản, dựng, kiểm, rồi báo clip xong ở `thanh-pham/<tên>.mp4` kèm ảnh bìa
   `thanh-pham/<tên>-thumbnail.jpg` để đăng.
4. Muốn đổi gì thì nói («chữ to hơn», «đổi nhạc vui hơn», «chuyển cảnh số 7»); thích thì nói thêm «lưu lại».

Clip gốc chỉ được đọc, không bao giờ bị sửa hay xoá; bộ công cụ không tải clip lên mạng. Một clip mất khoảng 1–10
phút tuỳ máy.

## 2. AI xem và hiểu clip trước khi dựng

- AI chạy `reels.py doc` cho từng clip: lấy độ dài, khung hình, các điểm chuyển cảnh, một ảnh tóm tắt từng cảnh, và
  (nếu đã cài nhận lời nói) chuyển lời nói thành chữ có giờ từng câu, từng từ.
- AI ghi lại clip có gì, sản phẩm gì, câu nói nào hay, rồi tự chọn hướng làm: quảng cáo, giới thiệu tính năng,
  review, mở hộp, so sánh, mẹo dùng, đời thường — và viết kịch bản mở đầu → giữa → kết.
- AI không hỏi mục đích clip; chỉ hỏi điều clip không thể cho thấy (ví dụ tên cửa hàng để in ở cảnh kết). Không bịa
  giá, thông số, khuyến mãi.

## 3. Hiệu ứng có sẵn

| Nhóm | Có gì |
|---|---|
| Ảnh bìa (thumbnail) | Giây đầu là ảnh bìa thiết kế: hình sản phẩm + câu móc chữ to. Xuất thêm file ảnh bìa riêng để đăng. |
| Mở đầu hiện dần | 4 kiểu: thanh màu quét lộ chữ · màn tách đôi, chữ trồi từng ký tự · khung tự vẽ · gõ chữ và tô dạ quang. Kèm vệt sáng hoặc lấp lánh. |
| Chuyển cảnh | 8 kiểu: mảng màu che · dải màu so le · mờ nhòe · zoom xuyên · lóe sáng · lia nhanh · vòng tròn mở ra · rèm dọc rơi xuống. |
| Giới thiệu tính năng | Chữ thật to · thẻ tên phần · bảng lợi ích · câu lợi ích nền mờ · xé giấy sang ý mới · nhát cắt nhấn mạnh · tên sản phẩm to · mũi tên chỉ chi tiết · ghim nhãn thông số · thẻ tính năng lướt qua · nhãn dán ngôi sao · thẻ tích từng điểm · lấp lánh · khung nhỏ lồng cảnh cận · tuyết rơi. |
| Kết động | Thẻ tên + địa chỉ cửa hàng hoặc nút theo dõi, thêm lời mời «Theo dõi để xem thêm», kèm pháo giấy, tia sáng hoặc lấp lánh. |
| Dựng hình | Khung dọc 9:16 từ clip ngang hoặc dọc (clip ngang: giữ cả hình trên nền mờ), zoom chậm vào/ra, cắt sát, chỉnh màu nhẹ, tăng tốc 1–1.6 lần giữ nguyên giọng. |

Danh sách đánh số đầy đủ: `docs/BANG-HIEU-UNG.md`; xem tận mắt: `mau/BANG-HIEU-UNG.mp4`.

## 4. Phụ đề và kiểu chữ

- 6 kiểu chữ, mỗi clip một kiểu; máy tự đổi để các clip liền nhau không giống nhau (bạn nói số kiểu chữ thì giữ đúng
  kiểu đó): đỏ viền vàng · vàng trắng nảy · chữ nhấn trong thẻ xanh · in hoa hiện theo lời nói · chữ nhấn nền hồng ·
  chữ viết tay màu kem.
- 10 họ phông chữ đủ dấu tiếng Việt (Be Vietnam Pro, Anton, Paytone One, Chakra Petch, Patrick Hand, Pacifico,
  Bungee, Playfair Display, Caveat, Space Mono). Phụ đề cỡ lớn, đọc rõ trên điện thoại.
- Phụ đề lấy từ lời nói trong clip (khi đã cài nhận lời nói), hoặc từ chữ AI viết cho cảnh không có lời.
- Chữ quan trọng không bị tách đôi: số đi liền đơn vị (2m3, 500ml, 20%), tên riêng và cụm từ thường dùng nằm trọn
  một thẻ; không để một chữ lẻ một mình; thẻ 2–3 chữ, không chồng nhau.
- Mỗi lúc chỉ một khối chữ lớn: phụ đề tự ẩn khi đang có hiệu ứng chữ, khi mở đầu và khi kết.

## 5. Âm thanh

- Giữ giọng thật của người trong clip, lọc ồn nhẹ; chỗ không có lời giữ tiếng tự nhiên nhỏ.
- Kho đi kèm: **85 tiếng hiệu ứng** (vút, bụp, ting, chuông, tách, trượt, lấp lánh, đập, nhạc hiệu ngắn…) và
  **10 bản nhạc nền** (vui vẻ, sôi động, ấm áp, nhẹ nhàng, chill, mạnh…). Tất cả **CC0**: dùng trong clip thương mại,
  đăng mọi nền tảng, không cần ghi tên, không lo bị tắt tiếng vì bản quyền. Nguồn từng file: `docs/NGUON-GIAY-PHEP.md`.
- Tiếng động đặt đúng lúc: vút ở chuyển cảnh, tách ở cắt thường, bụp khi chữ hiện, ting ở mở đầu, chuông hoặc nhạc
  hiệu ở cảnh kết; mỗi lần một tiếng khác, không lặp liền nhau.
- Nhạc nền thấp hơn giọng ~16 dB; độ to chuẩn mạng xã hội (-14 LUFS).
- Thêm tiếng / nhạc của riêng bạn: chép file vào `am-thanh/sfx/` hoặc `am-thanh/nhac-nen/` và thêm một dòng vào
  `am-thanh/danh-sach.json` (cùng mẫu các dòng có sẵn). Chỉ thêm file bạn có quyền dùng.

## 6. AI ghi nhớ khẩu vị của bạn

Bạn dặn một thay đổi và nói «lưu lại» hoặc «ghi nhớ»: AI ghi vào `lam-viec/yeu-cau.md` và báo lại đã nhớ gì. Mọi clip
sau đọc file này trước; điều bạn dặn thắng cài đặt mặc định. Hỏi «Em đang nhớ những gì?» để nghe lại; nói «bỏ cái
dặn … đi» để xoá một điều. Ví dụ những điều hay được lưu: nói nhanh 1.3 lần · chữ to hơn · luôn dùng chữ kiểu số 5 ·
không dùng pháo giấy · nhạc nhẹ thôi · luôn kết bằng tên cửa hàng.

## 7. Kiểm chất lượng tự động

Mỗi clip được kiểm trước khi đưa ra: khung dọc 1080×1920 · 30 hình/giây · độ dài 6–90 giây · có tiếng · độ to
-16…-12 LUFS · đỉnh tiếng không vượt -1 dBTP · có ảnh bìa thiết kế · mở đầu hiện dần · kết có lời mời theo dõi · có
chữ trên clip · đủ hiệu ứng (ít nhất 6) · có tiếng động · có file ảnh bìa riêng. Chưa đạt thì AI tự sửa kế hoạch tối đa
2 lần, rồi mới báo bạn. Sau đó AI còn tự xem ảnh bìa và vài khung để bắt lỗi chữ đè mặt, sai chính tả.

Kiểm lại một clip bất kỳ: `python3 reels.py kiem-tra thanh-pham/<tên>.mp4`.

## 8. Chọn hiệu ứng theo số

Xem clip mẫu đánh số `mau/BANG-HIEU-UNG.mp4` (khoảng 1 phút), rồi nói số cho AI: «mở đầu số 2, chữ kiểu số 5,
chuyển cảnh số 7, hiệu ứng số 8». Thích thì nói thêm «lưu lại». Số không bao giờ đổi nghĩa.

| Nhóm | Số |
|---|---|
| Ảnh bìa | 1 Ảnh sản phẩm + chữ hook to, giây đầu clip |
| Mở đầu | 1 Thanh màu quét lộ chữ · 2 Màn tách đôi, chữ trồi từng ký tự · 3 Khung tự vẽ, chữ trượt vào · 4 Gõ chữ từng ký tự + bút dạ quang |
| Kiểu chữ | 1 Đỏ viền vàng · 2 Vàng trắng nảy · 3 Thẻ xanh trượt lên · 4 In hoa, hiện từng chữ theo lời nói · 5 Nền hồng khuyến mãi · 6 Viết tay màu kem |
| Chuyển cảnh | 1 Mảng màu che · 2 Dải màu so le · 3 Mờ nhòe · 4 Zoom xuyên · 5 Lóe sáng · 6 Lia nhanh · 7 Vòng tròn mở ra · 8 Rèm dọc rơi xuống |
| Hiệu ứng trong clip | 1 Chữ thật to 1–2 từ · 2 Thẻ tên phần · 3 Bảng lợi ích · 4 Câu lợi ích, nền mờ · 5 Xé giấy sang ý mới · 6 Nhát cắt nhấn mạnh · 7 Tên sản phẩm to · 8 Mũi tên chỉ tính năng · 9 Ghim nhãn thông số · 10 Thẻ tính năng lướt qua · 11 Nhãn dán ngôi sao · 12 Thẻ tích từng điểm · 13 Lấp lánh · 14 Khung nhỏ cảnh cận ở góc · 15 Tuyết rơi |
| Điểm nhấn mở đầu và kết | 1 Vệt sáng quét qua (mở đầu) · 2 Lấp lánh (mở đầu hoặc kết) · 3 Pháo giấy (kết) · 4 Tia sáng (kết) |
| Kết | 1 Thẻ cửa hàng + nút theo dõi · 2 Nút theo dõi (kênh cá nhân) |

Bảng có mã từng hiệu ứng và cách ghi vào kế hoạch: `docs/BANG-HIEU-UNG.md`. Vẽ lại clip mẫu: `python3 reels.py bang`.

## 9. Học cách làm từ clip mẫu (Reels, YouTube, TikTok)

Gửi AI link hoặc file một clip bạn thích: «Xem clip này rồi lưu lại cách làm, gọi là kiểu bếp nướng: https://…».
AI tải clip (chỉ clip công khai, không dùng tài khoản của ai), đo nhịp cắt, độ dài từng cảnh, nghe lời nói, xem mở
đầu, kiểu chữ, hiệu ứng, chuyển cảnh, nhạc, câu kết — rồi lưu thành một «cách làm» có tên, viết bằng lời thường kèm
các số trong bảng ở mục 8, và kể lại cho bạn. Lần sau: «Làm clip nồi lẩu theo cách làm kiểu bếp nướng». Hỏi «Em có
những cách làm nào?» để xem danh sách. AI chỉ học cách làm; không chép hình, chữ hay nhạc của clip mẫu.

Link bắt đăng nhập (thường là Instagram, Facebook riêng tư): AI báo không tải được. Bạn tải clip về máy rồi gửi
đường dẫn file. Tải từ link cần `yt-dlp` (mục 11, tuỳ chọn).

## 10. Logo

Đưa AI một file logo PNG nền trong: «Đây là logo cửa hàng, lưu lại để clip nào cũng gắn». Kết số 1 hiện logo trên thẻ
cửa hàng; các kiểu kết khác gắn logo nhỏ ở góc trên bên phải.

## 11. Cài đặt

Cách dễ nhất: đưa AI link repo và nói «Cài bộ làm reels này giúp tôi». AI làm theo `AGENTS.md`. Tự cài bằng tay:

| Cần | macOS | Windows | Linux (Debian/Ubuntu) |
|---|---|---|---|
| Python 3.8+ | có sẵn / `brew install python` | `winget install Python.Python.3.12` | có sẵn |
| ffmpeg | `brew install ffmpeg` | `winget install --id Gyan.FFmpeg -e` | `sudo apt-get install -y ffmpeg` |
| Node.js 22+ | `brew install node` | `winget install --id OpenJS.NodeJS.LTS -e` | `curl -fsSL https://deb.nodesource.com/setup_22.x \| sudo -E bash - && sudo apt-get install -y nodejs` (apt của Debian 12 chỉ có Node 18, không đủ) |
| Nhận lời nói (tuỳ chọn) | `python3 -m pip install --user faster-whisper` | `py -m pip install --user faster-whisper` | như macOS |
| Tải clip từ link (tuỳ chọn) | `brew install yt-dlp` | `winget install --id yt-dlp.yt-dlp -e` | `python3 -m pip install --user yt-dlp` |

Rồi trong thư mục repo: `python3 reels.py kiem` → `python3 reels.py cai` → `python3 reels.py kiem` (phải in
`SAN SANG`). `cai` tải Hyperframes + GSAP từ npm và một trình duyệt ẩn (~150 MB) để vẽ hiệu ứng. Linux thiếu thư viện
cho trình duyệt: lỗi in sẵn lệnh `apt-get` cần chạy.

Dung lượng: repo ~40 MB; sau khi cài ~700 MB (máy vẽ + trình duyệt); model nhận lời nói thêm ~500 MB.

## 12. Mọi công cụ

| Lệnh | Làm gì |
|---|---|
| `python3 reels.py kiem` | Kiểm máy đủ công cụ chưa; thiếu gì in lệnh cài cho đúng hệ điều hành. In `SAN SANG` khi đủ. |
| `python3 reels.py cai` | Cài máy vẽ hiệu ứng (npm), tìm/tải trình duyệt ẩn, vẽ thử 1 giây. |
| `python3 reels.py doc <clip…>` | Đọc clip: thông tin, ảnh từng cảnh, lời nói thành chữ (nếu có faster-whisper). Ghi vào `lam-viec/chu/`. Thêm `--khong-nghe` để bỏ qua nhận lời nói, `--ngon-ngu en` cho clip tiếng Anh. |
| `python3 reels.py dung <kế hoạch.json>` | Dựng theo kế hoạch (`docs/KE-HOACH.md`), tự kiểm; đạt thì chép sang `thanh-pham/`. |
| `python3 reels.py nhanh <clip…> [--tieu-de "A\|B"] [--chu "…\|…"] [--san-pham "…"] [--loi-ich "a\|b\|c"] [--ket "Tên\|Địa chỉ"] [--dai 20]` | Tự lên kế hoạch đơn giản và dựng luôn (để thử nhanh; AI viết kế hoạch thì clip hay hơn). |
| `python3 reels.py kiem-tra <clip.mp4>` | Kiểm chất lượng một clip đã dựng (mục 7). |
| `python3 reels.py menu` | In bảng số hiệu ứng. |
| `python3 reels.py bang` | Vẽ lại clip mẫu đánh số `mau/BANG-HIEU-UNG.mp4` + ảnh tóm tắt `.jpg`. |
| `python3 reels.py hoc <link hoặc file> --ten <tên>` | Đo một clip mẫu (nhịp cắt, độ dài cảnh, ảnh từng cảnh, độ to) vào `lam-viec/cach-lam/`; AI viết «cách làm» theo `skills/hoc-cach-lam/SKILL.md`. |
| `python3 tools/tao-sfx.py [--kiem]` | Tạo lại / kiểm các tiếng hiệu ứng «tự tạo». |
| `python3 tools/tao-tai-lieu.py [--kiem]` | Sinh lại bảng số và trang nguồn giấy phép từ dữ liệu. |
| `python3 tools/quet-dau-vet.py` | Quét repo tìm dấu vết không nên công khai (đường dẫn máy, khoá, email, số điện thoại…). |
| `python3 -m unittest discover -s tests` | Kiểm bộ còn nguyên vẹn (không cần ffmpeg cho phần lớn bài kiểm). |

Thư mục: `lam-viec/` (bản nháp, chữ, kế hoạch, yêu cầu đã lưu, cách làm — không đưa lên git) · `thanh-pham/` (clip
xong) · `am-thanh/` (kho tiếng + nhạc) · `hieu-ung/` (thư viện hiệu ứng + bảng số) · `phong-chu/` (6 kiểu chữ + phông) ·
`mau/` (clip mẫu, bảng hiệu ứng) · `skills/` (hướng dẫn cho AI) · `tools/`, `tests/`.

Biến môi trường (tuỳ chọn): `REELS_FFMPEG`, `REELS_FFPROBE`, `REELS_NODE`, `REELS_YTDLP` (đường dẫn công cụ),
`REELS_LAM_VIEC`, `REELS_THANH_PHAM` (đổi thư mục làm việc / thành phẩm), `REELS_WHISPER` (model nhận lời nói,
mặc định `small`; máy mạnh: `medium`).

## 13. Câu mẫu để nói với AI

| Muốn | Nói |
|---|---|
| Cài lần đầu | «Cài bộ làm reels này giúp tôi: <link repo>» |
| Làm clip | «Làm reels từ mấy clip trong thư mục Videos/noi-com» · «Dựng clip quảng cáo nồi cơm từ 3 clip này» |
| Kênh cá nhân | «Làm clip đời thường từ clip đi chợ sáng nay, kết bằng nút theo dõi» |
| Chọn hiệu ứng | «Mở đầu số 2, chữ kiểu số 5, chuyển cảnh số 7» · «Thêm hiệu ứng số 9 chỗ nói dung tích» |
| Sửa | «Chữ to hơn» · «Nói nhanh lên chút» · «Đổi nhạc vui hơn» · «Bỏ pháo giấy» · «Clip ngắn lại còn 20 giây» |
| Lưu khẩu vị | «Từ giờ luôn dùng chữ kiểu số 5, lưu lại» · «Em đang nhớ những gì?» · «Bỏ cái dặn chữ to đi» |
| Học cách làm | «Xem clip này rồi lưu lại cách làm, gọi là kiểu bếp nướng: <link>» · «Làm clip nồi lẩu theo cách làm kiểu bếp nướng» |
| Xem hiệu ứng | «Có những hiệu ứng nào?» · «Số 8 là gì?» |
| Logo | «Đây là logo cửa hàng (file …), lưu lại để clip nào cũng gắn» |

## 14. Giới hạn

- Cần một AI chạy được lệnh trên máy (Codex, Claude Code, Cursor, Gemini CLI…). ChatGPT/Claude trên web không chạy
  lệnh trên máy bạn nên không dùng được bộ này.
- Cần Node.js và một trình duyệt ẩn để vẽ hiệu ứng, phụ đề (vì nhiều bản ffmpeg không có bộ vẽ chữ). Lần cài đầu cần
  mạng (npm, trình duyệt ~150 MB); dựng clip thì không cần mạng.
- Máy yếu (không card đồ hoạ): 5–15 phút một clip; bước vẽ hiệu ứng là lâu nhất. Máy mạnh: 1–3 phút.
- Không có nhận lời nói (faster-whisper) thì phụ đề không theo lời nói thật; AI viết chữ cho từng cảnh. Nhận lời nói
  tiếng Việt đôi khi sai chữ: AI bỏ câu nghe không khớp hình, nhưng bạn vẫn nên xem lại phụ đề.
- Không có giọng đọc máy (lồng tiếng): clip dùng giọng thật trong clip, hoặc nhạc + chữ.
- Không có hiệu ứng tách người khỏi nền, bám theo mặt người.
- Không tự đăng clip lên mạng xã hội; bạn tự đăng file trong `thanh-pham/`.
- Tải clip mẫu từ link chỉ với clip công khai; các trang có thể đổi cách chặn tải bất cứ lúc nào.
- Kiểu chữ và hiệu ứng được làm cho tiếng Việt; tiếng Anh vẫn dùng được, chưa thử với chữ không phải Latin.
- Thử thật trên: macOS (Apple Silicon) và Linux (Debian, trong Docker). Windows: công cụ viết cho chạy được (không dùng
  gì riêng của macOS/Linux) nhưng chưa thử trên máy Windows thật.

## 15. Khi có lỗi

| Thấy | Làm |
|---|---|
| `CHUA SAN SANG` ở `kiem` | Cài mục ✗ theo lệnh in kèm, chạy lại. |
| `LOI: Chưa cài máy vẽ hiệu ứng` | `python3 reels.py cai` |
| Vẽ thử hỏng trên Linux | Chạy lệnh `apt-get install …` in trong lỗi, rồi `python3 reels.py cai` lại. |
| `lỗi trong trang hiệu ứng` | Một hiệu ứng nhận tham số sai (thường là chữ quá dài hoặc thiếu `items`): AI sửa kế hoạch. |
| `CHUA DAT: độ to` | Hiếm; dựng lại. Clip gốc quá nhỏ tiếng: tăng `tieng` của đoạn đó. |
| `Không thấy clip` | Đường dẫn sai: dùng đường dẫn đầy đủ, dấu `/`. |
| Bước vẽ hiệu ứng lâu, không in gì | Bình thường (1–10 phút). Chỉ coi là treo khi quá 15 phút. |
| AI báo `connect EACCES 127.0.0.1` | Khung an toàn của AI chặn trình duyệt ẩn: cho phép AI chạy lệnh dựng ngoài khung an toàn (Codex sẽ hỏi; bấm cho phép lần đó). |
