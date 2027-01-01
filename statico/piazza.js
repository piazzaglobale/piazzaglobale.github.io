/* Piazza Globale: tema chiaro/scuro, grafico interattivo, numeri che scorrono, prezzi crypto dal vivo,
   widget TradingView su richiesta, orologio, borse aperte/chiuse, tempi relativi e filtri delle notizie.
   Nessuna libreria esterna. */
(function () {
  "use strict";
  var root = document.documentElement;
  root.classList.add("js");
  var L = root.lang === "it" ? "it" : "en";
  var W = {
    it: { open: "Aperta", closed: "Chiusa", closes: "chiude tra", opens: "apre tra", d: "g", h: "h", m: "min", now: "adesso", ago: " fa", tz: "ora italiana",
          prev: "chiusura prec.", prev24: "24 ore fa", d1: "ultima seduta, ogni 15 minuti", d24: "ultime 24 ore, ogni ora", ora: "Ora", val: "Valore", tab: "Vedi i dati in tabella", chart: "Andamento di" },
    en: { open: "Open", closed: "Closed", closes: "closes in", opens: "opens in", d: "d", h: "h", m: "min", now: "just now", ago: " ago", tz: "CET",
          prev: "prev. close", prev24: "24h ago", d1: "last session, every 15 minutes", d24: "last 24 hours, hourly", ora: "Time", val: "Value", tab: "See the data as a table", chart: "Price of" }
  }[L];
  var ROMA = "Europe/Rome", DAY = 864e5;
  var pocoMoto = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---- numeri nel formato della lingua (1.234,56 / 1,234.56) ---- */
  function num(v, dec) {
    if (v == null || isNaN(v)) return "–";
    var s = Math.abs(v).toFixed(dec), p = s.split("."), int = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, L === "it" ? "." : ",");
    return (v < 0 ? "−" : "") + int + (p[1] ? (L === "it" ? "," : ".") + p[1] : "");
  }
  function pct(v) { return v == null ? "–" : (v >= 0 ? "+" : "−") + num(Math.abs(v), 2) + "%"; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  var fmtOra = new Intl.DateTimeFormat(L, { timeZone: ROMA, hour: "2-digit", minute: "2-digit" });
  var fmtGiorno = new Intl.DateTimeFormat(L, { timeZone: ROMA, weekday: "short", hour: "2-digit", minute: "2-digit" });

  /* ---- tema chiaro / scuro (ricordato sul dispositivo) ---- */
  function temaAttuale() {
    var t = root.dataset.theme;
    if (t) return t;
    return window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  var bt = document.getElementById("tema");
  if (bt) bt.addEventListener("click", function () {
    var nuovo = temaAttuale() === "dark" ? "light" : "dark";
    root.dataset.theme = nuovo;
    try { localStorage.setItem("pg-tema", nuovo); } catch (x) {}
    rimontaTV();
    if (fuoco) fuoco.disegna(false);
  });

  /* ---- widget TradingView: montati quando entrano nello schermo, nel tema giusto ---- */
  var tvVisti = [];
  function montaTV(box) {
    var cfg = JSON.parse(box.getAttribute("data-cfg"));
    cfg.colorTheme = temaAttuale();
    if (box.classList.contains("ticker")) cfg.isTransparent = true;
    box.innerHTML = "";
    var c = document.createElement("div"); c.className = "tradingview-widget-container"; c.style.height = "100%";
    var w = document.createElement("div"); w.className = "tradingview-widget-container__widget"; w.style.height = "100%";
    var s = document.createElement("script"); s.type = "text/javascript"; s.async = true;
    s.src = "https://s3.tradingview.com/external-embedding/embed-widget-" + box.getAttribute("data-tv") + ".js";
    s.text = JSON.stringify(cfg);
    c.appendChild(w); c.appendChild(s); box.appendChild(c);
    box._montato = cfg.colorTheme;
  }
  function rimontaTV() { tvVisti.forEach(function (b) { if (b._montato && b._montato !== temaAttuale()) montaTV(b); }); }
  var tvBox = [].slice.call(document.querySelectorAll("[data-tv]"));
  if ("IntersectionObserver" in window) {
    var ioTV = new IntersectionObserver(function (voci) {
      voci.forEach(function (v) { if (v.isIntersecting) { ioTV.unobserve(v.target); tvVisti.push(v.target); montaTV(v.target); } });
    }, { rootMargin: "300px" });
    tvBox.forEach(function (b) { ioTV.observe(b); });
  } else tvBox.forEach(function (b) { tvVisti.push(b); montaTV(b); });

  /* ---- numeri che scorrono fino al valore ---- */
  function scorri(el) {
    var fine = parseFloat(el.getAttribute("data-count")), dec = +el.getAttribute("data-dec") || 0;
    if (isNaN(fine)) return;
    var t0 = null, da = fine * 0.985;
    function passo(t) {
      if (!t0) t0 = t;
      var k = Math.min(1, (t - t0) / 1100), e = 1 - Math.pow(1 - k, 3);
      el.textContent = num(da + (fine - da) * e, dec);
      if (k < 1) requestAnimationFrame(passo);
    }
    requestAnimationFrame(passo);
  }

  /* ---- comparsa dei riquadri mentre si scorre ---- */
  var daMostrare = [].slice.call(document.querySelectorAll("main .box, main .card, main .crd, main .sec-list, main .b30, main .tgbox, main .pts"));
  if ("IntersectionObserver" in window) {
    daMostrare.forEach(function (el) { if (!el.classList.contains("pts")) el.classList.add("rv"); });
    var ioRv = new IntersectionObserver(function (voci) {
      voci.forEach(function (v) {
        if (!v.isIntersecting) return;
        ioRv.unobserve(v.target);
        v.target.classList.add("vis");
        if (v.target.classList.contains("pts")) v.target.querySelectorAll("[data-count]").forEach(scorri);
      });
    }, { threshold: 0.08 });
    daMostrare.forEach(function (el) { ioRv.observe(el); });
  } else daMostrare.forEach(function (el) { el.classList.add("vis"); });

  /* ---- grafico grande: mirino, etichetta, tastiera, tabella ---- */
  var fuoco = null;
  (function () {
    var box = document.getElementById("fz"), dati = document.getElementById("fz-dati");
    if (!box || !dati) return;
    var D = JSON.parse(dati.textContent), idx = 0;
    var svg = box.querySelector(".fz-s"), tip = box.querySelector(".fz-tip"), NS = "http://www.w3.org/2000/svg";
    var tiles = [].slice.call(document.querySelectorAll(".ptl[data-i]"));
    var tabella = document.createElement("details"); tabella.className = "fz-tbl"; box.appendChild(tabella);
    var geo = null, sel = -1;
    svg.setAttribute("tabindex", "0");

    function el(n, a) { var x = document.createElementNS(NS, n); for (var k in a) x.setAttribute(k, a[k]); return x; }
    function intestazione(m) {
      box.querySelector(".fz-n").textContent = m.n;
      box.querySelector(".fz-v").textContent = num(m.v, m.d);
      var c = box.querySelector(".fz-c");
      c.textContent = (m.c >= 0 ? "▲ " : "▼ ") + pct(m.c);
      c.className = "fz-c " + (m.c >= 0 ? "up" : "down");
      box.querySelector(".fz-x").textContent = m.x === "24h" ? W.d24 : W.d1;
      svg.setAttribute("aria-label", W.chart + " " + m.n + ": " + num(m.v, m.d) + " (" + pct(m.c) + ")");
      var righe = "";
      for (var i = m.s.length - 1; i >= 0; i--) righe += "<tr><td>" + (m.t[i] ? fmtOra.format(new Date(m.t[i] * 1000)) : i) + "</td><td>" + num(m.s[i], m.d) + "</td></tr>";
      tabella.innerHTML = "<summary>" + W.tab + "</summary><div class=tw><table><thead><tr><th>" + W.ora + "</th><th>" + W.val + "</th></tr></thead><tbody>" + righe + "</tbody></table></div>";
    }
    function tacche(lo, hi, n) {
      var passo = (hi - lo) / n, p = Math.pow(10, Math.floor(Math.log10(passo))), r = passo / p;
      passo = (r < 1.5 ? 1 : r < 3 ? 2 : r < 7 ? 5 : 10) * p;
      var out = [], v = Math.ceil(lo / passo) * passo;
      for (; v <= hi + 1e-9; v += passo) out.push(v);
      return { v: out, dec: Math.max(0, -Math.floor(Math.log10(passo))) };
    }
    function disegna(anima) {
      var m = D[idx], s = m.s;
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      tip.hidden = true; sel = -1;
      var r = svg.getBoundingClientRect(), Wd = Math.max(200, r.width), Ht = Math.max(160, r.height);
      svg.setAttribute("viewBox", "0 0 " + Wd + " " + Ht);
      if (!s || s.length < 2) { geo = null; return; }
      var PL = 6, PR = 62, PT = 12, PB = 24;
      var lo = Math.min.apply(null, s), hi = Math.max.apply(null, s);
      if (m.p) { lo = Math.min(lo, m.p); hi = Math.max(hi, m.p); }
      var pad = (hi - lo) * 0.1 || Math.abs(hi) * 0.002 || 1; lo -= pad; hi += pad;
      var X = function (i) { return PL + i * (Wd - PL - PR) / (s.length - 1); };
      var Y = function (v) { return PT + (hi - v) / (hi - lo) * (Ht - PT - PB); };
      geo = { X: X, Y: Y, m: m, PL: PL, PR: PR, Wd: Wd, Ht: Ht, PT: PT, PB: PB };
      var defs = el("defs", {}), g = el("linearGradient", { id: "fz-grad", x1: 0, y1: 0, x2: 0, y2: 1 });
      g.appendChild(el("stop", { offset: "0", "stop-color": "var(--series)", "stop-opacity": ".32" }));
      g.appendChild(el("stop", { offset: "1", "stop-color": "var(--series)", "stop-opacity": "0" }));
      defs.appendChild(g); svg.appendChild(defs);
      var tk = tacche(lo, hi, 4), dec = Math.min(Math.max(tk.dec, 0), Math.max(m.d, 0) + 1);
      tk.v.forEach(function (v) {
        svg.appendChild(el("line", { x1: PL, x2: Wd - PR, y1: Y(v), y2: Y(v), "class": "gl" }));
        var t = el("text", { x: Wd - PR + 8, y: Y(v) + 4, "class": "ax-t" }); t.textContent = num(v, dec); svg.appendChild(t);
      });
      var nx = Math.min(5, s.length), usati = {};
      for (var k = 0; k < nx; k++) {
        var i = Math.round(k * (s.length - 1) / (nx - 1));
        if (usati[i] || !m.t[i]) continue; usati[i] = 1;
        var tx = el("text", { x: X(i), y: Ht - 6, "class": "ax-t", "text-anchor": k === 0 ? "start" : k === nx - 1 ? "end" : "middle" });
        tx.textContent = fmtOra.format(new Date(m.t[i] * 1000)); svg.appendChild(tx);
      }
      if (m.p) {
        svg.appendChild(el("line", { x1: PL, x2: Wd - PR, y1: Y(m.p), y2: Y(m.p), "class": "pc" }));
        var pt = el("text", { x: PL + 4, y: Y(m.p) - 5, "class": "pc-t" }); pt.textContent = (m.x === "24h" ? W.prev24 : W.prev) + " " + num(m.p, m.d); svg.appendChild(pt);
      }
      var d = "";
      s.forEach(function (v, i) { d += (i ? "L" : "M") + X(i).toFixed(1) + "," + Y(v).toFixed(1); });
      svg.appendChild(el("path", { d: d + "L" + X(s.length - 1).toFixed(1) + "," + (Ht - PB) + "L" + PL + "," + (Ht - PB) + "Z", "class": "ar" + (anima ? " fade" : "") }));
      svg.appendChild(el("path", { d: d, "class": "ln" + (anima ? " draw" : ""), pathLength: 1 }));
      var ux = X(s.length - 1), uy = Y(s[s.length - 1]);
      svg.appendChild(el("circle", { cx: ux, cy: uy, r: 4, "class": "last-r" }));
      svg.appendChild(el("circle", { cx: ux, cy: uy, r: 4, "class": "last" }));
      geo.xh = el("line", { y1: PT, y2: Ht - PB, "class": "xh", visibility: "hidden" });
      geo.xd = el("circle", { r: 5, "class": "xd", visibility: "hidden" });
      svg.appendChild(geo.xh); svg.appendChild(geo.xd);
    }
    function mostra(i) {
      if (!geo) return;
      var m = geo.m, s = m.s; i = Math.max(0, Math.min(s.length - 1, i)); sel = i;
      var x = geo.X(i), y = geo.Y(s[i]);
      geo.xh.setAttribute("x1", x); geo.xh.setAttribute("x2", x); geo.xh.setAttribute("visibility", "visible");
      geo.xd.setAttribute("cx", x); geo.xd.setAttribute("cy", y); geo.xd.setAttribute("visibility", "visible");
      var rif = m.p || s[0], c = (s[i] - rif) / rif * 100;
      var quando = m.t[i] ? (m.x === "24h" ? fmtGiorno : fmtOra).format(new Date(m.t[i] * 1000)) : "";
      tip.innerHTML = "<strong>" + num(s[i], m.d) + "</strong><span>" + esc(quando) + "</span> · <b class=" + (c >= 0 ? "up" : "down") + ">" + pct(c) + "</b>";
      tip.hidden = false;
      var r = svg.getBoundingClientRect(), px = x / geo.Wd * r.width, w = tip.offsetWidth / 2 + 4;
      tip.style.left = Math.max(w, Math.min(r.width - w, px)) + "px";
      tip.style.top = (y / geo.Ht * r.height > 70 ? 4 : r.height - tip.offsetHeight - 30) + "px";
    }
    function nascondi() { if (!geo) return; tip.hidden = true; geo.xh.setAttribute("visibility", "hidden"); geo.xd.setAttribute("visibility", "hidden"); sel = -1; }
    svg.addEventListener("pointermove", function (ev) {
      if (!geo) return;
      var r = svg.getBoundingClientRect(), x = (ev.clientX - r.left) / r.width * geo.Wd;
      mostra(Math.round((x - geo.PL) / (geo.Wd - geo.PL - geo.PR) * (geo.m.s.length - 1)));
    });
    svg.addEventListener("pointerleave", nascondi);
    svg.addEventListener("blur", nascondi);
    svg.addEventListener("keydown", function (ev) {
      if (!geo) return;
      var n = geo.m.s.length;
      if (ev.key === "ArrowLeft") { mostra(sel < 0 ? n - 1 : sel - 1); ev.preventDefault(); }
      else if (ev.key === "ArrowRight") { mostra(sel < 0 ? 0 : sel + 1); ev.preventDefault(); }
      else if (ev.key === "Home") { mostra(0); ev.preventDefault(); }
      else if (ev.key === "End") { mostra(n - 1); ev.preventDefault(); }
      else if (ev.key === "Escape") nascondi();
    });
    function scegli(i, anima) {
      idx = i;
      tiles.forEach(function (t) { t.setAttribute("aria-pressed", +t.getAttribute("data-i") === i ? "true" : "false"); });
      intestazione(D[i]); disegna(anima);
    }
    tiles.forEach(function (t) {
      t.addEventListener("click", function () {
        scegli(+t.getAttribute("data-i"), true);
        if (window.innerWidth < 1040) box.scrollIntoView({ behavior: pocoMoto ? "auto" : "smooth", block: "center" });
      });
    });
    scegli(0, true);
    if ("ResizeObserver" in window) {
      var ultimo = 0;
      new ResizeObserver(function (e) { var w = Math.round(e[0].contentRect.width); if (w !== ultimo) { ultimo = w; disegna(false); } }).observe(svg);
    }
    fuoco = { disegna: disegna, D: D, aggiorna: function (i, v) { D[i].v = v; if (i === idx) box.querySelector(".fz-v").textContent = num(v, D[i].d); } };
  })();

  /* ---- prezzi crypto dal vivo (CoinGecko, ogni minuto, solo con la pagina in vista) ---- */
  (function () {
    var nodi = [].slice.call(document.querySelectorAll("[data-live]"));
    if (!nodi.length || !window.fetch) return;
    var ids = [], dec = {};
    nodi.forEach(function (n) { var k = n.getAttribute("data-live"); if (ids.indexOf(k) < 0) ids.push(k); });
    function giro() {
      if (document.hidden) return;
      fetch("https://api.coingecko.com/api/v3/simple/price?vs_currencies=usd&include_24hr_change=true&ids=" + ids.join(","))
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (j) {
          if (!j) return;
          nodi.forEach(function (n) {
            var k = n.getAttribute("data-live"), q = j[k];
            if (!q || q.usd == null) return;
            var d = +(n.getAttribute("data-dec") || (q.usd >= 10000 ? 0 : 2)), nuovo = num(q.usd, d);
            if (n.textContent === nuovo) return;
            var prima = parseFloat(n.getAttribute("data-count") || "0");
            n.textContent = nuovo; n.setAttribute("data-count", q.usd);
            { n.classList.remove("fl-up", "fl-down"); void n.offsetWidth; n.classList.add(q.usd >= prima ? "fl-up" : "fl-down"); }
            var vr = n.parentNode && n.parentNode.querySelector(".vr");
            if (vr && q.usd_24h_change != null) { vr.textContent = (q.usd_24h_change >= 0 ? "▲ " : "▼ ") + pct(q.usd_24h_change); vr.className = "vr " + (q.usd_24h_change >= 0 ? "up" : "down"); }
            if (fuoco && n.closest && n.closest(".ptl")) fuoco.aggiorna(+n.closest(".ptl").getAttribute("data-i"), q.usd);
          });
        })["catch"](function () {});
    }
    setTimeout(giro, 8000);
    setInterval(giro, 60000);
  })();

  /* ---- barra di lettura sulle pagine lunghe ---- */
  if (document.querySelector(".doc")) {
    var barra = document.createElement("div"); barra.className = "prog"; document.body.appendChild(barra);
    var su = function () { var h = document.documentElement, k = h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight); barra.style.transform = "scaleX(" + Math.min(1, k) + ")"; };
    addEventListener("scroll", su, { passive: true }); su();
  }

  /* ---- pulsante "Copia link" ---- */
  document.addEventListener("click", function (ev) {
    var b = ev.target.closest && ev.target.closest("[data-copia]");
    if (!b || !navigator.clipboard) return;
    navigator.clipboard.writeText(b.getAttribute("data-copia")).then(function () {
      var prima = b.textContent;
      b.textContent = b.getAttribute("data-ok");
      setTimeout(function () { b.textContent = prima; }, 1800);
    });
  });

  /* ---- tempi relativi ("12 min fa") ---- */
  function relativo(t) {
    var m = Math.round((Date.now() - new Date(t)) / 6e4);
    if (m < 1) return W.now;
    var s = m < 60 ? m + " " + W.m : m < 1440 ? Math.floor(m / 60) + " " + W.h : Math.floor(m / 1440) + " " + W.d;
    return s + W.ago;
  }
  function aggiornaRelativi() {
    document.querySelectorAll("time[data-rel]").forEach(function (x) { x.textContent = relativo(x.getAttribute("datetime")); });
  }

  /* ---- fusi orari senza librerie: offset in minuti di un fuso in un istante ---- */
  var cacheFmt = {};
  function parti(tz, ms) {
    var f = cacheFmt[tz] || (cacheFmt[tz] = new Intl.DateTimeFormat("en-US", { timeZone: tz, hourCycle: "h23",
      year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", second: "2-digit" }));
    var p = {};
    f.formatToParts(new Date(ms)).forEach(function (x) { p[x.type] = x.value; });
    return { y: +p.year, mo: +p.month - 1, d: +p.day, h: +p.hour % 24, mi: +p.minute, s: +p.second };
  }
  function offset(tz, ms) {
    var p = parti(tz, ms);
    return (Date.UTC(p.y, p.mo, p.d, p.h, p.mi, p.s) - Math.floor(ms / 1000) * 1000) / 6e4;
  }
  function minuti(hhmm) { var a = hhmm.split(":"); return +a[0] * 60 + +a[1]; }
  function istante(tz, y, mo, d, min) {
    var g = Date.UTC(y, mo, d, 0, min), t = g - offset(tz, g) * 6e4;
    return g - offset(tz, t) * 6e4;
  }
  function seduta(tz, o, c, adesso, feste) {
    var p = parti(tz, adesso), base = Date.UTC(p.y, p.mo, p.d), oggi = null, prossima = null;
    for (var k = -1; k < 9; k++) {
      var g = new Date(base + k * DAY), wd = g.getUTCDay();
      var a = istante(tz, g.getUTCFullYear(), g.getUTCMonth(), g.getUTCDate(), minuti(o));
      var b = istante(tz, g.getUTCFullYear(), g.getUTCMonth(), g.getUTCDate(), minuti(c));
      if (k === 0) oggi = [a, b];
      if (wd === 0 || wd === 6 || (feste || "").indexOf(g.toISOString().slice(0, 10)) >= 0) continue;
      if (adesso >= a && adesso < b) return { aperta: true, fino: b, oggi: [a, b] };
      if (a > adesso && !prossima) prossima = a;
    }
    return { aperta: false, fino: prossima, oggi: oggi };
  }
  function durata(ms) {
    var m = Math.max(0, Math.round(ms / 6e4)), g = Math.floor(m / 1440), h = Math.floor((m % 1440) / 60);
    if (g) return g + " " + W.d + " " + h + " " + W.h;
    if (h) return h + " " + W.h + " " + (m % 60) + " " + W.m;
    return (m % 60) + " " + W.m;
  }
  function minRoma(ms) { var p = parti(ROMA, ms); return p.h * 60 + p.mi; }

  function aggiornaBorse() {
    var adesso = Date.now();
    document.querySelectorAll("[data-tz]").forEach(function (el) {
      var s = seduta(el.dataset.tz, el.dataset.o, el.dataset.c, adesso, el.dataset.f);
      if (!s) return;
      var stato = s.aperta ? W.open : W.closed;
      var resto = s.fino ? (s.aperta ? W.closes : W.opens) + " " + durata(s.fino - adesso) : "";
      el.classList.toggle("on", s.aperta);
      el.title = (el.querySelector(".sx-n") || el).textContent + ": " + stato + (resto ? " · " + resto : "");
      var st = el.querySelector(".sx-s");
      if (st) st.innerHTML = "<strong>" + stato + "</strong>" + resto;
      var bar = el.querySelector(".sx-bar");
      if (bar && s.oggi) {
        var ini = minRoma(s.oggi[0]), len = (s.oggi[1] - s.oggi[0]) / 6e4, seg = bar.querySelectorAll("i");
        var fine1 = Math.min(ini + len, 1440);
        seg[0].style.left = ini / 14.4 + "%"; seg[0].style.width = (fine1 - ini) / 14.4 + "%";
        seg[1].style.left = "0%"; seg[1].style.width = Math.max(0, ini + len - 1440) / 14.4 + "%";
        var now = bar.querySelector("b") || bar.appendChild(document.createElement("b"));
        now.style.left = minRoma(adesso) / 14.4 + "%";
      }
    });
    var clk = document.getElementById("clk");
    if (clk) {
      clk.textContent = new Intl.DateTimeFormat(L, { timeZone: ROMA, weekday: "short", day: "numeric", month: "short",
        hour: "2-digit", minute: "2-digit", second: "2-digit" }).format(new Date(adesso)) + " " + W.tz;
    }
  }

  /* ---- filtri della pagina Notizie (impatto, tema, testo) ---- */
  function filtri() {
    var box = document.getElementById("flt");
    if (!box) return;
    var q = box.querySelector("input"), contatore = box.querySelector(".flt-n");
    var righe = [].slice.call(document.querySelectorAll(".feed .ff-row"));
    var gruppi = [].slice.call(document.querySelectorAll(".feed .ffg"));
    var vuoto = document.querySelector(".feed .vuoto");
    var imp = { h: true, m: true, l: true }, cat = "";
    righe.forEach(function (r) { r._t = r.textContent.toLowerCase(); });
    function applica() {
      var s = q.value.trim().toLowerCase(), n = 0;
      righe.forEach(function (r) {
        var ok = imp[r.dataset.imp] && (!cat || (" " + r.dataset.cat + " ").indexOf(" " + cat + " ") >= 0) && (!s || r._t.indexOf(s) >= 0);
        r.hidden = !ok;
        if (ok) n++;
      });
      gruppi.forEach(function (g) { g.hidden = !g.querySelector(".ff-row:not([hidden])"); });
      if (vuoto) vuoto.hidden = n > 0;
      contatore.textContent = box.dataset.n.replace("{n}", n);
    }
    box.querySelectorAll(".tg").forEach(function (b) {
      b.addEventListener("click", function () {
        var k = b.dataset.imp; imp[k] = !imp[k];
        b.setAttribute("aria-pressed", imp[k]);
        applica();
      });
    });
    box.querySelectorAll(".chip").forEach(function (b) {
      b.addEventListener("click", function () {
        cat = b.dataset.cat;
        box.querySelectorAll(".chip").forEach(function (x) { x.setAttribute("aria-pressed", x === b); });
        applica();
      });
    });
    q.addEventListener("input", applica);
    applica();
  }

  aggiornaRelativi();
  aggiornaBorse();
  filtri();
  setInterval(aggiornaBorse, 1000);
  setInterval(aggiornaRelativi, 30000);
})();

/* Calcolatori delle guide: tutto nel browser, nessun dato viene inviato. */
(function () {
  "use strict";
  function n(v, d) { return v.toLocaleString("it-IT", { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0, useGrouping: "always" }); }
  function eu(v, d) { return n(v, d) + " €"; }
  function big(v) { return '<strong class="big">' + v + "</strong>"; }
  function grafico(p) {
    var W = 720, H = 240, L = 8, R = 8, T = 14, B = 26, max = p[p.length - 1][1] || 1, k = p.length - 1;
    max = Math.max(max, p[k][2]) || 1;
    function x(i) { return L + (W - L - R) * i / k; }
    function y(v) { return H - B - (H - T - B) * v / max; }
    function via(c) { return p.map(function (r, i) { return (i ? "L" : "M") + x(i).toFixed(1) + " " + y(r[c]).toFixed(1); }).join(""); }
    var zone = p.map(function (r, i) {
      return '<rect x="' + (x(i) - (W / k) / 2).toFixed(1) + '" y="0" width="' + (W / k).toFixed(1) + '" height="' + H + '" fill="transparent"><title>Anno ' + r[0] +
        ": capitale " + eu(r[1]) + ", versato " + eu(r[2]) + "</title></rect>";
    }).join("");
    return '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Crescita del capitale negli anni"><path d="M' + L + " " + (H - B) + "H" + (W - R) +
      '" stroke="var(--line)"/><path d="' + via(1) + "L" + x(k) + " " + (H - B) + "L" + L + " " + (H - B) + 'Z" fill="var(--accent)" opacity=".12"/><path d="' + via(2) +
      '" fill="none" stroke="var(--ink-3)" stroke-width="2"/><path d="' + via(1) + '" fill="none" stroke="var(--accent)" stroke-width="2.5"/><text x="' + L + '" y="' + (H - 6) +
      '" font-size="13" fill="var(--ink-3)">oggi</text><text x="' + (W - R) + '" y="' + (H - 6) + '" text-anchor="end" font-size="13" fill="var(--ink-3)">tra ' + p[k][0] +
      " anni</text>" + zone + '</svg><div class="calc-leg"><span><i style="background:var(--accent)"></i>Capitale</span><span><i style="background:var(--ink-3)"></i>Soldi versati</span></div>';
  }
  var conti = {
    composto: function (v) {
      var a = Math.min(60, Math.max(1, Math.round(v.a))), t = Math.min(v.t, 50), g = Math.pow(1 + t / 100, 1 / 12) - 1, c = v.c, p = [[0, c, c]];
      for (var i = 1; i <= a; i++) { for (var m = 0; m < 12; m++) c = c * (1 + g) + v.m; p.push([i, c, v.c + v.m * 12 * i]); }
      var ver = p[a][2];
      return big(eu(c)) + "dopo " + a + (a === 1 ? " anno" : " anni") + ": hai versato " + eu(ver) + " e gli interessi sono " + eu(c - ver) + "." + grafico(p);
    },
    inflazione: function (v) {
      var r = v.c / Math.pow(1 + v.t / 100, v.a);
      return big(eu(r)) + "è il potere d'acquisto, in euro di oggi, di " + eu(v.c) + " tra " + n(v.a) + " anni. Perdita: " + (v.c ? n((1 - r / v.c) * 100, 1) : 0) + "%.";
    },
    cambio: function (v) {
      if (!v.x) return "Inserisci il cambio.";
      return big(eu(v.c, 2) + " = " + n(v.c * v.x, 2) + " $") + "Al contrario: " + n(v.c, 2) + " $ = " + eu(v.c / v.x, 2) + ".";
    },
    grammo: function (v) {
      if (!v.x) return "Inserisci il cambio.";
      var g = v.o / 31.1034768 / v.x, k = Math.min(24, v.k) / 24;
      return big(eu(g * k * v.g, 2)) + "per " + n(v.g, v.g % 1 ? 2 : 0) + " grammi a " + n(Math.min(24, v.k)) + " carati. Oro puro: " + eu(g, 2) + " al grammo.";
    },
    argento: function (v) {
      if (!v.x) return "Inserisci il cambio.";
      var g = v.o / 31.1034768 / v.x, k = Math.min(1000, v.k);
      return big(eu(g * k / 1000 * v.g, 2)) + "per " + n(v.g, v.g % 1 ? 2 : 0) + " grammi di argento " + n(k) + ". Argento puro: " + eu(g, 2) + " al grammo.";
    },
    mutuo: function (v) {
      var m = Math.min(50, Math.max(1, Math.round(v.a))) * 12;
      function rata(t) { var r = t / 1200; return r ? v.c * r / (1 - Math.pow(1 + r, -m)) : v.c / m; }
      var x = rata(v.t);
      return big(eu(x, 2) + " al mese") + "per " + n(m / 12) + (m === 12 ? " anno" : " anni") + ". Interessi totali: " + eu(x * m - v.c) + ". In tutto restituisci " + eu(x * m) +
        ".<br>Con un tasso più alto di 1 punto la rata sarebbe " + eu(rata(v.t + 1), 2) + ".";
    },
    stipendio: function (v) {
      var m = Math.min(40, Math.max(1, Math.round(v.a))) * 12, r = v.t / 1200, x = v.s / 3 - v.d, c = r ? x * (1 - Math.pow(1 + r, -m)) / r : x * m;
      if (!v.s) return "Inserisci il reddito netto.";
      if (x <= 0) return "Le rate che già paghi superano un terzo del reddito: con questa regola non resta spazio per un mutuo.";
      return big("circa " + eu(Math.round(c / 1000) * 1000)) + "in " + n(m / 12) + (m === 12 ? " anno" : " anni") + ", con una rata di " + eu(x) + " al mese. Se il mutuo copre l'80%, la casa può costare circa " +
        eu(Math.round(c / 800) * 1000) + ".";
    },
    risparmi: function (v) {
      var a = Math.min(50, Math.max(1, Math.round(v.a)));
      function fine(t, tasse, conto) {
        var c = v.c;
        for (var i = 0; i < a; i++) c = conto ? c * (1 + t / 100 * (1 - tasse)) - (c > 5000 ? 34.2 : 0) : c * (1 + t / 100 * (1 - tasse) - 0.002);
        return c;
      }
      function riga(nome, c) {
        var d = Math.round(c - v.c);
        return '<li><div><strong>' + nome + "</strong><span>" + eu(c) + " <b>(" + (d >= 0 ? "+" : "−") + eu(Math.abs(d)) + ")</b></span></div></li>";
      }
      return "Dopo " + a + (a === 1 ? " anno" : " anni") + ", al netto di tasse e bollo:" + '<ul class="drv">' + riga("Conto corrente", fine(v.k, 0.26, true)) +
        riga("Deposito vincolato", fine(v.d, 0.26)) + riga("Titoli di Stato", fine(v.s, 0.125)) + "</ul>Per comprare quello che oggi compri con " + eu(v.c) +
        " serviranno " + eu(v.c * Math.pow(1 + v.i / 100, a)) + ".";
    },
    prestito: function (v) {
      var m = Math.min(480, Math.max(1, Math.round(v.a))), r = v.t / 1200, x = r ? v.c * r / (1 - Math.pow(1 + r, -m)) : v.c / m;
      return big(eu(x, 2) + " al mese") + "per " + n(m) + (m === 1 ? " mese" : " mesi") + ". Interessi totali: " + eu(x * m - v.c) + ". In tutto restituisci " + eu(x * m) + ".";
    },
    obiettivo: function (v) {
      var a = Math.min(60, Math.max(1, Math.round(v.a))), m = a * 12, g = Math.pow(1 + Math.min(v.t, 50) / 100, 1 / 12) - 1, k = Math.pow(1 + g, m);
      var manca = v.f - v.c * k, x = g ? manca * g / (k - 1) : manca / m, dopo = a + (a === 1 ? " anno" : " anni");
      if (!v.f) return "Inserisci la cifra da raggiungere.";
      if (manca <= 0) return big("Ci sei già") + "Con quello che hai da parte raggiungi " + eu(v.f) + " senza aggiungere altro.";
      return big(eu(x, 2) + " al mese") + "per arrivare a " + eu(v.f) + " in " + dopo + ". Metti da parte tu " + eu(x * m) + (v.c ? ", oltre ai " + eu(v.c) + " che hai già" : "") +
        (g ? "; gli interessi sono " + eu(v.f - x * m - v.c) : "") + ".";
    },
    dividendo: function (v) {
      if (!v.p) return "Inserisci il prezzo dell'azione.";
      var l = v.d * v.n;
      return big(n(v.d / v.p * 100, 2) + "%") + "di rendimento annuo lordo. Con " + n(v.n) + " azioni: " + eu(l, 2) + " lordi, " + eu(l * (1 - Math.min(100, v.i) / 100), 2) + " netti.";
    }
  };
  /* Risultato in una riga di testo per WhatsApp: parte solo se la persona preme il pulsante. */
  function testo(out) {
    var c = out.cloneNode(true);
    c.querySelectorAll("svg, .calc-leg").forEach(function (x) { x.remove(); });
    c.querySelectorAll("li").forEach(function (x) { x.append("\n"); });
    c.querySelectorAll("ul").forEach(function (x) { x.prepend("\n"); });
    c.querySelectorAll("strong, br").forEach(function (x) { x.after(" "); });
    return c.textContent.replace(/[ \u00a0]+/g, " ").replace(/ ?\n ?/g, "\n").trim();
  }
  document.querySelectorAll("[data-calc]").forEach(function (b) {
    var wa = b.querySelector(".calc-wa"), titolo = b.querySelector("h2").textContent;
    var out = b.querySelector(".calc-out"), campi = b.querySelectorAll("input");
    function agg() {
      var v = {};
      campi.forEach(function (c) { v[c.name] = Math.max(0, parseFloat(c.value) || 0); });
      out.innerHTML = conti[b.dataset.calc](v);
      if (!wa) return;
      wa.hidden = !out.querySelector(".big, .drv");
      wa.href = "https://wa.me/?text=" + encodeURIComponent(titolo + "\n" + testo(out) + "\n\nFai il tuo calcolo gratis: " + wa.dataset.url);
    }
    b.addEventListener("input", agg);
    agg();
  });
})();
