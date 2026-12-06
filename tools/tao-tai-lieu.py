#!/usr/bin/env python3
"""Sinh lại docs/BANG-HIEU-UNG.md và docs/NGUON-GIAY-PHEP.md từ dữ liệu của bộ, để tài liệu không bao giờ lệch dữ liệu.

    python3 tools/tao-tai-lieu.py          # ghi đè hai file
    python3 tools/tao-tai-lieu.py --kiem   # chỉ so, báo khác (tests/ gọi cái này)
"""
import json
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
MENU = json.loads((GOC / "hieu-ung/menu-hieu-ung.json").read_text(encoding="utf-8"))
KHO = json.loads((GOC / "am-thanh/danh-sach.json").read_text(encoding="utf-8"))

VI_DU = {
    "bia": "«ảnh bìa số 1» (luôn có, AI tự làm)",
    "mo-dau": "«mở đầu số 2»",
    "chu": "«chữ kiểu số 5»",
    "chuyen-canh": "«chuyển cảnh số 7»",
    "hieu-ung": "«hiệu ứng số 9 ở cảnh nồi cơm»",
    "diem-nhan": "«điểm nhấn số 3 ở cuối»",
    "ket": "«kết số 1»",
}
KE_HOACH = {
    "bia": "tự động (chữ lấy từ `tieu_de`, đổi bằng `bia_chu`)",
    "mo-dau": "`\"mo_dau\": 2`",
    "chu": "`\"phong_chu\": 5`",
    "chuyen-canh": "`\"chuyen\": 7` trong một đoạn",
    "hieu-ung": "`\"hieu_ung\": {\"so\": 9, \"text\": \"...\"}` trong một đoạn (số 14: `\"chen\"`)",
    "diem-nhan": "`\"diem_nhan_mo_dau\": 1` hoặc `\"diem_nhan_ket\": 3`",
    "ket": "`\"ket\": 1` (+ `\"ket_chu\"`) hoặc `\"ket\": 2`",
}


def bang():
    out = ["# Bảng số hiệu ứng", "",
           "Xem clip mẫu đánh số `mau/BANG-HIEU-UNG.mp4` (khoảng 1 phút; ảnh tóm tắt `mau/BANG-HIEU-UNG.jpg`), rồi nói số",
           "cho AI: «mở đầu số 2, chữ kiểu số 5, chuyển cảnh số 7, hiệu ứng số 9». **Số không bao giờ đổi nghĩa**: hiệu",
           "ứng mới chỉ được thêm số mới ở cuối nhóm.", "",
           "File này sinh từ `hieu-ung/menu-hieu-ung.json` bằng `python3 tools/tao-tai-lieu.py`; đừng sửa tay.", ""]
    for g in MENU["nhom"]:
        out += [f"## {g['ten']}", "", f"Nói: {VI_DU.get(g['id'], '')} · Ghi vào kế hoạch: {KE_HOACH.get(g['id'], g['ghi_vao'])}", "",
                "| Số | Hiệu ứng | Mã (`id`) |", "|---:|---|---|"]
        for m in g["muc"]:
            out.append(f"| {m['so']} | {m['ten']} | `{m['id']}` |")
        out.append("")
    return "\n".join(out)


def nguon():
    out = ["# Nguồn và giấy phép của từng file", "",
           "File này sinh từ `am-thanh/danh-sach.json` bằng `python3 tools/tao-tai-lieu.py`; đừng sửa tay.", "",
           "Tóm tắt: **mọi file âm thanh là CC0 1.0** (được dùng, sửa, phát lại, dùng thương mại, không bắt ghi tên tác giả).",
           "Mọi phông chữ là **SIL Open Font License 1.1** (được dùng, nhúng vào video, phát lại kèm giấy phép; không được bán",
           "riêng phông). Không file nào trong repo lấy từ Mixkit hay kho có giấy phép cấm phát lại.", "",
           "## Tiếng hiệu ứng (SFX)", "",
           "| File | Dùng cho | Nguồn | Tác giả | Giấy phép | SHA-256 |", "|---|---|---|---|---|---|"]
    for x in KHO["sfx"]:
        src = f"[{x['nguon']}]({x['trang']})" if x["trang"].startswith("http") else f"{x['nguon']}"
        out.append(f"| `am-thanh/{x['file']}` | {x['mo_ta']} | {src} — tên gốc `{x['ten_goc']}` | {x['tac_gia']} | "
                   f"[{x['giay_phep']}]({x['giay_phep_url']}) | `{x['sha256'][:16]}…` |")
    out += ["", "Kenney đặt giấy phép CC0 trong file `License.txt` của từng gói tải về (trang gói ghi «CC0 licensed»). File",
            "`.ogg` trong repo giữ nguyên từng byte như trong gói, nên SHA-256 khớp với gói gốc.", "",
            "Tiếng «tự tạo» do `tools/tao-sfx.py` sinh từ công thức toán (không lấy từ đâu); chạy lại ra đúng từng byte",
            "(`python3 tools/tao-sfx.py --kiem`).", "",
            "## Nhạc nền", "",
            "| File | Hợp với | Tên gốc | Tác giả | Nguồn | Giấy phép | Đã sửa |", "|---|---|---|---|---|---|---|"]
    for x in KHO["nhac_nen"]:
        out.append(f"| `am-thanh/{x['file']}` | {x['mo_ta']} | {x['ten_goc']} | {x['tac_gia']} | [{x['nguon']}]({x['trang']}) "
                   f"([file gốc]({x['url_goc']}), SHA-256 gốc `{x['sha256_goc'][:16]}…`) | [{x['giay_phep']}]({x['giay_phep_url']}) | {x['da_sua']} |")
    out += ["", "Komiku phát hành các album này theo CC0 (trang Internet Archive của từng album ghi giấy phép",
            "`publicdomain/zero/1.0`). CC0 cho phép cắt, chuẩn hoá âm lượng và phát lại như đã làm ở cột «Đã sửa».", "",
            "## Phông chữ", "",
            "| File | Họ phông | Giấy phép | Bản giấy phép đi kèm |", "|---|---|---|---|",
            "| `hieu-ung/thu-vien/fonts/*.woff2` (23 file) + `fonts.css` | Be Vietnam Pro, Space Mono, Playfair Display, Caveat (bản web của Google Fonts) | SIL OFL 1.1 | `phong-chu/ttf/OFL-bevietnampro.txt`, `OFL-spacemono.txt`, `OFL-playfairdisplay.txt`, `OFL-caveat.txt` |",
            "| `phong-chu/ttf/BeVietnamPro-Black.ttf`, `BeVietnamPro-ExtraBold.ttf` | Be Vietnam Pro | SIL OFL 1.1 | `phong-chu/ttf/OFL-bevietnampro.txt` |",
            "| `phong-chu/ttf/Anton-Regular.ttf` | Anton | SIL OFL 1.1 | `phong-chu/ttf/OFL-anton.txt` |",
            "| `phong-chu/ttf/PaytoneOne-Regular.ttf` | Paytone One | SIL OFL 1.1 | `phong-chu/ttf/OFL-paytoneone.txt` |",
            "| `phong-chu/ttf/ChakraPetch-Bold.ttf` | Chakra Petch | SIL OFL 1.1 | `phong-chu/ttf/OFL-chakrapetch.txt` |",
            "| `phong-chu/ttf/PatrickHand-Regular.ttf` | Patrick Hand | SIL OFL 1.1 | `phong-chu/ttf/OFL-patrickhand.txt` |",
            "| `phong-chu/ttf/Pacifico-Regular.ttf` | Pacifico | SIL OFL 1.1 | `phong-chu/ttf/OFL-pacifico.txt` |",
            "| `phong-chu/ttf/Bungee-Regular.ttf` | Bungee | SIL OFL 1.1 | `phong-chu/ttf/OFL-bungee.txt` |",
            "", "Các file `.ttf` tải nguyên bản từ kho `github.com/google/fonts` (thư mục `ofl/<tên phông>/`), không sửa.", "",
            "## Clip mẫu và mã nguồn", "",
            "| Thứ | Nguồn | Giấy phép |", "|---|---|---|",
            "| `mau/hop-thuy-tinh.mp4`, `mau/noi-com.mp4`, `mau/nguoi-gioi-thieu.mp4` | Footage do MADIAD tạo bằng AI (sản phẩm không logo, người trong clip là nhân vật hư cấu) | CC0 1.0 |",
            "| `mau/BANG-HIEU-UNG.mp4`, `.jpg` | Vẽ bằng `python3 reels.py bang` trên clip mẫu ở trên, nhạc nền là một bản CC0 trong kho | CC0 1.0 |",
            "| `reels.py`, `tools/`, `tests/`, `hieu-ung/thu-vien/*.js`, `*.css` | MADIAD viết | MIT (`LICENSE`) |",
            "| Hyperframes (máy vẽ hiệu ứng) | Tải từ npm về máy người dùng khi chạy `python3 reels.py cai`; không nằm trong repo | Apache-2.0 |",
            "| GSAP (thư viện chuyển động) | Tải từ npm về máy người dùng khi chạy `python3 reels.py cai`; không nằm trong repo | GreenSock Standard «no charge» License (gsap.com/standard-license) |",
            ""]
    return "\n".join(out)


def main():
    files = {GOC / "docs/BANG-HIEU-UNG.md": bang(), GOC / "docs/NGUON-GIAY-PHEP.md": nguon()}
    if "--kiem" in sys.argv:
        bad = [str(p.relative_to(GOC)) for p, s in files.items() if not p.exists() or p.read_text(encoding="utf-8") != s]
        print("KHOP" if not bad else "LECH: " + ", ".join(bad) + " (chạy python3 tools/tao-tai-lieu.py)")
        sys.exit(1 if bad else 0)
    for p, s in files.items():
        p.parent.mkdir(exist_ok=True)
        p.write_text(s, encoding="utf-8")
        print(p.relative_to(GOC))


if __name__ == "__main__":
    main()
