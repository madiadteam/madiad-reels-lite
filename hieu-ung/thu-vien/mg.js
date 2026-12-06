/* mg.js — motion-graphics INTRO / OUTRO presets and cut TRANSITIONS for 9:16 reels (1080x1920), generic: every text,
colour and logo comes from the caller, nothing brand-specific lives here. Written for a reel whose footage is ONE plate video with hard cuts: every transition here peaks
exactly on the cut time T, so the hard cut underneath is hidden by the cover / blur / flash.

Seek-safe like fx-ui.js: the renderer SEEKS, so there is no tl.call and no onUpdate; every element is created up
front and hidden; every motion is a fromTo (immediateRender:false) or a set on the timeline passed in.

  const M = MG({ layer: document.getElementById("mg"), stage: document.getElementById("stage") }, tl);
  Intros (at = 0 by default):   M.introKinetic({ lines: ["Bữa cơm", "ngày mưa"], accent: "#ffc928" })
                                M.introLogo({ text: "Tên kênh", logo: "assets/logo.png" })      // logo optional
                                M.introLowerThird({ name: "Tên", sub: "dòng phụ", at: 0.3 })
  Outros (at = start of the ending): M.outroCard({ lines: ["Dòng 1", "Dòng 2"], logo, color })
                                M.outroFollow({ text: "Theo dõi", handle: "@kenh" })
  Transitions (T = the cut):    M.cover({ at: T, colors: ["#ffc928", "#16181d"] })  M.blocks({ at: T, n: 6 })
                                M.blur({ at: T })  M.zoomThrough({ at: T })  M.lightLeak({ at: T })  M.whip({ at: T, dir: 1 })
  Reveal intros: M.introReveal / introSplit / introBox / introType({ lines, sub, kicker, accent, color, panel })
  More transitions: M.iris({ at: T, colors })  M.curtain({ at: T, colors })   Features: M.badge({ text, at }) M.checklist({ items, at })
Every call returns its root element (transitions on the stage return the stage). Text is set with textContent.
*/
(function () {
  function el(cls, parent) { const d = document.createElement("div"); d.className = cls; parent.appendChild(d); return d; }
  function txt(cls, parent, t) { const d = el(cls, parent); d.textContent = String(t == null ? "" : t).normalize("NFC"); return d; }
  function need(name, v, what) { if (typeof v !== "string" || !v.trim()) throw new Error("MG." + name + ": " + what + " must be non-empty text"); }
  const HEX = /^#[0-9a-fA-F]{3,8}$/;
  function col(v, d) { return typeof v === "string" && HEX.test(v) ? v : d; }

  window.MG = function (ctx, tl) {
    const layer = ctx.layer, stage = ctx.stage;
    const hideAll = (n, at, dur) => { tl.set(n, { autoAlpha: 1 }, at); tl.set(n, { autoAlpha: 0 }, at + dur); };
    // reveal intros: 1-2 title lines, each non-empty
    const revealLines = (name, lines) => {
      if (!Array.isArray(lines) || !lines.length) throw new Error("MG." + name + ": lines must be a list of 1-2 texts");
      const L = lines.slice(0, 2); L.forEach((l) => need(name, l, "every line")); return L;
    };
    // font size so a line fits the width (≈0.6 em per character for the display fonts used)
    const fitSize = (l, max, width) => Math.max(56, Math.min(max, Math.floor(width / (Array.from(String(l)).length * 0.6))));
    // a sub line whose words rise in one after another
    const wordsIn = (box, text, t, color) => {
      box.style.color = col(color, "#fff");
      String(text).normalize("NFC").split(/\s+/).filter(Boolean).forEach((w, i) => {
        const s = document.createElement("span"); s.className = "mg-rv-sw"; s.textContent = w; box.appendChild(s);
        gsap.set(s, { autoAlpha: 0, y: 26 });
        tl.fromTo(s, { autoAlpha: 0, y: 26 }, { autoAlpha: 1, y: 0, duration: 0.26, ease: "power2.out", immediateRender: false }, t + i * 0.07);
      });
    };

    const api = {
      /* ---------------- INTROS ---------------- */
      introKinetic({ lines, at = 0, dur = 1.8, color = "#ffffff", accent = "#ffc928", y = 640 }) {
        if (!Array.isArray(lines) || !lines.length) throw new Error("MG.introKinetic: lines must be a list of 1-3 texts");
        lines.slice(0, 3).forEach((l) => need("introKinetic", l, "every line"));
        const n = el("mg-ik", layer); n.style.top = y + "px"; gsap.set(n, { autoAlpha: 0 });
        const dim = el("mg-dim", layer); layer.insertBefore(dim, n); gsap.set(dim, { autoAlpha: 0 });   // under the title, not over it
        tl.fromTo(dim, { autoAlpha: 0 }, { autoAlpha: 0.45, duration: 0.15, immediateRender: false }, at);
        tl.to(dim, { autoAlpha: 0, duration: 0.25, immediateRender: false }, at + dur - 0.25);
        tl.set(n, { autoAlpha: 1 }, at);
        lines.slice(0, 3).forEach((l, i) => {
          const r = txt("mg-ik-l", n, l); r.style.color = i % 2 ? col(accent, "#ffc928") : col(color, "#fff");
          const len = Array.from(l).length; r.style.fontSize = Math.min(150, Math.floor(960 / (len * 0.62))) + "px";
          const t0 = at + 0.08 + i * 0.14;
          tl.fromTo(r, { autoAlpha: 0, scale: 2.2, y: -40 }, { autoAlpha: 1, scale: 1, y: 0, duration: 0.22, ease: "power4.in", immediateRender: false }, t0);
          tl.fromTo(r, { x: 0 }, { x: 8, duration: 0.04, yoyo: true, repeat: 3, immediateRender: false }, t0 + 0.22);
          tl.to(r, { y: -160, autoAlpha: 0, duration: 0.3, ease: "power3.in", immediateRender: false }, at + dur - 0.3 + i * 0.04);
        });
        tl.set(n, { autoAlpha: 0 }, at + dur + 0.2);
        return n;
      },

      introLogo({ text, logo = "", at = 0, dur = 2.0, color = "#ffffff", ring = "#ffc928", y = 760 }) {
        need("introLogo", text, "text");
        const n = el("mg-il", layer); n.style.top = y + "px"; gsap.set(n, { autoAlpha: 0 });
        const r = el("mg-il-ring", n); r.style.borderColor = col(ring, "#ffc928");
        let img = null;
        if (logo && /^assets\/[\w.\-\/]+\.(png|jpg|jpeg|webp)$/.test(logo) && !logo.includes("..")) { img = document.createElement("img"); img.className = "mg-il-img"; img.src = logo; n.appendChild(img); }
        const t = txt("mg-il-t", n, text); t.style.color = col(color, "#fff");
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(r, { scale: 0, autoAlpha: 1 }, { scale: 1, duration: 0.35, ease: "back.out(1.8)", immediateRender: false }, at + 0.05);
        if (img) tl.fromTo(img, { scale: 0.2, autoAlpha: 0, rotation: -20 }, { scale: 1, autoAlpha: 1, rotation: 0, duration: 0.4, ease: "back.out(2)", immediateRender: false }, at + 0.2);
        tl.fromTo(t, { autoAlpha: 0, letterSpacing: "0.6em", y: 30 }, { autoAlpha: 1, letterSpacing: "0.02em", y: 0, duration: 0.5, ease: "power3.out", immediateRender: false }, at + 0.35);
        tl.to(n, { autoAlpha: 0, scale: 1.15, duration: 0.3, ease: "power2.in", immediateRender: false }, at + dur - 0.3);
        return n;
      },

      introLowerThird({ name, sub = "", at = 0.3, dur = 2.6, bar = "#ffc928", y = 1180 }) {
        need("introLowerThird", name, "name");
        const n = el("mg-lt", layer); n.style.top = y + "px"; gsap.set(n, { autoAlpha: 0 });
        const b = el("mg-lt-bar", n); b.style.background = col(bar, "#ffc928");
        const a = txt("mg-lt-n", n, name); const s = sub ? txt("mg-lt-s", n, sub) : null;
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(b, { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, at);
        tl.fromTo(a, { x: -60, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, at + 0.12);
        if (s) tl.fromTo(s, { x: -40, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, at + 0.22);
        tl.to(n, { x: -1100, duration: 0.35, ease: "power3.in", immediateRender: false }, at + dur - 0.35);
        tl.set(n, { autoAlpha: 0 }, at + dur);
        return n;
      },

      /* ---------------- REVEAL INTROS ----------------
         Build-up reveals: layers enter one after another, the title is UNCOVERED (wipe / mask / outline / typing), not
         popped on as a card. All four take the same parameters, so the builder can swap one for another:
           { lines: ["1-2 dòng"], sub: "dòng phụ", kicker: "nhãn nhỏ", at, dur, color, accent, panel, y }
         Title font = CSS var --mg-font (the reel's text style), fallback Be Vietnam Pro. */
      introReveal({ lines, sub = "", kicker = "", at = 0, dur = 2.8, color = "#ffffff", accent = "#ffd400", panel = "#16181d", y = 620 }) {
        const L = revealLines("introReveal", lines);
        const n = el("mg-rv", layer); n.style.top = y + "px"; gsap.set(n, { autoAlpha: 0 });
        const dim = el("mg-dim", layer); layer.insertBefore(dim, n); gsap.set(dim, { autoAlpha: 0 });   // under the title, not over it
        tl.fromTo(dim, { autoAlpha: 0 }, { autoAlpha: 0.35, duration: 0.25, immediateRender: false }, at);
        tl.to(dim, { autoAlpha: 0, duration: 0.3, immediateRender: false }, at + dur - 0.3);
        tl.set(n, { autoAlpha: 1 }, at);
        let t = at + 0.08;
        if (kicker) {
          const k = txt("mg-rv-k", n, kicker); k.style.background = col(accent, "#ffd400"); k.style.color = col(panel, "#16181d");
          gsap.set(k, { scale: 0 });
          tl.fromTo(k, { scale: 0, rotation: -8 }, { scale: 1, rotation: -3, duration: 0.3, ease: "back.out(2.4)", immediateRender: false }, t);
          t += 0.22;
        }
        const rows = L.map((l, i) => {
          const w = el("mg-rv-w", n), r = txt("mg-rv-t mg-tf", w, l); r.style.color = col(color, "#fff");
          r.style.fontSize = fitSize(l, 140, 920) + "px";
          const bar = el("mg-rv-bar", w); bar.style.background = col(i % 2 ? color : accent, "#ffd400");
          gsap.set(r, { autoAlpha: 0 }); gsap.set(bar, { scaleX: 0, transformOrigin: "0% 50%" });
          const t0 = t + i * 0.32;
          // block wipe: the bar sweeps in, the text is set under it at full cover, the bar leaves to the right
          tl.set(bar, { transformOrigin: "0% 50%" }, t0);
          tl.fromTo(bar, { scaleX: 0 }, { scaleX: 1, duration: 0.24, ease: "power3.in", immediateRender: false }, t0);
          tl.set(r, { autoAlpha: 1 }, t0 + 0.24);
          tl.set(bar, { transformOrigin: "100% 50%" }, t0 + 0.24);
          tl.fromTo(bar, { scaleX: 1 }, { scaleX: 0, duration: 0.26, ease: "power3.out", immediateRender: false }, t0 + 0.24);
          tl.fromTo(r, { x: -24 }, { x: 0, duration: 0.35, ease: "power2.out", immediateRender: false }, t0 + 0.24);
          return w;
        });
        t += L.length * 0.32 + 0.2;
        const u = el("mg-rv-u", n); u.style.background = col(accent, "#ffd400"); gsap.set(u, { scaleX: 0, transformOrigin: "0% 50%" });
        tl.fromTo(u, { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power2.out", immediateRender: false }, t);
        if (sub) wordsIn(txt("mg-rv-s", n, ""), sub, t + 0.15, color);
        tl.to(n, { y: -90, autoAlpha: 0, duration: 0.32, ease: "power3.in", immediateRender: false }, at + dur - 0.32);
        tl.set(n, { autoAlpha: 0 }, at + dur + 0.05);
        return n;
      },

      introSplit({ lines, sub = "", kicker = "", at = 0, dur = 2.8, color = "#ffffff", accent = "#ffd400", panel = "#16181d", y = 680 }) {
        const L = revealLines("introSplit", lines);
        // two panels cover the frame, then part (top up, bottom down) and uncover the footage + the title rising letter by letter
        const p1 = el("mg-sp-p mg-sp-top", layer), p2 = el("mg-sp-p mg-sp-bot", layer);
        p1.style.background = col(panel, "#16181d"); p2.style.background = col(accent, "#ffd400");
        gsap.set([p1, p2], { autoAlpha: 0 });
        tl.set([p1, p2], { autoAlpha: 1 }, at);
        tl.fromTo(p1, { yPercent: 0 }, { yPercent: -101, duration: 0.5, ease: "power4.inOut", immediateRender: false }, at + 0.12);
        tl.fromTo(p2, { yPercent: 0 }, { yPercent: 101, duration: 0.5, ease: "power4.inOut", immediateRender: false }, at + 0.12);
        tl.set([p1, p2], { autoAlpha: 0 }, at + 0.7);
        const n = el("mg-sl", layer); n.style.top = y + "px"; gsap.set(n, { autoAlpha: 0 });
        // a dim like the other reveals, so the letters read over a busy wall
        const dim = el("mg-dim", layer); layer.insertBefore(dim, n); gsap.set(dim, { autoAlpha: 0 });   // under the title, not over it
        tl.fromTo(dim, { autoAlpha: 0 }, { autoAlpha: 0.4, duration: 0.25, immediateRender: false }, at + 0.3);
        tl.to(dim, { autoAlpha: 0, duration: 0.3, immediateRender: false }, at + dur - 0.3);
        tl.set(n, { autoAlpha: 1 }, at + 0.3);
        if (kicker) {
          const k = txt("mg-sl-k", n, kicker); k.style.color = col(accent, "#ffd400");
          tl.fromTo(k, { autoAlpha: 0, letterSpacing: "0.5em" }, { autoAlpha: 1, letterSpacing: "0.12em", duration: 0.4, ease: "power2.out", immediateRender: false }, at + 0.35);
        }
        let t = at + 0.45;
        L.forEach((l, i) => {
          const row = el("mg-sl-r mg-tf", n); row.style.fontSize = fitSize(l, 132, 920) + "px";
          const ch = Array.from(String(l).normalize("NFC"));
          const step = Math.min(0.04, 0.6 / Math.max(1, ch.length));
          ch.forEach((c, j) => {
            const m = el("mg-sl-m", row), s = txt("mg-sl-c", m, c === " " ? " " : c); s.style.color = col(i % 2 ? accent : color, "#fff");
            gsap.set(s, { yPercent: 110 });
            tl.fromTo(s, { yPercent: 110 }, { yPercent: 0, duration: 0.32, ease: "power3.out", immediateRender: false }, t + j * step);
          });
          t += ch.length * step + 0.12;
        });
        const line = el("mg-sl-line", n); line.style.background = col(accent, "#ffd400"); gsap.set(line, { scaleX: 0 });
        tl.fromTo(line, { scaleX: 0 }, { scaleX: 1, duration: 0.35, ease: "power2.out", immediateRender: false }, t);
        if (sub) wordsIn(txt("mg-rv-s", n, ""), sub, t + 0.2, color);
        tl.to(n, { autoAlpha: 0, scale: 1.08, duration: 0.3, ease: "power2.in", immediateRender: false }, at + dur - 0.3);
        tl.set(n, { autoAlpha: 0 }, at + dur + 0.05);
        return n;
      },

      introBox({ lines, sub = "", kicker = "", at = 0, dur = 2.8, color = "#ffffff", accent = "#ffd400", panel = "#16181d", y = 600 }) {
        const L = revealLines("introBox", lines);
        const n = el("mg-bx", layer); n.style.top = y + "px"; gsap.set(n, { autoAlpha: 0 });
        const dim = el("mg-dim", layer); layer.insertBefore(dim, n); gsap.set(dim, { autoAlpha: 0 });   // under the title, not over it
        tl.fromTo(dim, { autoAlpha: 0 }, { autoAlpha: 0.3, duration: 0.25, immediateRender: false }, at);
        tl.to(dim, { autoAlpha: 0, duration: 0.3, immediateRender: false }, at + dur - 0.3);
        tl.set(n, { autoAlpha: 1 }, at);
        // the frame draws itself (stroke offset), then the lines slide in inside it, the tag lands on its corner
        const W = 900, H = 150 + L.length * 150 + (sub ? 80 : 0), P = 2 * (W + H);
        const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
        svg.setAttribute("width", W + 20); svg.setAttribute("height", H + 20); svg.setAttribute("class", "mg-bx-svg");
        const rc = document.createElementNS("http://www.w3.org/2000/svg", "rect");
        rc.setAttribute("x", 10); rc.setAttribute("y", 10); rc.setAttribute("width", W); rc.setAttribute("height", H); rc.setAttribute("rx", 28);
        rc.setAttribute("fill", "none"); rc.setAttribute("stroke", col(accent, "#ffd400")); rc.setAttribute("stroke-width", 12);
        rc.setAttribute("stroke-dasharray", P); svg.appendChild(rc); n.appendChild(svg);
        gsap.set(rc, { attr: { "stroke-dashoffset": P } });
        tl.fromTo(rc, { attr: { "stroke-dashoffset": P } }, { attr: { "stroke-dashoffset": 0 }, duration: 0.7, ease: "power2.inOut", immediateRender: false }, at + 0.05);
        const inner = el("mg-bx-in", n); inner.style.height = H + "px";
        L.forEach((l, i) => {
          const w = el("mg-rv-w", inner), r = txt("mg-bx-t mg-tf", w, l); r.style.color = col(i % 2 ? accent : color, "#fff");
          r.style.fontSize = fitSize(l, 124, 800) + "px"; gsap.set(r, { xPercent: -105 });
          tl.fromTo(r, { xPercent: -105 }, { xPercent: 0, duration: 0.42, ease: "power3.out", immediateRender: false }, at + 0.45 + i * 0.22);
        });
        if (sub) wordsIn(txt("mg-rv-s", inner, ""), sub, at + 0.6 + L.length * 0.22, color);
        if (kicker) {
          const k = txt("mg-bx-k", n, kicker); k.style.background = col(accent, "#ffd400"); k.style.color = col(panel, "#16181d");
          gsap.set(k, { scale: 0 });
          tl.fromTo(k, { scale: 0, rotation: 14 }, { scale: 1, rotation: 6, duration: 0.3, ease: "back.out(2.6)", immediateRender: false }, at + 0.75);
        }
        tl.to(n, { autoAlpha: 0, scale: 1.1, duration: 0.3, ease: "power2.in", immediateRender: false }, at + dur - 0.3);
        tl.set(n, { autoAlpha: 0 }, at + dur + 0.05);
        return n;
      },

      introType({ lines, sub = "", kicker = "", at = 0, dur = 2.8, color = "#ffffff", accent = "#ffd400", panel = "#16181d", y = 640 }) {
        const L = revealLines("introType", lines);
        const n = el("mg-ty", layer); n.style.top = y + "px"; gsap.set(n, { autoAlpha: 0 });
        const dim = el("mg-dim", layer); layer.insertBefore(dim, n); gsap.set(dim, { autoAlpha: 0 });   // under the title, not over it
        tl.fromTo(dim, { autoAlpha: 0 }, { autoAlpha: 0.4, duration: 0.2, immediateRender: false }, at);
        tl.to(dim, { autoAlpha: 0, duration: 0.3, immediateRender: false }, at + dur - 0.3);
        tl.set(n, { autoAlpha: 1 }, at);
        if (kicker) { const k = txt("mg-ty-k", n, kicker); k.style.color = col(accent, "#ffd400"); tl.fromTo(k, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.2, immediateRender: false }, at + 0.05); }
        // letters typed one by one with a block cursor, then a marker swipe behind the last line
        const total = L.reduce((s, l) => s + Array.from(l).length, 0);
        const step = Math.min(0.055, 1.1 / Math.max(1, total));
        let t = at + 0.2, last = null, lastRow = null;
        L.forEach((l, i) => {
          const row = el("mg-ty-r mg-tf", n); row.style.fontSize = fitSize(l, 128, 900) + "px"; row.style.color = col(color, "#fff");
          const mk = el("mg-ty-mk", row); mk.style.background = col(i === L.length - 1 ? accent : panel, "#ffd400"); gsap.set(mk, { scaleX: 0, transformOrigin: "0% 50%" });
          Array.from(String(l).normalize("NFC")).forEach((c) => {
            const s = txt("mg-ty-c", row, c === " " ? " " : c); gsap.set(s, { autoAlpha: 0 });
            tl.set(s, { autoAlpha: 1 }, t); t += step; last = s;
          });
          lastRow = { mk, row, i };
          t += 0.1;
        });
        const cur = el("mg-ty-cur", lastRow ? lastRow.row : n); cur.style.background = col(accent, "#ffd400"); gsap.set(cur, { autoAlpha: 0 });
        tl.set(cur, { autoAlpha: 1 }, at + 0.2);
        tl.fromTo(cur, { autoAlpha: 1 }, { autoAlpha: 0, duration: 0.14, yoyo: true, repeat: 7, immediateRender: false }, t);
        tl.set(cur, { autoAlpha: 0 }, t + 1.2);
        if (lastRow) {
          tl.fromTo(lastRow.mk, { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power2.out", immediateRender: false }, t + 0.05);
          tl.set(lastRow.row, { color: col(panel, "#16181d") }, t + 0.2);
        }
        if (sub) wordsIn(txt("mg-rv-s", n, ""), sub, t + 0.3, color);
        tl.to(n, { autoAlpha: 0, y: -60, duration: 0.3, ease: "power2.in", immediateRender: false }, at + dur - 0.3);
        tl.set(n, { autoAlpha: 0 }, at + dur + 0.05);
        return n;
      },

      /* ---------------- THUMBNAIL + ACCENTS ---------------- */
      // designed cover for the first ~1 s: fully drawn ON FRAME 0 (the platform cover), product frame behind,
      // big hook text in the reel's title font, kicker tag, accent bar; leaves quickly so the reveal can build
      thumbCard({ lines, sub = "", kicker = "", at = 0, dur = 0.95, color = "#ffffff", accent = "#ffd400", panel = "#16181d", y = 560 }) {
        const L = revealLines("thumbCard", lines);
        const shade = el("mg-th-shade", layer);
        const n = el("mg-th", layer); n.style.top = y + "px";
        // at 0 it is visible from page load: frame 0 must never depend on a set AT time 0 being rendered by the seek
        if (at > 0.01) { gsap.set([shade, n], { autoAlpha: 0 }); tl.set([shade, n], { autoAlpha: 1 }, at); }
        if (kicker) { const k = txt("mg-rv-k", n, kicker); k.style.background = col(accent, "#ffd400"); k.style.color = col(panel, "#16181d"); k.style.transform = "rotate(-3deg)"; }
        L.forEach((l, i) => { const r = txt("mg-th-t mg-tf", n, l); r.style.color = col(i % 2 ? accent : color, "#fff"); r.style.fontSize = fitSize(l, 150, 960) + "px"; });
        const bar = el("mg-rv-u", n); bar.style.background = col(accent, "#ffd400");
        if (sub) { const s = txt("mg-rv-s", n, sub); s.style.color = col(color, "#fff"); }
        tl.to(n, { autoAlpha: 0, scale: 1.12, duration: 0.18, ease: "power2.in", immediateRender: false }, at + dur - 0.18);
        tl.to(shade, { autoAlpha: 0, duration: 0.2, immediateRender: false }, at + dur - 0.18);
        tl.set([shade, n], { autoAlpha: 0 }, at + dur + 0.02);
        return n;
      },

      // a soft dark band behind a text effect so it reads over a busy background (a big sign on the wall behind the speaker);
      // top = the band's top edge, h = its height
      plate({ at, dur, top = 120, h = 640 }) {
        const p = el("mg-plate", layer); p.style.top = Math.max(0, top) + "px"; p.style.height = h + "px";
        layer.insertBefore(p, layer.firstChild);   // under every text layer
        gsap.set(p, { autoAlpha: 0 });
        tl.fromTo(p, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.15, immediateRender: false }, at);
        tl.to(p, { autoAlpha: 0, duration: 0.2, immediateRender: false }, at + Math.max(0.3, dur - 0.2));
        return p;
      },

      // a diagonal light band sweeps across the frame (intro accent)
      shine({ at, dur = 0.8 }) {
        const g = el("mg-shine", layer); gsap.set(g, { autoAlpha: 0, xPercent: -120 });
        tl.set(g, { autoAlpha: 1 }, at);
        tl.fromTo(g, { xPercent: -120 }, { xPercent: 120, duration: dur, ease: "power2.inOut", immediateRender: false }, at);
        tl.set(g, { autoAlpha: 0 }, at + dur + 0.02);
        return g;
      },

      // confetti burst from the bottom centre (outro accent); seeded, so every render is the same
      confetti({ at, dur = 2.0, n = 40, colors = ["#ffd400", "#e61e2a", "#ffffff"], seed = 11 }) {
        const box = el("mg-cf", layer); gsap.set(box, { autoAlpha: 0 });
        let r = seed >>> 0; const rnd = () => { r = (r * 1664525 + 1013904223) >>> 0; return r / 4294967296; };
        tl.set(box, { autoAlpha: 1 }, at);
        for (let i = 0; i < Math.min(60, Math.max(10, n | 0)); i++) {
          const p = el("mg-cf-p", box); p.style.background = col(colors[i % colors.length], "#ffd400");
          const dx = (rnd() - 0.5) * 1100, up = 900 + rnd() * 700, rot = (rnd() - 0.5) * 900, t0 = at + rnd() * 0.25;
          gsap.set(p, { x: 0, y: 0, rotation: 0 });
          tl.fromTo(p, { x: 0, y: 0, rotation: 0 }, { x: dx, y: -up, rotation: rot, duration: 0.7, ease: "power3.out", immediateRender: false }, t0);
          tl.to(p, { y: -up + 500 + rnd() * 400, x: dx * 1.15, rotation: rot * 1.6, duration: Math.max(0.6, dur - 0.75), ease: "power1.in", immediateRender: false }, t0 + 0.7);
        }
        tl.set(box, { autoAlpha: 0 }, at + dur + 0.3);
        return box;
      },

      // slow rotating light rays behind the ending (outro accent)
      rays({ at, dur = 2.4, color = "#ffd400" }) {
        const g = el("mg-rays", layer); g.style.background = "repeating-conic-gradient(from 0deg, " + col(color, "#ffd400") + "55 0deg 10deg, transparent 10deg 24deg)";
        gsap.set(g, { autoAlpha: 0, rotation: 0, scale: 0.6 });
        tl.fromTo(g, { autoAlpha: 0, scale: 0.6 }, { autoAlpha: 0.55, scale: 1, duration: 0.4, ease: "power2.out", immediateRender: false }, at);
        tl.fromTo(g, { rotation: 0 }, { rotation: 40, duration: dur, ease: "none", immediateRender: false }, at);
        tl.to(g, { autoAlpha: 0, duration: 0.3, immediateRender: false }, at + dur - 0.3);
        return g;
      },

      /* ---------------- OUTROS ---------------- */
      outroCard({ lines, logo = "", at, dur = 2.6, color = "#d9262e", ink = "#ffffff" }) {
        if (!Array.isArray(lines) || !lines.length) throw new Error("MG.outroCard: lines must be a list of 1-3 texts");
        lines.slice(0, 3).forEach((l) => need("outroCard", l, "every line"));
        const n = el("mg-oc", layer); gsap.set(n, { autoAlpha: 0 }); n.style.background = col(color, "#d9262e");
        if (logo && /^assets\/[\w.\-\/]+\.(png|jpg|jpeg|webp)$/.test(logo) && !logo.includes("..")) { const img = document.createElement("img"); img.className = "mg-oc-img"; img.src = logo; n.appendChild(img); }
        const ls = lines.slice(0, 3).map((l, i) => { const t = txt(i ? "mg-oc-s" : "mg-oc-t", n, l); t.style.color = col(ink, "#fff"); return t; });
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { yPercent: 105 }, { yPercent: 0, duration: 0.4, ease: "power4.out", immediateRender: false }, at);
        ls.forEach((t, i) => tl.fromTo(t, { autoAlpha: 0, y: 40 }, { autoAlpha: 1, y: 0, duration: 0.3, ease: "power3.out", immediateRender: false }, at + 0.25 + i * 0.12));
        tl.set(n, { autoAlpha: 0 }, at + dur + 5);
        return n;
      },

      outroFollow({ text, handle = "", at, dur = 2.6, pill = "#ffffff", ink = "#16181d", y = 1180 }) {
        need("outroFollow", text, "text");
        const n = el("mg-of", layer); n.style.top = y + "px"; gsap.set(n, { autoAlpha: 0 });
        const p = txt("mg-of-p", n, text); p.style.background = col(pill, "#fff"); p.style.color = col(ink, "#16181d");
        const h = handle ? txt("mg-of-h", n, handle) : null;
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(p, { scale: 0, rotation: -8 }, { scale: 1, rotation: 0, duration: 0.35, ease: "back.out(2.2)", immediateRender: false }, at + 0.05);
        tl.fromTo(p, { scale: 1 }, { scale: 1.07, duration: 0.25, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }, at + 0.6);
        if (h) tl.fromTo(h, { autoAlpha: 0, y: 30 }, { autoAlpha: 1, y: 0, duration: 0.3, immediateRender: false }, at + 0.3);
        tl.set(n, { autoAlpha: 0 }, at + dur + 5);
        return n;
      },

      /* ---------------- FEATURE EFFECTS (showing a product) ---------------- */
      // arrow + label pointing at a point of the picture (x, y = the thing the label is about)
      callout({ text, x = 540, y = 900, at, dur = 2.4, color = "#d9262e", ink = "#ffffff", side = "auto" }) {
        need("callout", text, "text");
        const left = side === "left" || (side === "auto" && x > 540);
        const n = el("mg-co", layer); gsap.set(n, { autoAlpha: 0 });
        const dot = el("mg-co-dot", n); dot.style.left = x - 18 + "px"; dot.style.top = y - 18 + "px"; dot.style.borderColor = col(color, "#d9262e");
        const lx = left ? Math.max(60, x - 470) : Math.min(x + 90, 1020 - 400), ly = Math.max(160, y - 170);
        const line = el("mg-co-line", n); line.style.background = col(color, "#d9262e");
        const dx = (left ? lx + 400 : lx) - x, dy = ly + 40 - y, len = Math.hypot(dx, dy);
        line.style.left = x + "px"; line.style.top = y + "px"; line.style.width = len + "px"; gsap.set(line, { rotation: Math.atan2(dy, dx) * 180 / Math.PI, transformOrigin: "0% 50%" });
        const lab = txt("mg-co-lab", n, text); lab.style.left = lx + "px"; lab.style.top = ly + "px"; lab.style.background = col(color, "#d9262e"); lab.style.color = col(ink, "#fff");
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(dot, { scale: 0 }, { scale: 1, duration: 0.2, ease: "back.out(3)", immediateRender: false }, at);
        tl.fromTo(dot, { scale: 1 }, { scale: 1.25, duration: 0.35, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }, at + 0.25);
        tl.fromTo(line, { scaleX: 0 }, { scaleX: 1, duration: 0.25, ease: "power2.out", immediateRender: false }, at + 0.12);
        tl.fromTo(lab, { autoAlpha: 0, scale: 0.6 }, { autoAlpha: 1, scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }, at + 0.3);
        tl.to(n, { autoAlpha: 0, duration: 0.2, immediateRender: false }, at + dur - 0.2);
        return n;
      },

      // a map-pin chip that slides in from the left (size, origin, a key fact)
      pinLabel({ text, y = 320, at, dur = 2.4, color = "#d9262e" }) {
        need("pinLabel", text, "text");
        const n = el("mg-pin", layer); n.style.top = y + "px"; gsap.set(n, { autoAlpha: 0 });
        const pin = el("mg-pin-i", n); pin.style.background = col(color, "#d9262e");
        txt("mg-pin-t", n, text);
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { x: -700 }, { x: 0, duration: 0.35, ease: "power3.out", immediateRender: false }, at);
        tl.fromTo(pin, { y: -60 }, { y: 0, duration: 0.3, ease: "bounce.out", immediateRender: false }, at + 0.2);
        tl.to(n, { x: -700, duration: 0.3, ease: "power3.in", immediateRender: false }, at + dur - 0.3);
        tl.set(n, { autoAlpha: 0 }, at + dur);
        return n;
      },

      // product / dish name, big two-tone title that pops in (e.g. «Chăn bông mùa đông»)
      productTitle({ text, sub = "", y = 1100, at, dur = 2.2, color = "#d9262e", outline = "#ffffff" }) {
        need("productTitle", text, "text");
        const n = el("mg-pt", layer); n.style.top = y + "px"; gsap.set(n, { autoAlpha: 0 });
        const t = txt("mg-pt-t", n, text); t.style.color = col(color, "#d9262e"); t.style.webkitTextStroke = "4px " + col(outline, "#fff");
        const len = Array.from(String(text)).length; t.style.fontSize = Math.min(120, Math.floor(1700 / Math.max(6, len))) + "px";
        const s = sub ? txt("mg-pt-s", n, sub) : null;
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(t, { scale: 0.3, rotation: -6, autoAlpha: 0 }, { scale: 1, rotation: -3, autoAlpha: 1, duration: 0.3, ease: "back.out(2.4)", immediateRender: false }, at);
        if (s) tl.fromTo(s, { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, duration: 0.25, immediateRender: false }, at + 0.2);
        tl.to(n, { autoAlpha: 0, scale: 0.9, duration: 0.2, immediateRender: false }, at + dur - 0.2);
        return n;
      },

      // carousel: 2-4 feature cards (title + still from the clip) slide past one after another
      featureCarousel({ items, imgs = [], at, dur = 3.6, y = 260, color = "#ffffff", ink = "#16181d", accent = "#ffd400" }) {
        if (!Array.isArray(items) || items.length < 2) throw new Error("MG.featureCarousel: items must list 2-4 features");
        items.slice(0, 4).forEach((x) => need("featureCarousel", x, "every item"));
        const n = el("mg-fc", layer); n.style.top = y + "px"; gsap.set(n, { autoAlpha: 0 });
        const k = Math.min(4, items.length), per = (dur - 0.4) / k;
        tl.set(n, { autoAlpha: 1 }, at);
        items.slice(0, k).forEach((it, i) => {
          const c = el("mg-fc-c", n); c.style.background = col(color, "#fff");
          // a card shows a picture ONLY when the builder passed one for THIS item (a product-only frame); otherwise it is
          // a designed text card 
          const im = imgs[i];
          if (im && /^assets\/[\w.\-\/]+\.(png|jpg|jpeg|webp)$/.test(im) && !im.includes("..")) { const p = el("mg-fc-img", c); p.style.backgroundImage = "url(" + im + ")"; }
          else { c.classList.add("mg-fc-chu"); const s = el("mg-fc-stripe", c); s.style.background = col(accent, "#ffd400"); }
          const n2 = txt("mg-fc-n", c, String(i + 1).padStart(2, "0")); n2.style.color = col(ink, "#16181d");
          const t = txt("mg-fc-t", c, it); t.style.color = col(ink, "#16181d");
          gsap.set(c, { x: 1100, autoAlpha: 0 });
          const t0 = at + 0.1 + i * per;
          tl.set(c, { autoAlpha: 1 }, t0);   // a from-only autoAlpha in fromTo is not applied: show the card with its own set
          tl.fromTo(c, { x: 1100, rotation: 4 }, { x: 0, rotation: 0, duration: 0.3, ease: "power3.out", immediateRender: false }, t0);
          tl.to(c, { x: -1100, rotation: -4, duration: 0.3, ease: "power3.in", immediateRender: false }, t0 + per - 0.05);
        });
        tl.set(n, { autoAlpha: 0 }, at + dur + 0.3);
        return n;
      },

      // twinkles over the frame (the sample's sparkle on fabric / packaging); seeded so every render is the same
      // snowfall over the whole frame: soft round flakes in three depths fall and sway; the screen is already snowing at `at`
      snow({ at, dur = 3.5, n = 110, color = "#ffffff", seed = 5 }) {
        const box = el("mg-sn", layer); gsap.set(box, { autoAlpha: 0 });
        let r = seed >>> 0; const rnd = () => { r = (r * 1664525 + 1013904223) >>> 0; return r / 4294967296; };
        tl.fromTo(box, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3, immediateRender: false }, at);
        const k = Math.min(120, Math.max(10, n | 0));
        for (let i = 0; i < k; i++) {
          const depth = rnd(); const size = Math.round(8 + depth * 20); const fall = 3.6 - depth * 1.6;   // near flakes: big, fast
          const f = el("mg-sn-f", box); f.style.width = f.style.height = size + "px"; f.style.left = Math.round(rnd() * 1080) + "px";
          f.style.background = col(color, "#fff"); f.style.opacity = (0.45 + depth * 0.5).toFixed(2);
          if (depth < 0.35) f.style.filter = "blur(2px)";
          const y0 = -40 - rnd() * 1960;            // spread over a full screen height above, so it is snowing from the first frame
          const drift = (rnd() - 0.5) * 160;
          gsap.set(f, { y: y0 + 1960 * Math.min(1, 0.3 / fall), x: 0 });
          tl.to(f, { y: y0 + 1960 * ((dur + 0.3) / fall), x: drift, duration: dur + 0.3, ease: "none", immediateRender: false }, at);
        }
        tl.to(box, { autoAlpha: 0, duration: 0.4, immediateRender: false }, at + dur - 0.1);
        tl.set(box, { autoAlpha: 0 }, at + dur + 0.3);
        return box;
      },
      sparkle({ at, dur = 1.8, n = 22, color = "#ffffff", seed = 7 }) {
        const box = el("mg-sp", layer); gsap.set(box, { autoAlpha: 0 });
        let r = seed >>> 0; const rnd = () => { r = (r * 1664525 + 1013904223) >>> 0; return r / 4294967296; };
        tl.set(box, { autoAlpha: 1 }, at);
        for (let i = 0; i < Math.min(30, Math.max(4, n | 0)); i++) {
          const s = el("mg-sp-s", box); s.style.left = Math.round(80 + rnd() * 920) + "px"; s.style.top = Math.round(200 + rnd() * 1300) + "px";
          s.style.background = col(color, "#fff"); const z = 0.5 + rnd();
          gsap.set(s, { scale: 0, rotation: 45 });
          const t0 = at + rnd() * Math.max(0.2, dur - 0.6);
          tl.fromTo(s, { scale: 0 }, { scale: z, duration: 0.25, ease: "power2.out", immediateRender: false }, t0);
          tl.to(s, { scale: 0, duration: 0.3, ease: "power2.in", immediateRender: false }, t0 + 0.3);
        }
        tl.set(box, { autoAlpha: 0 }, at + dur + 0.1);
        return box;
      },

      // «lồng ghép»: animate a picture-in-picture frame whose <video> the builder placed in #pipN (untimed wrapper)
      pip({ el: id, at, dur, side = "right", y = 260 }) {
        const w = document.getElementById(id); if (!w) throw new Error("MG.pip: no element " + id);
        w.style.top = y + "px"; w.style[side === "left" ? "left" : "right"] = "48px";
        gsap.set(w, { autoAlpha: 0 });
        const off = side === "left" ? -560 : 560;
        tl.set(w, { autoAlpha: 1 }, at);
        tl.fromTo(w, { x: off, rotation: side === "left" ? -6 : 6 }, { x: 0, rotation: 0, duration: 0.35, ease: "back.out(1.6)", immediateRender: false }, at);
        tl.to(w, { x: off, duration: 0.3, ease: "power3.in", immediateRender: false }, at + dur - 0.3);
        tl.set(w, { autoAlpha: 0 }, at + dur);
        return w;
      },

      /* ---------------- TRANSITIONS (peak on the cut T) ---------------- */
      cover({ at, colors = ["#ffc928", "#16181d"], dur = 0.5 }) {
        const h = dur / 2, ps = colors.slice(0, 3).map((c, i) => { const d = el("mg-panel", layer); d.style.background = col(c, "#ffc928"); gsap.set(d, { x: -1100, autoAlpha: 0 }); return d; });
        ps.forEach((d, i) => {
          tl.set(d, { autoAlpha: 1 }, at - h - 0.01);
          tl.fromTo(d, { x: -1100 }, { x: 0, duration: h, ease: "power3.in", immediateRender: false }, at - h + i * 0.04 - (ps.length - 1) * 0.04);
          tl.fromTo(d, { x: 0 }, { x: 1100, duration: h, ease: "power3.out", immediateRender: false }, at + i * 0.04);
          tl.set(d, { autoAlpha: 0 }, at + h + 0.2);
        });
        return layer;
      },

      blocks({ at, n = 6, colors = ["#ffc928", "#16181d"], dur = 0.5 }) {
        const k = Math.max(3, Math.min(12, n | 0)), H = Math.ceil(1920 / k), h = dur / 2, st = 0.025;
        for (let i = 0; i < k; i++) {
          const d = el("mg-strip", layer); d.style.top = i * H + "px"; d.style.height = H + 1 + "px"; d.style.background = col(colors[i % colors.length], "#ffc928");
          gsap.set(d, { x: 1100, autoAlpha: 0 });
          tl.set(d, { autoAlpha: 1 }, at - h - k * st);
          tl.fromTo(d, { x: 1100 }, { x: 0, duration: h, ease: "power3.in", immediateRender: false }, at - h - (k - 1 - i) * st);
          tl.fromTo(d, { x: 0 }, { x: -1100, duration: h, ease: "power3.out", immediateRender: false }, at + i * st);
          tl.set(d, { autoAlpha: 0 }, at + h + k * st + 0.05);
        }
        return layer;
      },

      blur({ at, dur = 0.5, amount = 28 }) {
        const h = dur / 2;
        tl.fromTo(stage, { filter: "blur(0px)", scale: 1 }, { filter: "blur(" + amount + "px)", scale: 1.06, duration: h, ease: "power2.in", immediateRender: false }, at - h);
        tl.fromTo(stage, { filter: "blur(" + amount + "px)", scale: 1.06 }, { filter: "blur(0px)", scale: 1, duration: h, ease: "power2.out", immediateRender: false }, at);
        return stage;
      },

      zoomThrough({ at, dur = 0.5 }) {
        const h = dur / 2;
        tl.fromTo(stage, { scale: 1, filter: "blur(0px)" }, { scale: 1.8, filter: "blur(18px)", duration: h, ease: "power3.in", immediateRender: false }, at - h);
        tl.fromTo(stage, { scale: 1.8, filter: "blur(18px)" }, { scale: 1, filter: "blur(0px)", duration: h, ease: "power3.out", immediateRender: false }, at);   // never under 1: a smaller stage shows black edges
        return stage;
      },

      lightLeak({ at, dur = 0.7, color = "#ffb347" }) {
        const h = dur / 2, g = el("mg-leak", layer); g.style.background = "radial-gradient(closest-side, " + col(color, "#ffb347") + "ee, " + col(color, "#ffb347") + "00)";
        gsap.set(g, { autoAlpha: 0, x: -900 });
        tl.fromTo(g, { autoAlpha: 0, x: -900 }, { autoAlpha: 1, x: 0, duration: h, ease: "sine.in", immediateRender: false }, at - h);
        tl.fromTo(g, { autoAlpha: 1, x: 0 }, { autoAlpha: 0, x: 900, duration: h, ease: "sine.out", immediateRender: false }, at);
        tl.fromTo(stage, { filter: "brightness(1)" }, { filter: "brightness(1.9)", duration: h, ease: "sine.in", immediateRender: false }, at - h);
        tl.fromTo(stage, { filter: "brightness(1.9)" }, { filter: "brightness(1)", duration: h, ease: "sine.out", immediateRender: false }, at);
        return g;
      },

      whip({ at, dur = 0.4, dir = 1 }) {
        const h = dur / 2, s = dir < 0 ? -1 : 1;
        // the slide is paired with a scale so the shifted stage still covers the frame: at x 420 a 1080 px stage needs
        // scale >= 1 + 2*420/1080 ~ 1.78, else a 420 px black strip shows for ~0.2 s
        tl.fromTo(stage, { x: 0, scale: 1, filter: "blur(0px)" }, { x: -420 * s, scale: 1.85, filter: "blur(24px)", duration: h, ease: "power3.in", immediateRender: false }, at - h);
        tl.fromTo(stage, { x: 420 * s, scale: 1.85, filter: "blur(24px)" }, { x: 0, scale: 1, filter: "blur(0px)", duration: h, ease: "power3.out", immediateRender: false }, at);
        return stage;
      },

      // circle iris: two rings grow from the centre to cover the cut, then shrink away
      iris({ at, colors = ["#ffc928", "#16181d"], dur = 0.6 }) {
        const h = dur / 2;
        colors.slice(0, 2).forEach((c, i) => {
          const d = el("mg-iris", layer); d.style.background = col(c, "#ffc928"); gsap.set(d, { scale: 0, autoAlpha: 0 });
          tl.set(d, { autoAlpha: 1 }, at - h - 0.01);
          tl.fromTo(d, { scale: 0 }, { scale: 1, duration: h - i * 0.06, ease: "power3.in", immediateRender: false }, at - h + i * 0.06);
          tl.fromTo(d, { scale: 1 }, { scale: 0, duration: h - i * 0.06, ease: "power3.out", immediateRender: false }, at + (1 - i) * 0.06);
          tl.set(d, { autoAlpha: 0 }, at + h + 0.05);
        });
        return layer;
      },

      // curtain: vertical strips drop from the top over the cut and carry on down
      curtain({ at, n = 5, colors = ["#ffc928", "#16181d"], dur = 0.56 }) {
        const k = Math.max(3, Math.min(9, n | 0)), W = Math.ceil(1080 / k), h = dur / 2, st = 0.03;
        for (let i = 0; i < k; i++) {
          const d = el("mg-strip-v", layer); d.style.left = i * W + "px"; d.style.width = W + 1 + "px"; d.style.background = col(colors[i % colors.length], "#ffc928");
          gsap.set(d, { yPercent: -101, autoAlpha: 0 });
          tl.set(d, { autoAlpha: 1 }, at - h - k * st);
          tl.fromTo(d, { yPercent: -101 }, { yPercent: 0, duration: h, ease: "power3.in", immediateRender: false }, at - h - (k - 1 - i) * st);
          tl.fromTo(d, { yPercent: 0 }, { yPercent: 101, duration: h, ease: "power3.out", immediateRender: false }, at + i * st);
          tl.set(d, { autoAlpha: 0 }, at + h + k * st + 0.05);
        }
        return layer;
      },

      // starburst sticker with a short text («MỚI VỀ», «2 cỡ», «Giảm 20%» — only words the clip or the user gave)
      badge({ text, x = 800, y = 440, at, dur = 2.0, color = "#e61e2a", ink = "#ffffff" }) {
        need("badge", text, "text");
        const n = el("mg-bd", layer); n.style.left = x - 150 + "px"; n.style.top = y - 150 + "px"; gsap.set(n, { autoAlpha: 0 });
        [0, 45].forEach((r) => { const s = el("mg-bd-s", n); s.style.background = col(color, "#e61e2a"); gsap.set(s, { rotation: r }); });
        const t = txt("mg-bd-t mg-tf", n, text); t.style.color = col(ink, "#fff");
        t.style.fontSize = Math.max(34, Math.min(64, Math.floor(420 / Math.max(3, Array.from(String(text)).length)))) + "px";
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { scale: 0, rotation: -40 }, { scale: 1, rotation: -8, duration: 0.35, ease: "back.out(2.6)", immediateRender: false }, at);
        tl.fromTo(n, { rotation: -8 }, { rotation: 4, duration: 0.3, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }, at + 0.4);
        tl.to(n, { scale: 0, duration: 0.2, ease: "power2.in", immediateRender: false }, at + dur - 0.2);
        tl.set(n, { autoAlpha: 0 }, at + dur);
        return n;
      },

      // checklist card: 2-4 points, each tick pops then its text slides in (the features the person names)
      checklist({ items, y = 340, at, dur = 3.2, color = "#ffffff", ink = "#16181d", tick = "#1fa83a" }) {
        if (!Array.isArray(items) || items.length < 2) throw new Error("MG.checklist: items must list 2-4 points");
        items.slice(0, 4).forEach((x) => need("checklist", x, "every item"));
        const k = Math.min(4, items.length);
        const n = el("mg-ck", layer); n.style.top = y + "px"; n.style.background = col(color, "#fff"); gsap.set(n, { autoAlpha: 0 });
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { scaleY: 0, transformOrigin: "50% 0%" }, { scaleY: 1, duration: 0.28, ease: "power3.out", immediateRender: false }, at);
        const per = Math.max(0.3, (dur - 0.9) / k);
        items.slice(0, k).forEach((it, i) => {
          const r = el("mg-ck-r", n), c = el("mg-ck-c", r); c.style.background = col(tick, "#1fa83a");
          const t = txt("mg-ck-t", r, it); t.style.color = col(ink, "#16181d");
          gsap.set(c, { scale: 0 }); gsap.set(t, { autoAlpha: 0, x: -30 });
          const t0 = at + 0.3 + i * per;
          tl.fromTo(c, { scale: 0 }, { scale: 1, duration: 0.22, ease: "back.out(3)", immediateRender: false }, t0);
          tl.fromTo(t, { autoAlpha: 0, x: -30 }, { autoAlpha: 1, x: 0, duration: 0.25, ease: "power2.out", immediateRender: false }, t0 + 0.08);
        });
        tl.to(n, { autoAlpha: 0, y: -40, duration: 0.25, immediateRender: false }, at + dur - 0.25);
        tl.set(n, { autoAlpha: 0 }, at + dur);
        return n;
      },
    };
    return api;
  };
})();
