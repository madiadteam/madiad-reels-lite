"""Kiểm bộ còn nguyên vẹn: python3 -m unittest discover -s tests

Phần lớn không cần ffmpeg/Node. Mọi thứ ghi ra đều nằm trong thư mục tạm (REELS_LAM_VIEC trỏ vào đó).
"""
import contextlib
import hashlib
import io
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
TMP = tempfile.mkdtemp(prefix="reels-test-")
os.environ["REELS_LAM_VIEC"] = os.path.join(TMP, "lam-viec")
os.environ["REELS_THANH_PHAM"] = os.path.join(TMP, "thanh-pham")
sys.path.insert(0, str(GOC))
import reels  # noqa: E402


def nap(ten, file):
    spec = importlib.util.spec_from_file_location(ten, GOC / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


KHO = json.loads((GOC / "am-thanh/danh-sach.json").read_text(encoding="utf-8"))
MENU = json.loads((GOC / "hieu-ung/menu-hieu-ung.json").read_text(encoding="utf-8"))
SRC = (GOC / "reels.py").read_text(encoding="utf-8")
JS = "\n".join(p.read_text(encoding="utf-8") for p in (GOC / "hieu-ung/thu-vien").glob("*.js"))


DT = "madiadteam@users." + "noreply.github.com"


def png(*khoi):
    """Một PNG đúng cấu trúc: chữ ký, IHDR 1x1, các khối cho trước, IEND."""
    def k(loai, data):
        return len(data).to_bytes(4, "big") + loai + data + zlib.crc32(loai + data).to_bytes(4, "big")
    ihdr = (1).to_bytes(4, "big") * 2 + bytes([8, 0, 0, 0, 0])
    return b"\x89PNG\r\n\x1a\n" + k(b"IHDR", ihdr) + b"".join(k(t, x) for t, x in khoi) + k(b"IEND", b"")


def W(t):
    return [{"w": w, "a": i * 0.3, "b": i * 0.3 + 0.28} for i, w in enumerate(t.split())]


def the(t, nhan=()):
    return [" ".join(x["w"] for x in c["tu"]) for c in reels.tach_the(W(t), list(nhan))]


class KhoAmThanh(unittest.TestCase):
    def test_moi_file_co_nguon_giay_phep_va_khop_sha(self):
        for x in KHO["sfx"] + KHO["nhac_nen"]:
            p = GOC / "am-thanh" / x["file"]
            self.assertTrue(p.is_file(), x["file"])
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), x["sha256"], x["file"])
            self.assertEqual(x["giay_phep"], "CC0 1.0", x["file"])
            self.assertIn("creativecommons.org/publicdomain/zero/1.0", x["giay_phep_url"], x["file"])
            for k in ("nguon", "tac_gia", "trang", "ten_goc"):
                self.assertTrue(x.get(k), f"{x['file']} thiếu {k}")

    def test_khong_file_am_thanh_nao_ngoai_danh_sach(self):
        ds = {x["file"] for x in KHO["sfx"] + KHO["nhac_nen"]}
        that = {p.relative_to(GOC / "am-thanh").as_posix() for p in (GOC / "am-thanh").rglob("*")
                if p.suffix.lower() in (".ogg", ".mp3", ".wav", ".m4a", ".flac")}
        self.assertEqual(that - ds, set(), "file âm thanh chưa ghi nguồn")

    def test_khong_co_mixkit(self):
        for x in KHO["sfx"] + KHO["nhac_nen"]:
            self.assertNotIn("mixkit", json.dumps(x).lower())
        self.assertEqual([p for p in GOC.rglob("*mixkit*") if "node_modules" not in p.parts], [])

    def test_sfx_tu_tao_tai_tao_dung_tung_byte(self):
        r = subprocess.run([sys.executable, str(GOC / "tools/tao-sfx.py"), "--kiem"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class PhongChu(unittest.TestCase):
    def test_moi_ttf_co_giay_phep_ofl(self):
        ofl = {p.stem.replace("OFL-", "") for p in (GOC / "phong-chu/ttf").glob("OFL-*.txt")}
        for p in (GOC / "phong-chu/ttf").glob("*.ttf"):
            ho = re.sub(r"-.*", "", p.stem).lower()
            self.assertIn(ho, ofl, p.name)
        for p in (GOC / "phong-chu/ttf").glob("OFL-*.txt"):
            self.assertIn("SIL OPEN FONT LICENSE", p.read_text(encoding="utf-8", errors="replace").upper(), p.name)

    def test_moi_woff2_thuoc_ho_co_giay_phep(self):
        css = (GOC / "hieu-ung/thu-vien/fonts/fonts.css").read_text(encoding="utf-8")
        ofl = {p.stem.replace("OFL-", "") for p in (GOC / "phong-chu/ttf").glob("OFL-*.txt")}
        for ho in set(re.findall(r"font-family:\s*['\"]?([^;'\"]+)", css)):
            self.assertIn(ho.replace(" ", "").lower(), ofl, ho)

    def test_kieu_chu_tro_toi_phong_co_that(self):
        for p in (GOC / "phong-chu").glob("*.json"):
            j = json.loads(p.read_text(encoding="utf-8"))
            f = j["tieu_de"]["file"]
            self.assertTrue((GOC / "phong-chu/ttf" / f).is_file(), f"{p.name}: {f}")


class BangSo(unittest.TestCase):
    def test_so_lien_tuc_tu_1(self):
        for g in MENU["nhom"]:
            self.assertEqual([m["so"] for m in g["muc"]], list(range(1, len(g["muc"]) + 1)), g["id"])

    def test_moi_hieu_ung_trong_bang_duoc_bo_dung_biet(self):
        for g in MENU["nhom"]:
            for m in g["muc"]:
                if g["id"] == "chu":
                    self.assertTrue((GOC / "phong-chu" / f"{m['id']}.json").is_file(), m["id"])
                else:
                    # gọi thẳng trong reels.py, hoặc gọi theo tên lấy từ bảng (mở đầu) và phải có hàm cùng tên trong thư viện
                    co = re.search(r"[\"'.]" + re.escape(m["id"]) + r"\b", SRC) or re.search(r"\b" + re.escape(m["id"]) + r"\s*\(", JS)
                    self.assertTrue(co, f"{g['id']} {m['id']} không có trong reels.py hay thư viện hiệu ứng")

    def test_menu_tra_so_va_id(self):
        self.assertEqual(reels.menu_tra("mo-dau", 3), "introBox")
        self.assertEqual(reels.menu_tra("mo-dau", "introBox"), "introBox")
        with self.assertRaises(reels.Loi):
            reels.menu_tra("chuyen-canh", 99)

    def test_tai_lieu_khop_du_lieu(self):
        r = subprocess.run([sys.executable, str(GOC / "tools/tao-tai-lieu.py"), "--kiem"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)


class PhuDe(unittest.TestCase):
    def test_so_khong_tach_khoi_don_vi(self):
        self.assertIn("2m3 nha", " | ".join(the("Hộp này có kích thước 2 m 3 nha.")))
        out = " | ".join(the("Bình 500 ml giá 20 % thôi"))
        self.assertIn("500ml", out)
        self.assertIn("20%", out)

    def test_khong_mot_chu_le(self):
        for t in ["Chị chủ giới thiệu", "Nồi cơm chín đều", "Giữ đồ tươi lâu hơn cả tuần", "Mua ngay tại Hà Nội hôm nay"]:
            for c in the(t):
                self.assertGreater(len(c.split()), 1, f"{t}: «{c}» lẻ một chữ")

    def test_cum_tu_thuong_dung_khong_bi_tach(self):
        self.assertIn("giới thiệu", the("Chị chủ giới thiệu"))


class Ffmpeg51(unittest.TestCase):
    """ffmpeg 5.1 (bản của Debian 12) không tự chọn được số kênh sau loudnorm/amix khi đầu vào là «unknown» rồi
    hỏng ở bước xuất AAC (thấy trong lần chạy máy sạch). Mọi chuỗi loudnorm phải chốt stereo trước và sau."""

    def test_loudnorm_ra_file_luon_chot_stereo(self):
        self.assertIn("aformat=channel_layouts=stereo,{lnf},aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo", SRC)
        bang = re.search(r'"aformat=channel_layouts=stereo,loudnorm=I=-20[^"]*"', SRC)
        self.assertTrue(bang and bang.group(0).endswith('channel_layouts=stereo"'), "bảng hiệu ứng: loudnorm chưa chốt stereo")

    def test_tron_tieng_chot_stereo(self):
        self.assertIn("dropout_transition=0,aformat=channel_layouts=stereo", SRC)


class DuongDan(unittest.TestCase):
    def test_ten_khong_thanh_duong_dan(self):
        for x in ["../../ngoai", "/tmp/x", "..\\..\\ngoai", "", None]:
            t = reels.ten_an_toan(x)
            self.assertRegex(t, r"^[a-z0-9-]+$", repr(x))
            self.assertNotIn("..", t)

    def test_concat_thoat_dau_nhay(self):
        self.assertEqual(reels.concat_ten("/a/O'Brien/x.mkv"), "'/a/O'\\''Brien/x.mkv'")

    def test_doc_ghi_theo_ca_khoa(self):
        # khoá có dạng «ten.<hash>»: tên file đọc ra phải giữ nguyên khoá (with_suffix từng cắt mất phần hash)
        self.assertNotIn("with_suffix(", SRC.split("def cmd_doc")[1].split("def cat_canh")[0])
        self.assertIn('LAM / "chu" / (khoa_clip(src) + ".tu.json")', SRC)

    def test_ten_thiet_bi_windows(self):
        for x in ("con", "NUL", "com1", "lpt9"):
            self.assertTrue(reels.ten_an_toan(x).startswith("clip-"), x)
        self.assertEqual(reels.ten_an_toan("console"), "console")

    def test_gom_moi_nguon(self):
        kh = {"logo": "l.png", "anh_bia": {"clip": "b.mp4"}, "doan": [{"clip": "a.mp4", "chen": {"clip": "c.mp4"}}]}
        self.assertEqual(sorted(reels.nguon_trong(kh)), ["a.mp4", "b.mp4", "c.mp4", "l.png"])

    def test_phu_de_cu_chi_dung_khi_clip_chua_doi(self):
        self.assertIn('.get("dau") == dau_clip(src)', SRC)
        doc = SRC.split("def cmd_doc")[1].split("def cat_canh")[0]
        self.assertIn("unlink(missing_ok=True)", doc)
        f = Path(tempfile.mkdtemp(dir=TMP)) / "c.mp4"
        f.write_bytes(b"1")
        a = reels.dau_clip(f)
        f.write_bytes(b"22")
        self.assertNotEqual(a, reels.dau_clip(f))

    def test_can_node_22(self):
        lock = json.loads((GOC / "hieu-ung/may/package-lock.json").read_text(encoding="utf-8"))
        eng = lock["packages"]["node_modules/hyperframes"].get("engines", {}).get("node", "")
        self.assertIn("22", eng)
        self.assertIn("major >= 22", SRC)


class KeHoach(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp(dir=TMP))

    def loi(self, kh):
        with self.assertRaises(reels.Loi) as c:
            reels.dung(kh, self.d, True)
        return str(c.exception)

    def test_thieu_tieu_de(self):
        self.assertIn("tieu_de", self.loi({"ten": "t", "doan": [{"clip": "a"}, {"clip": "b"}]}))

    def test_it_hon_2_doan(self):
        self.assertIn("2 đoạn", self.loi({"ten": "t", "tieu_de": ["A"], "doan": [{"clip": "a"}]}))

    def test_toc_do_ngoai_khoang(self):
        self.assertIn("toc_do", self.loi({"ten": "t", "tieu_de": ["A"], "toc_do": 2, "doan": [{"clip": "a"}, {"clip": "b"}]}))

    def test_ket_1_can_ten_cua_hang(self):
        self.assertIn("ket_chu", self.loi({"ten": "t", "tieu_de": ["A"], "ket": 1, "doan": [{"clip": "a"}, {"clip": "b"}]}))

    def test_chu_co_ky_tu_nguy_hiem_bi_chan(self):
        self.assertIn("ký tự", self.loi({"ten": "t", "tieu_de": ["<script>"], "doan": [{"clip": "a"}, {"clip": "b"}]}))

    def test_ke_hoach_loi_khong_xoa_ban_nhap_cu(self):
        D = reels.LAM / "_dung" / "giu"
        D.mkdir(parents=True, exist_ok=True)
        (D / "cu.mp4").write_bytes(b"x")
        self.loi({"ten": "giu", "tieu_de": ["A"], "doan": [{"clip": "a"}]})
        self.assertTrue((D / "cu.mp4").exists())

    def test_nguon_la_chinh_file_ra(self):
        reels.RA.mkdir(parents=True, exist_ok=True)
        ra = reels.RA / "thu-de.mp4"
        ra.write_bytes((GOC / "mau/noi-com.mp4").read_bytes())
        e = self.loi({"ten": "thu-de", "tieu_de": ["A b c"], "doan": [{"clip": str(ra), "tu": 0, "den": 1},
                                                                       {"clip": "mau/noi-com.mp4", "tu": 0, "den": 1}]})
        self.assertIn("chính file sẽ được ghi ra", e)
        self.assertTrue(ra.exists())

    def test_nguon_la_hard_link_cua_file_ra(self):
        reels.RA.mkdir(parents=True, exist_ok=True)
        ra = reels.RA / "thu-hl.mp4"
        ra.write_bytes((GOC / "mau/noi-com.mp4").read_bytes())
        hl = self.d / "nguon.mp4"
        os.link(ra, hl)
        e = self.loi({"ten": "thu-hl", "tieu_de": ["A b c"], "doan": [{"clip": str(hl), "tu": 0, "den": 1},
                                                                       {"clip": "mau/noi-com.mp4", "tu": 0, "den": 1}]})
        self.assertIn("chính file sẽ được ghi ra", e)

    def test_thay_thu_muc_giu_ban_cu_khi_loi(self):
        g = Path(tempfile.mkdtemp(dir=TMP))
        (g / "dich").mkdir()
        (g / "dich" / "cu.txt").write_text("cu")
        (g / "moi").mkdir()
        (g / "moi" / "moi.txt").write_text("moi")
        reels.thay_thu_muc(g / "moi", g / "dich")
        self.assertEqual(sorted(x.name for x in g.iterdir()), ["dich"])
        self.assertTrue((g / "dich" / "moi.txt").exists())
        with self.assertRaises(OSError):
            reels.thay_thu_muc(g / "khong-co", g / "dich")
        self.assertTrue((g / "dich" / "moi.txt").exists())

    def test_hoc_dung_ten_an_toan(self):
        self.assertIn("ten_an_toan(a.ten", SRC.split("def cmd_hoc")[1][:800])

    def cuoi(self, ten, dat):
        """Chạy đoạn cuối của một lần dựng với kiem_tra giả trả `dat`; trả (mã, chữ in ra, D, D_cu)."""
        D_cu = reels.LAM / "_dung" / ten
        D_cu.mkdir(parents=True, exist_ok=True)
        (D_cu / f"{ten}.mp4").write_bytes(b"nhap-cu")
        D = reels.LAM / "_dung" / f"{ten}.dang-dung-1-1"
        D.mkdir()
        (D / f"{ten}.mp4").write_bytes(b"nhap-moi")
        (D / f"{ten}-thumbnail.jpg").write_bytes(b"bia-moi")
        (D / "ket-qua.json").write_text("{}", encoding="utf-8")
        goc, reels.kiem_tra = reels.kiem_tra, (lambda p, k=None: dat)
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                ma = reels.xong_ban_nhap(ten, D, D_cu, D / f"{ten}.mp4", D / f"{ten}-thumbnail.jpg", False, 0)
        finally:
            reels.kiem_tra = goc
        return ma, out.getvalue(), D, D_cu

    def test_chua_dat_khong_thay_ban_nhap(self):
        ma, out, D, D_cu = self.cuoi("chua-dat", False)
        self.assertEqual(ma, 2)
        self.assertEqual((D_cu / "chua-dat.mp4").read_bytes(), b"nhap-cu")  # bản nháp trước còn nguyên từng byte
        self.assertFalse((reels.RA / "chua-dat.mp4").exists())
        self.assertTrue((D / "chua-dat.mp4").exists())
        self.assertIn(f'--ket-qua "{D / "ket-qua.json"}"', out)  # lệnh kiểm lại trỏ đúng kết quả của bản nháp mới

    def test_dat_thay_ban_nhap_va_khong_ghi_vao_hard_link(self):
        reels.RA.mkdir(parents=True, exist_ok=True)
        ngoai = Path(tempfile.mkdtemp(dir=TMP)) / "nguon-cua-toi.mp4"
        ngoai.write_bytes(b"clip-goc")
        os.link(ngoai, reels.RA / "dat.mp4")  # file ra cũ là hard link của một clip nguồn
        ma, out, D, D_cu = self.cuoi("dat", True)
        self.assertEqual(ma, 0)
        self.assertEqual((D_cu / "dat.mp4").read_bytes(), b"nhap-moi")
        self.assertFalse(D.exists())
        self.assertEqual((reels.RA / "dat.mp4").read_bytes(), b"nhap-moi")
        self.assertEqual(ngoai.read_bytes(), b"clip-goc")  # clip nguồn không bị ghi đè qua hard link
        self.assertEqual([x.name for x in reels.RA.iterdir() if x.name.endswith(".tam")], [])

    def test_tim_ket_qua_canh_ban_nhap_truoc(self):
        D_cu = reels.LAM / "_dung" / "kq"
        D_cu.mkdir(parents=True, exist_ok=True)
        (D_cu / "ket-qua.json").write_text("{}", encoding="utf-8")
        D = reels.LAM / "_dung" / "kq.dang-dung-1-1"
        D.mkdir()
        (D / "ket-qua.json").write_text("{}", encoding="utf-8")
        self.assertEqual(reels.tim_ket_qua(D / "kq.mp4"), D / "ket-qua.json")
        self.assertEqual(reels.tim_ket_qua(reels.RA / "kq.mp4"), D_cu / "ket-qua.json")

    def test_mot_lan_dung_moi_ten(self):
        with reels.khoa_ten("dang-dung"):
            e = self.loi({"ten": "dang-dung", "tieu_de": ["A"], "doan": [{"clip": "a"}, {"clip": "b"}]})
        self.assertIn("lần dựng khác cùng tên", e)
        self.assertIn("2 đoạn", self.loi({"ten": "dang-dung", "tieu_de": ["A"], "doan": [{"clip": "a"}]}))  # khoá đã nhả

    def test_don_thu_muc_tam_cua_lan_dung_truoc(self):
        d = reels.LAM / "_dung"
        for x in ("don.dang-dung-11-1", "don.cu-12", "don-khac.dang-dung-1-1", "don"):
            (d / x).mkdir(parents=True, exist_ok=True)
        self.loi({"ten": "don", "tieu_de": ["A"], "doan": [{"clip": "a"}]})
        self.assertEqual(sorted(x.name for x in d.iterdir() if x.name.startswith("don")),
                         ["don", "don-khac.dang-dung-1-1", "don.khoa"])

    def test_loi_giua_chung_xoa_thu_muc_tam(self):
        goc = reels._dung

        def hong(kh, plan_dir, khong_kiem, ten, D):
            D.mkdir(parents=True)
            (D / "ghep.mkv").write_bytes(b"x" * 100)
            raise reels.Loi("ffmpeg hỏng")
        reels._dung = hong
        try:
            self.loi({"ten": "hong"})
        finally:
            reels._dung = goc
        self.assertEqual([x.name for x in (reels.LAM / "_dung").glob("hong.dang-dung-*")], [])

    def test_anh_bia_trong_thu_muc_nhap(self):
        D = reels.LAM / "_dung" / "bia"
        D.mkdir(parents=True, exist_ok=True)
        f = D / "bia.mp4"
        f.write_bytes((GOC / "mau/noi-com.mp4").read_bytes())
        e = self.loi({"ten": "bia", "tieu_de": ["A b c"], "anh_bia": {"clip": str(f), "giay": 0.5},
                      "doan": [{"clip": "mau/noi-com.mp4", "tu": 0, "den": 1}, {"clip": "mau/noi-com.mp4", "tu": 1, "den": 2}]})
        self.assertIn("thư mục nháp", e)
        self.assertTrue(f.exists())

    def test_yeu_cau_rieng_bat_buoc_khi_co_file(self):
        yc = reels.LAM / "yeu-cau.md"
        yc.parent.mkdir(parents=True, exist_ok=True)
        yc.write_text("- 06/12/2026: chữ to hơn\n", encoding="utf-8")
        try:
            self.assertIn("yeu_cau_rieng", self.loi({"ten": "t", "tieu_de": ["A"], "doan": [{"clip": "a"}, {"clip": "b"}]}))
        finally:
            yc.unlink()


class QuetDauVet(unittest.TestCase):
    def test_repo_sach(self):
        r = subprocess.run([sys.executable, str(GOC / "tools/quet-dau-vet.py")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-3000:])

    def test_bat_duoc_dau_vet_cai_vao(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        khoa = "s" + "k-" + "abcdefghij" * 2
        mau = ["/Users/ai-do/clip", khoa, "ten@congty.vn", "0912 345 678", "100.64.1.2", "may-a.tail1234.ts.net",
               "3f2a9c1e-1111-2222-3333-444455556666", "row 1234abcd", "giá 1.500.000đ", "D:\\khach\\clip.mp4",
               "Cửa hàng Ẩn Danh", "8.8.4.4", "2001:db8::1", "giá 500000đ"]
        khoa2 = "gh" + "p_" + "Z" * 30
        (d / "a.md").write_text("\n".join(mau + ["x" * 5000 + " " + khoa2, "ai@congty.vn và example.com"]), encoding="utf-8")
        (d / "tu.txt").write_text("cua hang an danh\n", encoding="utf-8")
        r = subprocess.run([sys.executable, str(GOC / "tools/quet-dau-vet.py"), "--thu-muc", str(d), "--tu", str(d / "tu.txt")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        for loai in ("duong-dan-may", "khoa", "email", "so-dien-thoai", "ip", "may-noi-bo", "ma-dinh-danh", "so-hang-so",
                     "gia-tien", "o-dia-windows", "tu-cam"):
            self.assertIn(f": {loai}:", r.stdout, loai)
        for frag in ("8.8.4.4", "2001:db8::1", "500000đ", "ai@congty.vn"):
            self.assertIn(frag, r.stdout, frag)
        self.assertIn("a.md:15: khoa:", r.stdout)  # khoá ở cuối một dòng rất dài
        self.assertIn("a.md:16: email:", r.stdout)  # email đứng cạnh một tên miền được phép vẫn bị bắt

    def test_bat_duoc_khoa_chi_co_trong_commit_gop(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        g = ["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@users.noreply.github.com", "-c", "commit.gpgsign=false"]
        run = lambda *a: subprocess.run(g + list(a), check=True, capture_output=True)  # noqa: E731
        subprocess.run(["git", "init", "-q", "-b", "chinh", str(d)], check=True)
        (d / "a.md").write_text("1\n", encoding="utf-8")
        run("add", "-A"); run("commit", "-qm", "1")
        run("checkout", "-qb", "nhanh")
        (d / "b.md").write_text("b\n", encoding="utf-8")
        run("add", "-A"); run("commit", "-qm", "2")
        run("checkout", "-q", "chinh")
        (d / "c.md").write_text("c\n", encoding="utf-8")
        run("add", "-A"); run("commit", "-qm", "3")
        run("merge", "-q", "--no-commit", "nhanh")
        (d / "gop.md").write_text("ghi chú gộp: /Users/ai-do/bi-mat\n", encoding="utf-8")
        run("add", "-A"); run("commit", "-qm", "gop")
        (d / "gop.md").unlink()
        run("add", "-A"); run("commit", "-qm", "xoa")
        r = subprocess.run([sys.executable, str(GOC / "tools/quet-dau-vet.py"), "--thu-muc", str(d), "--git"], capture_output=True, text=True)
        self.assertIn("gop.md (git blob", r.stdout)

    def quet(self, d, *a, env=None):
        return subprocess.run([sys.executable, str(GOC / "tools/quet-dau-vet.py"), "--thu-muc", str(d), *a],
                              capture_output=True, text=True, env=env)

    def test_ipv6_duoi_v4_va_email_trong_nhi_phan(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        (d / "a.md").write_text("máy ::ffff:" + "9.9." + "9.9 ở đây\n", encoding="utf-8")
        (d / "b.bin").write_bytes(b"\0" * 16 + b"lien.he@" + b"congty.vn" + b"\0" * 16)
        r = self.quet(d)
        self.assertIn("ip: ::ffff:9.9." + "9.9", r.stdout)
        self.assertIn("email: lien.he@" + "congty.vn", r.stdout)

    def test_ban_da_git_add_cung_bi_quet(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        subprocess.run(["git", "init", "-q", str(d)], check=True)
        (d / "a.md").write_text("ở /Users/" + "nguoi-x/clip\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(d), "add", "a.md"], check=True)
        (d / "a.md").write_text("sạch\n", encoding="utf-8")
        r = self.quet(d)
        self.assertIn("a.md (bản đã git add)", r.stdout)

    def test_git_hong_la_loi_quet(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        (d / ".git").write_text("gitdir: " + str(d / "khong-co") + "\n", encoding="utf-8")
        (d / "a.md").write_text("sạch\n", encoding="utf-8")
        r = self.quet(d)
        self.assertEqual(r.returncode, 1)
        self.assertIn("loi-quet", r.stdout)

    def test_ffprobe_tra_rong_la_khong_kiem_duoc(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        b = d / "bin"
        b.mkdir()
        (b / "ffprobe").write_text("#!/bin/sh\necho '{}'\n", encoding="utf-8")
        (b / "ffprobe").chmod(0o755)
        (d / "x.mp3").write_bytes(b"ID3" + b"\x00" * 64)
        r = self.quet(d, env=dict(os.environ, PATH=str(b)))
        self.assertIn("không kiểm được", r.stdout)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "cần ffmpeg")
    def test_metadata_trong_lich_su_git(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        g = ["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@users.noreply.github.com", "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "init", "-q", str(d)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=8000:cl=mono", "-t", "0.2", "-metadata",
                        "artist=Nguoi That", str(d / "t.mp3")], check=True)
        subprocess.run(g + ["add", "-A"], check=True, capture_output=True)
        subprocess.run(g + ["commit", "-qm", "1"], check=True, capture_output=True)
        (d / "t.mp3").unlink()
        subprocess.run(g + ["commit", "-qam", "2"], check=True, capture_output=True)
        r = self.quet(d, "--git")
        self.assertIn("artist=Nguoi That", r.stdout)

    def test_ipv4_kem_cong(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        (d / "a.md").write_text("máy chủ 9.9." + "9.9:443 nhé\n", encoding="utf-8")
        self.assertIn("ip: 9.9." + "9.9", self.quet(d).stdout)

    def test_ten_file_da_git_add_roi_xoa(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        subprocess.run(["git", "init", "-q", str(d)], check=True)
        ten = "lien.he@" + "congty.vn.md"
        (d / ten).write_text("x\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(d), "add", "-A"], check=True)
        (d / ten).unlink()
        self.assertIn("(tên file đã git add)", self.quet(d).stdout)

    def test_ten_thu_hai_cua_cung_noi_dung_trong_lich_su(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        g = ["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@users.noreply.github.com", "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "init", "-q", str(d)], check=True)
        (d / "a.md").write_text("cùng nội dung\n", encoding="utf-8")
        subprocess.run(g + ["add", "-A"], check=True, capture_output=True)
        subprocess.run(g + ["commit", "-qm", "1"], check=True, capture_output=True)
        (d / ("lien.he@" + "congty.vn.md")).write_text("cùng nội dung\n", encoding="utf-8")
        subprocess.run(g + ["add", "-A"], check=True, capture_output=True)
        subprocess.run(g + ["commit", "-qm", "2"], check=True, capture_output=True)
        subprocess.run(g + ["rm", "-q", "lien.he@" + "congty.vn.md"], check=True, capture_output=True)
        subprocess.run(g + ["commit", "-qm", "3"], check=True, capture_output=True)
        self.assertIn("email: lien.he@" + "congty.vn", self.quet(d, "--git").stdout)

    def test_png_co_the_chu_nen(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        (d / "a.png").write_bytes(png((b"IDAT", b"\0" * 70000), (b"zTXt", b"Comment\0\0x")))  # sau 64 KiB
        self.assertIn("PNG có thẻ chữ", self.quet(d).stdout)

    def test_png_chu_trong_du_lieu_anh_khong_phai_the(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        (d / "a.png").write_bytes(png((b"IDAT", b"\x01tEXt\x02iTXt\x03")))  # 4 byte trùng tên khối, nằm trong dữ liệu nén
        self.assertEqual(self.quet(d).returncode, 0)

    def test_png_hong_la_khong_kiem_duoc(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        (d / "a.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\0" * 100)
        self.assertIn("không kiểm được: PNG hỏng", self.quet(d).stdout)

    def test_media_khong_duoi_trong_cay_va_lich_su(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        g = ["git", "-C", str(d), "-c", "user.name=MADIAD", "-c", "user.email=" + DT, "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "init", "-q", str(d)], check=True)
        (d / "anh").write_bytes(png((b"tEXt", b"Author\0Nguoi That")))
        self.assertIn("anh:0: metadata: PNG có thẻ chữ", self.quet(d).stdout)  # cây làm việc: nhận theo byte đầu
        subprocess.run(g + ["add", "-A"], check=True, capture_output=True)
        subprocess.run(g + ["commit", "-qm", "1"], check=True, capture_output=True)
        subprocess.run(g + ["rm", "-q", "anh"], check=True, capture_output=True)
        subprocess.run(g + ["commit", "-qm", "2"], check=True, capture_output=True)
        self.assertIn("anh (git blob", self.quet(d, "--git").stdout)  # lịch sử: cũng nhận theo byte đầu

    def git_mot_commit(self, an, ae, loi="1"):
        d = Path(tempfile.mkdtemp(dir=TMP))
        subprocess.run(["git", "init", "-q", str(d)], check=True)
        (d / "a.md").write_text("sạch\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(d), "-c", "user.name=" + an, "-c", "user.email=" + ae, "-c", "commit.gpgsign=false",
                        "commit", "-q", "--allow-empty", "-m", loi], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(d), "add", "-A"], check=True)
        return self.quet(d, "--git")

    def test_danh_tinh_git_dung_tung_cap(self):
        self.assertEqual(self.git_mot_commit("MADIAD", DT).stdout.strip(), "SACH")  # đối chứng dương
        r = self.git_mot_commit("Nguoi Rieng", "4242+canhan@users." + "noreply.github.com")
        self.assertIn("danh-tinh-git: Nguoi Rieng <4242+canhan@users." + "noreply.github.com>", r.stdout)
        self.assertIn("danh-tinh-git", self.git_mot_commit("Nguoi Rieng", DT).stdout)  # đúng email, sai tên
        self.assertIn("danh-tinh-git", self.git_mot_commit("GitHub", "noreply@" + "github.com").stdout)  # GitHub chỉ là người commit
        r = self.git_mot_commit("MADIAD", DT, "cảm ơn 4242+canhan@users." + "noreply.github.com")
        self.assertIn("(git: lời commit):1: email:", r.stdout)  # noreply trong lời commit không được miễn

    def test_noreply_trong_file_bi_bat(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        (d / "a.md").write_text("liên hệ 4242+canhan@users." + "noreply.github.com\n", encoding="utf-8")
        self.assertIn("a.md:1: email:", self.quet(d).stdout)

    def test_email_ngan_trong_nhi_phan(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        (d / "x.bin").write_bytes(b"\0\1" + b"a@" + b"b.io" + b"\0\2")  # 6 byte
        self.assertIn("email: a@" + "b.io", self.quet(d).stdout)

    def test_ffprobe_luong_hong_la_khong_kiem_duoc(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        b = d / "bin"
        b.mkdir()
        (b / "ffprobe").write_text("#!/bin/sh\necho '{\"format\": {}, \"streams\": [null]}'\n", encoding="utf-8")
        (b / "ffprobe").chmod(0o755)
        (d / "x.mp3").write_bytes(b"ID3" + b"\x00" * 64)
        r = self.quet(d, env=dict(os.environ, PATH=str(b)))
        self.assertIn("không kiểm được", r.stdout)

    def test_thieu_ffprobe_la_khong_kiem_duoc(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        (d / "x.mp3").write_bytes(b"ID3" + b"\x00" * 64)
        env = dict(os.environ, PATH=str(d))  # không có ffprobe
        r = subprocess.run([sys.executable, str(GOC / "tools/quet-dau-vet.py"), "--thu-muc", str(d)], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 1)
        self.assertIn("không kiểm được", r.stdout)

    def test_bat_duoc_dau_vet_da_xoa_trong_lich_su_git(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        g = ["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@users.noreply.github.com", "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "init", "-q", str(d)], check=True)
        (d / "a.md").write_text("clip ở /Users/ai-do/Desktop\n", encoding="utf-8")
        subprocess.run(g + ["add", "-A"], check=True)
        subprocess.run(g + ["commit", "-qm", "1"], check=True)
        (d / "a.md").write_text("sạch\n", encoding="utf-8")
        subprocess.run(g + ["commit", "-qam", "2"], check=True)
        tool = [sys.executable, str(GOC / "tools/quet-dau-vet.py"), "--thu-muc", str(d)]
        self.assertEqual(subprocess.run(tool, capture_output=True).returncode, 0)  # cây hiện tại sạch
        r = subprocess.run(tool + ["--git"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("a.md (git ", r.stdout)


class TaiLieu(unittest.TestCase):
    def test_tai_lieu_du_muc(self):
        hd = (GOC / "docs/HUONG-DAN.md").read_text(encoding="utf-8")
        for muc in ["## 1. Cách làm việc", "## 2. AI xem và hiểu clip", "## 3. Hiệu ứng có sẵn", "## 4. Phụ đề và kiểu chữ",
                    "## 5. Âm thanh", "## 6. AI ghi nhớ", "## 7. Kiểm chất lượng", "## 8. Chọn hiệu ứng theo số",
                    "## 9. Học cách làm", "## 10. Logo", "## 11. Cài đặt", "## 12. Mọi công cụ", "## 13. Câu mẫu",
                    "## 14. Giới hạn"]:
            self.assertIn(muc, hd)

    def test_moi_lenh_cua_reels_co_trong_huong_dan(self):
        hd = (GOC / "docs/HUONG-DAN.md").read_text(encoding="utf-8")
        for lenh in re.findall(r'add_parser\("([a-z-]+)"', SRC):
            self.assertIn(f"python3 reels.py {lenh}", hd, lenh)

    def test_lien_ket_noi_bo_ton_tai(self):
        for md in [GOC / "README.md", GOC / "AGENTS.md", *(GOC / "docs").glob("*.md"), *(GOC / "skills").rglob("*.md")]:
            for link in re.findall(r"\]\(([^)#:]+)\)", md.read_text(encoding="utf-8")):
                self.assertTrue((md.parent / link).exists(), f"{md.name}: {link}")


if __name__ == "__main__":
    unittest.main()
