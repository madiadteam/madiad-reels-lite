# Bộ làm reels bằng AI — miễn phí

[English](README.md)

Đưa link repo này cho AI trên máy bạn (Codex, Claude Code…), AI tự cài, rồi chỉ cần nói
**«Làm reels từ mấy clip trong thư mục này»** là có clip dọc 9:16 đăng TikTok / Reels / Shorts: có ảnh bìa, mở đầu
bắt mắt, phụ đề động, hiệu ứng giới thiệu sản phẩm, chuyển cảnh, tiếng động, nhạc nền và cảnh kết mời theo dõi.

![Bảng 40 hiệu ứng đánh số](mau/BANG-HIEU-UNG.jpg)

- **Kho âm thanh miễn phí đi kèm**: 85 tiếng hiệu ứng + 10 bản nhạc nền, tất cả CC0 — dùng cho clip bán hàng, không
  lo bị tắt tiếng vì bản quyền.
- **40 hiệu ứng đánh số**: xem clip mẫu `mau/BANG-HIEU-UNG.mp4` rồi nói «mở đầu số 2, chữ kiểu số 5».
- **AI tự xem clip trước khi dựng**: hiểu clip có gì, tự viết kịch bản, tự kiểm chất lượng.
- **Nhớ khẩu vị của bạn**: nói «chữ to hơn, lưu lại» — lần sau tự làm vậy.
- **Học cách làm từ clip mẫu**: gửi link một clip bạn thích, AI lưu thành «cách làm» để dùng lại.
- **Dựng ngay trên máy bạn**: bộ công cụ không tải clip lên đâu cả. AI bạn dùng có đọc ảnh chụp và lời nói trong clip để lên kịch bản, nên phần đó đi qua nhà cung cấp AI ấy.

## Bắt đầu trong 3 bước

1. Mở AI lập trình trên máy (ví dụ [Codex](https://developers.openai.com/codex) hoặc
   [Claude Code](https://claude.com/claude-code)) trong một thư mục trống.
2. Dán câu này: **«Cài bộ làm reels này giúp tôi: https://github.com/madiadteam/madiad-reels-lite»**.
   AI tự tải về, cài những gì còn thiếu (có thể nhờ bạn chạy một lệnh cài đặt), và dựng thử một clip từ clip mẫu.
   Lần đầu mất khoảng 5–15 phút.
3. Chép clip quay thô của bạn vào một thư mục và nói: **«Làm reels từ mấy clip trong thư mục Videos/noi-com»**.
   Clip xong nằm ở thư mục `thanh-pham/`, kèm ảnh bìa để đăng.

## Nói gì với AI

| Muốn | Nói |
|---|---|
| Làm clip | «Làm reels từ 3 clip này» · «Dựng clip quảng cáo nồi cơm, kết bằng tên cửa hàng Bếp Nhà Lan, 12 Hoa Hồng» |
| Chọn hiệu ứng | «Mở đầu số 2, chữ kiểu số 5, chuyển cảnh số 7» |
| Sửa | «Chữ to hơn» · «Nói nhanh lên chút» · «Đổi nhạc vui hơn» · «Ngắn lại còn 20 giây» |
| Ghi nhớ | «Từ giờ luôn dùng chữ kiểu số 5, lưu lại» · «Em đang nhớ những gì?» |
| Học cách làm | «Xem clip này rồi lưu lại cách làm, gọi là kiểu bếp nướng: <link>» |
| Logo | «Đây là logo cửa hàng, lưu lại để clip nào cũng gắn» |

## Cần gì

- Máy macOS, Windows hoặc Linux; một AI lập trình chạy được lệnh trên máy (ChatGPT/Claude trên web không chạy được).
- AI sẽ tự cài: Python 3.8+, ffmpeg, Node.js 22+ và một trình duyệt ẩn để vẽ hiệu ứng. Tuỳ chọn: nhận lời nói thành
  chữ (faster-whisper) để làm phụ đề từ giọng trong clip; yt-dlp để học từ link.
- Khoảng 1 GB trống. Mạng chỉ cần lúc cài.

## Tài liệu

- [Hướng dẫn đầy đủ](docs/HUONG-DAN.md): cách làm việc, mọi hiệu ứng, phụ đề, âm thanh, ghi nhớ, kiểm chất lượng,
  học cách làm, logo, cài đặt, mọi công cụ, câu mẫu, giới hạn, khi có lỗi.
- [Bảng số hiệu ứng](docs/BANG-HIEU-UNG.md) · [Cách AI viết kế hoạch dựng](docs/KE-HOACH.md)
- [Nguồn và giấy phép từng file nhạc, tiếng động, phông chữ](docs/NGUON-GIAY-PHEP.md)
- Cho AI: [AGENTS.md](AGENTS.md), [skills/](skills/)

## Góp mã

Bạn gửi được thay đổi: đọc [CONTRIBUTING.md](CONTRIBUTING.md) (tiếng Anh) trước nhé.

## Giấy phép

Mã nguồn: MIT ([LICENSE](LICENSE)). Nhạc, tiếng động, clip mẫu: CC0 1.0. Phông chữ: SIL Open Font License 1.1 (bản
giấy phép trong `phong-chu/ttf/`). Hyperframes (Apache-2.0) và GSAP (giấy phép miễn phí của GreenSock) được tải từ npm
về máy bạn khi cài, không nằm trong repo. Chi tiết: [docs/NGUON-GIAY-PHEP.md](docs/NGUON-GIAY-PHEP.md).

Làm bởi [MADIAD](https://madiad.com).
