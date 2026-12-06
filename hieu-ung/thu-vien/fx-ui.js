/* fx-ui.js — 20 speaker overlays (+1 variant) for person-speaking 9:16 clips, 1080x1920, Vietnamese-safe, seek-safe.
Companion of overlays.js (giant / comment / prompt / voice / title / list). Written from scratch, no third-party code. Conventions copied from overlays.js: every element is created up front and
hidden, every motion is a tween on the timeline you pass in at `at`, hidden again at `at + dur`, one span per character
(NFC) for typing, safe area y 100..1620, fonts are the clip's own local files (Be Vietnam Pro, Space Mono, Playfair
Display, Caveat — see the demo's fetch_fonts.py), never a CDN.

  (a stylesheet link to assets/fx-ui.css and a script tag for assets/fx-ui.js after overlays.js; no closing script tag may appear in
   this file — the Hyperframes bundler inlines it)
  const F = FxUI(document.getElementById("ov"), tl, { stage, plate, plate2, under, thumbs, tiles });
  F.kineticHook({ words: ["TỰ ĐỘNG", "HÓA"], at: 1 });  ...  see fx-catalog/ui.json for every signature.

The CTX (3rd argument, all optional, default to the elements with these ids):
  stage  (#stage)  a div that wraps the plate video(s); effects that move the footage (rackFocus, videoCard, layerExplode,
                   filmLook) tween it. Put the plate(s) inside it, nothing else.
  plate  (#plate)  the footage video element.   plate2 (#plate2) a SECOND video element, a byte copy of the same file (lint flags two videos with one src), with identical data-start /
                   data-media-start, used by bladeSlice (second half) and gradeSlider (graded copy). Hidden until used.
  under  (#under)  a layer BEHIND the stage (created before the stage if missing): backdrops for tears, cards, 3D.
  thumbs [urls]    portrait stills (storyboardDeck, reelFeed, fileDrop).   tiles [urls] 8-frame sprite strips 428x300
                   per frame, stepped by background-position (playingGrid).
Moving the footage uses fromTo with explicit start AND end values only, so every state is a function of time; an effect
leaves stage/plate/plate2 exactly as it found them. Never call two effects that touch the stage at overlapping times.
Every call returns its root element (or an array for multi-root effects). Positions are px in the 1080x1920 frame. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  let uid = 0;
  const el = (cls, html, tag = "div") => { const d = document.createElement(tag); if (cls) d.className = cls; if (html != null) d.innerHTML = html; return d; };
  const esc = (t) => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  const arr = (t) => Array.from(String(t).normalize("NFC"));                       // NFC: a decomposed mark must not get its own span
  const chars = (t, cls = "fxc") => arr(t).map((c) => `<span class="${cls}">${c === " " ? "&nbsp;" : esc(c)}</span>`).join("");
  const rnd = (i, s = 1) => { const x = Math.sin(i * 12.9898 + s * 78.233) * 43758.5453; return x - Math.floor(x); };
  const strip = (c) => c.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/gi, "d").toLowerCase();

  window.FxUI = function (layer, tl, ctx = {}) {
    const $ = (s) => document.querySelector(s);
    const stage = ctx.stage || $("#stage"), plate = ctx.plate || $("#plate"), plate2 = ctx.plate2 || $("#plate2");
    let under = ctx.under || $("#under");
    if (!under && stage) { under = el(""); under.id = "under"; under.style.cssText = "position:absolute;inset:0"; stage.parentNode.insertBefore(under, stage); }
    const thumbs = ctx.thumbs || [], tiles = ctx.tiles || [];
    if (plate2) gsap.set(plate2, { autoAlpha: 0 });

    const add = (n, parent = layer, ref = null) => { n.id = n.id || "fx" + uid++; n.setAttribute("data-layout-allow-overlap", ""); if (ref) parent.insertBefore(n, ref); else parent.appendChild(n); gsap.set(n, { autoAlpha: 0 }); return n; };
    const life = (n, at, dur, out = 0.22) => { out = Math.min(out, dur / 2); tl.set(n, { autoAlpha: 1 }, at); tl.to(n, { autoAlpha: 0, duration: out }, at + dur - out); };
    // shortest window each effect's own choreography fits in (r1 #2: dur 0 or negative put the fade before the show and the overlay stayed visible)
    const MIN_DUR = { kineticHook: 1.8, gravityDrop: 2.0, predictKeys: 2.6, letterDive: 1.6, layerExplode: 1.8, bladeSlice: 1.3, rackFocus: 1.2, paperTear: 2.0, storyboardDeck: 2.0, iconStrike: 1.6, fileDrop: 2.0,
      nleTimeline: 2.4, jiggleDelete: 2.4, gradeSlider: 2.0, eyedropperGrade: 2.0, filmLook: 1.2, playingGrid: 1.6, reelFeed: 2.2, videoCard: 1.6, commentCTA: 2.4, commentDrop2: 1.4 };
    const bad = (name, msg) => { throw new Error(`FxUI.${name}: ${msg}`); };
    const check = (name, o) => {
      if (!o || !Number.isFinite(o.at) || o.at < 0) bad(name, `at must be a finite number >= 0 (got ${o && o.at})`);
      if (o.dur !== undefined && !(Number.isFinite(o.dur) && o.dur >= MIN_DUR[name])) bad(name, `dur must be a finite number >= ${MIN_DUR[name]} s (got ${o.dur})`);
    };
    const needText = (name, v, what) => { if (typeof v !== "string" || !v.trim()) bad(name, `${what} must be a non-empty string`); };
    // type spans one by one; a caret rides on the last visible char (seek-safe: opacity only)
    const typeSpans = (spans, t0, per, caretCls = "fx-caret") => {
      gsap.set(spans, { opacity: 0 });
      spans.forEach((s, i) => {
        const c = el(caretCls, null, "i"); s.appendChild(c); gsap.set(c, { opacity: 0 });
        const t = t0 + i * per;
        tl.set(s, { opacity: 1 }, t);
        tl.set(c, { opacity: 1 }, t);
        if (i < spans.length - 1) tl.set(c, { opacity: 0 }, t0 + (i + 1) * per);
      });
    };
    const Y = (n, y) => { n.style.top = y + "px"; return n; };

    const api = {
      /* 1 ─ two big words slam in stacked, a split runs through the letters, they settle */
      kineticHook({ words = ["LÀM", "NHANH"], at, dur = 2.2, y = 110, x = 0, w = 1080, safeTop = 380, color = "#fff", accent = "#ffc928", size = 0 }) {
        if (!Array.isArray(words) || !words.length || words.some((x) => typeof x !== "string" || !x.trim())) bad("kineticHook", "words must be a non-empty array of non-empty strings");
        const n = Y(add(el("fx-kh")), y); n.style.left = x + "px"; n.style.width = w + "px"; const boxW = w;
        words.forEach((w, i) => {
          const len = arr(w).length, fs = size || Math.min(220, Math.floor((boxW - 40) / (len * 0.8)), Math.floor((safeTop - y) / (1.14 * words.length)));   // the stack must end above the head (safeTop)
          const row = el("fx-kh-w", `<span class="fx-kh-a">${esc(w)}</span><span class="fx-kh-b">${esc(w)}</span><i class="fx-kh-cut"></i>`);
          row.style.fontSize = fs + "px"; row.style.color = i % 2 ? accent : color;
          n.appendChild(row); gsap.set(row, { autoAlpha: 0 });
          const a = row.querySelector(".fx-kh-a"), b = row.querySelector(".fx-kh-b"), cut = row.querySelector(".fx-kh-cut");
          gsap.set(cut, { autoAlpha: 0 });
          const t0 = at + i * 0.16, tc = at + 0.62 + i * 0.1;
          tl.set(row, { autoAlpha: 1 }, t0);
          tl.fromTo(row, { scale: 2.8, y: -70, rotation: i % 2 ? 5 : -5 }, { scale: 1, y: 0, rotation: 0, duration: 0.2, ease: "power4.in", immediateRender: false }, t0);
          tl.fromTo(row, { y: 0 }, { y: 9, duration: 0.05, yoyo: true, repeat: 3, immediateRender: false }, t0 + 0.2);
          tl.set(cut, { autoAlpha: 1 }, tc);
          tl.fromTo(a, { x: 0 }, { x: -38, duration: 0.14, ease: "power2.out", immediateRender: false }, tc);
          tl.fromTo(b, { x: 0 }, { x: 38, duration: 0.14, ease: "power2.out", immediateRender: false }, tc);
          tl.fromTo(cut, { scaleX: 0 }, { scaleX: 1, duration: 0.14, ease: "power3.out", immediateRender: false }, tc);
          tl.to(a, { x: 0, duration: 0.3, ease: "back.out(2.4)" }, tc + 0.42);
          tl.to(b, { x: 0, duration: 0.3, ease: "back.out(2.4)" }, tc + 0.42);
          tl.set(cut, { autoAlpha: 0 }, tc + 0.56);
        });
        life(n, at, dur);
        return n;
      },

      /* 2 ─ a small italic kicker, then a big serif word whose letters fall one by one and bounce */
      gravityDrop({ kicker = "trọng lực", word = "RƠI", at, dur = 2.4, y = 110, x = 0, w = 1080, safeTop = 380, color = "#f3ecd9", accent = "#ffc928" }) {
        needText("gravityDrop", word, "word");
        const len = arr(word).length, fs = Math.min(330, Math.floor((w - 40) / (len * 0.82)), Math.floor((safeTop - y - 100) / 1.12));   // kicker 90 px + word end above the head (safeTop)
        const n = Y(add(el("fx-gd", `<em class="fx-gd-k">${esc(kicker)}</em><div class="fx-gd-w" style="font-size:${fs}px;color:${color}">${chars(word)}</div><i class="fx-gd-r"></i>`)), y); n.style.left = x + "px"; n.style.width = w + "px";
        n.querySelector(".fx-gd-k").style.color = accent; n.querySelector(".fx-gd-r").style.background = accent;
        const ls = n.querySelectorAll(".fxc"), k = n.querySelector(".fx-gd-k"), r = n.querySelector(".fx-gd-r");
        gsap.set(ls, { autoAlpha: 0 }); gsap.set(k, { autoAlpha: 0 }); gsap.set(r, { scaleX: 0 });
        tl.set(n, { autoAlpha: 1 }, at);
        tl.set(k, { autoAlpha: 1 }, at);
        tl.fromTo(k, { y: 26 }, { y: 0, duration: 0.3, ease: "power3.out", immediateRender: false }, at);
        ls.forEach((l, i) => {
          const t = at + 0.5 + i * 0.13;
          tl.set(l, { autoAlpha: 1 }, t);
          tl.fromTo(l, { y: -1000 }, { y: 0, duration: 0.72, ease: "bounce.out", immediateRender: false }, t);
        });
        tl.fromTo(r, { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power2.out", immediateRender: false }, at + 0.5 + (ls.length - 1) * 0.13 + 0.45);
        tl.to(n, { autoAlpha: 0, duration: 0.22 }, at + dur - 0.22);
        return n;
      },

      /* 3 ─ phone keyboard slides up, text types into a field, the suggestion bar updates word by word */
      predictKeys({ text = "Mình muốn học AI", suggestions = [["Tôi", "Mình", "Anh"], ["muốn", "đang", "sẽ"], ["học", "làm", "biết"], ["AI", "cách", "gì"], ["nhanh", "hơn", "thế"]], at, dur = 3.4, y = 1010, sendColor = "#16a34a" }) {
        needText("predictKeys", text, "text");
        const field = Y(add(el("fx-pk-f", `<i class="fx-pk-av"></i><span class="fx-pk-t">${chars(text)}</span><span class="fx-pk-ph">Nhập tin nhắn…</span><span class="fx-pk-send">↑</span>`)), y);
        const kb = Y(add(el("fx-pk-kb")), y + 118);
        const rows = ["qwertyuiop", "asdfghjkl", "zxcvbnm"];
        const keys = {};
        let h = `<div class="fx-pk-bar">` + suggestions.map((s, i) => `<div class="fx-pk-set">${s.map((w, j) => `<b data-j="${j}">${esc(w)}</b>`).join("")}</div>`).join("") + `</div>`;
        rows.forEach((r, ri) => { h += `<div class="fx-pk-row r${ri}">` + (ri === 2 ? `<u class="fx-pk-fn">⇧</u>` : "") + arr(r).map((c) => `<u data-k="${c}">${c}</u>`).join("") + (ri === 2 ? `<u class="fx-pk-fn">⌫</u>` : "") + `</div>`; });
        h += `<div class="fx-pk-row r3"><u class="fx-pk-fn w2">123</u><u class="fx-pk-sp">dấu cách</u><u class="fx-pk-fn w2">xong</u></div>`;
        kb.innerHTML = h;
        kb.querySelectorAll("u[data-k]").forEach((u) => { keys[u.dataset.k] = u; });
        const sets = kb.querySelectorAll(".fx-pk-set"); gsap.set(sets, { autoAlpha: 0 });
        const words = text.split(" "), sp = field.querySelectorAll(".fxc"), send = field.querySelector(".fx-pk-send"), ph = field.querySelector(".fx-pk-ph");
        tl.fromTo(kb, { y: 600 }, { y: 0, duration: 0.4, ease: "power3.out", immediateRender: false }, at);
        tl.set(field, { autoAlpha: 1 }, at); tl.set(kb, { autoAlpha: 1 }, at);
        tl.fromTo(field, { y: 40 }, { y: 0, duration: 0.3, ease: "power3.out", immediateRender: false }, at);
        gsap.set(sp, { opacity: 0 });
        const per = 0.12;
        let t = at + 0.55, idx = 0;
        tl.set(sets[0], { autoAlpha: 1 }, at + 0.3);
        tl.to(ph, { autoAlpha: 0, duration: 0.05 }, t - 0.06);      // gone BEFORE the first key: at t both showed for a frame ("ĐNhập tin nhắn…")
        words.forEach((w, wi) => {
          const wc = arr(w).length + (wi < words.length - 1 ? 1 : 0), tw = t;
          if (wi === 0) {                                              // first word typed key by key
            for (let c = 0; c < wc; c++) {
              const sp_ = sp[idx + c], tt = t + c * per;
              tl.set(sp_, { opacity: 1 }, tt);
              const key = keys[strip(arr(w)[c] || "")];
              if (key) tl.fromTo(key, { backgroundColor: "#ffffff", y: 0 }, { backgroundColor: "#b9bec8", y: 3, duration: 0.05, yoyo: true, repeat: 1, immediateRender: false }, tt);
            }
            t += wc * per + 0.1;
          } else {                                                     // the rest tapped from the suggestion bar
            const j = suggestions[wi] ? suggestions[wi].findIndex((s) => s === w) : -1;
            const b = j >= 0 ? sets[wi].querySelectorAll("b")[j] : null;
            if (b) tl.fromTo(b, { backgroundColor: "rgba(0,0,0,0)" }, { backgroundColor: "#ffc928", duration: 0.08, yoyo: true, repeat: 1, immediateRender: false }, t);
            for (let c = 0; c < wc; c++) tl.set(sp[idx + c], { opacity: 1 }, t + 0.1);
            t += 0.4;
          }
          idx += wc;
          if (sets[wi + 1]) { tl.set(sets[wi], { autoAlpha: 0 }, t - 0.02); tl.set(sets[wi + 1], { autoAlpha: 1 }, t - 0.02); }
        });
        if (t + 0.3 > at + dur - 0.3) bad("predictKeys", `dur ${dur} s is too short to type "${text}" (needs ${(t + 0.3 - at + 0.3).toFixed(1)} s)`);
        tl.fromTo(send, { scale: 1, backgroundColor: "#9aa0a6" }, { scale: 1.2, backgroundColor: sendColor, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, t);
        tl.set(send, { backgroundColor: sendColor }, t + 0.25);
        tl.to(kb, { y: 600, duration: 0.3, ease: "power3.in" }, at + dur - 0.3);
        tl.to(field, { y: 40, duration: 0.25 }, at + dur - 0.28);
        tl.set(field, { autoAlpha: 0 }, at + dur); tl.set(kb, { autoAlpha: 0 }, at + dur);
        return [field, kb];
      },

      /* 4 ─ a cream card with a huge serif word; the footage shows through the letters; the camera dives into one letter */
      letterDive({ word = "đi sâu", at, dur = 2.4, y = 1010, dive = 1, bg = "#f3ecd9", ink = "#16181d" }) {
        needText("letterDive", word, "word");
        word = arr(word).join("").trim().replace(/\s+/g, " ");       // NFC + SVG whitespace collapsing, so getExtentOfChar indexes match what renders
        { const a = arr(word); let k = Math.min(Math.max(0, Math.trunc(dive) || 0), a.length - 1); for (let j = 0; j < a.length && a[k] === " "; j++) k = (k + 1) % a.length; dive = k; }   // clamp into the word, never on a space
        const len = arr(word).length, fs = Math.min(340, Math.floor(940 / (len * 0.6))), id = "fxm" + uid++;
        const svg = document.createElementNS(NS, "svg");
        svg.setAttribute("viewBox", "0 0 1080 1920"); svg.setAttribute("width", "1080"); svg.setAttribute("height", "1920"); svg.setAttribute("class", "fx-ld"); svg.setAttribute("data-layout-allow-overlap", ""); svg.setAttribute("data-layout-allow-overflow", "");
        const T = `x="540" y="${y}" text-anchor="middle" font-size="${fs}"`;
        svg.innerHTML = `<defs><mask id="${id}" maskUnits="userSpaceOnUse" x="-300" y="-300" width="1680" height="2520"><rect x="-300" y="-300" width="1680" height="2520" fill="#fff"/><text class="fx-ld-t" ${T} fill="#000">${esc(word)}</text></mask></defs>` +
          `<g class="fx-ld-g"><rect x="-300" y="-300" width="1680" height="2520" fill="${bg}" mask="url(#${id})"/><text ${T} fill="none" stroke="${ink}" stroke-width="3">${esc(word)}</text>` +
          `<text x="540" y="${y - fs * 1.2}" text-anchor="middle" class="fx-ld-k" fill="${ink}">ĐI SÂU VÀO TỪNG CHI TIẾT</text></g>`;
        layer.appendChild(svg); gsap.set(svg, { autoAlpha: 0 });
        const g = svg.querySelector(".fx-ld-g"), tx = svg.querySelector(".fx-ld-t");
        let P = null;
        const pt = () => { if (P) return P; const e = tx.getExtentOfChar(dive); P = [e.x + e.width / 2, y - fs * 0.2]; return P; };
        const proxy = { s: 1 };
        const apply = () => { const p = pt(), s = proxy.s; g.setAttribute("transform", s === 1 ? "" : `translate(${p[0]} ${p[1]}) scale(${s}) translate(${-p[0]} ${-p[1]})`); };
        tl.fromTo(svg, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.2, immediateRender: false }, at);
        tl.fromTo(g, { scale: 1.12, svgOrigin: "540 960" }, { scale: 1, svgOrigin: "540 960", duration: 0.35, ease: "power3.out", immediateRender: false }, at);
        const td = at + 0.95, dd = dur - 0.95 - 0.15;
        tl.fromTo(proxy, { s: 1 }, { s: 34, duration: dd, ease: "power3.in", onUpdate: apply, immediateRender: false }, td);
        tl.to(svg, { autoAlpha: 0, duration: 0.14 }, at + dur - 0.14);
        return svg;
      },

      /* 5 ─ the frame (footage + overlays) splits into parallel layers in 3D perspective, turns to show depth, flattens */
      layerExplode({ at, dur = 2.6, labels = ["LỚP 1 · QUAY", "LỚP 2 · KÍNH", "LỚP 3 · GIAO DIỆN", "LỚP 4 · CHỮ"], word = "tầng" }) {
        const par = layer.parentNode;
        const bg = add(el("fx-le-bg"), under);
        const glass = add(el("fx-le-pane", `<b>${esc(labels[1])}</b>`), par, layer);
        const front = add(el("fx-le-pane fx-le-front", `<b>${esc(labels[3])}</b><em>${esc(word)}</em>`), par);
        const tag = (n, txt) => { const b = el("fx-le-tag", esc(txt)); n.appendChild(b); gsap.set(b, { autoAlpha: 0 }); return b; };
        const t1 = add(el("fx-le-tag", esc(labels[0])), par, layer), t3 = add(el("fx-le-tag", esc(labels[2])), par);
        t1.style.top = "1850px"; t3.style.top = "1850px"; t3.style.left = "540px";
        const P = 1800, tIn = 0.75, tOut = 0.65, hold = dur - tIn - tOut;
        const cfg = [[stage, -240], [glass, 0], [layer, 260], [front, 520], [t1, -240], [t3, 260]];
        tl.fromTo(bg, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.25, immediateRender: false }, at);
        [glass, front, t1, t3].forEach((n) => tl.fromTo(n, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3, immediateRender: false }, at + 0.2));
        cfg.forEach(([n, z], i) => {
          const base = { rotationY: 0, rotationX: 0, scale: 1, z: 0, x: 0, y: 0, transformPerspective: P, transformOrigin: "50% 50%" };
          const open = { rotationY: -34, rotationX: 9, scale: 0.76, z, x: 40, y: 0, transformPerspective: P, transformOrigin: "50% 50%" };
          const turn = { rotationY: -22, rotationX: 5, scale: 0.78, z, x: 20, y: 0, transformPerspective: P, transformOrigin: "50% 50%" };
          tl.fromTo(n, i < 4 ? base : { ...base }, { ...open, duration: tIn, ease: "power3.inOut", immediateRender: false }, at);
          tl.fromTo(n, open, { ...turn, duration: hold, ease: "none", immediateRender: false }, at + tIn);
          tl.fromTo(n, turn, { ...base, duration: tOut, ease: "power3.inOut", immediateRender: false }, at + tIn + hold);
        });
        tl.to([glass, front, t1, t3, bg], { autoAlpha: 0, duration: 0.2 }, at + dur - 0.2);
        return [glass, front];
      },

      /* 6 ─ a thin blade streaks across diagonally; the frame splits along it, the halves slide apart, rejoin */
      bladeSlice({ at, dur = 2.0, angle = -26, shift = 36 }) {
        const th = (angle * Math.PI) / 180, yAt = (x) => 960 + (x - 540) * Math.tan(th);
        const y0 = Math.round(yAt(0)), y1 = Math.round(yAt(1080));
        const up = `polygon(0px 0px, 1080px 0px, 1080px ${y1}px, 0px ${y0}px)`, lo = `polygon(0px ${y0}px, 1080px ${y1}px, 1080px 1920px, 0px 1920px)`;
        const nx = -Math.sin(th), ny = Math.cos(th);
        const bg = add(el("fx-bs-bg"), under);
        const w = add(el("fx-bs-w"));
        w.style.transform = `rotate(${angle}deg)`;
        const b = el("fx-bs-b"); w.appendChild(b);
        const tS = at + 0.1, tOpen = tS + 0.3, hold = dur - 1.1;   // 0.1 lead + 0.3 sweep + 0.26 open + hold + 0.34 rejoin + 0.1 tail: every timing follows dur
        tl.fromTo(bg, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.1, immediateRender: false }, tS + 0.1);
        tl.set(w, { autoAlpha: 1 }, tS);
        tl.fromTo(b, { scaleX: 0, transformOrigin: "0% 50%" }, { scaleX: 1, transformOrigin: "0% 50%", duration: 0.3, ease: "power4.in", immediateRender: false }, tS);
        tl.set(plate, { clipPath: up }, tOpen); tl.set(plate2, { clipPath: lo, autoAlpha: 1, filter: "none" }, tOpen);
        const open = (n, s) => tl.fromTo(n, { x: 0, y: 0 }, { x: nx * s, y: ny * s, duration: 0.26, ease: "power3.out", immediateRender: false }, tOpen);
        const close = (n, s) => tl.fromTo(n, { x: nx * s, y: ny * s }, { x: 0, y: 0, duration: 0.34, ease: "back.out(1.8)", immediateRender: false }, tOpen + 0.26 + hold);
        open(plate, -shift); open(plate2, shift); close(plate, -shift); close(plate2, shift);
        tl.fromTo(b, { height: 8 }, { height: 14, duration: 0.2, immediateRender: false }, tOpen);
        const tEnd = tOpen + 0.26 + hold + 0.34;
        tl.set(plate, { clipPath: "none", x: 0, y: 0 }, tEnd); tl.set(plate2, { autoAlpha: 0, clipPath: "none", x: 0, y: 0 }, tEnd);
        tl.to(w, { autoAlpha: 0, duration: 0.15 }, tEnd - 0.05);
        tl.set(bg, { autoAlpha: 0 }, tEnd);
        return w;
      },

      /* 7 ─ focus pull: footage blurs while a foreground card is sharp, then it reverses */
      rackFocus({ kicker = "TIÊU ĐIỂM", title = "Nét ở chữ, mờ ở nền", text = "Kéo nét sang điều cần nhớ", at, dur = 2.4, y = 1230, blur = 16 }) {
        const n = Y(add(el("fx-rf", `<small>${esc(kicker)}</small><b>${esc(title)}</b><span>${esc(text)}</span>`)), y);
        const tIn = 0.45, tOut = 0.5;
        tl.fromTo(stage, { filter: "blur(0px)" }, { filter: `blur(${blur}px)`, duration: tIn, ease: "power2.inOut", immediateRender: false }, at);
        tl.fromTo(stage, { filter: `blur(${blur}px)` }, { filter: "blur(0px)", duration: tOut, ease: "power2.inOut", immediateRender: false }, at + dur - tOut);
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { filter: "blur(18px)", scale: 1.14, y: 60 }, { filter: "blur(0px)", scale: 1, y: 0, duration: tIn, ease: "power3.out", immediateRender: false }, at);
        tl.fromTo(n, { filter: "blur(0px)", scale: 1 }, { filter: "blur(18px)", scale: 0.92, duration: tOut, ease: "power2.in", immediateRender: false }, at + dur - tOut);
        tl.set(n, { autoAlpha: 0 }, at + dur);
        return n;
      },

      /* 8 ─ a torn-paper edge rips across the footage and reveals a coloured layer underneath, then the paper slides back */
      paperTear({ kicker = "TRANG MỚI", word = "lật trang", at, dur = 2.2, color = "#ffc928", ink = "#16181d" }) {
        const N = 33, X0 = -300, X1 = 1400, edge = (s, off) => Array.from({ length: N }, (_, i) => [Math.round(((rnd(i, s) - 0.5) * 76) + (i * 60 - 960) * 0.14 + off), i * 60 - 60]);
        const poly = (pts, X) => "polygon(" + pts.map(([x, yy]) => `${x + X}px ${yy}px`).join(", ") + `, 3000px 1980px, 3000px -60px)`;
        const ep = edge(1, 0), rp = edge(2, -24).map(([x, yy], i) => [x + Math.round(rnd(i, 9) * 18), yy]);
        const pane = add(el("fx-pt-u", `<small>${esc(kicker)}</small><em>${esc(word)}</em>`), under);
        pane.style.background = color; pane.style.color = ink;
        const rim = add(el("fx-pt-rim"), under);
        const tIn = 0.75, tOut = 0.7, tHold = dur - tIn - tOut;
        tl.set(pane, { autoAlpha: 1 }, at); tl.set(rim, { autoAlpha: 1 }, at);
        tl.fromTo(plate, { clipPath: poly(ep, X0) }, { clipPath: poly(ep, X1), duration: tIn, ease: "power3.in", immediateRender: false }, at);
        tl.fromTo(rim, { clipPath: poly(rp, X0) }, { clipPath: poly(rp, X1), duration: tIn, ease: "power3.in", immediateRender: false }, at);
        tl.fromTo(pane.querySelector("em"), { y: 60 }, { y: 0, duration: 0.5, ease: "power3.out", immediateRender: false }, at + tIn - 0.2);
        tl.fromTo(plate, { clipPath: poly(ep, X1) }, { clipPath: poly(ep, X0), duration: tOut, ease: "power2.out", immediateRender: false }, at + tIn + tHold);
        tl.fromTo(rim, { clipPath: poly(rp, X1) }, { clipPath: poly(rp, X0), duration: tOut, ease: "power2.out", immediateRender: false }, at + tIn + tHold);
        tl.set(plate, { clipPath: "none" }, at + dur); tl.set([pane, rim], { autoAlpha: 0 }, at + dur);
        return pane;
      },

      /* 9 ─ a stack of vertical thumbnail cards fans out in a row at the bottom */
      storyboardDeck({ count = 5, label = "Kịch bản · 5 cảnh", at, dur = 2.6, y = 1240, thumbs: th = thumbs, cardBg = "linear-gradient(160deg,#2f5d4a,#16402f)" }) {
        const W = 190, G = 16, left = Math.round((1080 - (count * W + (count - 1) * G)) / 2);
        const n = Y(add(el("fx-sd", `<small>${esc(label)}</small>`)), y);
        const cs = [];
        for (let i = 0; i < count; i++) {
          const c = el("fx-sd-c", `<i>${String(i + 1).padStart(2, "0")}</i>`); const im = th[i % Math.max(1, th.length)];
          if (im) c.style.backgroundImage = `url(${im})`; else c.style.background = cardBg;
          n.appendChild(c); cs.push(c);
          const cx = left + i * (W + G), stackX = Math.round(540 - W / 2 - cx + (i - (count - 1) / 2) * 8);
          gsap.set(c, { autoAlpha: 0, left: cx });
          tl.set(c, { autoAlpha: 1 }, at + 0.1 + i * 0.08);
          tl.fromTo(c, { x: stackX, y: 90, scale: 0.8, rotation: (rnd(i, 3) - 0.5) * 16 }, { x: stackX, y: 0, scale: 1, rotation: (rnd(i, 3) - 0.5) * 16, duration: 0.3, ease: "back.out(1.6)", immediateRender: false }, at + 0.1 + i * 0.08);
          tl.fromTo(c, { x: stackX, rotation: (rnd(i, 3) - 0.5) * 16 }, { x: 0, rotation: (i - (count - 1) / 2) * 2.2, duration: 0.55, ease: "back.out(1.3)", immediateRender: false }, at + 0.85 + i * 0.06);
        }
        const sm = n.querySelector("small"); gsap.set(sm, { autoAlpha: 0 }); tl.fromTo(sm, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3, immediateRender: false }, at + 1.2);
        tl.set(n, { autoAlpha: 1 }, at);
        tl.to(cs, { y: 120, autoAlpha: 0, duration: 0.3, stagger: 0.04, ease: "power2.in" }, at + dur - 0.55);
        tl.to(sm, { autoAlpha: 0, duration: 0.2 }, at + dur - 0.5);
        tl.set(n, { autoAlpha: 0 }, at + dur);
        return n;
      },

      /* 10 ─ generic app-style icons pop in, a red hand-drawn strike line draws across each */
      iconStrike({ names = ["Cắt", "Chỉnh", "Xuất"], label = "gạch bỏ", at, dur = 2.4, y = 230, x = 50 }) {
        const G = [
          `<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="30" fill="none" stroke="#fff" stroke-width="7"/><path d="M42 36 L66 50 L42 64Z" fill="#fff"/></svg>`,
          `<svg viewBox="0 0 100 100"><rect x="22" y="30" width="38" height="38" rx="8" fill="#fff" opacity=".55"/><rect x="40" y="42" width="38" height="38" rx="8" fill="#fff"/></svg>`,
          `<svg viewBox="0 0 100 100"><g fill="#fff"><rect x="22" y="40" width="9" height="22" rx="4"/><rect x="38" y="26" width="9" height="50" rx="4"/><rect x="54" y="34" width="9" height="34" rx="4"/><rect x="70" y="44" width="9" height="14" rx="4"/></g></svg>`,
        ];
        const GR = ["linear-gradient(145deg,#7c5cff,#3b2bb5)", "linear-gradient(145deg,#ff9f43,#e5541b)", "linear-gradient(145deg,#27c4b4,#0e7c86)"];
        const n = add(el("fx-is"));
        const lb = el("fx-is-l", esc(label)); lb.style.left = x + 10 + "px"; n.appendChild(lb); gsap.set(lb, { autoAlpha: 0 });
        const items = names.map((nm, i) => {
          const it = el("fx-is-i", `<div class="fx-is-ic" style="background:${GR[i % 3]}">${G[i % 3]}</div><small>${esc(nm)}</small><svg class="fx-is-x" viewBox="0 0 200 200"><path pathLength="1" d="M-6 160 C 30 138 56 120 84 92 S 150 34 206 12"/></svg>`);
          it.style.left = x + i * 215 + "px"; it.style.top = y + "px"; n.appendChild(it); gsap.set(it, { autoAlpha: 0 });
          const p = it.querySelector(".fx-is-x path"); gsap.set(p, { strokeDasharray: 1, strokeDashoffset: 1 });
          const t = at + 0.15 + i * 0.22;
          tl.set(it, { autoAlpha: 1 }, t);
          tl.fromTo(it, { scale: 0.2, rotation: -14 }, { scale: 1, rotation: 0, duration: 0.35, ease: "back.out(2.2)", immediateRender: false }, t);
          tl.fromTo(p, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.28, ease: "power2.out", immediateRender: false }, t + 0.75);
          tl.fromTo(it.querySelector(".fx-is-ic"), { opacity: 1 }, { opacity: 0.5, duration: 0.2, immediateRender: false }, t + 0.9);
          return it;
        });
        tl.set(lb, { autoAlpha: 1 }, at + 0.8);
        tl.fromTo(lb, { scale: 1.6, rotation: -2 }, { scale: 1, rotation: -6, duration: 0.25, ease: "back.out(2)", immediateRender: false }, at + 0.8);
        life(n, at, dur);
        return n;
      },

      /* 11 ─ a dashed drop zone, a file card drops into it, the zone confirms */
      fileDrop({ zone = "Thả video vào đây", file = "clip-tho-01.mp4", meta = "00:15 · 38 MB", ok = "Đã nhận", at, dur = 3.0, x = 70, y = 130, thumb = thumbs[0] || "" }) {
        const n = add(el("fx-fd"));
        n.style.left = x + "px"; n.style.top = y + "px";
        n.innerHTML = `<div class="fx-fd-z"><i class="fx-fd-d"></i><i class="fx-fd-s"></i><svg viewBox="0 0 64 64" class="fx-fd-ic"><path d="M32 10v28M20 28l12 12 12-12M12 46v6h40v-6" fill="none" stroke="#f3ecd9" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg><b>${esc(zone)}</b></div>` +
          `<div class="fx-fd-f"><span class="fx-fd-th" ${thumb ? `style="background-image:url(${thumb})"` : ""}></span><div><b>${esc(file)}</b><small>${esc(meta)}</small></div></div><div class="fx-fd-ok"><u>✓</u>${esc(ok)}</div>`;
        const z = n.querySelector(".fx-fd-z"), d = n.querySelector(".fx-fd-d"), s = n.querySelector(".fx-fd-s"), f = n.querySelector(".fx-fd-f"), o = n.querySelector(".fx-fd-ok"), ic = n.querySelector(".fx-fd-ic"), zb = z.querySelector("b");
        gsap.set([f, o, s], { autoAlpha: 0 });
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(z, { scale: 0.85 }, { scale: 1, duration: 0.3, ease: "back.out(1.8)", immediateRender: false }, at);
        const td = at + 0.9;
        tl.set(f, { autoAlpha: 1 }, td);
        tl.fromTo(f, { y: -430, rotation: 7 }, { y: 0, rotation: 0, duration: 0.5, ease: "bounce.out", immediateRender: false }, td);
        tl.to([ic, zb], { autoAlpha: 0, duration: 0.15 }, td + 0.3);
        tl.set(d, { autoAlpha: 0 }, td + 0.5); tl.set(s, { autoAlpha: 1 }, td + 0.5);
        tl.fromTo(z, { scale: 1 }, { scale: 1.04, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, td + 0.5);
        tl.set(o, { autoAlpha: 1 }, td + 0.6);
        tl.fromTo(o, { scale: 0.4 }, { scale: 1, duration: 0.3, ease: "back.out(2.6)", immediateRender: false }, td + 0.6);
        life(n, at, dur);
        return n;
      },

      /* 12 ─ an editing timeline slides up: ruler, tracks, clip blocks, waveform, a moving playhead */
      nleTimeline({ at, dur = 3.4, y = 1150, title = "Dòng thời gian", tc = "00:00:12:08" }) {
        const n = Y(add(el("fx-nle")), y);
        const TW = 878, ticks = Array.from({ length: 12 }, (_, i) => `<i style="left:${Math.round(i * (TW - 60) / 11)}px"><em>0:${String(i * 5).padStart(2, "0")}</em></i>`).join("");
        const trk = [["V2", "#ffc928", [[30, 200, "Tiêu đề"], [420, 280, "Hình chèn"]]], ["V1", "#3aa8a0", [[0, 180, "Cảnh 1"], [186, 220, "Cảnh 2"], [412, 150, "Cảnh 3"], [568, 310, "Cảnh 4"]]], ["A1", "", 0], ["A2", "", 1]];
        let rows = "";
        trk.forEach(([nm, col, bl], r) => {
          rows += `<div class="fx-nle-r"><u>${nm}</u><div class="fx-nle-t">` +
            (Array.isArray(bl) ? bl.map(([bx, bw, lab]) => `<b style="left:${bx}px;width:${bw}px;background:${col}">${esc(lab)}</b>`).join("") : `<span class="fx-nle-w ${bl ? "w2" : ""}">${Array.from({ length: 78 }, (_, i) => `<s style="height:${8 + Math.round(40 * Math.abs(Math.sin(i * (bl ? 0.9 : 0.55) + r) * Math.cos(i * 0.21)))}px"></s>`).join("")}</span>`) + `</div></div>`;
        });
        n.innerHTML = `<div class="fx-nle-h"><b>${esc(title)}</b><span>${esc(tc)}</span></div><div class="fx-nle-ru"><div>${ticks}</div></div>${rows}<div class="fx-nle-ph"></div>`;
        const bl = n.querySelectorAll(".fx-nle-t b"), ss = n.querySelectorAll(".fx-nle-w s"), ph = n.querySelector(".fx-nle-ph");
        gsap.set(bl, { scaleX: 0, transformOrigin: "0% 50%" }); gsap.set(ss, { scaleY: 0 });
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { y: 560 }, { y: 0, duration: 0.45, ease: "power3.out", immediateRender: false }, at);
        tl.to(bl, { scaleX: 1, duration: 0.3, ease: "power3.out", stagger: 0.09 }, at + 0.5);
        tl.to(ss, { scaleY: 1, duration: 0.12, ease: "power2.out", stagger: 0.7 / ss.length }, at + 0.9);
        tl.fromTo(ph, { x: 0 }, { x: 640, duration: dur - 1.4, ease: "none", immediateRender: false }, at + 1.1);
        tl.to(n, { y: 560, duration: 0.3, ease: "power3.in" }, at + dur - 0.3);
        tl.set(n, { autoAlpha: 0 }, at + dur);
        return n;
      },

      /* 13 ─ a row of generic app icons jiggles in edit mode, one gets deleted, the rest close the gap */
      jiggleDelete({ names = ["Cắt", "Chỉnh", "Âm", "Xuất"], head = "CHẾ ĐỘ SỬA", done = "Xong", del = 1, at, dur = 3.0, y = 1250 }) {
        const GR = ["linear-gradient(145deg,#7c5cff,#3b2bb5)", "linear-gradient(145deg,#ff9f43,#e5541b)", "linear-gradient(145deg,#27c4b4,#0e7c86)", "linear-gradient(145deg,#ff5d8f,#c2185b)"];
        const GL = [`<path d="M40 34 L68 50 L40 66Z" fill="#fff"/>`, `<rect x="30" y="30" width="26" height="26" rx="6" fill="#fff" opacity=".6"/><rect x="42" y="42" width="26" height="26" rx="6" fill="#fff"/>`, `<g fill="#fff"><rect x="28" y="42" width="8" height="16" rx="4"/><rect x="42" y="30" width="8" height="40" rx="4"/><rect x="56" y="38" width="8" height="24" rx="4"/></g>`, `<path d="M50 28v30M38 48l12 12 12-12M32 70h36" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>`];
        if (!Array.isArray(names) || !names.length) bad("jiggleDelete", "names must be a non-empty array");
        names = names.slice(0, 4); del = Math.min(Math.max(0, Math.trunc(del) || 0), names.length - 1);   // 4 icons fit the card; del clamps into the row
        const n = Y(add(el("fx-jd", `<div class="fx-jd-h"><small>${esc(head)}</small><b>${esc(done)}</b></div>`)), y);
        const S = 190, slot = S, left = 50 + 60;
        const its = names.map((nm, i) => {
          const it = el("fx-jd-i", `<div class="fx-jd-ic" style="background:${GR[i % 4]}"><svg viewBox="0 0 100 100">${GL[i % 4]}</svg></div><small>${esc(nm)}</small><i class="fx-jd-m"></i>`);
          it.style.left = left + i * slot + "px"; n.appendChild(it); return it;
        });
        const tJ = at + 0.304, tD = at + 1.5;   // 4 ms off the 30 fps grid: a fromTo whose start value differs from the resting value renders differently when a seek lands exactly on its first frame (play_vs_seek, 13/11)
        tl.fromTo(n, { y: 40 }, { y: 0, duration: 0.3, ease: "power3.out", immediateRender: false }, at);
        its.forEach((it, i) => {
          const end = i === del ? tD + 0.25 : at + dur - 0.35, seg = 0.09, cnt = Math.max(1, Math.floor((end - tJ - i * 0.03) / seg) - 1);
          const cnt_ = cnt % 2 ? cnt : cnt - 1;
          tl.fromTo(it, { rotation: -2.4 }, { rotation: 2.4, duration: seg, ease: "sine.inOut", yoyo: true, repeat: cnt_, immediateRender: false }, tJ + i * 0.03);
          tl.set(it, { rotation: 0 }, tJ + i * 0.03 + seg * (cnt_ + 1));
        });
        const dm = its[del].querySelector(".fx-jd-m");
        tl.fromTo(dm, { scale: 1 }, { scale: 1.35, duration: 0.1, yoyo: true, repeat: 1, immediateRender: false }, tD - 0.15);
        tl.fromTo(its[del], { scale: 1, autoAlpha: 1 }, { scale: 0, autoAlpha: 0, duration: 0.22, ease: "back.in(2)", immediateRender: false }, tD + 0.1);
        its.forEach((it, i) => { if (i > del) tl.fromTo(it, { x: 0 }, { x: -slot, duration: 0.4, ease: "power3.inOut", immediateRender: false }, tD + 0.3); });
        tl.fromTo(n, { y: 0 }, { y: 50, duration: 0.25, ease: "power2.in", immediateRender: false }, at + dur - 0.3);
        life(n, at, dur);
        return n;
      },

      /* 14 ─ before / after wipe: a vertical divider with a round handle sweeps; one side shows a graded copy of the plate */
      gradeSlider({ before = "TRƯỚC", after = "SAU", filter = "sepia(.7) saturate(2.4) hue-rotate(-22deg) contrast(1.4) brightness(.82)", at, dur = 2.6, hy = 1480 }) {
        const n = add(el("fx-gs", `<i class="fx-gs-d"></i><span class="fx-gs-h">‹ ›</span><b class="fx-gs-b">${esc(before)}</b><b class="fx-gs-a">${esc(after)}</b>`));
        const d = n.querySelector(".fx-gs-d"), h = n.querySelector(".fx-gs-h"), cb = n.querySelector(".fx-gs-b"), ca = n.querySelector(".fx-gs-a");
        h.style.top = hy + "px";
        const cl = (x) => `inset(0px 0px 0px ${Math.round(x)}px)`;
        const legs = [[940, 140, 0.9, "power2.inOut"], [140, 540, 0.7, "power2.inOut"]], t0 = at + 0.35;
        tl.set(plate2, { autoAlpha: 1, clipPath: cl(940), filter }, at);   // the graded filter lives only inside this window: plate2 is shared with bladeSlice
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, at);
        let t = t0;
        legs.forEach(([a, b, dd, ez]) => {
          tl.fromTo(d, { x: a }, { x: b, duration: dd, ease: ez, immediateRender: false }, t);
          tl.fromTo(h, { x: a }, { x: b, duration: dd, ease: ez, immediateRender: false }, t);
          tl.fromTo(plate2, { clipPath: cl(a) }, { clipPath: cl(b), duration: dd, ease: ez, immediateRender: false }, t);
          t += dd + 0.05;
        });
        tl.set(d, { x: 940 }, at); tl.set(h, { x: 940 }, at);
        tl.to(n, { opacity: 0, duration: 0.2 }, at + dur - 0.2);
        tl.set(plate2, { autoAlpha: 0, clipPath: "none", filter: "none" }, at + dur); tl.set(n, { autoAlpha: 0 }, at + dur);
        return n;
      },

      /* 15 ─ an eyedropper visits points on the frame; a swatch bar fills with the sampled colours + hex codes.
         points = [{x, y, hex}] — hex values must be sampled from the real frame at build time and hard-coded. */
      eyedropperGrade({ points = [{ x: 545, y: 700, hex: "#C08D7E" }, { x: 110, y: 520, hex: "#C8B396" }, { x: 240, y: 740, hex: "#242006" }, { x: 860, y: 1490, hex: "#D8B196" }], head = "MẪU MÀU", at, dur = 3.4, y = 1470 }) {
        if (!Array.isArray(points) || !points.length) bad("eyedropperGrade", "points must be a non-empty array");
        if (0.25 + points.length * 0.55 + 0.3 > dur - 0.22) bad("eyedropperGrade", `dur ${dur} s is too short for ${points.length} points`);
        const n = add(el("fx-ed")), bar = Y(el("fx-ed-bar", `<small>${esc(head)}</small>` + points.map((p) => `<div class="fx-ed-s"><u class="fx-ed-ph"></u><div><i style="background:${p.hex}"></i><b>${esc(p.hex)}</b></div></div>`).join("")), y);
        n.appendChild(bar);
        const cur = el("fx-ed-c", `<svg viewBox="0 0 64 64"><path d="M44 6c4-4 12 0 14 4s0 8-4 10l-6-2-4 4-4-4 4-4-6-6z" fill="#16181d"/><path d="M40 14l10 10-24 24-12 4 4-12z" fill="#fff" stroke="#16181d" stroke-width="3" stroke-linejoin="round"/><path d="M14 52l-4 4" stroke="#16181d" stroke-width="5" stroke-linecap="round"/></svg>`);
        n.appendChild(cur);
        const sw = bar.querySelectorAll(".fx-ed-s > div"); gsap.set(sw, { autoAlpha: 0 });   // dashed empty chips (.fx-ed-ph) stay: the bar never reads as empty before the first sample
        const rings = points.map((p) => { const r = el("fx-ed-r"); r.style.left = p.x - 60 + "px"; r.style.top = p.y - 60 + "px"; r.style.background = p.hex; n.appendChild(r); gsap.set(r, { autoAlpha: 0 }); return r; });
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(bar, { y: 200 }, { y: 0, duration: 0.25, ease: "power3.out", immediateRender: false }, at);
        const off = [-21, -78];                                          // icon tip (bottom-left) lands on the point
        let px = 90, py = 160, t = at + 0.25;
        tl.set(cur, { x: px + off[0], y: py + off[1] }, at);
        points.forEach((p, i) => {
          tl.fromTo(cur, { x: px + off[0], y: py + off[1] }, { x: p.x + off[0], y: p.y + off[1], duration: 0.3, ease: "power2.inOut", immediateRender: false }, t);
          const tp = t + 0.3;
          tl.fromTo(cur, { scale: 1 }, { scale: 0.86, duration: 0.07, yoyo: true, repeat: 1, immediateRender: false }, tp);
          tl.set(rings[i], { autoAlpha: 1 }, tp + 0.05);
          tl.fromTo(rings[i], { scale: 0 }, { scale: 1, duration: 0.25, ease: "back.out(2.4)", immediateRender: false }, tp + 0.05);
          tl.to(rings[i], { autoAlpha: 0, duration: 0.25 }, tp + 0.7);
          tl.set(sw[i], { autoAlpha: 1 }, tp + 0.1);
          tl.fromTo(sw[i], { scale: 0.5, y: 24 }, { scale: 1, y: 0, duration: 0.3, ease: "back.out(2)", immediateRender: false }, tp + 0.1);
          px = p.x; py = p.y; t = tp + 0.25;
        });
        tl.to(n, { autoAlpha: 0, duration: 0.22 }, at + dur - 0.22);
        return n;
      },

      /* 16 ─ film look: animated grain, gate weave, vignette, warm curve, a light-leak sweep */
      filmLook({ label = "PHIM 35 MM", at, dur = 2.6, fps = 12 }) {
        const n = add(el("fx-fl", `<i class="fx-fl-g" data-layout-allow-overflow></i><i class="fx-fl-v"></i><i class="fx-fl-w"></i><i class="fx-fl-k" data-layout-allow-overflow></i><span>${esc(label)}</span>`));
        const g = n.querySelector(".fx-fl-g"), v = n.querySelector(".fx-fl-v"), w = n.querySelector(".fx-fl-w"), k = n.querySelector(".fx-fl-k"), lb = n.querySelector("span");
        gsap.set([g, v, w, k, lb], { autoAlpha: 0 });
        const id = { filter: "sepia(0) contrast(1) saturate(1) brightness(1)", x: 0, y: 0, rotation: 0, scale: 1 };
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(stage, { filter: id.filter }, { filter: "sepia(.3) contrast(1.12) saturate(1.1) brightness(.96)", duration: 0.4, immediateRender: false }, at);
        tl.fromTo([v, w, lb], { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.4, immediateRender: false }, at);
        tl.fromTo(g, { autoAlpha: 0 }, { autoAlpha: 0.5, duration: 0.4, immediateRender: false }, at);
        const steps = Math.floor((dur - 0.6) * fps);
        for (let i = 0; i < steps; i++) {
          const t = at + 0.3 + i / fps;
          tl.set(g, { x: -Math.round(rnd(i, 1) * 250), y: -Math.round(rnd(i, 2) * 250) }, t);
          tl.set(stage, { x: (rnd(i, 3) - 0.5) * 7, y: (rnd(i, 4) - 0.5) * 7, rotation: (rnd(i, 5) - 0.5) * 0.35, scale: 1.035 }, t);
        }
        const tk = at + 0.5;
        tl.set(k, { autoAlpha: 1 }, tk);
        tl.fromTo(k, { x: -1300 }, { x: 1100, duration: 1.3, ease: "power1.inOut", immediateRender: false }, tk);
        tl.set(k, { autoAlpha: 0 }, tk + 1.3);
        tl.to([g, v, w, lb], { autoAlpha: 0, duration: 0.3 }, at + dur - 0.3);
        tl.fromTo(stage, { filter: "sepia(.3) contrast(1.12) saturate(1.1) brightness(.96)" }, { filter: id.filter, duration: 0.3, immediateRender: false }, at + dur - 0.3);
        tl.set(stage, { x: 0, y: 0, rotation: 0, scale: 1 }, at + dur - 0.3 + 0.001);
        tl.set(n, { autoAlpha: 0 }, at + dur);
        return n;
      },

      /* 17 ─ a grid of small looping video tiles with bold caption labels pops in beside the speaker */
      playingGrid({ labels = ["Mở đầu", "Ví dụ", "Bước 1", "Bước 2", "Kết quả", "Lời kêu gọi"], tiles: tl_ = tiles, at, dur = 2.8, x = 30, y = 120 }) {
        const W = 214, H = 150, n = add(el("fx-pg"));
        n.style.left = x + "px"; n.style.top = y + "px";
        const ts = labels.slice(0, 6).map((lab, i) => {
          const t = el("fx-pg-t", `<b>${esc(lab)}</b>`); t.style.left = (i % 3) * (W + 12) + "px"; t.style.top = Math.floor(i / 3) * (H + 12) + "px";
          const im = tl_[i % Math.max(1, tl_.length)];
          if (im) { t.style.backgroundImage = `url(${im})`; t.style.backgroundSize = `${8 * W}px ${H}px`; }
          n.appendChild(t); gsap.set(t, { autoAlpha: 0 });
          const t0 = at + 0.1 + i * 0.12;
          tl.set(t, { autoAlpha: 1 }, t0);
          tl.fromTo(t, { scale: 0.55, y: 30 }, { scale: 1, y: 0, duration: 0.35, ease: "back.out(2)", immediateRender: false }, t0);
          const loop = 7 / 8, reps = Math.max(0, Math.ceil((dur - 0.5 - i * 0.12) / loop) - 1);
          tl.fromTo(t, { backgroundPositionX: "0px" }, { backgroundPositionX: `${-7 * W}px`, duration: loop, ease: "steps(7)", repeat: reps, immediateRender: false }, t0);
          return t;
        });
        tl.set(n, { autoAlpha: 1 }, at);
        tl.to(ts, { scale: 0.6, autoAlpha: 0, duration: 0.25, stagger: 0.03, ease: "power2.in" }, at + dur - 0.45);
        tl.set(n, { autoAlpha: 0 }, at + dur);
        return n;
      },

      /* 18 ─ a phone frame with a vertical feed that scrolls card by card (own frames, generic UI, fake handles) */
      reelFeed({ cards = [{ handle: "@kenh.cua.ban", cap: "Làm một lần, đăng khắp nơi", likes: "12,4K" }, { handle: "@kenh.ai", cap: "Ba bước tự động hóa gọn", likes: "8,1K" }, { handle: "@cua.hang", cap: "Ghi lại để mai dùng tiếp", likes: "5,9K" }], at, dur = 3.2, x = 50, y = 1000, thumbs: th = thumbs }) {
        const SW = 336, SH = 596;
        const n = add(el("fx-rf2"));
        n.style.left = x + "px"; n.style.top = y + "px";
        n.innerHTML = `<div class="fx-rf2-s" data-layout-allow-overflow><div class="fx-rf2-tr">${cards.map((c, i) => `<div class="fx-rf2-c" style="${th.length ? `background-image:url(${th[(i + 1) % th.length]})` : ""}"><small>Dành cho bạn</small><div class="fx-rf2-ic"><u>♥</u><em>${esc(c.likes)}</em><u>●</u><u>➤</u></div><div class="fx-rf2-cp"><span><i></i><b>${esc(c.handle)}</b><s>Theo dõi</s></span><p>${esc(c.cap)}</p></div></div>`).join("")}</div></div><i class="fx-rf2-no"></i>`;
        const tr = n.querySelector(".fx-rf2-tr");
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { y: 700, rotation: 6 }, { y: 0, rotation: -2, duration: 0.5, ease: "power3.out", immediateRender: false }, at);
        const step = (dur - 1.0) / (cards.length - 1);
        for (let i = 0; i < cards.length - 1; i++) {
          tl.fromTo(tr, { y: -i * SH }, { y: -(i + 1) * SH, duration: 0.5, ease: "power3.inOut", immediateRender: false }, at + 0.75 + i * step);
        }
        tl.to(n, { y: 700, rotation: 6, duration: 0.35, ease: "power3.in" }, at + dur - 0.35);
        tl.set(n, { autoAlpha: 0 }, at + dur);
        return n;
      },

      /* 19 ─ the footage shrinks into a rounded card with a caption line and progress bar, then expands back */
      videoCard({ title = "Video card", sub = "Bản quay thô", time = "0:08 / 0:15", at, dur = 2.6, top = 170, scale = 0.62, shiftX = -150 }) {
        const bg = add(el("fx-vc-bg"), under), sh = add(el("fx-vc-sh"), under);
        const cap = add(el("fx-vc-cap", `<b>${esc(title)}<em>·</em><span>${esc(sub)}</span></b><div><i></i></div><small>${esc(time)}</small>`));
        const W = 1080 * scale, H = 1920 * scale, L = (1080 - W) / 2 + shiftX;
        sh.style.cssText += `;left:${L}px;top:${top}px;width:${W}px;height:${H}px`;
        cap.style.left = L + 6 + "px"; cap.style.top = top + H + 26 + "px"; cap.style.width = W - 12 + "px";
        const bar = cap.querySelector("i"), r = Math.round(100 / scale * scale);
        const full = { scale: 1, x: 0, y: 0, clipPath: "inset(0px 0px 0px 0px round 0px)", transformOrigin: "50% 0%" };
        const card = { scale, x: shiftX, y: top, clipPath: `inset(0px 0px 0px 0px round ${Math.round(70 / scale)}px)`, transformOrigin: "50% 0%" };
        const tIn = 0.6, tOut = 0.55;
        tl.fromTo(bg, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.25, immediateRender: false }, at);
        tl.fromTo(sh, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3, immediateRender: false }, at + 0.25);
        tl.fromTo(stage, full, { ...card, duration: tIn, ease: "power3.inOut", immediateRender: false }, at);
        tl.fromTo(stage, card, { ...full, duration: tOut, ease: "power3.inOut", immediateRender: false }, at + dur - tOut);
        tl.set(cap, { autoAlpha: 1 }, at + tIn - 0.1);
        tl.fromTo(cap, { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.3, immediateRender: false }, at + tIn - 0.1);
        tl.fromTo(bar, { width: "0%" }, { width: "100%", duration: dur - tIn - tOut, ease: "none", immediateRender: false }, at + tIn);
        tl.to(cap, { autoAlpha: 0, duration: 0.2 }, at + dur - tOut - 0.2);
        tl.to([bg, sh], { autoAlpha: 0, duration: 0.2 }, at + dur - 0.2);
        return cap;
      },

      /* 20 ─ a comment box types the keyword, Post flashes, the creator's reply bubble appears */
      commentCTA({ text = "EDIT", name = "bạn", handle = "kenh", reply = "Đã gửi, kiểm tra tin nhắn nhé", ph = "Viết bình luận…", at, dur = 3.4, y = 1250 }) {
        needText("commentCTA", text, "text");
        const n = Y(add(el("fx-cc")), y);
        n.innerHTML = `<div class="fx-cc-f"><i class="fx-cc-av"></i><span class="fx-cc-ph">${esc(ph)}</span><span class="fx-cc-t">${chars(text)}</span><b class="fx-cc-post">Đăng</b></div>` +
          `<div class="fx-cc-p"><i class="fx-cc-av"></i><div><small>${esc(name)} · vừa xong</small><b>${esc(text)}</b></div><u>♥</u></div>` +
          `<div class="fx-cc-d"><i></i><i></i><i></i></div>` +
          `<div class="fx-cc-r"><i class="fx-cc-av g"></i><div><small>${esc(handle)} · tác giả</small><b>${esc(reply)}</b></div></div>`;
        const f = n.querySelector(".fx-cc-f"), p = n.querySelector(".fx-cc-p"), r = n.querySelector(".fx-cc-r"), dd = n.querySelector(".fx-cc-d"), post = n.querySelector(".fx-cc-post"), phn = n.querySelector(".fx-cc-ph"), sp = n.querySelectorAll(".fx-cc-t .fxc");
        gsap.set([p, r, dd], { autoAlpha: 0 });
        const per = 0.16, t0 = at + 0.5, tEnd = t0 + sp.length * per;
        typeSpans(sp, t0, per);
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(f, { y: 50, opacity: 0 }, { y: 0, opacity: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, at);
        tl.to(phn, { autoAlpha: 0, duration: 0.05 }, t0);
        tl.fromTo(post, { backgroundColor: "#d5d8dd", color: "#7b808a", scale: 1 }, { backgroundColor: "#ffc928", color: "#16181d", scale: 1.18, duration: 0.14, yoyo: true, repeat: 1, immediateRender: false }, tEnd + 0.1);
        tl.set(post, { backgroundColor: "#ffc928", color: "#16181d" }, tEnd + 0.4);
        const tp = tEnd + 0.5;
        if (tp + 0.7 + 0.5 > at + dur - 0.22) bad("commentCTA", `dur ${dur} s is too short for ${sp.length} typed characters + reply (needs ${(tp + 1.42 - at).toFixed(1)} s)`);
        tl.set(f, { autoAlpha: 0 }, tp);
        tl.set(p, { autoAlpha: 1 }, tp);
        tl.fromTo(p, { y: -14 }, { y: 0, duration: 0.25, ease: "power3.out", immediateRender: false }, tp);
        tl.set(dd, { autoAlpha: 1 }, tp + 0.35);
        tl.fromTo(dd.querySelectorAll("i"), { y: 0 }, { y: -8, duration: 0.15, yoyo: true, repeat: 3, stagger: 0.08, immediateRender: false }, tp + 0.35);
        tl.set(dd, { autoAlpha: 0 }, tp + 0.7);
        tl.set(r, { autoAlpha: 1 }, tp + 0.7);
        tl.fromTo(r, { y: 24, scale: 0.9 }, { y: 0, scale: 1, duration: 0.35, ease: "back.out(2)", immediateRender: false }, tp + 0.7);
        tl.to(n, { autoAlpha: 0, duration: 0.22 }, at + dur - 0.22);
        return n;
      },

      /* 20b ─ variant: big letters fall from the top of the frame into the comment field */
      commentDrop2({ text = "EDIT", ph = "Viết bình luận…", at, dur = 2.8, y = 1260, x = 14 }) {
        needText("commentDrop2", text, "text");
        if (arr(text).length > 6) bad("commentDrop2", "text is limited to 6 characters (the letters fall in the left margin)");
        const n = Y(add(el("fx-cd")), y);
        n.innerHTML = `<div class="fx-cc-f"><i class="fx-cc-av"></i><span class="fx-cc-ph">${esc(ph)}</span><span class="fx-cc-t">${chars(text)}</span><b class="fx-cc-post">Đăng</b></div>`;
        const f = n.querySelector(".fx-cc-f"), post = n.querySelector(".fx-cc-post"), phn = n.querySelector(".fx-cc-ph"), sp = n.querySelectorAll(".fx-cc-t .fxc");
        gsap.set(sp, { opacity: 0 });
        const big = arr(text).map((c, i, a) => {
          const b = el("fx-cd-b", esc(c)); b.style.left = x + i * 70 + "px"; b.style.top = "0px"; layer.appendChild(b); gsap.set(b, { autoAlpha: 0 });
          return b;
        });
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(f, { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, at);
        const fall = 0.5, t0 = at + 0.5, nL = big.length;
        const gap = nL > 1 ? Math.min(0.3, (dur - 0.22 - 0.5 - fall - 0.5) / (nL - 1)) : 0;   // fit every letter inside the window
        if (nL > 1 && gap < 0.08) bad("commentDrop2", `dur ${dur} s is too short for ${nL} letters`);
        big.forEach((b, i) => {
          const t = t0 + i * gap;
          tl.set(b, { autoAlpha: 1 }, t); tl.set(b, { autoAlpha: 0 }, at + dur);   // big letters live on the shared layer: hard-hide at the window end
          tl.fromTo(b, { y: 110, scale: 1, rotation: (rnd(i, 7) - 0.5) * 14 }, { y: y - 20, scale: 1, rotation: 0, duration: fall, ease: "power2.in", immediateRender: false }, t);
          tl.to(b, { scale: 0.2, autoAlpha: 0, duration: 0.12, ease: "power2.in" }, t + fall);
          tl.set(sp[i], { opacity: 1 }, t + fall + 0.02);
          if (i === 0) tl.to(phn, { autoAlpha: 0, duration: 0.05 }, t + fall);
          tl.fromTo(f, { y: 0 }, { y: 7, duration: 0.06, yoyo: true, repeat: 1, immediateRender: false }, t + fall);
        });
        const tEnd = t0 + (big.length - 1) * gap + fall + 0.3;
        tl.fromTo(post, { backgroundColor: "#d5d8dd", color: "#7b808a", scale: 1 }, { backgroundColor: "#ffc928", color: "#16181d", scale: 1.18, duration: 0.14, yoyo: true, repeat: 1, immediateRender: false }, tEnd);
        tl.set(post, { backgroundColor: "#ffc928", color: "#16181d" }, tEnd + 0.4);
        tl.to(n, { autoAlpha: 0, duration: 0.22 }, at + dur - 0.22);
        return n;
      },
    };
    const idAll = (root) => { if (!root) return; if (!root.id) root.id = "fx" + uid++; root.querySelectorAll("*").forEach((e) => { if (!e.id) e.id = "fx" + uid++; }); };
    const out = {};
    Object.keys(api).forEach((k) => { out[k] = (o) => { check(k, o); const r = api[k](o); idAll(layer.parentNode); idAll(under); return r; }; });   // every element gets an id: play_vs_seek only compares elements with one
    return out;
  };
})();
