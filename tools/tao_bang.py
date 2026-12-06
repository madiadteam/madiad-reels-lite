#!/usr/bin/env python3
"""Trang Hyperframes của clip mẫu đánh số mọi hiệu ứng (reels.py bang gọi file này).

Mỗi mục của hieu-ung/menu-hieu-ung.json chạy một lần, đúng thứ tự trong bảng, trên clip mẫu của bộ, có dải
ghi số + tên ở dưới: «MỞ ĐẦU SỐ 2 · Màn tách đôi…». Số chỉ lấy từ file bảng, nên clip, skill và tài liệu không lệch nhau.
"""
import html
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CM = HERE.parent
MENU = json.loads((CM / "hieu-ung/menu-hieu-ung.json").read_text(encoding="utf-8"))
STYLE_DIR = CM / "phong-chu"

# demo words: the sample footage shows a glass food box and a rice cooker (mau/*.mp4)
DEMO = {
    "giant": ("O.giant", lambda at, d: f'O.giant("CHÍN ĐỀU", {js(dict(at=at, dur=d, y=700))});'),
    "title": ("O.title", lambda at, d: f"O.title({js(dict(kicker='PHẦN 2', title='Cách dùng', at=at, dur=d, y=600))});"),
    "list": ("O.list", lambda at, d: f"O.list({js(dict(items=['Chín đều', 'Giữ ấm', 'Dễ rửa'], head='ƯU ĐIỂM', at=at, dur=d, active=[at, at + 0.5, at + 1.0], x=560, y=360))});"),
    "rackFocus": ("F.rackFocus", lambda at, d: f"F.rackFocus({js(dict(kicker='ƯU ĐIỂM', title='Cơm dẻo, chín đều', text='', at=at, dur=d, y=560, blur=5))});"),
    "paperTear": ("F.paperTear", lambda at, d: f"F.paperTear({js(dict(kicker='Ý MỚI', word='giữ ấm', at=at, dur=d))});"),
    "bladeSlice": ("F.bladeSlice", lambda at, d: f"F.bladeSlice({js(dict(at=at, dur=d))});"),
    "productTitle": ("M.productTitle", lambda at, d: f"M.productTitle({js(dict(text='Nồi cơm điện', sub='nắp gài, chín đều', y=1000, at=at, dur=d))});"),
    "callout": ("M.callout", lambda at, d: f"M.callout({js(dict(text='Lòng nồi chống dính', x=560, y=980, at=at, dur=d))});"),
    "pinLabel": ("M.pinLabel", lambda at, d: f"M.pinLabel({js(dict(text='Lòng nồi dày', y=380, at=at, dur=d))});"),
    "featureCarousel": ("M.featureCarousel", lambda at, d: f"M.featureCarousel({js(dict(items=['Nấu cơm', 'Hấp', 'Giữ ấm'], imgs=['', '', ''], at=at, dur=d))});"),
    "badge": ("M.badge", lambda at, d: f"M.badge({js(dict(text='Mới về', at=at, dur=d))});"),
    "checklist": ("M.checklist", lambda at, d: f"M.checklist({js(dict(items=['Chín đều', 'Giữ ấm', 'Dễ rửa'], at=at, dur=d))});"),
    "sparkle": ("M.sparkle", lambda at, d: f"M.sparkle({js(dict(at=at, dur=d))});"),
    "snow": ("M.snow", lambda at, d: f"M.snow({js(dict(at=at, dur=d))});"),
    "chen": ("M.pip", lambda at, d: f"M.pip({js({'el': 'pip1', 'at': at, 'dur': d, 'side': 'right'})});"),
    "shine": ("M.shine", lambda at, d: f"M.shine({js(dict(at=at, dur=d))});"),
    "confetti": ("M.confetti", lambda at, d: f"M.confetti({js(dict(at=at, dur=d))});"),
    "rays": ("M.rays", lambda at, d: f"M.rays({js(dict(at=at, dur=d))});"),
    "outroCard": ("M.outroCard", lambda at, d: f"{{ const oc = M.outroCard({js(dict(lines=['Cửa Hàng Của Bạn', 'Địa chỉ cửa hàng'], at=at, dur=d))}); tl.set(oc, {{autoAlpha: 0}}, {r3(at + d)}); }}"),
    "outroFollow": ("M.outroFollow", lambda at, d: f"M.outroFollow({js(dict(text='Theo dõi', at=at, dur=d))});"),
}
# seconds each item stays on screen; the library minimums (fx-ui MIN_DUR) are respected
DUR = {"mo-dau": 2.5, "chu": 1.3, "chuyen-canh": 1.0, "diem-nhan": 1.0, "ket": 2.4, "bia": 1.2}
DUR_FX = {"giant": 1.4, "title": 1.6, "list": 2.0, "rackFocus": 1.6, "paperTear": 2.3, "bladeSlice": 1.6,
          "productTitle": 1.7, "callout": 1.8, "pinLabel": 1.7, "featureCarousel": 2.4, "badge": 1.4,
          "checklist": 2.2, "sparkle": 1.4, "chen": 1.8, "snow": 2.0}
FX_MIN = {"paperTear": 2.0, "bladeSlice": 1.3, "rackFocus": 1.2}
TRANS = {"che-mau": "cover", "khoi": "blocks", "mo-nhoe": "blur", "zoom-xuyen": "zoomThrough", "anh-sang": "lightLeak",
         "quet": "whip", "vong-tron": "iris", "rem": "curtain"}
INTRO_TEXT = {"introReveal": (["Hộp thủy tinh", "kín hơi"], "Giữ đồ tươi lâu", "Mới về"),
              "introSplit": (["Nồi cơm điện", "nắp gài"], "Cơm chín đều", "Mới về"),
              "introBox": (["Review", "nồi cơm"], "Dùng thử tại cửa hàng", "Review"),
              "introType": (["Bữa cơm", "ngày mưa"], "cơm nhà là ngon nhất", "")}
FONT_FILE = {"Be Vietnam Pro": "BeVietnamPro-Black.ttf", "Be Vietnam Pro ExtraBold": "BeVietnamPro-ExtraBold.ttf",
             "Paytone One": "PaytoneOne-Regular.ttf", "Chakra Petch": "ChakraPetch-Bold.ttf", "Anton": "Anton-Regular.ttf",
             "Patrick Hand": "PatrickHand-Regular.ttf"}


def js(o):
    return json.dumps(o, ensure_ascii=False).replace("</", "<\\/")


def r3(x):
    return round(x + 1e-9, 3)


def build():
    t = 0.0
    calls, labels, styles, faces, timeline = [], [], [], set(), []
    for g in MENU["nhom"]:
        for item in g["muc"]:
            so, iid, ten = item["so"], item["id"], item["ten"]
            gid = g["id"]
            d = DUR_FX[iid] if gid == "hieu-ung" else DUR[gid]
            at = r3(t + 0.15)
            if gid == "bia":
                calls.append(f"M.thumbCard({js(dict(lines=['Hộp thủy tinh', 'kín hơi?'], kicker='Mới về', at=r3(t), dur=d))});")
            elif gid == "mo-dau":
                lines, sub, kicker = INTRO_TEXT[iid]
                o = dict(lines=lines, sub=sub, at=at, dur=d - 0.2)
                if kicker:
                    o["kicker"] = kicker
                calls.append(f"M.{iid}({js(o)});")
            elif gid == "chu":
                st = json.loads((STYLE_DIR / f"{iid}.json").read_text(encoding="utf-8"))
                styles.append((f"cs{so}", st, r3(t + 0.1), d - 0.15))
                faces.add(st["chu"]["font"])
            elif gid == "chuyen-canh":
                at = r3(t + 0.3)
                calls.append(f"M.{TRANS[iid]}({js(dict(at=at))});")
            elif gid in ("hieu-ung", "diem-nhan", "ket"):
                # fx-ui.js THROWS under its MIN_DUR and the whole page then shows nothing animated
                calls.append(DEMO[iid][1](at, r3(max(d - 0.25, FX_MIN.get(iid, 0)))))
            else:
                raise SystemExit("unknown group " + gid)
            labels.append((r3(t), d, g["ten"].upper(), so, ten, len(g["muc"]) > 1))
            timeline.append({"nhom": gid, "so": so, "id": iid, "ten": ten, "tu": r3(t), "dai": d})
            t += d
    total = r3(t + 0.3)
    return calls, labels, styles, faces, timeline, total


def caption_html(cid, st):
    c, n = st["chu"], st["nhan"]
    words = ["Giữ", "đồ", "tươi", "lâu", "hơn"]
    key = {"lâu", "hơn"}
    out = []
    for w in words:
        w2 = w.upper() if c.get("in_hoa") else w
        if w in key:
            k = n["kieu"]
            s = f"font-size:{n['co']}px;color:#{n['mau']};"
            if k == "nen-mau":
                s += f"background:#{n['mau_vien']};padding:0 14px;border-radius:12px;-webkit-text-stroke:0;"
            elif k == "gach-chan":
                s += f"text-decoration:underline;text-decoration-color:#{n['mau']};text-decoration-thickness:10px;text-underline-offset:14px;"
                s += f"color:#{c['mau']};-webkit-text-stroke:{n['vien']}px #{n['mau_vien']};"
            else:
                s += f"-webkit-text-stroke:{n['vien']}px #{n['mau_vien']};"
            out.append(f'<span class="w" style="{s}">{html.escape(w2)}</span>')
        else:
            out.append(f'<span class="w">{html.escape(w2)}</span>')
    fam = c["font"].replace(" ", "")
    s = (f"font-family:'{fam}';font-size:{c['co']}px;color:#{c['mau']};-webkit-text-stroke:{c['vien']}px #{c['mau_vien']};"
         f"font-weight:{900 if c.get('dam') else 400};")
    return f'<div id="{cid}" class="cap" style="{s}">{" ".join(out)}</div>'


def caption_anim(cid, st, at, d):
    e = st["hieu_ung"]
    sel = f'"#{cid}"'
    words = f'"#{cid} .w"'
    show = f"tl.set({sel}, {{autoAlpha: 1}}, {at}); tl.set({sel}, {{autoAlpha: 0}}, {r3(at + d)});"
    if e == "pop":
        a = f"tl.fromTo({words}, {{scale: 0.4, autoAlpha: 0}}, {{scale: 1, autoAlpha: 1, duration: 0.22, stagger: 0.06, ease: 'back.out(2.5)', immediateRender: false}}, {at});"
    elif e == "nay":
        a = f"tl.fromTo({words}, {{y: -60, autoAlpha: 0}}, {{y: 0, autoAlpha: 1, duration: 0.35, stagger: 0.06, ease: 'bounce.out', immediateRender: false}}, {at});"
    elif e == "truot-len":
        a = f"tl.fromTo({words}, {{y: 80, autoAlpha: 0}}, {{y: 0, autoAlpha: 1, duration: 0.25, stagger: 0.05, ease: 'power3.out', immediateRender: false}}, {at});"
    elif e == "go-chu":
        a = f"tl.fromTo({words}, {{autoAlpha: 0}}, {{autoAlpha: 1, duration: 0.01, stagger: 0.14, immediateRender: false}}, {at});"
    else:  # mo-dan
        a = f"tl.fromTo({words}, {{autoAlpha: 0}}, {{autoAlpha: 1, duration: 0.4, stagger: 0.08, ease: 'sine.out', immediateRender: false}}, {at});"
    return f"gsap.set({sel}, {{autoAlpha: 0}}); gsap.set({words}, {{autoAlpha: 0}}); {show} {a}"


def page():
    calls, labels, styles, faces, timeline, total = build()
    font_css = "".join(
        f"@font-face {{ font-family: '{f.replace(' ', '')}'; src: url('assets/font/{FONT_FILE[f]}'); }}\n" for f in sorted(faces))
    caps = "\n".join(caption_html(cid, st) for cid, st, _, _ in styles)
    cap_js = "\n".join(caption_anim(cid, st, at, d) for cid, st, at, d in styles)
    lab_html, lab_js = [], []
    for i, (at, d, grp, so, ten, numbered) in enumerate(labels):
        num = f'<div class="n">{so}</div>' if numbered else ""
        nh = f"{grp} SỐ {so}" if numbered else grp
        top = ' style="top:150px"' if grp == "KẾT" else ""
        lab_html.append(f'<div id="lb{i}" class="lb"{top}>{num}<div class="tx"><div class="g">{html.escape(nh)}</div>'
                        f'<div class="t">{html.escape(ten)}</div></div></div>')
        lab_js.append(f'gsap.set("#lb{i}", {{autoAlpha: 0}}); tl.set("#lb{i}", {{autoAlpha: 1}}, {at}); '
                      f'tl.fromTo("#lb{i}", {{y: 40}}, {{y: 0, duration: 0.2, ease: "power2.out", immediateRender: false}}, {at}); '
                      f'tl.set("#lb{i}", {{autoAlpha: 0}}, {r3(at + d - 0.02)});')
    pip = [x for x in timeline if x["id"] == "chen"][0]
    pip_at, pip_d = r3(pip["tu"] + 0.15), r3(pip["dai"] - 0.25)
    D = total
    doc = f"""<!DOCTYPE html>
<html lang="vi" data-resolution="portrait">
<head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<meta http-equiv="Content-Security-Policy" content="default-src 'self' data: blob:; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' data: blob:; font-src 'self' data:" />
<link rel="stylesheet" href="assets/fonts/fonts.css" /><link rel="stylesheet" href="assets/overlays.css" /><link rel="stylesheet" href="assets/fx-ui.css" /><link rel="stylesheet" href="assets/mg.css" />
<script src="assets/vendor/gsap.min.js"></script><script src="assets/overlays.js"></script><script src="assets/fx-ui.js"></script><script src="assets/mg.js"></script>
<style>{font_css}@font-face {{ font-family: "PCTieuDe"; src: url("assets/font/BeVietnamPro-Black.ttf"); }} :root {{ --mg-font: "PCTieuDe"; }}</style>
<style>* {{ margin: 0; padding: 0; box-sizing: border-box; }} html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; font-family: "Be Vietnam Pro", sans-serif; }}
video {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
#stage, #top, #ov, #mgl, #lab {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }} #stage {{ overflow: hidden; }}
.cap {{ position: absolute; left: 60px; right: 60px; top: 980px; text-align: center; line-height: 1.25; paint-order: stroke fill; }}
.cap .w {{ display: inline-block; paint-order: stroke fill; }}
.lb {{ position: absolute; left: 60px; right: 60px; top: 1440px; height: 170px; display: flex; align-items: center; gap: 28px; background: rgba(10,10,14,0.82); border-radius: 28px; padding: 0 34px; }}
.lb .n {{ flex: 0 0 auto; width: 128px; height: 128px; border-radius: 64px; background: #ffd400; color: #16181d; font: 900 82px/128px "Be Vietnam Pro", sans-serif; text-align: center; }}
.lb .g {{ color: #ffd400; font: 800 40px/1.1 "Be Vietnam Pro", sans-serif; letter-spacing: 1px; }}
.lb .t {{ color: #fff; font: 700 44px/1.2 "Be Vietnam Pro", sans-serif; margin-top: 8px; }}
.mg-pip video {{ position: absolute; inset: 0; width: 100%; height: 100%; }}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
<div id="stage" style="position:absolute;inset:0">
<video id="plate" class="clip" muted playsinline src="assets/video/plate.mp4" data-start="0" data-duration="{D}" data-media-start="0" data-track-index="2"></video>
</div>
<div id="top" class="clip" data-start="0" data-duration="{D}" data-track-index="5"><div id="ov"></div></div>
<div id="pip1" class="mg-pip"><video id="pipv1" class="clip" muted playsinline src="assets/video/pip.mp4" data-start="{pip_at}" data-duration="{pip_d}" data-media-start="0" data-track-index="7"></video></div>
<div id="mgtop" class="clip" data-start="0" data-duration="{D}" data-track-index="6"><div id="mgl"></div></div>
<div id="labtop" class="clip" data-start="0" data-duration="{D}" data-track-index="8"><div id="lab">
{caps}
{chr(10).join(lab_html)}
</div></div></div>
<script>
const tl = gsap.timeline({{ paused: true }});
const O = Overlays(document.getElementById("ov"), tl);
const F = FxUI(document.getElementById("ov"), tl, {{ thumbs: [], tiles: [] }});
const M = MG({{ layer: document.getElementById("mgl"), stage: document.getElementById("stage") }}, tl);
{chr(10).join(calls)}
{cap_js}
{chr(10).join(lab_js)}
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;
</script></body></html>
"""
    return doc, timeline, total


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    doc, timeline, total = page()
    (out / "index.html").write_text(doc, encoding="utf-8")
    (out / "hyperframes.json").write_text('{ "paths": { "assets": "assets" } }\n', encoding="utf-8")
    (out / "bang.json").write_text(json.dumps({"tong": total, "muc": timeline}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(timeline)} items, {total} s -> {out / 'index.html'}")


if __name__ == "__main__":
    main()
