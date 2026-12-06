/* overlays.js — six overlays for speaker footage, 1080x1920, Vietnamese-safe, seek-safe.

Written from scratch for 9:16 (Hyperframes' own catalog targets 16:9 and uses fonts without Vietnamese marks).

Seek-safe by construction: the render engine SEEKS, never plays (tl.call is a no-op under seeking),
so typing is one span per character with an opacity stagger, never a textContent callback. Every element is created
up front and hidden; all motion is tweens on a timeline you pass in.

  (a stylesheet link to assets/overlays.css and a script tag for assets/overlays.js; never write a closing script tag inside this comment — the Hyperframes bundler inlines the file and it ends the script early)
  const O = Overlays(document.getElementById("ov"), tl);      // ov = an absolutely positioned 1080x1920 layer
  O.giant("TỰ ĐỘNG", { at: 1.2, dur: 1.4 });                 // one or two words, full width, slams in
  O.comment({ name: "Minh Anh", text: "Cái này dùng sao anh?", at: 3, dur: 2.5, y: 520 });
  O.prompt({ text: "Viết 5 tiêu đề cho clip này", at: 5.5, dur: 2.6 });
  O.voice({ label: "0:07", at: 8.2, dur: 2.2 });
  O.title({ kicker: "PHẦN 2", title: "Tự động đăng bài", at: 10.5, dur: 1.8 });
  O.list({ items: ["Mở đầu", "Công cụ", "Kết quả"], at: 0, dur: 12, active: [0, 4, 8] });  // "in this video"
A clip COPIES these two files into its own assets/ (renders must not reach outside the clip folder). Every call returns its root element. Positions are px in the 1080x1920 frame; keep y inside 100..1620 (safe area).
*/
(function () {
  function el(cls, html) { const d = document.createElement("div"); d.className = cls; if (html != null) d.innerHTML = html; return d; }
  const esc = (t) => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  function chars(text) { return Array.from(String(text).normalize("NFC")).map((c) => `<span class="ovc">${esc(c)}</span>`).join(""); }  // NFC: a decomposed mark must not get its own span

  window.Overlays = function (layer, tl) {
    const hideAt = (n, at, dur, out = 0.22) => {
      tl.to(n, { autoAlpha: 0, duration: out }, at + dur - out);
    };
    const add = (n) => { layer.appendChild(n); gsapSet(n); return n; };
    const gsapSet = (n) => gsap.set(n, { autoAlpha: 0 });

    return {
      giant(text, { at, dur = 1.4, y = 760, color = "#fff", stroke = "#16181d" }) {
        const n = add(el("ov-giant", esc(text)));
        n.style.top = y + "px"; n.style.color = color; n.style.webkitTextStroke = `10px ${stroke}`;
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { scale: 2.6, rotation: -6 }, { scale: 1, rotation: -3, duration: 0.22, ease: "power4.in", immediateRender: false }, at);
        tl.fromTo(n, { y: 0 }, { y: 10, duration: 0.06, yoyo: true, repeat: 3, immediateRender: false }, at + 0.22);
        hideAt(n, at, dur);
        return n;
      },
      comment({ name, text, at, dur = 2.5, x = 70, y = 480, avatar = "" }) {
        const n = add(el("ov-comment", `<i>${avatar ? `<img src="${esc(avatar)}">` : esc(Array.from(String(name).trim())[0] || "?")}</i><div><b>${esc(name)}</b><p>${esc(text)}</p></div>`));
        n.style.left = x + "px"; n.style.top = y + "px";
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { y: -420, rotation: 8 }, { y: 0, rotation: -2, duration: 0.5, ease: "bounce.out", immediateRender: false }, at);
        hideAt(n, at, dur);
        return n;
      },
      prompt({ text, at, dur = 2.6, y = 1180 }) {
        const n = add(el("ov-prompt", `<span class="ovp-t">${chars(text)}</span><span class="ovp-k"></span><span class="ovp-go">↑</span>`));
        n.style.top = y + "px";
        const cs = n.querySelectorAll(".ovc");
        gsap.set(cs, { opacity: 0 });
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { y: 80 }, { y: 0, duration: 0.25, ease: "power3.out", immediateRender: false }, at);
        const typeDur = Math.min(dur * 0.55, cs.length * 0.045);
        tl.to(cs, { opacity: 1, duration: 0.01, stagger: typeDur / Math.max(1, cs.length) }, at + 0.3);
        tl.fromTo(n.querySelector(".ovp-go"), { scale: 1, backgroundColor: "#9aa0a6" }, { scale: 1.25, backgroundColor: "#16a34a", duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, at + 0.35 + typeDur);
        hideAt(n, at, dur);
        return n;
      },
      voice({ label = "0:07", at, dur = 2.2, x = 470, y = 1000, bars = 28 }) {
        const b = Array.from({ length: bars }, (_, i) => `<s style="height:${18 + Math.round(46 * Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.6)))}px"></s>`).join("");
        const n = add(el("ov-voice", `<span class="ovv-play">▶</span><span class="ovv-w">${b}</span><span class="ovv-l">${esc(label)}</span>`));
        n.style.left = x + "px"; n.style.top = y + "px";
        const ss = n.querySelectorAll(".ovv-w s");
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { scale: 0.4, transformOrigin: "0% 100%" }, { scale: 1, duration: 0.28, ease: "back.out(2)", immediateRender: false }, at);
        tl.to(ss, { backgroundColor: "#16a34a", duration: 0.01, stagger: Math.max(0.01, dur - 0.7) / ss.length }, at + 0.35);
        hideAt(n, at, dur);
        return n;
      },
      title({ kicker, title, at, dur = 1.8, y = 700 }) {
        const n = add(el("ov-title", `<span class="ovt-k">${esc(kicker)}</span><span class="ovt-t">${esc(title)}</span>`));
        n.style.top = y + "px";
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { clipPath: "inset(-40px 100% -40px -40px)" }, { clipPath: "inset(-40px -40px -40px -40px)", duration: 0.3, ease: "power3.out", immediateRender: false }, at);  // negative inset keeps the hard shadow
        tl.fromTo(n.querySelector(".ovt-t"), { x: -40 }, { x: 0, duration: 0.4, ease: "power3.out", immediateRender: false }, at + 0.1);
        hideAt(n, at, dur);
        return n;
      },
      list({ items, at, dur = 10, active = [at], x = 700, y = 230, head = "TRONG CLIP NÀY" }) {
        const n = add(el("ov-list", `<b>${esc(head)} <em class="ovl-n">01/${String(items.length).padStart(2, "0")}</em></b>` +
          items.map((t, i) => `<div class="ovl-i">${String(i + 1).padStart(2, "0")} ${esc(t)}</div>`).join("")));
        n.style.left = x + "px"; n.style.top = y + "px";
        const rows = n.querySelectorAll(".ovl-i"), num = n.querySelector(".ovl-n");
        tl.set(n, { autoAlpha: 1 }, at);
        tl.fromTo(n, { x: 400 }, { x: 0, duration: 0.3, ease: "power3.out", immediateRender: false }, at);
        active.forEach((t, i) => {
          tl.set(rows, { className: "ovl-i" }, t);
          tl.set(rows[i], { className: "ovl-i on" }, t);
          tl.set(num, { textContent: `${String(i + 1).padStart(2, "0")}/${String(items.length).padStart(2, "0")}` }, t);
        });
        hideAt(n, at, dur);
        return n;
      },
    };
  };
})();
