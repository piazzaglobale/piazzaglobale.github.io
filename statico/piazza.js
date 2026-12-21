/* Piazza Globale: orologio, borse aperte/chiuse, tempi relativi e filtri delle notizie. Nessuna libreria esterna. */
(function () {
  "use strict";
  var L = document.documentElement.lang === "it" ? "it" : "en";
  var W = {
    it: { open: "Aperta", closed: "Chiusa", closes: "chiude tra", opens: "apre tra", d: "g", h: "h", m: "min", now: "adesso", ago: " fa", tz: "ora italiana" },
    en: { open: "Open", closed: "Closed", closes: "closes in", opens: "opens in", d: "d", h: "h", m: "min", now: "just now", ago: " ago", tz: "CET" }
  }[L];
  var ROMA = "Europe/Rome", DAY = 864e5;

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
  /* istante in cui nel fuso tz è la data (y,mo,d) alle min minuti */
  function istante(tz, y, mo, d, min) {
    var g = Date.UTC(y, mo, d, 0, min), t = g - offset(tz, g) * 6e4;
    return g - offset(tz, t) * 6e4;
  }
  function seduta(tz, o, c, adesso) {
    var p = parti(tz, adesso), base = Date.UTC(p.y, p.mo, p.d), oggi = null, prossima = null;
    for (var k = -1; k < 9; k++) {
      var g = new Date(base + k * DAY), wd = g.getUTCDay();
      var a = istante(tz, g.getUTCFullYear(), g.getUTCMonth(), g.getUTCDate(), minuti(o));
      var b = istante(tz, g.getUTCFullYear(), g.getUTCMonth(), g.getUTCDate(), minuti(c));
      if (k === 0) oggi = [a, b];
      if (wd === 0 || wd === 6) continue;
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
      var s = seduta(el.dataset.tz, el.dataset.o, el.dataset.c, adesso);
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
        hour: "2-digit", minute: "2-digit" }).format(new Date(adesso)) + " " + W.tz;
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
  setInterval(function () { aggiornaRelativi(); aggiornaBorse(); }, 30000);
})();
