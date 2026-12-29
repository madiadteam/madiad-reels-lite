#!/usr/bin/env python3
"""Quét dấu vết không nên công khai trong repo: đường dẫn máy, khoá/token, email, số điện thoại, địa chỉ IP (v4, v6),
tên máy nội bộ, mã định danh dài (UUID), giá tiền, và thông tin kèm file media (metadata). Quét file chữ, chuỗi chữ
nằm trong file nhị phân, và (với --git) MỌI phiên bản của MỌI file từng có trong lịch sử git (kể cả commit gộp),
tên tác giả, lời commit, tên nhánh.

    python3 tools/quet-dau-vet.py                  # quét các file git đang theo dõi (hoặc mọi file nếu không có git)
    python3 tools/quet-dau-vet.py --git            # thêm toàn bộ lịch sử git
    python3 tools/quet-dau-vet.py --git --already-public <rev>   # like --git, but only for what is new after <rev>
    python3 tools/quet-dau-vet.py --tu tu-cam.txt  # thêm danh sách từ cấm riêng (mỗi dòng một từ; không đưa file này lên git)
    python3 tools/quet-dau-vet.py --thu-muc <dir>  # quét một thư mục khác

Thoát 0 và in SACH khi không thấy gì; thoát 1 và in từng chỗ thấy (file:dòng: loại: đoạn chữ). Không đọc được
metadata của một file media (thiếu ffprobe, ffprobe báo lỗi) cũng là một chỗ thấy: «không kiểm được» không phải «sạch».

Trong file nhị phân, chuỗi ngẫu nhiên hay trùng các mẫu ngắn (số điện thoại, giá, IP), nên ở đó chỉ tìm các loại dài
và ít nhầm: đường dẫn máy, khoá, email, tên máy nội bộ, UUID, từ cấm.

Tác giả và người commit của mọi commit phải đúng một cặp (tên, email) trong DANH_TINH_GIT (người commit còn được là
GitHub <noreply@github.com>, khi GitHub tạo commit gộp); mọi danh tính khác là một chỗ thấy, kể cả email noreply khác.

--already-public <rev>: commits reachable from <rev> are already on the public main branch. Nothing about them can be
taken back, and a contributor's commit carries the contributor's own name and message (for example a Co-Authored-By
line), so their author, committer, message and old files are not read. Every newer commit is checked in full: its
author, its message and its WHOLE tree, including files that did not change and are public already. The files on disk
are always scanned.

Ngoại lệ chỉ có một dạng: cặp chính xác (file, đoạn khớp) trong CHO_PHEP bên dưới — email tác giả phông trong giấy
phép của chính phông đó, mẫu giả của bài kiểm máy quét. Không có ngoại lệ theo thư mục, theo dòng hay theo blob.
Lỗi khi đọc git hay metadata là một chỗ thấy (loại «loi-quet»), không bao giờ là «sạch».
"""
import argparse
import ipaddress
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
TU_BO_QUA = "tools/quet-dau-vet.py"  # bảng mẫu của chính công cụ

MAU = [
    ("duong-dan-may", re.compile(r"(/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+|[A-Za-z]:\\\\?(Users|chatgpt|Projects)[\\/])", re.I)),
    ("o-dia-windows", re.compile(r"\b[D-Z]:[\\/][A-Za-z0-9._ -]{2,}")),
    ("khoa", re.compile(r"(sk-[A-Za-z0-9_-]{16,}|sk-ant-[A-Za-z0-9_-]{8,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"
                        r"|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|xox[abprs]-[A-Za-z0-9-]{10,}|eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}"
                        r"|-----BEGIN [A-Z ]*PRIVATE KEY-----|AGE-SECRET-KEY-1[0-9A-Z]{20,})")),
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("so-dien-thoai", re.compile(r"(?<![\d.])(\+?84|0)(3|5|7|8|9)\d(?:[ .-]?\d){7}(?![\d.])")),
    # mọi cụm chữ số hex / «:» / «.» đứng riêng; ipaddress quyết định có phải IP không (v4, v6, v6 có đuôi v4)
    ("ip", re.compile(r"(?<![\w:.])[0-9A-Fa-f:.]*[:.][0-9A-Fa-f:.]*(?![\w:])")),
    # tên máy / công cụ nội bộ của riêng bạn: đưa vào danh sách --tu (không commit); ở đây chỉ các dạng chung
    ("may-noi-bo", re.compile(r"(\btailscale\b|\.ts\.net\b|\.local\b(?!host)|claude\.ai/code|Claude-Session|\bsession[_ -]?id\b"
                              r"|\blocalhost:\d{2,5}\b|\bssh [a-z0-9_-]+@)", re.I)),
    ("ma-dinh-danh", re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)),
    ("gia-tien", re.compile(r"\b\d{1,3}(?:[.,]\d{3})+\s*(?:đ|₫|vnđ|vnd|đồng)(?!\w)|\b\d{4,}\s*(?:đ|₫|vnđ|vnd|đồng)(?!\w)"
                          r"|\b\d+(?:[.,]\d+)?\s*(?:triệu|tr|nghìn|ngàn|k)\s*(?:đ|đồng|vnđ)?\b(?=[^\n]{0,20}(giá|phí|đồng|tháng|gói))"
                          r"|\$\s?\d+(?:[.,]\d+)?|\b\d+(?:[.,]\d+)?\s?(?:usd|USD)\b", re.I)),
]
NHI_PHAN = {"duong-dan-may", "khoa", "email", "may-noi-bo", "ma-dinh-danh"}

# ngoại lệ: cặp chính xác (file, đoạn khớp); file tính theo đường dẫn trong repo, kể cả bản trong lịch sử git
CHO_PHEP = {
    # tác giả phông Patrick Hand, trong giấy phép OFL và trong chính file phông
    ("phong-chu/ttf/OFL-patrickhand.txt", "mail@patrickwagesreiter.at"),
    ("phong-chu/ttf/PatrickHand-Regular.ttf", "mail@patrickwagesreiter.at"),
    # chuỗi byte ngẫu nhiên trong tiếng tự tạo, trông giống email
    ("am-thanh/sfx/tu-tao/chuong-nho.wav", "C@CXIXI.K.KhIhI"),
    ("am-thanh/nhac-nen/nhac-nhe-nhang.mp3", "l@Bv.la"),
}
# mẫu GIẢ trong bài kiểm máy quét (mọi bản của tests/test_bo.py, cả trong lịch sử): đã đọc từng giá trị
for _f in ("/Users/ai-do", "ten@congty.vn", "0912 345 678", "100.64.1.2", "3f2a9c1e-1111-2222-3333-444455556666",
           "1.500.000đ", "500000đ", "8.8.4.4", "2001:db8::1", "ai@congty.vn", ".ts.net",
           "D:\\khach", "t@users.noreply.github.com"):
    CHO_PHEP.add(("tests/test_bo.py", _f))
# danh tính git được phép: đúng từng cặp (tên, email), không theo mẫu — mọi danh tính khác trong lịch sử là một chỗ thấy
DANH_TINH_GIT = {("MADIAD", "madiadteam@users.noreply.github.com")}
# người commit của commit gộp do chính GitHub tạo (nút/lệnh merge trên GitHub): danh tính công khai của GitHub, không của ai
NGUOI_COMMIT_GITHUB = {("GitHub", "noreply@github.com")}

# thẻ metadata được phép trong file media (thẻ kỹ thuật, không chứa người/máy/nơi chốn)
THE_CHO = {"major_brand", "minor_version", "compatible_brands", "encoder", "handler_name", "vendor_id", "language",
           "duration", "encoder_options"}
HANDLER_CHO = {"VideoHandler", "SoundHandler", "ISO Media file produced by Google Inc.", "Core Media Video", "Core Media Audio"}
# file gốc của bên thứ ba giữ nguyên từng byte (để SHA-256 khớp nguồn): thẻ tác giả của chính họ được phép
THE_GOC = {"am-thanh/sfx/kenney/": {"artist", "comments", "title", "software", "track"}}

DUOI_MEDIA = {".mp4", ".mov", ".mp3", ".ogg", ".wav", ".m4a", ".jpg", ".jpeg", ".png", ".webm"}


def bo_dau(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("đ", "d").replace("Đ", "D").lower()


def doc_tu_cam(p):
    if not p:
        return []
    return [x.strip() for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip() and not x.strip().startswith("#")]


def la_ip(frag):
    """Một địa chỉ IP thật (loopback 127.0.0.1 / ::1 và 0.0.0.0 không lộ máy nào: bỏ qua)."""
    try:
        ip = ipaddress.ip_address(frag)
    except ValueError:
        return False
    return not (ip.is_loopback or ip.is_unspecified)





def quet_dong(txt, tu_cam, nguon, thay, rel="", chi=None):
    """Quét cả dòng (không cắt); chỉ đoạn in ra bị rút ngắn."""
    tu2 = [(t, bo_dau(t)) for t in tu_cam]
    for i, line in enumerate(txt.splitlines(), 1):
        for loai, mau in MAU:
            if chi and loai not in chi:
                continue
            for m in mau.finditer(line):
                frag = m.group(0)
                if loai == "ip":
                    frag = frag.rstrip(".")
                    if not la_ip(frag):
                        host = frag.rsplit(":", 1)[0]  # IPv4 kèm cổng: 192.0.2.1:443
                        if "." not in host or not la_ip(host):
                            continue
                        frag = host
                if (rel, frag) in CHO_PHEP:
                    continue
                thay.append((nguon, i, loai, frag))
        if tu2:
            l2 = bo_dau(line)
            for t, t2 in tu2:
                if re.search(r"(?<![a-z0-9])" + re.escape(t2) + r"(?![a-z0-9])", l2):
                    thay.append((nguon, i, "tu-cam", t))


def chuoi_nhi_phan(b, toi_thieu=6):
    return "\n".join(m.group(0).decode("ascii") for m in re.finditer(rb"[\x20-\x7e]{%d,}" % toi_thieu, b))


def la_nhi_phan(b):
    return b"\0" in b[:8000]


def quet_noi_dung(b, rel, nguon, tu_cam, thay):
    if rel == TU_BO_QUA:
        return
    if not la_nhi_phan(b):
        quet_dong(b.decode("utf-8", errors="replace"), tu_cam, nguon, thay, rel)
    else:
        quet_dong(chuoi_nhi_phan(b), [t for t in tu_cam if len(t) >= 5], nguon + " (chuỗi trong file nhị phân)", thay, rel, NHI_PHAN)


def png_the_chu(b):
    """Đi theo danh sách khối của PNG (độ dài + loại), không tìm chuỗi trong dữ liệu ảnh nén.
    Trả «co» (có khối chữ/EXIF), «khong», hoặc «hong» (cấu trúc không đọc hết được = không kiểm được)."""
    i = 8
    while i + 8 <= len(b):
        n, loai = int.from_bytes(b[i:i + 4], "big"), b[i + 4:i + 8]
        if not loai.isalpha() or i + 12 + n > len(b):
            return "hong"
        if loai in (b"tEXt", b"iTXt", b"zTXt", b"eXIf"):
            return "co"
        if loai == b"IEND":
            return "khong"
        i += 12 + n
    return "hong"


def metadata(p, thay, rel, nguon=None, duoi=None):
    nguon = nguon or rel
    duoi = duoi or p.suffix.lower()
    if duoi in (".jpg", ".jpeg"):
        b = p.read_bytes()
        if b"Exif\x00\x00" in b or b"http://ns.adobe.com/xap" in b:
            thay.append((nguon, 0, "metadata", "ảnh có EXIF/XMP"))
        return
    if duoi == ".png":
        kq = png_the_chu(p.read_bytes())
        if kq == "co":
            thay.append((nguon, 0, "metadata", "PNG có thẻ chữ"))
        elif kq == "hong":
            thay.append((nguon, 0, "metadata", "không kiểm được: PNG hỏng cấu trúc"))
        return
    fp = shutil.which("ffprobe")
    if not fp:
        thay.append((nguon, 0, "metadata", "không kiểm được: thiếu ffprobe"))
        return
    r = subprocess.run([fp, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(p)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        if r.returncode != 0:
            raise ValueError((r.stderr or "").strip()[:100])
        j = json.loads(r.stdout or "")
        if (not isinstance(j, dict) or not isinstance(j.get("format"), dict) or not isinstance(j.get("streams"), list)
                or not all(isinstance(x, dict) and isinstance(x.get("tags", {}), dict) for x in j["streams"])
                or not isinstance(j["format"].get("tags", {}), dict)
                or not any(x.get("codec_type") in ("audio", "video") for x in j["streams"])):
            raise ValueError("kết quả không có luồng hình/tiếng hợp lệ")
    except ValueError as e:
        thay.append((nguon, 0, "metadata", f"không kiểm được: ffprobe hỏng ({e})"))
        return
    tags = [("format", j.get("format", {}).get("tags", {}))] + [(f"stream{s.get('index')}", s.get("tags", {})) for s in j.get("streams", [])]
    for where, t in tags:
        for k, v in (t or {}).items():
            kl = k.lower()
            if any(rel.startswith(g) and kl in v_ for g, v_ in THE_GOC.items()):
                continue
            if kl in THE_CHO and not (kl == "handler_name" and v not in HANDLER_CHO):
                continue
            thay.append((nguon, 0, "metadata", f"{where} {k}={v}"))


def ds_file(goc):
    if (goc / ".git").exists():
        r = subprocess.run(["git", "-C", str(goc), "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True)
        if r.returncode == 0:
            return [goc / x.decode("utf-8") for x in r.stdout.split(b"\0") if x]
    bo = {".git", "node_modules", "lam-viec", "thanh-pham", "__pycache__"}
    return [p for p in goc.rglob("*") if p.is_file() and not (set(p.relative_to(goc).parts) & bo)]


def git_chay(goc, *a, text=True):
    """Một lệnh git; lỗi thì ném ra (một lần quét không đọc được git không phải là sạch)."""
    kw = {"encoding": "utf-8", "errors": "replace"} if text else {}
    r = subprocess.run(["git", "-C", str(goc), *a], capture_output=True, text=text, **kw)
    if r.returncode != 0:
        err = r.stderr if text else r.stderr.decode("utf-8", "replace")
        raise RuntimeError(f"git {' '.join(a[:2])}: {err.strip()[:160]}")
    return r.stdout


DAU_MEDIA = [(b"\x89PNG", ".png"), (b"\xff\xd8\xff", ".jpg"), (b"ID3", ".mp3"), (b"OggS", ".ogg"), (b"RIFF", ".wav"),
             (b"\x1aE\xdf\xa3", ".webm")]


def duoi_media(path, b):
    """Đuôi media theo tên file, hoặc theo byte đầu khi tên không có đuôi media."""
    d = Path(path).suffix.lower()
    if d in DUOI_MEDIA:
        return d
    for dau, du in DAU_MEDIA:
        if b.startswith(dau):
            return du
    return ".mp4" if b[4:8] == b"ftyp" else None


def quet_blob(goc, sha, path, nguon, tu_cam, thay):
    b = git_chay(goc, "cat-file", "blob", sha, text=False)
    quet_noi_dung(b, path, nguon, tu_cam, thay)
    du = duoi_media(path, b)
    if du:
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / ("x" + du)
            f.write_bytes(b)
            metadata(f, thay, path, nguon)
    return b


def quet_stage(goc, tu_cam, thay):
    """Bản đã «git add» khác bản đang làm việc: quét cả bản đã add (nó mới là thứ sẽ được commit)."""
    for line in git_chay(goc, "ls-files", "-s", "-z").split("\0"):
        if not line:
            continue
        meta, _, path = line.partition("\t")
        sha = meta.split()[1]
        quet_dong(path, tu_cam, "(tên file đã git add)", thay)
        f = goc / path
        if f.is_file() and git_chay(goc, "hash-object", "--", path).strip() == sha:
            continue
        quet_blob(goc, sha, path, f"{path} (bản đã git add)", tu_cam, thay)


def quet_git(goc, tu_cam, thay, already_public=None):
    # every commit, or with --already-public only those not reachable from it
    moi = ["--all", "--not", already_public] if already_public else ["--all"]
    for dong in git_chay(goc, "log", "--format=%an%x00%ae%x00%cn%x00%ce", *moi, "--").splitlines():
        an, ae, cn, ce = dong.split("\0")
        if (an, ae) not in DANH_TINH_GIT:
            thay.append(("(git: tác giả)", 0, "danh-tinh-git", f"{an} <{ae}>"))
        if (cn, ce) not in DANH_TINH_GIT | NGUOI_COMMIT_GITHUB:
            thay.append(("(git: người commit)", 0, "danh-tinh-git", f"{cn} <{ce}>"))
    quet_dong(git_chay(goc, "log", "--format=%s%n%b", *moi, "--"), tu_cam, "(git: lời commit)", thay)
    quet_dong(git_chay(goc, "for-each-ref", "--format=%(refname)"), tu_cam, "(git: tên nhánh, thẻ)", thay)
    # mọi cặp (tên, nội dung) của mọi commit, kể cả commit gộp: đọc cây từng commit, không suy từ patch
    da_ten, da_doc = set(), set()
    for c in git_chay(goc, "rev-list", *moi, "--").split():
        for muc in git_chay(goc, "ls-tree", "-r", "-z", "--full-tree", c).split("\0"):
            if not muc:
                continue
            meta, _, path = muc.partition("\t")
            kieu, sha = meta.split()[1:3]
            if path not in da_ten:
                da_ten.add(path)
                quet_dong(path, tu_cam, f"(git: tên file {c[:8]})", thay)
            if kieu != "blob" or (sha, path) in da_doc:
                continue
            da_doc.add((sha, path))
            quet_blob(goc, sha, path, f"{path} (git blob {sha[:8]})", tu_cam, thay)


def quet(goc, tu_cam, git=False, already_public=None):
    thay = []
    for p in ds_file(goc):
        if not p.is_file():
            continue
        rel = p.relative_to(goc).as_posix()
        quet_dong(rel, tu_cam, "(tên file)", thay)
        b = p.read_bytes()
        quet_noi_dung(b, rel, rel, tu_cam, thay)
        du = duoi_media(rel, b)  # như lịch sử git: theo đuôi, hoặc theo byte đầu khi tên không có đuôi media
        if du:
            metadata(p, thay, rel, duoi=du)
    try:
        if (goc / ".git").exists():
            quet_stage(goc, tu_cam, thay)
            if git:
                quet_git(goc, tu_cam, thay, already_public)
    except RuntimeError as e:
        thay.append(("(git)", 0, "loi-quet", str(e)))
    seen, out = set(), []
    for x in thay:
        k = (x[0], x[2], x[3])
        if k not in seen:
            seen.add(k)
            out.append(x)
    return out


def main():
    ap = argparse.ArgumentParser(description="Quét dấu vết không nên công khai")
    ap.add_argument("--thu-muc", default=str(GOC))
    ap.add_argument("--tu", help="file danh sách từ cấm riêng (không đưa lên git)")
    ap.add_argument("--git", action="store_true", help="quét cả lịch sử git")
    ap.add_argument("--already-public", metavar="REV",
                    help="with --git: read only the commits not reachable from REV (those are already public)")
    a = ap.parse_args()
    thay = quet(Path(a.thu_muc).resolve(), doc_tu_cam(a.tu), a.git, a.already_public)
    for nguon, i, loai, frag in thay:
        print(f"{nguon}:{i}: {loai}: {frag[:120]}")
    print("SACH" if not thay else f"THAY {len(thay)} CHO")
    return 1 if thay else 0


if __name__ == "__main__":
    sys.exit(main())
