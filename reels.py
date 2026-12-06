#!/usr/bin/env python3
"""reels.py — dựng clip dọc 9:16 (reels / shorts / TikTok) từ clip quay thô, có hiệu ứng, phụ đề, tiếng động, nhạc nền.

Chạy được trên macOS, Linux, Windows. Cần: Python 3.8+, ffmpeg, Node.js 22+ (máy vẽ hiệu ứng Hyperframes).
Không cần thư viện Python nào ngoài thư viện chuẩn. Nhận lời nói thành chữ (tuỳ chọn): gói `faster-whisper`.

  python3 reels.py kiem                         kiểm máy đủ công cụ chưa, thiếu gì thì in lệnh cài
  python3 reels.py cai                          cài máy vẽ hiệu ứng (npm) + trình duyệt ẩn để vẽ
  python3 reels.py doc <clip> [<clip> ...]      đọc clip: thông tin, ảnh từng cảnh, lời nói (nếu có whisper)
  python3 reels.py nhanh <clip> [...] [--tieu-de "..."] [--ket "Dòng 1|Dòng 2"]   tự lên kế hoạch + dựng luôn
  python3 reels.py dung <ke-hoach.json>         dựng theo kế hoạch (AI viết kế hoạch, xem docs/KE-HOACH.md)
  python3 reels.py kiem-tra <clip.mp4>          kiểm chất lượng một clip đã dựng
  python3 reels.py menu                         in bảng số hiệu ứng
  python3 reels.py bang                         vẽ clip mẫu đánh số mọi hiệu ứng (mau/BANG-HIEU-UNG.mp4)
  python3 reels.py hoc <link|file> --ten <tên>  đo một clip mẫu để học «cách làm» (skill hoc-cach-lam)

Thư mục làm việc: lam-viec/ (bản nháp, chữ, kế hoạch). Thành phẩm: thanh-pham/<tên>.mp4 + <tên>-thumbnail.jpg.
Clip gốc chỉ được đọc, không bao giờ bị sửa hay xoá.
"""
import argparse
import contextlib
import hashlib
import html
import json
import math
import os
import platform
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

GOC = Path(__file__).resolve().parent
LAM = Path(os.environ.get("REELS_LAM_VIEC", GOC / "lam-viec"))
RA = Path(os.environ.get("REELS_THANH_PHAM", GOC / "thanh-pham"))
AM = GOC / "am-thanh"
HU = GOC / "hieu-ung"
MAY = HU / "may"
THU_VIEN = HU / "thu-vien"
PHONG = GOC / "phong-chu"
TTF = PHONG / "ttf"
MENU = json.loads((HU / "menu-hieu-ung.json").read_text(encoding="utf-8"))
W, H, FPS = 1080, 1920, 30
COVER = 1.0       # giây đầu: ảnh bìa thiết kế
INTRO = 2.8       # mở đầu hiện dần, ngay sau ảnh bìa
CTA = 2.8         # cảnh kết
FONT_FILE = {"Be Vietnam Pro": "BeVietnamPro-Black.ttf", "Be Vietnam Pro ExtraBold": "BeVietnamPro-ExtraBold.ttf",
             "Be Vietnam Pro Black": "BeVietnamPro-Black.ttf", "Paytone One": "PaytoneOne-Regular.ttf",
             "Chakra Petch": "ChakraPetch-Bold.ttf", "Anton": "Anton-Regular.ttf", "Patrick Hand": "PatrickHand-Regular.ttf",
             "Pacifico": "Pacifico-Regular.ttf", "Bungee": "Bungee-Regular.ttf"}
TRANS = {"che-mau": "cover", "khoi": "blocks", "mo-nhoe": "blur", "zoom-xuyen": "zoomThrough", "anh-sang": "lightLeak",
         "quet": "whip", "vong-tron": "iris", "rem": "curtain"}
XFADE = {"che-mau": "fadeblack", "khoi": "hblur", "mo-nhoe": "fade", "zoom-xuyen": "zoomin", "anh-sang": "fadewhite",
         "quet": "slideleft", "vong-tron": "circleopen", "rem": "vertopen"}
# in-clip effects: min / default seconds; fx-ui.js throws under its minimum and then the page shows nothing animated
FX_DUR = {"giant": 1.4, "title": 1.8, "list": 2.6, "rackFocus": 2.0, "paperTear": 2.3, "bladeSlice": 1.6,
          "productTitle": 2.2, "callout": 2.4, "pinLabel": 2.4, "featureCarousel": 3.2, "badge": 2.0, "checklist": 3.0,
          "sparkle": 1.6, "chen": 2.0, "snow": 3.0}
FX_MIN = {"paperTear": 2.0, "bladeSlice": 1.3, "rackFocus": 1.2}
# words that must stay together on one caption card (everyday Vietnamese two-syllable words)
GHEP = {g for g in """kích thước|bắt đầu|dạo này|thoải mái|rộng rãi|cả nhà|mùa lạnh|mùa đông|mùa hè|hàng mới|mẫu mới|chất liệu|
sản phẩm|cửa hàng|mọi người|nhà mình|thế này|không lo|vô cùng|người lớn|chống dính|dễ dàng|vệ sinh|giữ nhiệt|giữ lạnh|
thủy tinh|thuỷ tinh|chân không|nồi cơm|cơm điện|lòng nồi|nấu cơm|hạt cơm|theo dõi|tiện lợi|nhỏ gọn|chắc chắn|an toàn|
bền bỉ|mềm mại|giá tốt|khuyến mãi|miễn phí|giao hàng|chính hãng|bảo hành|siêu rẻ|đặc biệt|hôm nay|ngày mai|tuyệt vời|
xinh xắn|sạch sẽ|nhanh chóng|gia đình|trẻ em|em bé|thời trang|mỹ phẩm|làm đẹp|đồ ăn|món ăn|ngon lắm|thơm ngon|giới thiệu|đóng gói|hướng dẫn|sử dụng|cách dùng|mua ngay|liên hệ""".replace("\n", "").split("|")}
KY_HIEU = re.compile(r"^(?i:m|cm|mm|km|m2|m²|m3|l|ml|g|kg|w|kw|v|k|đ|%|h|tr|triệu|nghìn|ngàn)$")


class Loi(Exception):
    pass


# ---------------------------------------------------------------- tools
def tim(name, env):
    p = os.environ.get(env)
    if p:
        return p
    return shutil.which(name)


def ffmpeg():
    p = tim("ffmpeg", "REELS_FFMPEG")
    if not p:
        raise Loi("Chưa có ffmpeg. Chạy: python3 reels.py kiem (sẽ in lệnh cài cho máy này).")
    return p


def ffprobe():
    p = tim("ffprobe", "REELS_FFPROBE")
    if not p:
        raise Loi("Chưa có ffprobe (đi kèm ffmpeg). Chạy: python3 reels.py kiem")
    return p


def chay(args, buoc, cwd=None, env=None):
    r = subprocess.run([str(a) for a in args], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       cwd=cwd, env=env)
    if r.returncode != 0:
        tail = "\n".join((r.stderr or r.stdout or "").strip().splitlines()[-12:])
        raise Loi(f"Bước «{buoc}» hỏng (mã {r.returncode}):\n{tail}")
    return r.stdout + r.stderr


def ff(args, buoc):
    return chay([ffmpeg(), "-hide_banner", "-v", "error", "-y"] + list(args), buoc)


def F(x, n=3):
    return f"{x:.{n}f}"


def thong_tin(path):
    out = chay([ffprobe(), "-v", "error", "-show_entries",
                "format=duration:stream=codec_type,width,height,r_frame_rate:stream_side_data=rotation:stream_tags=rotate",
                "-of", "json", str(path)], "đọc thông tin clip")
    d = json.loads(out)
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), None)
    if not v:
        raise Loi(f"{path} không có hình (không phải file video?)")
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(float(sd["rotation"]))
    if abs(rot) in (90, 270):
        w, h = h, w
    return {"dur": float(d.get("format", {}).get("duration") or 0), "w": w, "h": h,
            "co_tieng": any(s.get("codec_type") == "audio" for s in d.get("streams", []))}


def concat_ten(p):
    """A path for an ffmpeg concat list: single-quoted, a ' inside written as '\\'' (concat demuxer syntax)."""
    return "'" + Path(p).as_posix().replace("'", "'\\''") + "'"


TEN_WINDOWS = {"con", "prn", "aux", "nul"} | {f"{a}{n}" for a in ("com", "lpt") for n in range(1, 10)}


def ten_an_toan(v, mac_dinh="reels"):
    """A plan/output name: lower-case letters, digits, dashes only — never a path, never a Windows device name."""
    t = re.sub(r"[^a-z0-9\-]+", "-", str(v or "").lower()).strip("-")[:60] or mac_dinh
    return f"clip-{t}" if t in TEN_WINDOWS else t


def thay_thu_muc(moi, dich):
    """Đưa thư mục `moi` vào chỗ `dich`; bản cũ chỉ bị xoá sau khi bản mới đã vào chỗ, lỗi thì trả bản cũ về."""
    cu = None
    if dich.exists():
        cu = dich.with_name(dich.name + f".cu-{os.getpid()}")
        dich.rename(cu)
    try:
        moi.rename(dich)
    except OSError:
        if cu is not None:
            cu.rename(dich)
        raise
    if cu is not None:
        shutil.rmtree(cu, ignore_errors=True)


def dau_clip(p):
    """Size + modification time: tells a cached transcript from a clip replaced at the same path."""
    st = Path(p).stat()
    return [st.st_size, st.st_mtime_ns]


def nguon_trong(kh):
    """Every file a plan points at (any «clip» or «logo» value, at any depth)."""
    out = []
    if isinstance(kh, dict):
        for k, v in kh.items():
            if k in ("clip", "logo") and isinstance(v, str):
                out.append(v)
            else:
                out += nguon_trong(v)
    elif isinstance(kh, list):
        for v in kh:
            out += nguon_trong(v)
    return out


def khoa_clip(path):
    p = Path(path).resolve()
    h = hashlib.sha1(str(p).encode("utf-8")).hexdigest()[:8]
    stem = re.sub(r"[^A-Za-z0-9\-]+", "-", p.stem).strip("-").lower() or "clip"
    return f"{stem}.{h}"


def tim_clip(name, plan_dir=None):
    """A clip in a plan: a path (absolute, or relative to the repo / the plan / cwd), or a key printed by `doc`."""
    cands = [Path(name)]
    if not Path(name).is_absolute():
        cands += [GOC / name, Path.cwd() / name] + ([Path(plan_dir) / name] if plan_dir else [])
    for c in cands:
        if c.is_file():
            return c.resolve()
    idx = LAM / "chu" / "_clip.json"
    if idx.exists():
        m = json.loads(idx.read_text(encoding="utf-8"))
        if name in m and Path(m[name]).is_file():
            return Path(m[name])
    raise Loi(f"Không thấy clip «{name}». Ghi đường dẫn tới file, hoặc tên do bước doc in ra.")


# ---------------------------------------------------------------- kiem (doctor)
def lenh_cai():
    s = platform.system()
    if s == "Darwin":
        return {"ffmpeg": "brew install ffmpeg", "node": "brew install node",
                "whisper": "python3 -m pip install --user faster-whisper", "yt-dlp": "brew install yt-dlp"}
    if s == "Windows":
        return {"ffmpeg": "winget install --id Gyan.FFmpeg -e", "node": "winget install --id OpenJS.NodeJS.LTS -e",
                "whisper": "py -m pip install --user faster-whisper", "yt-dlp": "winget install --id yt-dlp.yt-dlp -e"}
    return {"ffmpeg": "sudo apt-get install -y ffmpeg   (Fedora: sudo dnf install ffmpeg)",
            "node": "curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash - && sudo apt-get install -y nodejs   (cần Node 22+; apt của Debian 12/Ubuntu 22.04 chỉ có bản 18; hoặc dùng nvm: nvm install 22)",
            "whisper": "python3 -m pip install --user faster-whisper",
            "yt-dlp": "python3 -m pip install --user yt-dlp"}


def node_ok():
    n = tim("node", "REELS_NODE")
    if not n:
        return None, "chưa có"
    try:
        v = subprocess.run([n, "--version"], capture_output=True, text=True).stdout.strip()
        major = int(v.lstrip("v").split(".")[0])
        return (n if major >= 22 else None), v  # hyperframes 0.6.99: engines node >=22
    except Exception as e:  # noqa: BLE001
        return None, str(e)


def hf_cli():
    p = MAY / "node_modules" / "hyperframes" / "dist" / "cli.js"
    return p if p.is_file() else None


def co_whisper():
    try:
        import importlib.util
        return importlib.util.find_spec("faster_whisper") is not None
    except Exception:  # noqa: BLE001
        return False


def cmd_kiem(a):
    cai = lenh_cai()
    rows, thieu = [], []
    py_ok = sys.version_info >= (3, 8)
    rows.append(("Python 3.8+", py_ok, platform.python_version(), ""))
    for name, env in (("ffmpeg", "REELS_FFMPEG"), ("ffprobe", "REELS_FFPROBE")):
        p = tim(name, env)
        rows.append((name, bool(p), p or "chưa có", cai["ffmpeg"]))
        if not p:
            thieu.append("ffmpeg")
    n, v = node_ok()
    rows.append(("Node.js 22+", bool(n), v, cai["node"]))
    if not n:
        thieu.append("node")
    cli = hf_cli()
    rows.append(("Máy vẽ hiệu ứng (Hyperframes)", bool(cli), "đã cài" if cli else "chưa cài", "python3 reels.py cai"))
    if not cli:
        thieu.append("hieu-ung")
    gs = (MAY / "node_modules" / "gsap" / "dist" / "gsap.min.js").is_file()
    rows.append(("GSAP (thư viện chuyển động)", gs, "đã cài" if gs else "chưa cài", "python3 reels.py cai"))
    br = (LAM / "trinh-duyet.txt")
    br_ok = br.exists() and Path(br.read_text(encoding="utf-8").strip()).exists()
    rows.append(("Trình duyệt ẩn để vẽ", br_ok, "đã có" if br_ok else "chưa có", "python3 reels.py cai"))
    rows.append(("Nhận lời nói (faster-whisper, tuỳ chọn)", co_whisper(), "có" if co_whisper() else "không có — clip vẫn dựng được, phụ đề lấy từ chữ trong kế hoạch", cai["whisper"]))
    yd = tim("yt-dlp", "REELS_YTDLP")
    rows.append(("Tải clip mẫu từ link (yt-dlp, tuỳ chọn)", bool(yd), yd or "không có", cai["yt-dlp"]))
    so = len(json.loads((AM / "danh-sach.json").read_text(encoding="utf-8"))["sfx"])
    rows.append(("Kho âm thanh", so > 0, f"{so} tiếng hiệu ứng", ""))
    for ten, ok, gt, lenh in rows:
        print(f"{'✓' if ok else '✗'} {ten}: {gt}" + ("" if ok or not lenh else f"\n    cài: {lenh}"))
    base = py_ok and "ffmpeg" not in thieu and "node" not in thieu and "hieu-ung" not in thieu and gs and br_ok
    print("SAN SANG" if base else "CHUA SAN SANG: cài các mục ✗ ở trên (mục tuỳ chọn không bắt buộc), rồi chạy lại python3 reels.py kiem")
    return 0 if base else 1


def cmd_cai(a):
    n, v = node_ok()
    if not n:
        raise Loi(f"Cần Node.js 22 trở lên (đang: {v}). Cài: {lenh_cai()['node']}")
    npm = shutil.which("npm") or shutil.which("npm.cmd")
    if not npm:
        raise Loi("Có node nhưng không có npm. Cài lại Node.js bản đầy đủ: " + lenh_cai()["node"])
    print("- cài máy vẽ hiệu ứng (Hyperframes + GSAP, khoảng 1-3 phút)")
    args = [npm, "install", "--no-audit", "--no-fund", "--loglevel=error"]
    lock = MAY / "package-lock.json"
    if lock.exists():
        args[1] = "ci"
    r = subprocess.run(args, cwd=str(MAY), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise Loi("npm hỏng:\n" + "\n".join((r.stderr or r.stdout).splitlines()[-15:]))
    if not hf_cli():
        raise Loi("npm chạy xong nhưng không thấy hyperframes trong hieu-ung/may/node_modules")
    print("- tìm hoặc tải trình duyệt ẩn để vẽ (lần đầu khoảng 150 MB)")
    env = hf_env()
    o = chay([n, str(hf_cli()), "browser", "ensure"], "trình duyệt ẩn", cwd=str(MAY), env=env)
    path = ""
    for line in o.splitlines():
        m = re.search(r"(/[^\s]+chrome[^\s]*|[A-Za-z]:\\[^\s]+chrome[^\s]*\.exe)", line)
        if m and Path(m.group(1)).exists():
            path = m.group(1)
    if not path:
        o2 = chay([n, str(hf_cli()), "browser", "path"], "đường dẫn trình duyệt", cwd=str(MAY), env=env)
        cand = [x.strip() for x in re.sub(r"\x1b\[[0-9;]*m", "", o2).splitlines() if x.strip()]
        path = next((c for c in reversed(cand) if Path(c).exists()), "")
    if not path:
        raise Loi("Không tìm được trình duyệt để vẽ. Thử: node hieu-ung/may/node_modules/hyperframes/dist/cli.js doctor")
    LAM.mkdir(parents=True, exist_ok=True)
    (LAM / "trinh-duyet.txt").write_text(path, encoding="utf-8")
    print("- vẽ thử 1 giây")
    try:
        ve_thu()
    except Loi as e:
        if platform.system() == "Linux":
            raise Loi(str(e) + "\n\nTrên Linux, trình duyệt ẩn thường thiếu thư viện hệ thống. Debian/Ubuntu: sudo apt-get install -y "
                      "libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 "
                      "libxfixes3 libxrandr2 libgbm1 libasound2 libpango-1.0-0 libcairo2 fonts-liberation — rồi chạy lại python3 reels.py cai")
        raise
    print("XONG: máy vẽ hiệu ứng sẵn sàng. Chạy python3 reels.py kiem để xem lại.")
    return 0


def hf_env(tmp=None):
    env = dict(os.environ)
    env.update({"HYPERFRAMES_NO_UPDATE_CHECK": "1", "HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1"})
    f = tim("ffmpeg", "REELS_FFMPEG")
    p = tim("ffprobe", "REELS_FFPROBE")
    if f:
        env["HYPERFRAMES_FFMPEG_PATH"] = f
    if p:
        env["HYPERFRAMES_FFPROBE_PATH"] = p
    br = LAM / "trinh-duyet.txt"
    if br.exists():
        env["HYPERFRAMES_BROWSER_PATH"] = br.read_text(encoding="utf-8").strip()
    env.pop("NODE_OPTIONS", None)
    env.pop("NODE_PATH", None)
    if tmp:
        env["TMPDIR"] = env["TEMP"] = env["TMP"] = str(tmp)
    return env


def ve(dir_, out, buoc="vẽ hiệu ứng"):
    n, _ = node_ok()
    cli = hf_cli()
    if not n or not cli:
        raise Loi("Chưa cài máy vẽ hiệu ứng. Chạy: python3 reels.py cai")
    tmp = Path(dir_) / "tmp"
    tmp.mkdir(exist_ok=True)
    r = subprocess.run([n, str(cli), "render", str(dir_), "-o", str(out), "--quiet"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=str(MAY), env=hf_env(tmp))
    o = (r.stdout or "") + (r.stderr or "")
    (Path(dir_) / "ve.log").write_text(o, encoding="utf-8")
    loi = sorted({x for x in o.splitlines() if "PAGEERROR" in x})
    if loi:  # a script error in the page renders NOTHING animated and still exits 0
        raise Loi(f"«{buoc}»: lỗi trong trang hiệu ứng, không hiệu ứng nào hiện: " + " | ".join(loi)[:800])
    if r.returncode != 0 or not Path(out).exists():
        raise Loi(f"«{buoc}» hỏng (mã {r.returncode}), xem {Path(dir_) / 've.log'}:\n" + "\n".join(o.splitlines()[-12:]))


def chep_thu_vien(dst, title_ttf):
    a = Path(dst) / "assets"
    if a.exists():
        shutil.rmtree(a)
    shutil.copytree(THU_VIEN, a, ignore=shutil.ignore_patterns("fx-catalog"))
    (a / "vendor").mkdir(exist_ok=True)
    g = MAY / "node_modules" / "gsap" / "dist" / "gsap.min.js"
    if not g.is_file():
        raise Loi("Thiếu GSAP. Chạy: python3 reels.py cai")
    shutil.copyfile(g, a / "vendor" / "gsap.min.js")
    (a / "font").mkdir(exist_ok=True)
    for f in TTF.glob("*.ttf"):
        shutil.copyfile(f, a / "font" / f.name)
    (a / "video").mkdir(exist_ok=True)
    (Path(dst) / "hyperframes.json").write_text('{ "paths": { "assets": "assets" } }\n', encoding="utf-8")
    return a


def ve_thu():
    d = LAM / "_ve-thu"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    chep_thu_vien(d, "BeVietnamPro-Black.ttf")
    ff(["-f", "lavfi", "-i", f"color=c=0x203040:s={W}x{H}:r={FPS}:d=1", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        str(d / "assets" / "video" / "plate.mp4")], "nền vẽ thử")
    calls = ['M.thumbCard({"lines":["Vẽ thử"],"at":0,"dur":0.95});']
    (d / "index.html").write_text(trang(1.0, calls, [], "", ""), encoding="utf-8")
    ve(d, d / "thu.mp4", "vẽ thử")
    t = thong_tin(d / "thu.mp4")
    if t["w"] != W or t["h"] != H:
        raise Loi(f"Vẽ thử ra khung {t['w']}x{t['h']}, cần {W}x{H}")
    shutil.rmtree(d)


# ---------------------------------------------------------------- doc (read clips)
def cmd_doc(a):
    (LAM / "chu").mkdir(parents=True, exist_ok=True)
    idx_f = LAM / "chu" / "_clip.json"
    idx = json.loads(idx_f.read_text(encoding="utf-8")) if idx_f.exists() else {}
    wm = None
    for c in a.clip:
        p = tim_clip(c)
        k = khoa_clip(p)
        idx[k] = str(p)
        tt = thong_tin(p)
        base = LAM / "chu" / k
        tep = lambda duoi: LAM / "chu" / (k + duoi)  # noqa: E731 — with_suffix would cut the «.<hash>» off the key
        print(f"Dang doc: {k}  ({p.name}, {F(tt['dur'], 1)} giây, {tt['w']}x{tt['h']}, {'có' if tt['co_tieng'] else 'không có'} tiếng)")
        canh = cat_canh(p, tt["dur"])
        anh_canh(p, canh, tep(".anh.jpg"))
        info = {"clip": str(p), "khoa": k, "dai": round(tt["dur"], 3), "rong": tt["w"], "cao": tt["h"],
                "co_tieng": tt["co_tieng"], "canh": canh, "loi_noi": None, "dau": dau_clip(p)}
        if tt["co_tieng"] and co_whisper() and not a.khong_nghe:
            if wm is None:
                print("- nạp model nhận lời nói (lần đầu tải khoảng 500 MB)")
                from faster_whisper import WhisperModel
                wm = WhisperModel(os.environ.get("REELS_WHISPER", "small"), device="cpu", compute_type="int8")
            segs, _ = wm.transcribe(str(p), language=a.ngon_ngu, word_timestamps=True, vad_filter=True)
            words, lines = [], []
            for s in segs:
                lines.append(f"[{F(s.start, 2)} - {F(s.end, 2)}] {s.text.strip()}")
                for w in s.words or []:
                    t = w.word.strip()
                    if t:
                        words.append({"w": t, "s": round(w.start, 3), "e": round(w.end, 3)})
            tep(".txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
            tep(".tu.json").write_text(json.dumps(words, ensure_ascii=False, indent=0), encoding="utf-8")
            info["loi_noi"] = len(words)
        else:  # không nghe lần này: bỏ lời của lần đọc trước, kẻo nó bị dùng cho clip đã đổi
            for duoi in (".tu.json", ".txt"):
                tep(duoi).unlink(missing_ok=True)
        if tt["co_tieng"] and not co_whisper():
            print("  (không có faster-whisper: không nghe lời nói; phụ đề sẽ lấy từ chữ trong kế hoạch)")
        tep(".json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"  -> {base}.json, {base}.anh.jpg" + (f", {base}.txt" if info["loi_noi"] is not None else ""))
    idx_f.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


def cat_canh(p, dur):
    """Scene cut times (seconds) found by ffmpeg's scene score; always starts at 0."""
    o = subprocess.run([ffmpeg(), "-hide_banner", "-nostats", "-i", str(p), "-vf",
                        "scale=160:-2,select='gt(scene,0.32)',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    ts = [0.0] + [round(float(m), 2) for m in re.findall(r"pts_time:([0-9.]+)", o)]
    out = []
    for t in ts:
        if not out or t - out[-1] >= 0.6:
            out.append(t)
    return [x for x in out if x < dur - 0.3] or [0.0]


def anh_canh(p, canh, out, toi_da=12):
    """Contact sheet: one frame per scene (or evenly spaced), time stamp drawn by Hyperframes-free ffmpeg tile."""
    tt = thong_tin(p)
    ts = list(canh)
    if len(ts) < 6:
        step = tt["dur"] / 7
        ts = sorted(set(round(step * i, 2) for i in range(1, 7)) | set(ts))
    ts = ts[:toi_da]
    tmp = out.parent / (out.stem + "_k")
    tmp.mkdir(exist_ok=True)
    for i, t in enumerate(ts):
        ff(["-ss", F(min(t + 0.2, max(0, tt["dur"] - 0.1)), 2), "-i", str(p), "-frames:v", "1", "-vf", "scale=-2:360",
            str(tmp / f"k{i:02d}.jpg")], "ảnh cảnh")
    cols = 4 if len(ts) > 3 else len(ts)
    rows = math.ceil(len(ts) / cols)
    ff(["-framerate", "1", "-i", str(tmp / "k%02d.jpg"), "-vf", f"tile={cols}x{rows}:padding=6:color=white",
        "-frames:v", "1", "-q:v", "4", str(out)], "ảnh cảnh")
    (out.parent / (out.stem + ".gio.txt")).write_text(
        "Ảnh trong " + out.name + " theo thứ tự trái→phải, trên→dưới, ở các giây: " + ", ".join(F(t, 1) for t in ts) + "\n",
        encoding="utf-8")
    shutil.rmtree(tmp)


# ---------------------------------------------------------------- menu
def menu_tra(nhom, gt):
    """A number from the board («3») or an id («introBox») -> id. None stays None."""
    if gt is None or gt == "":
        return None
    g = next(x for x in MENU["nhom"] if x["id"] == nhom)
    if isinstance(gt, (int, float)) or (isinstance(gt, str) and gt.strip().isdigit()):
        so = int(gt)
        for m in g["muc"]:
            if m["so"] == so:
                return m["id"]
        lon = max(m["so"] for m in g["muc"])
        raise Loi(f"{g['ten']} không có số {so} (số lớn nhất: {lon}). Xem python3 reels.py menu")
    ids = [m["id"] for m in g["muc"]]
    if gt in ids:
        return gt
    raise Loi(f"{g['ten']}: «{gt}» không có. Dùng số 1-{len(ids)} hoặc một trong: {', '.join(ids)}")


def cmd_menu(a):
    for g in MENU["nhom"]:
        print(f"\n{g['ten']}  (người dùng nói «{g['noi']} N»)")
        for m in g["muc"]:
            print(f"  {m['so']:>2}  {m['ten']}   [{m['id']}]")
    return 0


# ---------------------------------------------------------------- captions
def tach_the(words, nhan=()):
    """Split words [{w,a,b}] into caption cards: ≤3 words / ≤20 chars, break after , . ! ? or a pause > 0.5 s,
    a number + unit is one word, a marked phrase / common two-syllable word / Capitalised Name never splits."""
    toks = []
    for w in words:
        t = dict(w)
        if toks and KY_HIEU.match(t["w"].strip(",.!?")) and re.match(r"^\d+([.,]\d+)?$", toks[-1]["w"]):
            toks[-1]["w"] += t["w"]
            toks[-1]["b"] = t["b"]
            continue
        if toks and t["w"].strip(",.!?") in ("2", "3") and re.match(r"^\d+([.,]\d+)?(m|cm|mm)$", toks[-1]["w"]):
            toks[-1]["w"] += t["w"]  # «2 m 3» -> «2m3» (square / cubic)
            toks[-1]["b"] = t["b"]
            continue
        toks.append(t)
    nh = [n.lower().split() for n in nhan if n]
    for t in toks:
        t["nhan"] = False
    i = 0
    groups = []
    while i < len(toks):
        hit = None
        for ph in nh:
            seg = [x["w"].lower().strip(",.!?") for x in toks[i:i + len(ph)]]
            if seg == ph:
                hit = len(ph)
                break
        if hit:
            for x in toks[i:i + hit]:
                x["nhan"] = True
            groups.append(toks[i:i + hit])
            i += hit
            continue
        if i + 1 < len(toks):
            pair = (toks[i]["w"] + " " + toks[i + 1]["w"]).lower().strip(",.!?")
            cap = toks[i]["w"][:1].isupper() and toks[i + 1]["w"][:1].isupper() and i > 0
            num = re.match(r"^\d", toks[i]["w"]) is not None
            if (pair in GHEP or cap or num) and not re.search(r"[,.!?]$", toks[i]["w"]):
                groups.append(toks[i:i + 2])
                i += 2
                continue
        groups.append([toks[i]])
        i += 1
    cards, cur = [], []

    def flush():
        if cur:
            cards.append(list(cur))
            cur.clear()

    for gi, g in enumerate(groups):
        nwords = sum(len(x["w"].split()) for x in cur)
        nchar = len(" ".join(x["w"] for x in cur))
        add_w = len(g)
        add_c = len(" ".join(x["w"] for x in g))
        if cur and (nwords + add_w > 3 or nchar + 1 + add_c > 20 or g[0]["a"] - cur[-1]["b"] > 0.5):
            flush()
        cur.extend(g)
        if re.search(r"[,.!?;:…]$", g[-1]["w"]):
            flush()
    flush()
    # never a lone word on a card when the card before it could share: 3|1 -> 2|2, 2|1 -> one card of 3
    for j in range(1, len(cards)):
        if len(cards[j]) == 1 and not re.search(r"[,.!?;:…]$", cards[j - 1][-1]["w"]):
            if len(cards[j - 1]) == 2:
                cards[j - 1].extend(cards[j])
                cards[j] = []
            elif len(cards[j - 1]) >= 3 and not cards[j - 1][-1]["nhan"]:
                cards[j].insert(0, cards[j - 1].pop())
    cards = [c for c in cards if c]
    out = []
    for c in cards:
        out.append({"a": c[0]["a"], "b": c[-1]["b"], "tu": [{"w": x["w"].rstrip(",.;:"), "nhan": x["nhan"]} for x in c]})
    for j in range(len(out) - 1):  # never overlap
        out[j]["b"] = min(out[j]["b"], out[j + 1]["a"] - 0.02)
    return out


def chu_thanh_tu(text, a, b):
    """On-screen text with no speech timing: spread its words over [a, b]."""
    ws = text.split()
    if not ws:
        return []
    step = (b - a) / len(ws)
    return [{"w": w, "a": a + i * step, "b": a + (i + 1) * step} for i, w in enumerate(ws)]


def the_html(cid, st, the):
    c, n = st["chu"], st["nhan"]
    parts = []
    for w in the["tu"]:
        w2 = w["w"].upper() if c.get("in_hoa") and not re.search(r"\d", w["w"]) else w["w"]
        if w["nhan"]:
            k = n["kieu"]
            s = f"font-size:{n['co']}px;color:#{n['mau']};paint-order:stroke fill;"
            if k == "nen-mau":
                s += f"background:#{n['mau_vien']};padding:0 14px;border-radius:12px;-webkit-text-stroke:0;"
            elif k == "gach-chan":
                s += (f"text-decoration:underline;text-decoration-color:#{n['mau']};text-decoration-thickness:10px;"
                      f"text-underline-offset:14px;color:#{c['mau']};-webkit-text-stroke:{n['vien']}px #{n['mau_vien']};")
            else:
                s += f"-webkit-text-stroke:{n['vien']}px #{n['mau_vien']};"
            parts.append(f'<span class="w" style="{s}">{html.escape(w2)}</span>')
        else:
            parts.append(f'<span class="w">{html.escape(w2)}</span>')
    fam = "PC" + re.sub(r"[^A-Za-z]", "", c["font"])
    s = (f"font-family:'{fam}';font-size:{c['co']}px;color:#{c['mau']};-webkit-text-stroke:{c['vien']}px #{c['mau_vien']};"
         f"bottom:{c.get('y', 520)}px;paint-order:stroke fill;text-shadow:0 4px 18px rgba(0,0,0,.45);")
    return f'<div id="{cid}" class="cap" style="{s}">{" ".join(parts)}</div>'


def the_js(cid, st, a, d):
    e = st["hieu_ung"]
    sel, words = f'"#{cid}"', f'"#{cid} .w"'
    show = f"tl.set({sel}, {{autoAlpha: 1}}, {F(a)}); tl.set({sel}, {{autoAlpha: 0}}, {F(a + d)});"
    if e == "pop":
        an = f"tl.fromTo({words}, {{scale: 0.4, autoAlpha: 0}}, {{scale: 1, autoAlpha: 1, duration: 0.22, stagger: 0.06, ease: 'back.out(2.5)', immediateRender: false}}, {F(a)});"
    elif e == "nay":
        an = f"tl.fromTo({words}, {{y: -60, autoAlpha: 0}}, {{y: 0, autoAlpha: 1, duration: 0.35, stagger: 0.06, ease: 'bounce.out', immediateRender: false}}, {F(a)});"
    elif e == "truot-len":
        an = f"tl.fromTo({words}, {{y: 80, autoAlpha: 0}}, {{y: 0, autoAlpha: 1, duration: 0.25, stagger: 0.05, ease: 'power3.out', immediateRender: false}}, {F(a)});"
    elif e == "go-chu":
        st_ = max(0.06, min(0.3, d / max(1, 2 * 3)))
        an = f"tl.fromTo({words}, {{autoAlpha: 0}}, {{autoAlpha: 1, duration: 0.01, stagger: {F(st_, 2)}, immediateRender: false}}, {F(a)});"
    else:
        an = f"tl.fromTo({words}, {{autoAlpha: 0}}, {{autoAlpha: 1, duration: 0.4, stagger: 0.08, ease: 'sine.out', immediateRender: false}}, {F(a)});"
    return f"gsap.set({sel}, {{autoAlpha: 0}}); gsap.set({words}, {{autoAlpha: 0}}); {show} {an}"


def js(o):
    return json.dumps(o, ensure_ascii=False).replace("</", "<\\/")


def trang(D, calls, caps, font_css, pip_html, title_ttf="BeVietnamPro-Black.ttf", cap_js=""):
    return f"""<!DOCTYPE html>
<html lang="vi" data-resolution="portrait">
<head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<meta http-equiv="Content-Security-Policy" content="default-src 'self' data: blob:; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'" />
<link rel="stylesheet" href="assets/fonts/fonts.css" /><link rel="stylesheet" href="assets/overlays.css" /><link rel="stylesheet" href="assets/fx-ui.css" /><link rel="stylesheet" href="assets/mg.css" />
<script src="assets/vendor/gsap.min.js"></script><script src="assets/overlays.js"></script><script src="assets/fx-ui.js"></script><script src="assets/mg.js"></script>
<style>{font_css}@font-face {{ font-family: "PCTieuDe"; src: url("assets/font/{title_ttf}"); }} :root {{ --mg-font: "PCTieuDe"; }}</style>
<style>* {{ margin: 0; padding: 0; box-sizing: border-box; }} html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; font-family: "Be Vietnam Pro", sans-serif; }}
video {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
#under, #stage, #top, #ov, #mgl, #capl {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }} #stage {{ overflow: hidden; }}
.cap {{ position: absolute; left: 60px; right: 60px; text-align: center; line-height: 1.22; paint-order: stroke fill; text-shadow: 0 6px 18px rgba(0,0,0,.45); }}
.cap .w {{ display: inline-block; paint-order: stroke fill; margin: 0 .12em; }}
.mg-pip video {{ position: absolute; inset: 0; width: 100%; height: 100%; }}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{F(D)}" data-width="1080" data-height="1920">
<div id="under" data-layout-allow-overlap class="clip" data-start="0" data-duration="{F(D)}" data-track-index="1"></div>
<div id="stage" style="position:absolute;inset:0">
<video id="plate" class="clip" muted playsinline src="assets/video/plate.mp4" data-start="0" data-duration="{F(D)}" data-media-start="0" data-track-index="2"></video>
<video id="plate2" class="clip" muted playsinline src="assets/video/plate.mp4" data-start="0" data-duration="{F(D)}" data-media-start="0" data-track-index="3"></video>
</div>
<div id="top" class="clip" data-start="0" data-duration="{F(D)}" data-track-index="5"><div id="ov"></div></div>
{pip_html}<div id="mgtop" class="clip" data-start="0" data-duration="{F(D)}" data-track-index="6"><div id="mgl"></div></div>
<div id="captop" class="clip" data-start="0" data-duration="{F(D)}" data-track-index="9"><div id="capl">
{chr(10).join(caps)}
</div></div></div>
<script>
const tl = gsap.timeline({{ paused: true }});
const O = Overlays(document.getElementById("ov"), tl);
const F = FxUI(document.getElementById("ov"), tl, {{ thumbs: [], tiles: [] }});
const M = MG({{ layer: document.getElementById("mgl"), stage: document.getElementById("stage") }}, tl);
{chr(10).join(calls)}
{cap_js}
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;
</script></body></html>
"""


# ---------------------------------------------------------------- plan helpers
SAFE = re.compile(r"[<>\"'`{}\\]")


def chu_an_toan(v, where, toi_da=60):
    if not isinstance(v, str):
        raise Loi(f"{where}: phải là chữ")
    v = v.strip()
    if SAFE.search(v):
        raise Loi(f"{where}: có ký tự không dùng được (< > \" ' ` {{ }} \\): «{v}»")
    if len(v) > toi_da:
        raise Loi(f"{where}: dài quá {toi_da} ký tự: «{v}»")
    return v


def ds_chu(v, where, toi_da=6):
    if isinstance(v, str):
        v = [v]
    if not isinstance(v, list) or not v:
        raise Loi(f"{where}: phải là danh sách chữ")
    if len(v) > toi_da:
        raise Loi(f"{where}: tối đa {toi_da} mục")
    return [chu_an_toan(x, where) for x in v]


def gan_day(n=4):
    d = LAM / "_dung"
    if not d.exists():
        return []
    fs = [f for f in d.glob("*/ket-qua.json") if "." not in f.parent.name]  # bỏ thư mục tạm (tên có «.»)
    fs = sorted(fs, key=lambda p: p.stat().st_mtime, reverse=True)[:n]
    out = []
    for f in fs:
        try:
            out.append(json.loads(f.read_text(encoding="utf-8")))
        except Exception:  # noqa: BLE001
            pass
    return out


def chon_moi(ds, da_dung, tranh=()):
    best, best_r = None, -2
    for x in ds:
        if x in tranh:
            continue
        r = da_dung.index(x) if x in da_dung else 99
        if r > best_r:
            best, best_r = x, r
    return best or ds[0]


def phong_chu(pid):
    p = PHONG / f"{pid}.json"
    if not p.exists():
        raise Loi(f"Không có kiểu chữ «{pid}»")
    return json.loads(p.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- dung (build)
def cmd_dung(a):
    kp = Path(a.ke_hoach).resolve()
    kh = json.loads(kp.read_text(encoding="utf-8"))
    return dung(kh, kp.parent, a.khong_kiem)


@contextlib.contextmanager
def khoa_ten(ten):
    """Mỗi tên chỉ một lần dựng tại một lúc. Khoá của hệ điều hành: tiến trình chết thì khoá tự nhả, không để lại khoá treo."""
    d = LAM / "_dung"
    d.mkdir(parents=True, exist_ok=True)
    f = open(d / f"{ten}.khoa", "a+b")
    giu = False
    try:
        try:
            if os.name == "nt":
                import msvcrt
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            giu = True
        except OSError:
            raise Loi(f"Đang có một lần dựng khác cùng tên «{ten}». Chờ nó xong, hoặc đặt \"ten\" khác trong kế hoạch.") from None
        yield
    finally:
        if giu and os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
        f.close()


def don_thu_muc_tam(ten):
    """Đang giữ khoá của `ten`: mọi thư mục tạm cùng tên còn lại là của lần dựng trước (đã xong, CHUA DAT hay bị ngắt)."""
    d = LAM / "_dung"
    for cu in list(d.glob(f"{ten}.dang-dung-*")) + list(d.glob(f"{ten}.cu-*")):
        if cu.is_dir():
            shutil.rmtree(cu, ignore_errors=True)


def dung(kh, plan_dir, khong_kiem=False):
    ten = ten_an_toan(kh.get("ten"))
    with khoa_ten(ten):
        don_thu_muc_tam(ten)
        # mỗi lần dựng một thư mục tạm riêng («.» không có trong ten_an_toan: không trùng tên nháp nào)
        D = LAM / "_dung" / f"{ten}.dang-dung-{os.getpid()}-{int(time.time())}"
        try:
            return _dung(kh, plan_dir, khong_kiem, ten, D)
        except BaseException:
            shutil.rmtree(D, ignore_errors=True)  # lỗi giữa chừng: bỏ đồ dở; bản nháp trước không bị đụng
            raise


def _dung(kh, plan_dir, khong_kiem, ten, D):
    t0 = time.time()
    D_cu = LAM / "_dung" / ten  # bản nháp lần trước: chỉ bị thay khi bản mới đã xong
    yc = LAM / "yeu-cau.md"
    if yc.exists() and kh.get("yeu_cau_rieng") is None:
        raise Loi(f"Có yêu cầu riêng đã lưu ({yc}): đọc file đó, ghi \"yeu_cau_rieng\": [các điều đã áp dụng] vào kế hoạch "
                  "([] nếu không điều nào hợp với clip này), rồi dựng lại.")
    log = []

    def buoc(s):
        log.append(s)
        print("- " + s, flush=True)

    doan = kh.get("doan") or []
    if len(doan) < 2:
        raise Loi("Kế hoạch cần ít nhất 2 đoạn («doan»).")
    if len(doan) > 20:
        raise Loi("Kế hoạch tối đa 20 đoạn.")
    tieu_de = ds_chu(kh.get("tieu_de") or [], "tieu_de", 2) if kh.get("tieu_de") else None
    if not tieu_de:
        raise Loi("Kế hoạch thiếu «tieu_de» (câu mở đầu 3-8 chữ, 1-2 dòng).")
    toc = float(kh.get("toc_do", 1.0))
    if not 1.0 <= toc <= 1.6:
        raise Loi("toc_do phải từ 1.0 đến 1.6")
    recent = gan_day()
    anh_chon = set(kh.get("anh_chon") or [])

    # ---- look: text style, intro, accents (fresh vs the last 4 reels unless the user picked)
    pc_all = sorted(p.stem for p in PHONG.glob("*.json"))
    pid = menu_tra("chu", kh.get("phong_chu"))
    dung_pc = [r.get("phong_chu") for r in recent if r.get("phong_chu")]
    if not pid or (pid in dung_pc and "phong_chu" not in anh_chon):
        moi = chon_moi(pc_all, dung_pc)
        if pid and pid != moi:
            print(f"  (kiểu chữ «{pid}» vừa dùng ở clip gần đây, đổi sang «{moi}»; người dùng tự chọn thì ghi \"anh_chon\": [\"phong_chu\"])")
        pid = moi
    PC = phong_chu(pid)
    if kh.get("co_chu") is not None:
        cc = int(kh["co_chu"])
        if not 72 <= cc <= 140:
            raise Loi("co_chu phải từ 72 đến 140")
        PC["chu"]["co"] = cc
        PC["nhan"]["co"] = max(PC["nhan"]["co"], cc)
    reveals = [m["id"] for m in next(g for g in MENU["nhom"] if g["id"] == "mo-dau")["muc"]]
    md = menu_tra("mo-dau", kh.get("mo_dau"))
    dung_md = [r.get("mo_dau") for r in recent if r.get("mo_dau")]
    if not md or (md in dung_md and "mo_dau" not in anh_chon):
        md = chon_moi(reveals, dung_md)
    dn = {m["so"]: m["id"] for m in next(g for g in MENU["nhom"] if g["id"] == "diem-nhan")["muc"]}
    md_hu = menu_tra("diem-nhan", kh.get("diem_nhan_mo_dau")) or chon_moi(["shine", "sparkle"], [r.get("diem_nhan_mo_dau") for r in recent])
    if md_hu not in ("shine", "sparkle"):
        raise Loi("diem_nhan_mo_dau chỉ nhận 1 (vệt sáng) hoặc 2 (lấp lánh)")
    ket_hu = menu_tra("diem-nhan", kh.get("diem_nhan_ket")) or chon_moi(["confetti", "rays", "sparkle"], [r.get("diem_nhan_ket") for r in recent], (md_hu,))
    if ket_hu == "shine":
        raise Loi("diem_nhan_ket chỉ nhận 2 (lấp lánh), 3 (pháo giấy), 4 (tia sáng)")
    ket_id = menu_tra("ket", kh.get("ket")) or ("outroCard" if kh.get("ket_chu") else "outroFollow")
    ket_chu = ds_chu(kh.get("ket_chu"), "ket_chu", 3) if kh.get("ket_chu") else None
    if ket_id == "outroCard" and not ket_chu:
        raise Loi("Kết số 1 (thẻ cửa hàng) cần «ket_chu»: [\"Tên cửa hàng\", \"Địa chỉ\"]. Không có thì dùng kết số 2.")
    theo_doi = chu_an_toan(kh.get("theo_doi") or "Theo dõi để xem thêm", "theo_doi", 40)
    logo = None
    if kh.get("logo"):
        logo = tim_clip(kh["logo"], plan_dir)
        if logo.suffix.lower() != ".png":
            raise Loi("logo phải là file .png")

    # ---- no source may sit where this build writes or deletes
    dich = {(RA / f"{ten}.mp4").resolve(), (RA / f"{ten}-thumbnail.jpg").resolve()}
    for nguon in nguon_trong(kh):
        src = tim_clip(nguon, plan_dir).resolve()
        if D_cu.resolve() in src.parents or D.resolve() in src.parents:
            raise Loi(f"«{nguon}» nằm trong thư mục nháp sẽ bị dựng lại ({D_cu}). Chép nó ra chỗ khác, hoặc đổi «ten».")
        if src in dich or any(d_.exists() and os.path.samefile(src, d_) for d_ in dich):
            raise Loi(f"«{nguon}» là chính file sẽ được ghi ra ({src.name}). Chép nó ra chỗ khác, hoặc đổi «ten».")
    if D.exists():
        shutil.rmtree(D)
    D.mkdir(parents=True)

    # ---- segments
    buoc("cắt từng đoạn")
    segs = []
    for i, d in enumerate(doan, 1):
        src = tim_clip(str(d.get("clip", "")), plan_dir)
        tt = thong_tin(src)
        tu, den = float(d.get("tu", 0)), float(d.get("den", tt["dur"]))
        den = min(den, tt["dur"])
        if tu < 0 or den - tu < 0.5:
            raise Loi(f"Đoạn {i}: tu/den sai ({tu} - {den}, clip dài {F(tt['dur'], 1)} giây)")
        words = []
        tuf = LAM / "chu" / (khoa_clip(src) + ".tu.json")
        inf = LAM / "chu" / (khoa_clip(src) + ".json")
        if tuf.exists() and inf.exists() and json.loads(inf.read_text(encoding="utf-8")).get("dau") == dau_clip(src):
            words = [w for w in json.loads(tuf.read_text(encoding="utf-8")) if tu - 0.05 <= w["s"] < den - 0.05]
        n = max(1, round((den - tu) / toc * FPS))
        zoom = d.get("zoom") or ("vao" if not words and i % 2 else "dung")
        if zoom not in ("vao", "ra", "dam", "dung"):
            raise Loi(f"Đoạn {i}: zoom chỉ nhận vao / ra / dam / dung")
        ch = d.get("chuyen")
        ch = None if ch in (None, "", "cat", 0) else menu_tra("chuyen-canh", ch)
        tieng = float(d["tieng"]) if d.get("tieng") is not None else (1.0 if words else 0.4)
        hu = d.get("hieu_ung")
        chen = d.get("chen")
        segs.append({"i": i, "src": src, "tt": tt, "tu": tu, "dur": n / FPS, "n": n, "zoom": zoom, "chuyen": ch,
                     "words": words, "chu": d.get("chu") or "", "nhan": d.get("nhan") or [], "tieng": tieng,
                     "khung": d.get("khung", ""), "lech": float(d.get("lech", 0)), "hu": hu, "chen": chen,
                     "file": D / f"s{i:02d}.mkv"})
    if segs[0]["chuyen"]:
        segs[0]["chuyen"] = None
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-g", "15",
           "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]
    grade = f"eq=contrast=1.04:saturation=1.08,setsar=1,fps={FPS},format=yuv420p"

    def khung_doc(tt, khung, lech, zoom, n):
        moving = zoom in ("vao", "ra")
        k = 1.5 if moving else (1.12 if zoom == "dam" else 1.0)
        SW, SH = int(math.ceil(W * k / 2) * 2), int(math.ceil(H * k / 2) * 2)
        L = F(max(-0.9, min(0.9, lech)))
        if (khung == "mo" or tt["w"] > tt["h"] * 1.2) and khung != "day":
            base = (f"fps={FPS},split[a][b];[a]scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH},"
                    f"boxblur=24:2,eq=brightness=-0.06[bg];[b]scale={SW}:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
        else:
            base = f"fps={FPS},scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH}:x=(iw-ow)/2*(1+{L}):y=(ih-oh)/2"
        if moving:
            z0, z1 = ("1.0", "1.08") if zoom == "vao" else ("1.08", "1.0")
            return f"{base},zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*0.42':d=1:s={W}x{H}:fps={FPS}"
        if zoom == "dam":
            return f"{base},crop={W}:{H}:x=(iw-ow)/2:y=(ih-oh)*0.4"
        return base

    def cat(src, tt, tu, dur, n, vf, tieng, out, toc_=1.0):
        af = (f"aresample=48000,aformat=channel_layouts=stereo,highpass=f=80,afftdn=nf=-25,"
              f"acompressor=threshold=-20dB:ratio=3:attack=5:release=80,volume={F(tieng, 2)},afade=t=in:d=0.02,"
              f"apad=whole_dur={F(dur, 4)},atrim=end={F(dur, 4)}")
        if toc_ != 1.0:
            vf = f"setpts=PTS/{F(toc_)}," + vf
            af = f"atempo={F(toc_)}," + af
        args = ["-ss", F(tu), "-t", F(dur * toc_ + 0.2), "-i", str(src)]
        if tt["co_tieng"]:
            args += ["-filter_complex", f"[0:v]{vf}[v];[0:a:0]{af}[a]"]
        else:
            args += ["-f", "lavfi", "-t", F(dur), "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex",
                     f"[0:v]{vf}[v];[1:a]apad=whole_dur={F(dur, 4)},atrim=end={F(dur, 4)}[a]"]
        ff(args + ["-map", "[v]", "-map", "[a]", "-frames:v", str(n)] + enc + [str(out)], f"cắt {Path(out).name}")

    for s in segs:
        cat(s["src"], s["tt"], s["tu"], s["dur"], s["n"], khung_doc(s["tt"], s["khung"], s["lech"], s["zoom"], s["n"]) + "," + grade,
            s["tieng"], s["file"], toc)

    buoc("ảnh bìa + cảnh kết")
    bia = kh.get("anh_bia") or {}
    b_src = tim_clip(bia["clip"], plan_dir) if bia.get("clip") else segs[0]["src"]
    b_t = float(bia.get("giay", segs[0]["tu"] + 0.3))
    btt = thong_tin(b_src)
    cn = int(COVER * FPS)
    ff(["-ss", F(b_t), "-i", str(b_src), "-frames:v", "1", str(D / "bia.png")], "ảnh bìa")
    ff(["-loop", "1", "-framerate", str(FPS), "-t", F(COVER), "-i", str(D / "bia.png"), "-f", "lavfi", "-t", F(COVER),
        "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex", f"[0:v]{khung_doc(btt, '', 0, 'dung', cn)},{grade}[v]",
        "-map", "[v]", "-map", "1:a", "-frames:v", str(cn)] + enc + [str(D / "s00.mkv")], "ảnh bìa")
    ls = segs[-1]
    ctan = int(CTA * FPS)
    tu_ket = ls["tu"] + ls["dur"] * toc
    if ls["tt"]["dur"] - tu_ket >= CTA + 0.05:
        cat(ls["src"], ls["tt"], tu_ket, ctan / FPS, ctan, khung_doc(ls["tt"], ls["khung"], ls["lech"], "dung", ctan) + "," + grade,
            0.3, D / "s99.mkv")
    else:
        ff(["-sseof", "-0.1", "-i", str(ls["file"]), "-frames:v", "1", "-update", "1", str(D / "cuoi.png")], "khung cuối")
        ff(["-loop", "1", "-framerate", str(FPS), "-t", F(CTA), "-i", str(D / "cuoi.png"), "-f", "lavfi", "-t", F(CTA),
            "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex",
            f"[0:v]scale={W}:{H},boxblur=14:2,eq=brightness=-0.12,setsar=1,fps={FPS},format=yuv420p[v]",
            "-map", "[v]", "-map", "1:a", "-frames:v", str(ctan)] + enc + [str(D / "s99.mkv")], "cảnh kết")

    # ---- join with hard cuts: the transitions are drawn on top, peaking on each cut
    buoc("ghép")
    parts = [{"file": D / "s00.mkv", "dur": COVER}] + segs + [{"file": D / "s99.mkv", "dur": ctan / FPS}]
    t = 0.0
    for p in parts:
        p["start"] = t
        t += p["dur"]
    total = t
    lst = D / "ghep.txt"
    lst.write_text("".join(f"file {concat_ten(p['file'])}\n" for p in parts), encoding="utf-8")
    ff(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(D / "ghep.mkv")], "ghép")
    cta_start = parts[-1]["start"]

    # ---- motion graphics + captions page
    buoc("lên hiệu ứng")
    mg = PC["mg"]
    calls, dung_hu = [], []
    th = {"lines": ds_chu((kh.get("bia_chu") or {}).get("lines") or tieu_de, "bia_chu", 2), "at": 0, "dur": round(COVER - 0.05, 3),
          "color": mg["color"], "accent": mg["accent"], "panel": mg["nen"]}
    for k in ("sub", "kicker"):
        v = (kh.get("bia_chu") or {}).get(k) or kh.get({"sub": "phu", "kicker": "nhan_tieu_de"}[k])
        if v:
            th[k] = chu_an_toan(v, k, 40)
    calls.append(f"M.thumbCard({js(th)});")
    intro = {"lines": tieu_de, "accent": mg["accent"], "color": mg["color"], "panel": mg["nen"], "at": COVER, "dur": INTRO}
    for k, kk in (("sub", "phu"), ("kicker", "nhan_tieu_de")):
        if kh.get(kk):
            intro[k] = chu_an_toan(kh[kk], kk, 40)
    calls.append(f"M.{md}({js(intro)});")
    t_hu = round(COVER + 1.0, 3)
    if md_hu == "shine":
        calls.append(f"M.shine({js({'at': t_hu, 'dur': 0.8})});")
    else:
        calls.append(f"M.sparkle({js({'at': t_hu, 'dur': 1.4, 'n': 16, 'color': mg['accent']})});")
    dung_hu += [("bia", 0), ("mo-dau:" + md, COVER), ("diem-nhan:" + md_hu, t_hu)]
    cuts = []
    for s in segs:
        if s["chuyen"]:
            T = round(s["start"], 3)
            ta = {"at": T}
            if s["chuyen"] in ("che-mau", "khoi", "vong-tron", "rem"):
                ta["colors"] = mg["chuyen"]
            if s["chuyen"] == "anh-sang":
                ta["color"] = mg["accent"]
            calls.append(f"M.{TRANS[s['chuyen']]}({js(ta)});")
            dung_hu.append(("chuyen-canh:" + s["chuyen"], T))
            cuts.append((T, "chuyen"))
        else:
            cuts.append((round(s["start"], 3), "cat"))
    # in-clip effects
    pips, cap_block = [], []
    for s in segs:
        hu = s["hu"]
        if hu:
            hid = menu_tra("hieu-ung", hu.get("so", hu.get("ten")) if isinstance(hu, dict) else hu)
            hu = hu if isinstance(hu, dict) else {}
            if hid == "chen":
                raise Loi(f"Đoạn {s['i']}: hiệu ứng 14 (khung nhỏ cảnh cận) ghi ở \"chen\": {{\"clip\": ..., \"tu\": ...}}, không ở hieu_ung")
            d_ = float(hu.get("dai", min(FX_DUR[hid], max(s["dur"] - 0.2, FX_MIN.get(hid, 1.0)))))
            d_ = max(d_, FX_MIN.get(hid, 0.8))
            at = round(s["start"] + float(hu.get("luc", 0.15)), 3)
            calls.append(goi_hieu_ung(hid, hu, at, round(d_, 3), mg, s["i"]))
            dung_hu.append(("hieu-ung:" + hid, at))
            if hid not in ("sparkle", "snow", "bladeSlice"):
                cap_block.append((at, at + d_))
        if s["chen"]:
            c = s["chen"]
            csrc = tim_clip(str(c.get("clip", "")), plan_dir)
            pi = len(pips) + 1
            pd = round(min(float(c.get("dai", 2.0)), s["dur"] - 0.2), 3)
            pat = round(s["start"] + 0.15, 3)
            ff(["-ss", F(float(c.get("tu", 0))), "-t", F(pd + 0.1), "-i", str(csrc), "-an", "-vf",
                f"fps={FPS},scale=400:520:force_original_aspect_ratio=increase,crop=400:520", "-c:v", "libx264", "-preset",
                "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-g", "15", str(D / f"pip{pi}.mp4")], "khung nhỏ")
            pips.append((pi, pat, pd, c.get("ben", "right")))
            calls.append(f"M.pip({js({'el': f'pip{pi}', 'at': pat, 'dur': pd, 'side': 'left' if c.get('ben') == 'left' else 'right'})});")
            dung_hu.append(("hieu-ung:chen", pat))
    # ending
    tk, dk = round(cta_start + 0.15, 3), round(CTA - 0.2, 3)
    if ket_hu == "confetti":
        calls.append(f"M.confetti({js({'at': tk, 'dur': dk, 'colors': mg['chuyen'] + [mg['accent'], '#ffffff']})});")
    elif ket_hu == "rays":
        calls.append(f"M.rays({js({'at': tk, 'dur': dk, 'color': mg['accent']})});")
    else:
        calls.append(f"M.sparkle({js({'at': tk, 'dur': dk, 'n': 20, 'color': mg['accent']})});")
    if ket_id == "outroCard":
        oc = {"lines": ket_chu, "at": round(cta_start + 0.05, 3), "dur": CTA}
        if logo:
            oc["logo"] = "assets/logo.png"
        calls.append(f"M.outroCard({js(oc)});")
        calls.append(f"M.outroFollow({js({'text': theo_doi, 'at': round(cta_start + 0.55, 3), 'dur': round(CTA - 0.6, 3), 'pill': mg['accent'], 'ink': '#16181d', 'y': 860})});")
    else:
        calls.append(f"M.outroFollow({js({'text': theo_doi, 'at': round(cta_start + 0.05, 3), 'dur': CTA, 'pill': mg['accent'], 'ink': '#16181d'})});")
    dung_hu += [("ket:" + ket_id, cta_start), ("diem-nhan:" + ket_hu, tk)]

    # captions: spoken words where the clip was heard, else the scene's on-screen text; never over the intro,
    # the ending, or an in-clip text effect (one block of big text at a time)
    buoc("phụ đề")
    caps, cap_js, the_dem, intro_end = [], [], 0, COVER + INTRO
    for s in segs:
        if s["words"]:
            ws = [{"w": w["w"], "a": s["start"] + (w["s"] - s["tu"]) / toc, "b": s["start"] + (w["e"] - s["tu"]) / toc} for w in s["words"]]
        elif s["chu"]:
            ws = chu_thanh_tu(chu_an_toan(s["chu"], f"đoạn {s['i']} chu", 80), s["start"] + 0.12, s["start"] + s["dur"] - 0.12)
        else:
            continue
        for c in tach_the(ws, [chu_an_toan(x, "nhan", 30) for x in s["nhan"]]):
            a_, b_ = max(c["a"], s["start"]), min(c["b"], s["start"] + s["dur"] - 0.04)
            if b_ - a_ < 0.25:
                b_ = min(a_ + 0.5, s["start"] + s["dur"] - 0.04)
            if a_ < intro_end or any(x < b_ and a_ < y for x, y in cap_block) or b_ - a_ < 0.2:
                continue
            the_dem += 1
            cid = f"c{the_dem}"
            caps.append(the_html(cid, PC, c))
            cap_js.append(the_js(cid, PC, a_, b_ - a_))
    fam = "PC" + re.sub(r"[^A-Za-z]", "", PC["chu"]["font"])
    font_css = f"@font-face {{ font-family: '{fam}'; src: url('assets/font/{FONT_FILE[PC['chu']['font']]}'); }}\n"

    buoc("vẽ hiệu ứng + phụ đề (vài phút, không in gì thêm trong lúc vẽ)")
    hfd = D / "ve"
    hfd.mkdir()
    a_ = chep_thu_vien(hfd, PC["tieu_de"]["file"])
    ff(["-i", str(D / "ghep.mkv"), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-g", "15", str(a_ / "video" / "plate.mp4")], "nền cho hiệu ứng")
    pip_html = ""
    for pi, pat, pd, _ in pips:
        shutil.copyfile(D / f"pip{pi}.mp4", a_ / "video" / f"pip{pi}.mp4")
        pip_html += (f'<div id="pip{pi}" class="mg-pip"><video id="pipv{pi}" class="clip" muted playsinline '
                     f'src="assets/video/pip{pi}.mp4" data-start="{F(pat)}" data-duration="{F(pd)}" data-media-start="0" '
                     f'data-track-index="{10 + pi}"></video></div>\n')
    if logo:
        shutil.copyfile(logo, a_ / "logo.png")
    (hfd / "index.html").write_text(trang(total, calls, caps, font_css, pip_html, PC["tieu_de"]["file"], "\n".join(cap_js)),
                                    encoding="utf-8")
    tv = time.time()
    ve(hfd, D / "hieu-ung.mp4")
    print(f"  vẽ xong trong {round(time.time() - tv)} giây")
    video = D / "hieu-ung.mp4"
    if logo and ket_id != "outroCard":
        ff(["-i", str(video), "-i", str(logo), "-filter_complex",
            "[1:v]scale=180:-1[lg];[0:v][lg]overlay=W-w-40:60:format=auto,format=yuv420p[v]", "-map", "[v]", "-c:v", "libx264",
            "-preset", "veryfast", "-crf", "17", str(D / "co-logo.mp4")], "gắn logo")
        video = D / "co-logo.mp4"

    # ---- sound: SFX on the cuts and effects, music under the voice, -14 LUFS
    buoc("tiếng động + nhạc nền")
    kho = json.loads((AM / "danh-sach.json").read_text(encoding="utf-8"))
    rnd = random.Random(ten)
    dem = {}

    def lay(vai):
        c = [x for x in kho["sfx"] if x["vai"] == vai]
        if not c:
            return None
        k = dem.get(vai, rnd.randrange(len(c)))
        dem[vai] = k + 1
        return c[k % len(c)]

    sfx = []

    def dat(t_, vai, muc):
        x = lay(vai)
        if x:
            sfx.append({"t": max(0.0, t_ - float(x["dinh"])), "file": AM / x["file"], "muc": muc * float(x["muc"]), "ten": x["file"]})

    dat(0.05, "chup-anh", 0.5)
    dat(COVER + 0.1, "vut-len", 0.55)
    dat(COVER + 0.9, "ting", 0.5)
    for T, kieu in cuts[1:]:
        dat(T, "vut" if kieu == "chuyen" else "tach", 0.6 if kieu == "chuyen" else 0.35)
    for name, at in dung_hu:
        if name.startswith("hieu-ung:"):
            hid = name.split(":")[1]
            vai = {"giant": "dap", "bladeSlice": "dap", "sparkle": "lap-lanh", "snow": "lap-lanh", "badge": "bup",
                   "checklist": "ting", "list": "ting", "featureCarousel": "truot", "chen": "truot", "paperTear": "truot"}.get(hid, "bup")
            dat(at + 0.1, vai, 0.5)
    dat(cta_start + 0.1, "nhac-hieu" if rnd.random() < 0.5 else "chuong", 0.5)
    if ket_hu in ("sparkle",):
        dat(cta_start + 0.4, "lap-lanh", 0.35)
    if sfx:
        ins, fc = [], []
        for j, x in enumerate(sfx):
            ins += ["-i", str(x["file"])]
            fc.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={F(x['muc'], 2)},adelay={int(x['t'] * 1000)}|{int(x['t'] * 1000)}[s{j}]")
        fc.append("".join(f"[s{j}]" for j in range(len(sfx))) + f"amix=inputs={len(sfx)}:normalize=0:dropout_transition=0,apad=whole_dur={F(total, 4)},atrim=end={F(total, 4)}[s]")
        ff(ins + ["-filter_complex", ";".join(fc), "-map", "[s]", "-c:a", "pcm_s16le", str(D / "sfx.wav")], "tiếng động")
    else:
        ff(["-f", "lavfi", "-t", F(total, 4), "-i", "anullsrc=r=48000:cl=stereo", "-c:a", "pcm_s16le", str(D / "sfx.wav")], "tiếng động rỗng")
    ff(["-i", str(D / "ghep.mkv"), "-map", "0:a", "-af", "aresample=48000,aformat=channel_layouts=stereo", "-c:a", "pcm_s16le",
        str(D / "giong.wav")], "tách tiếng gốc")  # ffmpeg 5.1 (Debian 12) cannot pick a layout for "unknown" later
    nhac_id = kh.get("nhac")
    co_noi = any(s["words"] for s in segs)
    mix_in = ["-i", str(D / "giong.wav"), "-i", str(D / "sfx.wav")]
    mf = "[0:a][1:a]"
    nhac_file = None
    if nhac_id != "khong":
        ds = kho["nhac_nen"]
        if nhac_id:
            m = [x for x in ds if Path(x["file"]).stem == nhac_id or x["file"] == nhac_id]
            if not m:
                raise Loi(f"Không có nhạc «{nhac_id}». Có: " + ", ".join(Path(x['file']).stem for x in ds))
            nhac_file = m[0]
        else:
            dung_n = [r.get("nhac") for r in recent]
            nhac_file = next((x for x in ds if Path(x["file"]).stem not in dung_n), ds[0])
        gain = -16 if co_noi else -9
        ff(["-stream_loop", "-1", "-i", str(AM / nhac_file["file"]), "-t", F(total, 4), "-af",
            f"aresample=48000,aformat=channel_layouts=stereo,volume={gain}dB,afade=t=in:d=0.4,afade=t=out:st={F(total - 1.2)}:d=1.2",
            "-c:a", "pcm_s16le", str(D / "nhac.wav")], "nhạc nền")
        mix_in += ["-i", str(D / "nhac.wav")]
        mf += "[2:a]"
    n_in = len(mix_in) // 2
    ff(mix_in + ["-filter_complex", f"{mf}amix=inputs={n_in}:normalize=0:dropout_transition=0,aformat=channel_layouts=stereo[m]", "-map", "[m]",
                 "-c:a", "pcm_s16le", str(D / "tron.wav")], "trộn tiếng")
    o = chay([ffmpeg(), "-hide_banner", "-nostats", "-i", str(D / "tron.wav"), "-af",
              "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], "đo độ to")
    mm = json.loads(o[o.rfind("{"):o.rfind("}") + 1])
    # gain to -14 LUFS by the measurement, then a limiter at -3 dBFS: peaks stay under -1 dBTP after AAC, and the
    # loudness does not sag the way linear loudnorm does when the peaks are high (measured: -15.8 LUFS there)
    gain = max(-30.0, min(30.0, -14.0 - float(mm["input_i"])))
    lim = 0.708
    lnf = f"volume={F(gain, 2)}dB,alimiter=limit={F(lim, 3)}:attack=2:release=60:level=disabled"
    buoc("xuất clip")
    nhap = D / f"{ten}.mp4"
    ff(["-i", str(video), "-i", str(D / "tron.wav"), "-filter_complex", f"[1:a]aformat=channel_layouts=stereo,{lnf},aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a]", "-map", "0:v",
        "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", F(total, 4), "-map_metadata", "-1", str(nhap)], "xuất")
    # Close the loop on the DELIVERED file: AAC pushes sharp SFX transients ~2 dB over the limiter, and the limiter
    # itself eats 0.5-2 dB of loudness on a peaky mix (measured -16.0 LUFS once). Measure loudness + true peak of the
    # mp4, nudge the gain toward -14 LUFS and lower the limiter ceiling by any overshoot above -1.3 dBTP, then
    # re-encode the audio only (video stream copied). Up to 3 passes.
    for _ in range(3):
        o = chay([ffmpeg(), "-hide_banner", "-nostats", "-i", str(nhap), "-map", "0:a", "-af",
                  "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"], "đo tiếng đã xuất")
        jm = json.loads(o[o.rfind("{"):o.rfind("}") + 1])
        li, tp = float(jm["input_i"]), float(jm["input_tp"])
        if -14.8 <= li <= -13.2 and tp <= -1.3:
            break
        gain = max(-30.0, min(30.0, gain + (-14.0 - li)))
        if tp > -1.3:  # only an overshoot lowers the ceiling; a fixed ceiling keeps the peaks put when the gain rises
            lim = max(0.1, lim * 10 ** (-(tp + 1.6) / 20))
        lnf = f"volume={F(gain, 2)}dB,alimiter=limit={F(lim, 3)}:attack=2:release=60:level=disabled"
        lai = D / f"{ten}.lai.mp4"
        ff(["-i", str(nhap), "-i", str(D / "tron.wav"), "-filter_complex",
            f"[1:a]aformat=channel_layouts=stereo,{lnf},aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a]",
            "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            "-t", F(total, 4), "-map_metadata", "-1", str(lai)], "chỉnh độ to")
        os.replace(lai, nhap)
    thumb = D / f"{ten}-thumbnail.jpg"
    ff(["-ss", "0.5", "-i", str(nhap), "-frames:v", "1", "-q:v", "2", str(thumb)], "ảnh bìa ra")
    kq = {"ten": ten, "dai": round(total, 2), "phong_chu": pid, "mo_dau": md, "diem_nhan_mo_dau": md_hu,
          "diem_nhan_ket": ket_hu, "ket": ket_id, "nhac": Path(nhac_file["file"]).stem if nhac_file else None,
          "so_the_phu_de": the_dem, "co_loi_noi": co_noi, "so_doan": len(segs),
          "hieu_ung": [{"loai": n_, "giay": round(t_, 2)} for n_, t_ in dung_hu],
          "so_hieu_ung": len(dung_hu), "tieng_dong": [{"file": x["ten"], "giay": round(x["t"], 2)} for x in sfx],
          "co_chu_tren_clip": the_dem > 0 or any(s["chu"] for s in segs), "thoi_gian_dung_giay": round(time.time() - t0)}
    (D / "ket-qua.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    return xong_ban_nhap(ten, D, D_cu, nhap, thumb, khong_kiem, t0)


def xong_ban_nhap(ten, D, D_cu, nhap, thumb, khong_kiem, t0):
    """Cuối một lần dựng: kiểm chất lượng; chỉ khi ĐẠT mới thay bản nháp cũ và chép ra thanh-pham/."""
    print(f"BAN NHAP: {nhap}")
    kq = D / "ket-qua.json"
    if not khong_kiem and not kiem_tra(nhap, kq):
        print("KET QUA: CHUA DAT — sửa kế hoạch theo các dòng CHUA DAT ở trên rồi dựng lại. Bản nháp mới ở " + str(nhap)
              + f" (giữ tới lần dựng «{ten}» kế tiếp; kiểm lại: python3 reels.py kiem-tra \"{nhap}\" --ket-qua \"{kq}\")"
              + (f"; bản nháp trước vẫn ở {D_cu}" if D_cu.exists() else ""))
        return 2
    thay_thu_muc(D, D_cu)  # bản mới đạt: giờ mới thay bản nháp cũ
    D = D_cu
    nhap, thumb = D / nhap.name, D / thumb.name
    if khong_kiem:
        return 0
    RA.mkdir(parents=True, exist_ok=True)
    for f in (nhap, thumb):  # chép ra file tạm rồi đổi tên: không ghi vào file (hay hard link) đang có ở đích
        tam = RA / f"{f.name}.{os.getpid()}.tam"
        try:
            shutil.copyfile(f, tam)
            os.replace(tam, RA / f.name)
        except BaseException:
            tam.unlink(missing_ok=True)
            raise
    print(f"KET QUA: DAT HET -> {RA / nhap.name} (+ {thumb.name}), dựng trong {round(time.time() - t0)} giây")
    return 0


def goi_hieu_ung(hid, hu, at, d, mg, i):
    w = f"đoạn {i} hieu_ung {hid}"

    def txt(k, req=True, n=40):
        v = hu.get(k)
        if v in (None, ""):
            if req:
                raise Loi(f"{w}: cần «{k}» (chữ thật của clip, không chữ mẫu)")
            return None
        return chu_an_toan(v, f"{w} {k}", n)

    if hid == "giant":
        return f"O.giant({js(txt('text', n=16))}, {js({'at': at, 'dur': d, 'y': 700})});"
    if hid == "title":
        o = {"title": txt("text", n=30), "at": at, "dur": d, "y": 600}
        o["kicker"] = txt("kicker", False, 20) or "PHẦN MỚI"
        return f"O.title({js(o)});"
    if hid == "list":
        items = ds_chu(hu.get("items"), f"{w} items", 4)
        step = d / (len(items) + 1)
        return f"O.list({js({'items': items, 'head': txt('head', False, 20) or 'ƯU ĐIỂM', 'at': at, 'dur': d, 'active': [round(at + step * k, 2) for k in range(len(items))], 'x': 560, 'y': 360})});"
    if hid == "rackFocus":
        return f"F.rackFocus({js({'kicker': txt('kicker', False, 20) or 'ƯU ĐIỂM', 'title': txt('text', n=30), 'text': '', 'at': at, 'dur': d, 'y': 560, 'blur': 5})});"
    if hid == "paperTear":
        return f"F.paperTear({js({'kicker': txt('kicker', False, 20) or 'Ý MỚI', 'word': txt('text', n=18), 'at': at, 'dur': d})});"
    if hid == "bladeSlice":
        return f"F.bladeSlice({js({'at': at, 'dur': d})});"
    if hid == "productTitle":
        o = {"text": txt("text", n=30), "y": 1000, "at": at, "dur": d, "color": mg["nen"]}
        if hu.get("sub"):
            o["sub"] = txt("sub", n=30)
        return f"M.productTitle({js(o)});"
    if hid == "callout":
        return f"M.callout({js({'text': txt('text', n=30), 'x': int(hu.get('x', 560)), 'y': int(hu.get('y', 980)), 'at': at, 'dur': d, 'color': mg['nen']})});"
    if hid == "pinLabel":
        return f"M.pinLabel({js({'text': txt('text', n=30), 'y': int(hu.get('y', 380)), 'at': at, 'dur': d, 'color': mg['nen']})});"
    if hid == "featureCarousel":
        items = ds_chu(hu.get("items"), f"{w} items", 4)
        if len(items) < 2:
            raise Loi(f"{w}: items cần 2-4 tính năng")
        return f"M.featureCarousel({js({'items': items, 'imgs': [''] * len(items), 'at': at, 'dur': d, 'accent': mg['accent']})});"
    if hid == "badge":
        return f"M.badge({js({'text': txt('text', n=14), 'at': at, 'dur': d, 'color': mg['nen']})});"
    if hid == "checklist":
        items = ds_chu(hu.get("items"), f"{w} items", 4)
        if len(items) < 2:
            raise Loi(f"{w}: items cần 2-4 điểm")
        return f"M.checklist({js({'items': items, 'at': at, 'dur': d})});"
    if hid == "sparkle":
        return f"M.sparkle({js({'at': at, 'dur': d, 'n': 18, 'color': mg['accent']})});"
    if hid == "snow":
        return f"M.snow({js({'at': at, 'dur': d})});"
    raise Loi(f"{w}: không biết hiệu ứng này")


# ---------------------------------------------------------------- nhanh (auto plan)
def cmd_nhanh(a):
    clips = [tim_clip(c) for c in a.clip]
    infos = [thong_tin(c) for c in clips]
    doan = []
    target = max(8.0, min(float(a.dai), 45.0))
    per = target / max(1, len(clips))
    trans = ["vong-tron", "quet", "che-mau", "anh-sang", "rem", "zoom-xuyen", "khoi", "mo-nhoe"]
    rnd = random.Random(",".join(c.name for c in clips))
    rnd.shuffle(trans)
    loi_ich = [x.strip() for x in (a.loi_ich or "").split("|") if x.strip()]
    for ci, (c, tt) in enumerate(zip(clips, infos)):
        canh = cat_canh(c, tt["dur"])
        use = min(per, tt["dur"])
        n = 2 if use >= 4.5 else 1
        starts = []
        for k in range(n):
            st = canh[min(len(canh) - 1, k)] if len(canh) > k else k * use / n
            starts.append(min(st + 0.2, max(0, tt["dur"] - use / n - 0.05)))
        for k, st in enumerate(starts):
            d = {"clip": str(c), "tu": round(st, 2), "den": round(min(tt["dur"], st + use / n), 2),
                 "zoom": ["vao", "dam", "dung", "ra"][(ci + k) % 4]}
            if doan and k == 0:
                d["chuyen"] = trans[ci % len(trans)]
            doan.append(d)
    if a.chu:
        texts = [x.strip() for x in a.chu.split("|") if x.strip()]
        for d, t_ in zip(doan[1:], texts):
            d["chu"] = t_
    if a.san_pham and len(doan) >= 2:
        doan[1]["hieu_ung"] = {"so": 7, "text": a.san_pham}
    if len(loi_ich) >= 2 and len(doan) >= 3:
        doan[-1]["hieu_ung"] = {"so": 12, "items": loi_ich[:4]}
    kh = {"ten": ten_an_toan(a.ten or Path(clips[0]).stem), "tieu_de": [x.strip() for x in a.tieu_de.split("|") if x.strip()][:2],
          "doan": doan, "theo_doi": a.theo_doi or "Theo dõi để xem thêm"}
    if a.ket:
        kh["ket"] = 1
        kh["ket_chu"] = [x.strip() for x in a.ket.split("|") if x.strip()][:3]
    yc = LAM / "yeu-cau.md"
    if yc.exists():
        kh["yeu_cau_rieng"] = []
    (LAM / "ke-hoach").mkdir(parents=True, exist_ok=True)
    kf = LAM / "ke-hoach" / f"{kh['ten']}.json"
    kf.write_text(json.dumps(kh, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Kế hoạch tự động: {kf}")
    return dung(kh, kf.parent)


# ---------------------------------------------------------------- kiem-tra (QC)
def tim_ket_qua(path):
    """ket-qua.json của một bản nháp: file nằm cạnh nó trước (cả bản nháp trong thư mục tạm), rồi bản nháp đã thay."""
    path = Path(path)
    return next((c for c in (path.parent / "ket-qua.json", LAM / "_dung" / path.stem / "ket-qua.json") if c.exists()), None)


def kiem_tra(path, kq_path=None):
    path = Path(path)
    if kq_path is None:
        kq_path = tim_ket_qua(path)
    kq = json.loads(Path(kq_path).read_text(encoding="utf-8")) if kq_path else None
    out = json.loads(chay([ffprobe(), "-v", "error", "-show_entries",
                           "format=duration:stream=codec_type,width,height,avg_frame_rate", "-of", "json", str(path)], "kiểm"))
    v = next((s for s in out["streams"] if s["codec_type"] == "video"), {})
    au = [s for s in out["streams"] if s["codec_type"] == "audio"]
    dur = float(out["format"]["duration"])
    num, den = (v.get("avg_frame_rate") or "0/1").split("/")
    fps = float(num) / float(den or 1)
    o = chay([ffmpeg(), "-hide_banner", "-nostats", "-i", str(path), "-af", "loudnorm=I=-14:TP=-1.5:print_format=json",
              "-f", "null", "-"], "đo độ to") if au else ""
    lu = json.loads(o[o.rfind("{"):o.rfind("}") + 1]) if au else {}
    rows = [("khung dọc 1080x1920", v.get("width") == W and v.get("height") == H, f"{v.get('width')}x{v.get('height')}"),
            ("30 hình/giây", abs(fps - FPS) < 0.5, F(fps, 2)),
            ("độ dài 6-90 giây", 6 <= dur <= 90, F(dur, 1) + " giây"),
            ("có tiếng", bool(au), "có" if au else "không"),
            ("độ to -16..-12 LUFS", bool(lu) and -16 <= float(lu.get("input_i", -99)) <= -12, lu.get("input_i", "-") + " LUFS" if lu else "-"),
            ("đỉnh tiếng ≤ -1 dBTP", bool(lu) and float(lu.get("input_tp", 9)) <= -0.9, lu.get("input_tp", "-") + " dBTP" if lu else "-")]
    if kq:
        names = [h["loai"] for h in kq["hieu_ung"]]
        so_bat = len([n for n in names if not n.startswith("diem-nhan:")])
        rows += [("có ảnh bìa thiết kế", "bia" in names, "có" if "bia" in names else "không"),
                 ("mở đầu hiện dần", any(n.startswith("mo-dau:") for n in names), next((n for n in names if n.startswith("mo-dau:")), "không")),
                 ("kết có lời mời theo dõi", any(n.startswith("ket:") for n in names), next((n for n in names if n.startswith("ket:")), "không")),
                 ("có chữ trên clip (phụ đề hoặc chữ hiệu ứng)", kq["so_the_phu_de"] > 0 or any(n.startswith("hieu-ung:") for n in names), f"{kq['so_the_phu_de']} thẻ phụ đề"),
                 ("đủ hiệu ứng (ít nhất 6)", kq["so_hieu_ung"] >= 6, f"{kq['so_hieu_ung']} hiệu ứng ({so_bat} không kể điểm nhấn)"),
                 ("có tiếng động", len(kq["tieng_dong"]) >= 3, f"{len(kq['tieng_dong'])} tiếng")]
        th = path.with_name(path.stem + "-thumbnail.jpg")
        rows.append(("có file ảnh bìa riêng", th.exists(), th.name))
    ok = all(r[1] for r in rows)
    for name, good, val in rows:
        print(f"  {'DAT' if good else 'CHUA DAT'}: {name} — {val}")
    print("DAT HET" if ok else "CHUA DAT")
    return ok


def cmd_kiem_tra(a):
    return 0 if kiem_tra(a.clip, a.ket_qua) else 2


# ---------------------------------------------------------------- bang (numbered board)
def cmd_bang(a):
    sys.path.insert(0, str(GOC / "tools"))
    import importlib
    tb = importlib.import_module("tao_bang")
    D = LAM / "_bang"
    if D.exists():
        shutil.rmtree(D)
    D.mkdir(parents=True)
    doc, timeline, total = tb.page()
    a_ = chep_thu_vien(D, "BeVietnamPro-Black.ttf")
    # plate: the sample clips one after another, looped to the board's length
    mau = sorted((GOC / "mau").glob("*.mp4"))
    mau = [m for m in mau if not m.name.startswith("BANG")]
    if not mau:
        raise Loi("Không có clip mẫu trong mau/")
    lst = D / "mau.txt"
    lst.write_text("".join(f"file {concat_ten(m)}\n" for m in mau), encoding="utf-8")
    ff(["-stream_loop", "-1", "-f", "concat", "-safe", "0", "-i", str(lst), "-t", F(total + 0.5), "-an", "-vf",
        f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p", "-c:v", "libx264",
        "-preset", "veryfast", "-crf", "20", "-g", "15", str(a_ / "video" / "plate.mp4")], "nền bảng")
    ff(["-ss", "1", "-t", "3", "-i", str(mau[-1]), "-an", "-vf",
        f"fps={FPS},scale=400:520:force_original_aspect_ratio=increase,crop=400:520", "-c:v", "libx264", "-preset",
        "veryfast", "-crf", "20", str(a_ / "video" / "pip.mp4")], "khung nhỏ")
    (D / "index.html").write_text(doc, encoding="utf-8")
    (D / "bang.json").write_text(json.dumps({"tong": total, "muc": timeline}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"- vẽ bảng hiệu ứng ({len(timeline)} mục, {F(total, 1)} giây; vài phút)")
    ve(D, D / "ve.mp4", "vẽ bảng hiệu ứng")
    out = Path(a.ra) if a.ra else GOC / "mau" / "BANG-HIEU-UNG.mp4"
    nhac = AM / json.loads((AM / "danh-sach.json").read_text(encoding="utf-8"))["nhac_nen"][0]["file"]
    ff(["-i", str(D / "ve.mp4"), "-stream_loop", "-1", "-i", str(nhac), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
        "-preset", "slow", "-crf", "31", "-af", f"aformat=channel_layouts=stereo,loudnorm=I=-20:TP=-2,afade=t=out:st={F(total - 1.5, 2)}:d=1.5,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo",
        "-t", F(total), "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-map_metadata", "-1", str(out)], "nhạc bảng")
    k = D / "k"
    k.mkdir()
    for i, m in enumerate(timeline):
        ff(["-ss", F(m["tu"] + m["dai"] * 0.6, 2), "-i", str(out), "-frames:v", "1", "-vf", "scale=270:-2", str(k / f"k{i:02d}.jpg")], "khung")
    ff(["-framerate", "1", "-i", str(k / "k%02d.jpg"), "-vf", "tile=8x5:padding=6:color=white", "-frames:v", "1", "-q:v", "3",
        str(out.with_suffix(".jpg"))], "bảng ảnh")
    print(f"XONG: {out} + {out.with_suffix('.jpg').name}")
    return 0


# ---------------------------------------------------------------- hoc (measure a sample clip)
def cmd_hoc(a):
    ten = ten_an_toan(a.ten, "")
    if not ten:
        raise Loi("--ten cần chữ cái/số, ví dụ --ten kieu-bep-nuong")
    d = LAM / "cach-lam"
    d.mkdir(parents=True, exist_ok=True)
    src = a.nguon
    if re.match(r"^https?://", src):
        yd = tim("yt-dlp", "REELS_YTDLP")
        if not yd:
            raise Loi("Cần yt-dlp để tải clip từ link. Cài: " + lenh_cai()["yt-dlp"] + " — hoặc tải clip về máy rồi đưa đường dẫn file.")
        out = d / f"{ten}.mau.mp4"
        r = subprocess.run([yd, "--no-playlist", "-f", "mp4/bv*+ba/b", "--merge-output-format", "mp4", "-o", str(out), src],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0 or not out.exists():
            raise Loi("Không tải được clip (link riêng tư hoặc bắt đăng nhập?). Tải clip về máy rồi đưa đường dẫn file.\n"
                      + "\n".join((r.stderr or "").splitlines()[-4:]))
        src = out
    p = tim_clip(str(src))
    tt = thong_tin(p)
    canh = cat_canh(p, tt["dur"])
    shots = [round(b - a_, 2) for a_, b in zip(canh, canh[1:] + [tt["dur"]])]
    anh_canh(p, canh, d / f"{ten}.anh.jpg", toi_da=16)
    lu = {}
    if tt["co_tieng"]:
        o = chay([ffmpeg(), "-hide_banner", "-nostats", "-i", str(p), "-af", "loudnorm=print_format=json", "-f", "null", "-"], "đo tiếng")
        lu = json.loads(o[o.rfind("{"):o.rfind("}") + 1])
    do = {"nguon": a.nguon, "dai": round(tt["dur"], 2), "khung": f"{tt['w']}x{tt['h']}", "so_canh": len(canh),
          "giay_cat": canh, "do_dai_canh": shots, "canh_trung_binh": round(sum(shots) / len(shots), 2),
          "canh_dau": shots[0] if shots else None, "do_to_lufs": lu.get("input_i"), "co_tieng": tt["co_tieng"]}
    (d / f"{ten}.do.json").write_text(json.dumps(do, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Đã đo: {d / (ten + '.do.json')} + {ten}.anh.jpg ({len(canh)} cảnh, trung bình {do['canh_trung_binh']} giây/cảnh)")
    print(f"Bước tiếp (AI làm): xem ảnh, đọc số đo, viết {d / (ten + '.md')} theo skill hoc-cach-lam.")
    return 0


# ---------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(prog="reels.py", description="Dựng reels 9:16 từ clip thô. Xem README.md")
    sp = ap.add_subparsers(dest="lenh", required=True)
    sp.add_parser("kiem").set_defaults(fn=cmd_kiem)
    sp.add_parser("cai").set_defaults(fn=cmd_cai)
    p = sp.add_parser("doc")
    p.add_argument("clip", nargs="+")
    p.add_argument("--ngon-ngu", default="vi")
    p.add_argument("--khong-nghe", action="store_true", help="bỏ qua nhận lời nói")
    p.set_defaults(fn=cmd_doc)
    p = sp.add_parser("dung")
    p.add_argument("ke_hoach")
    p.add_argument("--khong-kiem", action="store_true")
    p.set_defaults(fn=cmd_dung)
    p = sp.add_parser("nhanh")
    p.add_argument("clip", nargs="+")
    p.add_argument("--tieu-de", default="Xem ngay|có gì mới")
    p.add_argument("--ten")
    p.add_argument("--ket", help="kết số 1: 'Tên cửa hàng|Địa chỉ'")
    p.add_argument("--theo-doi")
    p.add_argument("--chu", help="chữ trên từng cảnh, ngăn bằng |")
    p.add_argument("--san-pham", help="tên sản phẩm (hiệu ứng số 7)")
    p.add_argument("--loi-ich", help="2-4 lợi ích ngăn bằng | (hiệu ứng số 12)")
    p.add_argument("--dai", default=20, type=float, help="độ dài mong muốn, giây (8-45)")
    p.set_defaults(fn=cmd_nhanh)
    p = sp.add_parser("kiem-tra")
    p.add_argument("clip")
    p.add_argument("--ket-qua")
    p.set_defaults(fn=cmd_kiem_tra)
    sp.add_parser("menu").set_defaults(fn=cmd_menu)
    p = sp.add_parser("bang")
    p.add_argument("--ra")
    p.set_defaults(fn=cmd_bang)
    p = sp.add_parser("hoc")
    p.add_argument("nguon")
    p.add_argument("--ten", required=True)
    p.set_defaults(fn=cmd_hoc)
    a = ap.parse_args(argv)
    try:
        return a.fn(a) or 0
    except Loi as e:
        print("LOI: " + str(e), file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
