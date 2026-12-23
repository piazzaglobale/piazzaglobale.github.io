/* Piazza Globale · widget gratuito dei mercati da incollare su blog e siti.
   Uso: <script src="https://piazzaglobale.github.io/widget.js" data-lingua="it" data-tema="scuro" async></script>
   Opzioni: data-lingua="it|en", data-tema="scuro|chiaro", data-righe="1..8". */
(function () {
  var SITO = "https://piazzaglobale.github.io/";
  var me = document.currentScript;
  if (!me) { var ss = document.querySelectorAll('script[src*="widget.js"]'); me = ss[ss.length - 1]; }
  if (!me || me.dataset.pgFatto) return;
  me.dataset.pgFatto = "1";
  if (me.dataset.sito) SITO = me.dataset.sito;
  var L = (me.dataset.lingua || "it").toLowerCase() === "en" ? "en" : "it";
  var scuro = (me.dataset.tema || "scuro").toLowerCase().indexOf("chiar") !== 0 && me.dataset.tema !== "light";
  var righe = Math.max(1, Math.min(8, parseInt(me.dataset.righe || "8", 10) || 8));
  var box = document.createElement("div");
  box.className = "piazza-globale-widget";
  box.style.cssText = "display:block;max-width:100%";
  me.parentNode.insertBefore(box, me.nextSibling);
  var root = box.attachShadow ? box.attachShadow({ mode: "open" }) : box;
  var c = scuro
    ? { bg: "#0b1120", bd: "#1e293b", tx: "#e2e8f0", mu: "#94a3b8", up: "#4ade80", dn: "#f87171", ac: "#60a5fa" }
    : { bg: "#ffffff", bd: "#e2e8f0", tx: "#0f172a", mu: "#64748b", up: "#15803d", dn: "#b91c1c", ac: "#1a5fd0" };
  var css = ":host{all:initial}.w{font:14px/1.35 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:" + c.bg + ";color:" + c.tx +
    ";border:1px solid " + c.bd + ";border-radius:12px;padding:12px 14px;min-width:240px;box-sizing:border-box}" +
    ".h{display:flex;justify-content:space-between;align-items:center;font-weight:700;margin-bottom:6px}.h small{color:" + c.mu + ";font-weight:400;font-size:11px}" +
    ".r{display:grid;grid-template-columns:1fr 64px auto auto;gap:8px;align-items:center;padding:6px 0;border-top:1px solid " + c.bd + "}" +
    ".n{font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.v{font-variant-numeric:tabular-nums;text-align:right}" +
    ".p{font-variant-numeric:tabular-nums;text-align:right;font-weight:600;min-width:62px}.up{color:" + c.up + "}.dn{color:" + c.dn + "}" +
    "svg{width:64px;height:20px;display:block}a{color:" + c.ac + ";text-decoration:none}a:hover{text-decoration:underline}" +
    ".f{margin-top:8px;font-size:11px;color:" + c.mu + ";display:flex;justify-content:space-between;gap:8px}";
  var T = L === "en"
    ? { t: "Markets", d: "Data: ", l: "Live markets", e: "Data not available right now" }
    : { t: "Mercati", d: "Dati: ", l: "Mercati in tempo reale", e: "Dati non disponibili al momento" };
  function num(v, d) { return Number(v).toLocaleString(L === "en" ? "en-GB" : "it-IT", { minimumFractionDigits: d, maximumFractionDigits: d }); }
  function spark(s, su) {
    if (!s || s.length < 2) return "";
    var lo = Math.min.apply(0, s), hi = Math.max.apply(0, s), sp = (hi - lo) || 1, p = [];
    for (var i = 0; i < s.length; i++) p.push((i * 64 / (s.length - 1)).toFixed(1) + "," + (18 - (s[i] - lo) / sp * 16).toFixed(1));
    return '<svg viewBox="0 0 64 20" preserveAspectRatio="none" aria-hidden="true"><polyline fill="none" stroke-width="1.6" stroke="' +
      (su ? c.up : c.dn) + '" points="' + p.join(" ") + '"/></svg>';
  }
  function esc(x) { return String(x).replace(/[&<>"]/g, function (k) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[k]; }); }
  var link = SITO + (L === "en" ? "en/" : "") + "?utm_source=widget&utm_medium=embed";
  function disegna(d) {
    var html = "<style>" + css + '</style><div class="w"><div class="h"><span>' + T.t + "</span><small>" + esc(d && d.ora ? d.ora : "") + "</small></div>";
    var m = (d && d.mercati) || [];
    if (!m.length) html += '<div class="r" style="grid-template-columns:1fr">' + T.e + "</div>";
    m.slice(0, righe).forEach(function (x) {
      var su = (x.c || 0) >= 0;
      html += '<div class="r"><span class="n">' + esc(x.n[L] || x.n.it) + "</span>" + spark(x.s, su) + '<span class="v">' + num(x.v, x.d) +
        '</span><span class="p ' + (su ? "up" : "dn") + '">' + (x.c == null ? "–" : (su ? "▲ +" : "▼ ") + num(x.c, 2) + "%") + "</span></div>";
    });
    html += '<div class="f"><span>' + T.d + '<a href="' + link + '" target="_blank" rel="noopener">Piazza Globale</a></span><a href="' + link +
      '" target="_blank" rel="noopener">' + T.l + " ›</a></div></div>";
    root.innerHTML = html;
  }
  function carica() {
    fetch(SITO + "dati/mercati.json?t=" + Math.floor(Date.now() / 600000), { cache: "no-store" })
      .then(function (r) { return r.json(); }).then(disegna).catch(function () { disegna(null); });
  }
  carica();
  setInterval(carica, 600000);
})();
