/* PROPAN-O-MAT – Seitenpanel für Home Assistant
 * Design nach dem Vorbild von Glow Dashboard (dunkel, Kacheln, Leuchtfarben). Schrift Outfit (SIL OFL 1.1, siehe OFL-Outfit.txt)
 * ist unten als Base64 eingebettet – das Panel braucht keine weiteren Dateien.
 */
const VERSION = "1.0.0";

const STYLE = `
:host{
  --bg:#0b0d12; --panel:#14171e; --line:rgba(255,255,255,.065);
  --tile:rgba(255,255,255,.032); --tileb:rgba(255,255,255,.07);
  --text:#f3f5f9; --muted:#8b91a1; --dim:#5d6373;
  --gold:#f7b733; --cyan:#38bdf8; --green:#34d399; --violet:#a78bfa; --orange:#fb923c; --red:#f87171; --blue:#60a5fa;
  display:block; min-height:100vh; background:var(--bg); container-type:inline-size;
  font-family:'Outfit','Segoe UI',system-ui,sans-serif; color:var(--text); -webkit-font-smoothing:antialiased;
}
*{box-sizing:border-box}
button{font:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer}
button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid var(--cyan);outline-offset:2px}
button[disabled]{opacity:.45;cursor:default}
ha-icon{--mdc-icon-size:18px;display:inline-flex;vertical-align:-3px}
.wrap{padding:14px 22px 28px;max-width:1700px;margin:0 auto}
.top{display:flex;align-items:center;gap:14px;margin-bottom:18px;flex-wrap:wrap}
.menu{display:none}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;letter-spacing:.14em;font-size:15px;color:var(--muted);text-transform:uppercase}
.brand svg{width:26px;height:26px}
.nav{display:flex;gap:2px;padding:4px;border-radius:14px;background:rgba(255,255,255,.035);border:1px solid var(--line);margin:0 auto}
.nav button{padding:7px 14px;border-radius:10px;font-size:14.5px;font-weight:500;color:var(--muted);white-space:nowrap}
.nav button.on{background:rgba(255,255,255,.09);color:var(--text);font-weight:600}
.nav button.ico{padding:7px 10px;display:flex;align-items:center}.nav button.ico ha-icon{--mdc-icon-size:19px}
.dev{position:relative}.dev:empty{display:none}
.dev select{appearance:none;font:inherit;font-size:14.5px;font-weight:600;color:var(--text);background:rgba(255,255,255,.045);border:1px solid var(--line);
  border-radius:14px;padding:8px 34px 8px 14px;cursor:pointer}
.dev:after{content:"";position:absolute;right:14px;top:50%;width:7px;height:7px;border-right:2px solid var(--muted);border-bottom:2px solid var(--muted);transform:translateY(-70%) rotate(45deg);pointer-events:none}
.dev option{background:#14171e}
.grid{display:grid;grid-template-columns:1fr 1.35fr 1fr;gap:20px;align-items:start}
.grid.two{grid-template-columns:1.4fr 1fr}
.col{display:flex;flex-direction:column;gap:20px;min-width:0}
.panel{background:linear-gradient(180deg,#161920,#12151b);border:1px solid var(--line);border-radius:30px;padding:20px 22px;position:relative;overflow:hidden;min-width:0}
.hd{display:flex;align-items:center;gap:12px;min-height:40px;margin-bottom:14px}
.ttl{font-size:15px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lbl{margin-left:auto;font-size:15px;color:rgba(243,245,249,.78);white-space:nowrap;display:inline-flex;align-items:center;gap:6px}
.lbl.ok{color:var(--green);font-weight:600}.lbl.warn{color:var(--orange);font-weight:600}.lbl.dim{color:var(--dim)}
.big{display:flex;align-items:flex-start;gap:4px;margin:4px 0 2px}
.big b{font-size:64px;font-weight:800;line-height:1;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.big sup{font-size:24px;font-weight:700;margin-top:6px;color:var(--text)}
.sub{font-size:17px;color:rgba(243,245,249,.85)}
.sub small{color:var(--muted)}
.bar{height:10px;border-radius:6px;background:rgba(255,255,255,.07);margin:18px 0 16px;position:relative}
.bar span{display:block;height:100%;border-radius:6px;background:linear-gradient(90deg,var(--green),#2dd4bf)}
.bar span.low{background:linear-gradient(90deg,var(--red),var(--orange))}
.bm{position:absolute;top:-4px;width:3px;height:18px;border-radius:2px;background:var(--orange);transform:translateX(-1px)}
.cline{display:flex;flex-wrap:wrap;gap:6px 16px;margin:-4px 0 16px;font-size:14.5px;color:var(--muted)}
.cline span{display:inline-flex;align-items:center;gap:6px;white-space:nowrap}
.cline b{color:var(--text);font-weight:700;font-variant-numeric:tabular-nums}
.tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.tiles.t3{grid-template-columns:repeat(3,minmax(0,1fr))}
.tiles.t4{grid-template-columns:repeat(4,minmax(0,1fr))}
.tile{padding:12px 14px;border-radius:18px;background:var(--tile);border:1px solid var(--tileb);min-width:0}
.tile span{display:block;font-size:12px;letter-spacing:.07em;text-transform:uppercase;color:var(--muted);font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tile b{display:block;font-size:22px;font-weight:700;font-variant-numeric:tabular-nums;margin-top:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tile b small{font-size:12.5px;color:var(--muted);font-weight:500;margin-left:3px}
.tile em{display:block;font-style:normal;font-size:12.5px;color:var(--muted);margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.c-green{color:var(--green)!important}.c-cyan{color:var(--cyan)!important}.c-gold{color:var(--gold)!important}.c-orange{color:var(--orange)!important}.c-red{color:var(--red)!important}.c-violet{color:var(--violet)!important}.c-dim{color:var(--dim)!important}
.segs{display:flex;gap:2px;padding:4px;border-radius:14px;background:rgba(255,255,255,.035);border:1px solid var(--line);margin-bottom:14px}
.segs button{flex:1;padding:6px 0;border-radius:10px;font-size:14px;font-weight:600;color:var(--muted);text-align:center}
.segs button.on{background:rgba(255,255,255,.09);color:var(--text)}
.chart{width:100%;height:auto;display:block}
.chart text{font-family:inherit;fill:var(--muted);font-size:13px}
.legend{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12.5px;color:var(--muted);margin-top:6px}
.legend span{display:inline-flex;align-items:center;gap:6px}
.legend i{display:inline-block;width:9px;height:9px;border-radius:3px}
.empf{padding:16px 18px;border-radius:22px;border:1px solid rgba(52,211,153,.45);
  background:radial-gradient(120% 140% at 0% 0%,rgba(52,211,153,.16),rgba(52,211,153,.03) 60%,transparent);margin-bottom:12px}
.empf.warnung{border-color:rgba(251,146,60,.5);background:radial-gradient(120% 140% at 0% 0%,rgba(251,146,60,.16),rgba(251,146,60,.03) 60%,transparent)}
.empf.info{border-color:rgba(56,189,248,.45);background:radial-gradient(120% 140% at 0% 0%,rgba(56,189,248,.14),rgba(56,189,248,.03) 60%,transparent)}
.empf .k{font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);font-weight:600}
.empf h3{margin:4px 0 6px;font-size:22px;font-weight:700}
.empf p{margin:0;font-size:14px;line-height:1.45;color:rgba(243,245,249,.78)}
.tipps{display:flex;flex-direction:column;gap:8px}
.tipp{display:flex;gap:12px;padding:12px 14px;border-radius:18px;background:var(--tile);border:1px solid var(--tileb);cursor:pointer}
.tipp .dot{flex:none;width:9px;height:9px;border-radius:50%;margin-top:7px;background:var(--cyan);box-shadow:0 0 10px var(--cyan)}
.tipp.warnung .dot{background:var(--orange);box-shadow:0 0 10px var(--orange)}
.tipp.ok .dot{background:var(--green);box-shadow:0 0 10px var(--green)}
.tipp b{display:block;font-size:15px;font-weight:600}
.tipp p{margin:4px 0 0;font-size:13.5px;line-height:1.45;color:var(--muted);display:none}
.tipp.auf p{display:block}
table{width:100%;border-collapse:collapse;font-size:13.5px;font-variant-numeric:tabular-nums}
th{font-size:11.5px;letter-spacing:.07em;text-transform:uppercase;color:var(--muted);font-weight:600;text-align:right;padding:6px 8px;border-bottom:1px solid var(--line)}
td{text-align:right;padding:7px 8px;border-bottom:1px solid var(--line);color:rgba(243,245,249,.88);white-space:nowrap}
th:first-child,td:first-child{text-align:left}
.tab-wrap{overflow-x:auto;border-radius:18px;background:var(--tile);border:1px solid var(--tileb);padding:4px 8px}
.form{display:flex;flex-wrap:wrap;gap:10px;align-items:end}
.fld{display:flex;flex-direction:column;gap:5px;min-width:0}
.fld label{font-size:12px;letter-spacing:.07em;text-transform:uppercase;color:var(--muted);font-weight:600}
input,select.in,textarea{font:inherit;font-size:15px;color:var(--text);background:rgba(255,255,255,.045);border:1px solid var(--line);border-radius:14px;padding:9px 12px;min-width:0}
textarea{width:100%;min-height:70px;resize:vertical}
.btn{display:inline-flex;align-items:center;gap:7px;height:40px;padding:0 15px;border-radius:14px;background:rgba(247,183,51,.14);border:1px solid rgba(247,183,51,.38);color:var(--gold);font-size:14.5px;font-weight:600;white-space:nowrap}
.btn.cyan{background:rgba(56,189,248,.12);border-color:rgba(56,189,248,.38);color:var(--cyan)}
.btn.green{background:rgba(52,211,153,.12);border-color:rgba(52,211,153,.4);color:var(--green)}
.btn.ghost{background:rgba(255,255,255,.04);border-color:var(--line);color:var(--muted)}
.btns{display:flex;flex-wrap:wrap;gap:8px}
.toggle{display:flex;align-items:center;gap:12px;padding:12px 14px;border-radius:18px;background:var(--tile);border:1px solid var(--tileb);cursor:pointer;width:100%;text-align:left}
.toggle .sw{width:42px;height:24px;border-radius:12px;background:rgba(255,255,255,.12);position:relative;flex:none;transition:background .2s}
.toggle .sw:after{content:"";position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%;background:#fff;transition:left .2s}
.toggle.on .sw{background:var(--green)}.toggle.on .sw:after{left:21px}
.toggle b{font-size:15px;font-weight:600;display:block}.toggle em{font-style:normal;font-size:12.5px;color:var(--muted)}
.note{font-size:13px;color:var(--muted);line-height:1.5;margin:10px 0 0}
.korr{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;margin-top:14px;padding:14px 16px;border-radius:20px;background:rgba(56,189,248,.06);border:1px solid rgba(56,189,248,.22)}
.korr .kt{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}
.korr .kw{font-size:15px;line-height:1.55}.korr .kw b{color:var(--cyan)}.korr .kw em{font-style:normal;color:var(--gold)}
.note b{color:var(--text)}
.steps{margin:0;padding-left:20px;font-size:14px;line-height:1.6;color:rgba(243,245,249,.82)}
.empty{color:var(--dim);font-size:14px;padding:12px 2px}
.msg{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);padding:12px 18px;border-radius:16px;background:#1c2029;border:1px solid var(--line);
  box-shadow:0 10px 30px rgba(0,0,0,.5);font-size:14.5px;z-index:10;max-width:90vw}
.msg.err{border-color:rgba(248,113,113,.5);color:var(--red)}
.load{opacity:.55;pointer-events:none}
.mono{font-variant-numeric:tabular-nums}
@container (max-width:1250px){.grid{grid-template-columns:1fr 1fr}.grid .col.wide{grid-column:1/-1;order:-1}}
@container (max-width:760px){
  .wrap{padding:10px 12px 24px}.grid,.grid.two{grid-template-columns:1fr}.grid .col.wide{order:0}
  .menu{display:block}.brand span{display:none}.nav{order:3;width:100%;overflow-x:auto}.nav button{flex:1;padding:7px 8px;font-size:13.5px}
  .panel{border-radius:24px;padding:16px}.big b{font-size:52px}.tiles.t3,.tiles.t4{grid-template-columns:repeat(2,minmax(0,1fr))}
  .tile b{font-size:19px}.ttl{font-size:13.5px}
}
`;

const LOGO = `<svg viewBox="0 0 64 64"><defs><linearGradient id="fl" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fb923c"/><stop offset="1" stop-color="#f7b733"/></linearGradient></defs>
<path fill="url(#fl)" d="M32 4c4 10 14 16 14 30a14 14 0 0 1-28 0c0-7 3-11 6-15 0 6 3 9 6 9-3-8 0-17 2-24z"/>
<path fill="#38bdf8" d="M32 38c2 4 6 6 6 10a6 6 0 0 1-12 0c0-4 4-6 6-10z"/></svg>`;

const TABS = [["uebersicht", "Übersicht"], ["analyse", "Analyse"], ["kalibrierung", "Kalibrierung"], ["protokoll", "Protokoll"],
  ["einstellungen", `<ha-icon icon="mdi:cog-outline"></ha-icon>`, "Einstellungen"]];
/* Fehler aus callWS lesbar machen (HA liefert {code, message}, manchmal auch nur einen Code) */
const PANEL_VERSION = "1.1.6";   // beim Bauen aus const.py eingesetzt
const fehlerText = (e) => (e && (e.message || e.code)) || (e && typeof e === "object" ? JSON.stringify(e) : String(e));
const ZEITRAUM = [[1, "1 T"], [7, "7 T"], [30, "30 T"], [90, "90 T"], [365, "1 J"]];

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const num = (x, d = 1) => (x === null || x === undefined || Number.isNaN(x) ? "–" :
  Number(x).toLocaleString("de-DE", { minimumFractionDigits: d, maximumFractionDigits: d }));
const g = (kg, d = 0) => (kg === null || kg === undefined ? "–" : num(kg * 1000, d));
const zeit = (ts, mitDatum = true) => {
  if (!ts) return "–";
  const d = new Date(ts * 1000);
  return mitDatum ? d.toLocaleString("de-DE", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })
    : d.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" });
};
const seit = (iso) => {
  if (!iso) return "–";
  const s = (Date.now() - new Date(iso).getTime()) / 1000;
  if (Number.isNaN(s)) return "–";
  if (s < 90) return "gerade eben";
  if (s < 5400) return `vor ${Math.round(s / 60)} min`;
  if (s < 172800) return `vor ${Math.round(s / 3600)} h`;
  return `vor ${Math.round(s / 86400)} Tagen`;
};

/* ------------------------------------------------------------------ Diagramme (SVG) */
function linienDiagramm(reihen, { h = 240, w = 640, marker = [], einheit = "kg", nachkomma = 1, band = null } = {}) {
  const alle = reihen.flatMap((r) => r.punkte).filter((p) => p[1] !== null);
  if (alle.length < 2) return `<div class="empty">Noch zu wenig Daten für ein Diagramm.</div>`;
  const pl = 50, pr = 12, pt = 12, pb = 28;
  let x0 = Math.min(...alle.map((p) => p[0])), x1 = Math.max(...alle.map((p) => p[0]));
  let y0 = Math.min(...alle.map((p) => p[1])), y1 = Math.max(...alle.map((p) => p[1]));
  if (band) { y0 = Math.min(y0, band[0]); y1 = Math.max(y1, band[1]); }
  if (y1 - y0 < 1e-6) { y0 -= 0.5; y1 += 0.5; }
  const pad = (y1 - y0) * 0.08; y0 -= pad; y1 += pad;
  if (x1 === x0) x1 = x0 + 1;
  const X = (x) => pl + ((x - x0) / (x1 - x0)) * (w - pl - pr);
  const Y = (y) => pt + (1 - (y - y0) / (y1 - y0)) * (h - pt - pb);
  let s = `<svg class="chart" viewBox="0 0 ${w} ${h}" preserveAspectRatio="xMidYMid meet"><defs>
    <linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#38bdf8" stop-opacity=".28"/><stop offset="1" stop-color="#38bdf8" stop-opacity="0"/></linearGradient>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>`;
  for (let i = 0; i <= 4; i++) {
    const v = y0 + ((y1 - y0) * i) / 4, y = Y(v);
    s += `<line x1="${pl}" x2="${w - pr}" y1="${y}" y2="${y}" stroke="rgba(255,255,255,.06)"/>
      <text x="${pl - 6}" y="${y + 4}" text-anchor="end">${num(v, nachkomma)}</text>`;
  }
  if (band) s += `<rect x="${pl}" width="${w - pl - pr}" y="${Y(band[1])}" height="${Math.max(0, Y(band[0]) - Y(band[1]))}" fill="rgba(52,211,153,.08)"/>`;
  const span = x1 - x0, zeitachse = x0 > 1e9;
  for (let i = 0; i <= 5; i++) {
    const v = x0 + (span * i) / 5;
    const t = zeitachse ? (span > 2 * 86400 ? new Date(v * 1000).toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit" }) : zeit(v, false)) : `${Math.round(v)} s`;
    s += `<text x="${X(v)}" y="${h - 6}" text-anchor="middle">${t}</text>`;
  }
  for (const m of marker) {
    if (m.ts < x0 || m.ts > x1) continue;
    s += `<line x1="${X(m.ts)}" x2="${X(m.ts)}" y1="${pt}" y2="${h - pb}" stroke="${m.farbe}" stroke-dasharray="3 4" stroke-opacity=".8"><title>${esc(m.titel)}</title></line>`;
  }
  for (const r of reihen) {
    const p = r.punkte.filter((q) => q[1] !== null);
    if (!p.length) continue;
    if (r.punkteOnly) {
      s += p.map((q) => `<circle cx="${X(q[0]).toFixed(1)}" cy="${Y(q[1]).toFixed(1)}" r="1.6" fill="${r.farbe}" fill-opacity=".45"/>`).join("");
      continue;
    }
    const d = p.map((q, i) => `${i ? "L" : "M"}${X(q[0]).toFixed(1)},${Y(q[1]).toFixed(1)}`).join("");
    if (r.flaeche) s += `<path d="${d}L${X(p[p.length - 1][0]).toFixed(1)},${h - pb}L${X(p[0][0]).toFixed(1)},${h - pb}Z" fill="url(#fill)"/>`;
    s += `<path d="${d}" fill="none" stroke="${r.farbe}" stroke-width="${r.breite || 2.2}" stroke-linejoin="round" ${r.glow ? 'filter="url(#glow)"' : ""}/>`;
  }
  return s + `</svg>`;
}

function balkenDiagramm(werte, { h = 220, w = 560, beschriftung = (i) => i, farbePos = "#fb923c", farbeNeg = "#38bdf8", fmt = (v) => num(v, 0) } = {}) {
  const v = werte.map((x) => (x === null || x === undefined ? null : x));
  const gueltig = v.filter((x) => x !== null);
  if (!gueltig.length) return `<div class="empty">Noch zu wenig Daten.</div>`;
  const m = Math.max(...gueltig.map(Math.abs), 1e-6);
  const pl = 44, pr = 8, pt = 10, pb = 24, n = v.length, bw = (w - pl - pr) / n;
  const Y = (y) => pt + (1 - (y + m) / (2 * m)) * (h - pt - pb);
  let s = `<svg class="chart" viewBox="0 0 ${w} ${h}">`;
  for (const t of [-m, 0, m]) s += `<line x1="${pl}" x2="${w - pr}" y1="${Y(t)}" y2="${Y(t)}" stroke="rgba(255,255,255,${t === 0 ? 0.14 : 0.06})"/><text x="${pl - 6}" y="${Y(t) + 4}" text-anchor="end">${fmt(t)}</text>`;
  v.forEach((x, i) => {
    if (i % Math.ceil(n / 8) === 0) s += `<text x="${pl + bw * i + bw / 2}" y="${h - 6}" text-anchor="middle">${beschriftung(i)}</text>`;
    if (x === null) return;
    const y = Math.min(Y(x), Y(0)), hh = Math.max(1, Math.abs(Y(x) - Y(0)));
    s += `<rect x="${(pl + bw * i + bw * 0.18).toFixed(1)}" width="${(bw * 0.64).toFixed(1)}" y="${y.toFixed(1)}" height="${hh.toFixed(1)}" rx="3" fill="${x >= 0 ? farbePos : farbeNeg}"><title>${beschriftung(i)}: ${fmt(x)}</title></rect>`;
  });
  return s + `</svg>`;
}

/* ------------------------------------------------------------------ Panel */
class PropanOMatPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._tab = "uebersicht";
    this._tage = 7;
    this._geraete = [];
    this._geraet = null;
    this._daten = null;
    this._offen = new Set();
    this._laedt = false;
    try { this._tab = localStorage.getItem("propan_o_mat_tab") || this._tab; this._tage = Number(localStorage.getItem("propan_o_mat_tage")) || this._tage; } catch (e) { /* egal */ }
    this.shadowRoot.addEventListener("click", (e) => this._klick(e));
    this.shadowRoot.addEventListener("change", (e) => this._aenderung(e));
  }

  set hass(hass) {
    const erst = !this._hass;
    this._hass = hass;
    if (erst) this._start();
    else this._live();
  }
  set narrow(v) { this._narrow = v; const m = this.shadowRoot.querySelector("ha-menu-button"); if (m) m.narrow = v; }
  set route(_v) { /* nicht gebraucht */ }
  set panel(_v) { /* nicht gebraucht */ }

  async _start() {
    this._zeiten = { start: performance.now() };
    schriftLaden();
    this._geruest();
    this._ausSpeicher();                 // zuletzt geladene Daten sofort zeigen, frische kommen im Hintergrund
    await this._geraeteLaden();
  }

  /* Letzten Stand im Browser merken (localStorage), damit das Panel beim Öffnen sofort etwas zeigt */
  _ausSpeicher() {
    try {
      const c = JSON.parse(localStorage.getItem("propan_o_mat_cache") || "null");
      if (!c || c.version !== PANEL_VERSION || !c.geraete?.length) return;
      this._geraete = c.geraete; this._wach = c.wach; this._kand = c.kand;
      this._geraet = this._geraete.find((d) => d.id === c.geraet) || this._geraete[0];
      if (c.daten && c.geraet === this._geraet.id && c.tage === this._tage) this._daten = c.daten;
      this._ausCache = true;
      this._render();
      this._zeiten.anzeige = performance.now() - this._zeiten.start;
    } catch (e) { /* egal */ }
  }

  _inSpeicher() {
    try {
      localStorage.setItem("propan_o_mat_cache", JSON.stringify({ version: PANEL_VERSION, geraete: this._geraete, wach: this._wach,
        kand: this._kand, geraet: this._geraet?.id, tage: this._tage, daten: this._daten }));
    } catch (e) { /* Speicher voll – egal */ }
  }

  async _geraeteLaden(versuch = 0) {
    try {
      const t = performance.now();
      const r = await this._hass.callWS({ type: "propan_o_mat/geraete" });
      this._zeiten.geraete = performance.now() - t;
      this._zeiten.geraete_ha = r.dauer_s;
      // Nach einem Update ohne Neustart liefert HA schon das neue Panel, die Integration im Speicher ist aber noch die alte
      this._versionFehler = r.version && r.version !== PANEL_VERSION
        ? `Home Assistant neu starten: Das Panel ist schon Version ${PANEL_VERSION}, die Integration läuft noch mit ${r.version}.` : null;
      this._fehler = this._versionFehler;
      this._geraete = r.geraete;
      this._wach = r.wach_entity;
      let wahl = null;
      try { wahl = localStorage.getItem("propan_o_mat_geraet"); } catch (e) { /* egal */ }
      this._geraet = this._geraete.find((d) => d.id === wahl) || this._geraete[0] || null;
      // Liste der ESPHome-Geräte zur Auswahl nur holen, wenn sie gebraucht wird (Einstellungen offen oder noch keine Waage)
      // erst nach der Auswertung: HA arbeitet Anfragen nacheinander ab, die Liste soll die Anzeige nicht aufhalten
      await this._auswerten();
      if (this._tab === "einstellungen" || !this._geraete.length) this._kandLaden();
    } catch (e) {
      if (versuch < 2) { await new Promise((ok) => setTimeout(ok, 1500)); return this._geraeteLaden(versuch + 1); }   // Verbindung beim Start noch nicht bereit
      this._fehler = fehlerText(e);
      this._render();
    }
  }

  async _kandLaden() {
    const t = performance.now();
    try {
      this._kand = await this._hass.callWS({ type: "propan_o_mat/kandidaten" });
      this._zeiten.kand_ha = this._kand.dauer_s;
      this._zeiten.kand_teile = this._kand.zeiten;
    } catch (e) {
      this._kand = { fehler: fehlerText(e) };
    }
    this._zeiten.kand = performance.now() - t;
    if (this._tab === "einstellungen" || !this._geraete?.length) this._render();
  }

  async _auswerten() {
    if (!this._geraet) { this._render(); return; }
    this._laedt = true;
    this._render();
    try {
      const t = performance.now();
      this._daten = await this._hass.callWS({ type: "propan_o_mat/auswertung", geraet: this._geraet.id, tage: this._tage });
      this._fehler = this._versionFehler || null;
      this._zeiten.auswertung = performance.now() - t;
      if (this._zeiten.fertig === undefined) this._zeiten.fertig = performance.now() - this._zeiten.start;
      if (this._zeiten.anzeige === undefined) this._zeiten.anzeige = this._zeiten.fertig;
      this._inSpeicher();
    } catch (e) {
      this._fehler = fehlerText(e);
    }
    this._laedt = false;
    this._render();
  }

  /* ---------- Hilfen für Zustände */
  _st(rolle) {
    const eid = this._geraet?.entitaeten?.[rolle];
    return eid ? this._hass.states[eid] : undefined;
  }
  _wert(rolle) {
    const s = this._st(rolle);
    if (!s || ["unknown", "unavailable", ""].includes(s.state)) return null;
    const v = parseFloat(s.state);
    return Number.isNaN(v) ? s.state : v;
  }
  _online() { return this._st("online")?.state === "on"; }
  _wachAn() { return this._wach && this._hass.states[this._wach]?.state === "on"; }

  /* ---------- Gerüst */
  _geruest() {
    this.shadowRoot.innerHTML = `<style>${STYLE}</style>
      <div class="wrap">
        <div class="top">
          <div class="menu"><ha-menu-button></ha-menu-button></div>
          <div class="brand">${LOGO}<span>PROPAN-O-MAT</span></div>
          <div class="dev" id="dev"></div>
          <div class="nav" id="nav">${TABS.map(([k, t, titel]) => `<button data-act="tab" data-tab="${k}"${titel ? ` title="${titel}" aria-label="${titel}" class="ico"` : ""}>${t}</button>`).join("")}</div>
        </div>
        <div id="inhalt"></div>
      </div>`;
    const m = this.shadowRoot.querySelector("ha-menu-button");
    if (m) { m.hass = this._hass; m.narrow = this._narrow; }
  }

  _render() {
    const sr = this.shadowRoot;
    if (!sr.getElementById("inhalt")) this._geruest();
    sr.querySelectorAll("#nav button").forEach((b) => b.classList.toggle("on", b.dataset.tab === this._tab));
    sr.getElementById("dev").innerHTML = this._geraete.length > 1
      ? `<select id="geraet" aria-label="Waage">${this._geraete.map((d) => `<option value="${esc(d.id)}" ${d.id === this._geraet?.id ? "selected" : ""}>${esc(d.name)}</option>`).join("")}</select>`
      : "";
    const inhalt = sr.getElementById("inhalt");
    inhalt.classList.toggle("load", this._laedt);
    if (!this._geraete.length) {
      inhalt.innerHTML = `<div class="grid two"><div class="col"><div class="panel"><div class="hd"><div class="ttl">Noch keine Waage gewählt</div></div>
        <p class="note">Unter <b>„Waagen“</b> das ESPHome-Gerät der Waage eintragen. Die Waage muss dafür in Home Assistant eingebunden
        sein (Einstellungen → Geräte & Dienste → ESPHome; beim Hinzufügen aufwecken mit WAKE-Taster oder USB).
        ${this._fehler ? `<br><span class="c-red">Fehler: ${esc(this._fehler)}</span>` : ""}</p>
        <div class="btns" style="margin-top:14px"><button class="btn cyan" data-act="neu">Neu laden</button></div></div></div>
        <div class="col">${this._waagenAuswahl()}</div></div>`;
      return;
    }
    const f = { uebersicht: this._uebersicht, analyse: this._analyse, kalibrierung: this._kalibrierung, protokoll: this._protokoll,
      einstellungen: this._einstellungen }[this._tab] || this._uebersicht;
    inhalt.innerHTML = (this._fehler ? `<div class="panel" style="margin-bottom:20px"><span class="c-red">${esc(this._fehler)}</span></div>` : "") + f.call(this);
    this._live();
  }

  /* ---------- Live-Werte (ohne Neuaufbau, damit Eingaben erhalten bleiben) */
  _live() {
    const sr = this.shadowRoot;
    if (!this._geraet || !sr.getElementById("inhalt")) return;
    const setze = (id, html) => { const el = sr.getElementById(id); if (el && el.innerHTML !== html) el.innerHTML = html; };
    const on = this._online();
    setze("l-status", on ? `<ha-icon icon="mdi:access-point"></ha-icon>Wach` : `<ha-icon icon="mdi:sleep"></ha-icon>Schläft`);
    const st = sr.getElementById("l-status"); if (st) st.className = "lbl " + (on ? "ok" : "dim");
    const rest = this._wert("rest"), pct = this._wert("pct"), brutto = this._wert("brutto"), roh = this._wert("roh");
    const restAnz = rest ?? this._daten?.aktuell_rest_kg;
    setze("l-rest", restAnz === null || restAnz === undefined ? "–" : num(restAnz, 1));
    setze("l-pct", pct === null ? "–" : `${num(pct, 0)} <small>% Füllstand</small>`);
    const bar = sr.getElementById("l-bar");
    if (bar) { bar.style.width = `${Math.max(0, Math.min(100, pct ?? 0))}%`; bar.className = (pct ?? 100) < 20 ? "low" : ""; }
    setze("l-brutto", brutto === null ? "–" : `${num(brutto, 2)} kg`);
    setze("l-akku", this._st("usb")?.state === "on" ? "USB" : this._wert("akku") === null ? (this._wert("akku_v") === null ? "USB" : `${num(this._wert("akku_v"), 2)} V`) : `${num(this._wert("akku"), 0)} %`);
    setze("l-wlan", this._wert("wlan") === null ? "–" : `${num(this._wert("wlan"), 0)} dBm`);
    setze("l-zuletzt", seit(this._st("zuletzt")?.state));
    setze("l-verbrauch", this._wert("verbrauch") === null ? "–" : `${num(this._wert("verbrauch"), 2)}<small>kg/Tag</small>`);
    setze("l-reichweite", this._wert("reichweite") === null ? "–" : `${num(this._wert("reichweite"), 0)}<small>Tage</small>`);
    setze("l-roh", roh === null ? "–" : num(roh, 0));
    setze("l-leer", this._wert("leer") === null ? "–" : `${num(this._wert("leer"), 1)}<small>kg</small>`);
    setze("l-offset", this._wert("offset") === null ? "–" : num(this._wert("offset"), 0));
    setze("l-faktor", this._wert("faktor") === null ? "–" : num(this._wert("faktor"), 1));
    const wach = sr.getElementById("l-wach");
    if (wach) wach.classList.toggle("on", !!this._wachAn());
    const ref = sr.getElementById("b-ref");
    if (ref) ref.disabled = !on;
    setze("l-refhinweis", on ? `<span class="c-green">Waage ist wach – Werte kommen alle ca. 3 s.</span>` :
      `<span class="c-orange">Waage schläft. „Wach halten“ einschalten und WAKE drücken oder bis zur nächsten Meldung warten.</span>`);
  }

  /* ---------- Kacheln */
  _tile(titel, wert, unter = "", farbe = "", id = "") {
    return `<div class="tile"><span>${titel}</span><b class="${farbe}" ${id ? `id="${id}"` : ""}>${wert}</b>${unter ? `<em>${unter}</em>` : ""}</div>`;
  }

  _wachToggle() {
    if (!this._wach) return `<p class="note">Schalter „wach halten“ fehlt – Paket <b>gasflaschenwaage_paket.yaml</b> einbinden.</p>`;
    return `<button class="toggle" id="l-wach" data-act="wach"><span class="sw"></span><span><b>Waage wach halten</b>
      <em>Werte laufend statt alle 30 min – für Kalibrierung und Einschwingmessung</em></span></button>`;
  }

  _zeitraum() {
    return `<div class="segs">${ZEITRAUM.map(([t, l]) => `<button data-act="tage" data-tage="${t}" class="${t === this._tage ? "on" : ""}">${l}</button>`).join("")}</div>`;
  }

  _marker() {
    const d = this._daten || {};
    return [
      ...(d.flaschenwechsel || []).map((w) => ({ ts: w.ts, farbe: "#34d399", titel: `Flaschenwechsel ${num(w.vorher, 1)} → ${num(w.nachher, 1)} kg` })),
      ...(d.ereignisse || []).filter((e) => e.typ === "referenz").map((e) => ({ ts: e.ts, farbe: "#f7b733", titel: `Referenz ${num(e.wert, 2)} kg` })),
      ...(d.ereignisse || []).filter((e) => e.typ === "notiz").map((e) => ({ ts: e.ts, farbe: "#a78bfa", titel: e.notiz || "Notiz" })),
    ];
  }

  _tipps(alle = false) {
    const t = this._daten?.empfehlungen || [];
    if (!t.length) return `<div class="empty">Keine Empfehlungen.</div>`;
    const [erste, ...rest] = t;
    const k = { warnung: "Empfehlung", info: "Hinweis", ok: "Alles gut" }[erste.stufe] || "Hinweis";
    return `<div class="empf ${esc(erste.stufe)}"><div class="k">${k}</div><h3>${esc(erste.titel)}</h3><p>${esc(erste.text)}</p></div>
      <div class="tipps">${(alle ? rest : rest.slice(0, 5)).map((x, i) => `<div class="tipp ${esc(x.stufe)} ${this._offen.has(x.titel) ? "auf" : ""}" data-act="tipp" data-titel="${esc(x.titel)}">
        <i class="dot"></i><div><b>${esc(x.titel)}</b><p>${esc(x.text)}</p></div></div>`).join("")}</div>`;
  }

  /* ---------- Reiter: Übersicht */
  _uebersicht() {
    const d = this._daten || {};
    const name = esc(this._geraet.name);
    const fuell = this._wert("fuell"), warn = null;
    const ein = d.einschwingen || {};
    return `<div class="grid">
      <div class="col">
        <div class="panel">
          <div class="hd"><div class="ttl">${name}</div><div class="lbl" id="l-status"></div></div>
          <div class="big"><b id="l-rest">–</b><sup>kg</sup></div>
          <div class="sub" id="l-pct"></div>
          <div class="bar"><span id="l-bar" style="width:0"></span></div>
          <div class="cline">
            <span><ha-icon icon="mdi:weight-kilogram"></ha-icon>Brutto <b id="l-brutto">–</b></span>
            <span><ha-icon icon="mdi:battery"></ha-icon><b id="l-akku">–</b></span>
            <span><ha-icon icon="mdi:wifi"></ha-icon><b id="l-wlan">–</b></span>
          </div>
          <div class="tiles">
            ${this._tile("Verbrauch", "–", "Firmware, geglättet", "", "l-verbrauch")}
            ${this._tile("Reichweite", "–", fuell ? `Füllmenge ${num(fuell, 0)} kg` : "", "c-cyan", "l-reichweite")}
            ${this._tile("Zuletzt gemeldet", "–", "", "", "l-zuletzt")}
            ${this._tile("Leergewicht", "–", "Flasche (TW)", "", "l-leer")}
          </div>
        </div>
        <div class="panel">
          <div class="hd"><div class="ttl">Messqualität</div><div class="lbl">${num(d.anzahl_messungen, 0)} Werte</div></div>
          <div class="tiles">
            ${this._tile("Rauschen wach", d.rauschen_wach_kg == null ? "–" : `± ${g(d.rauschen_wach_kg)}<small>g</small>`, d.rauschen_wach_roh ? `${num(d.rauschen_wach_roh, 0)} Digits` : "innerhalb einer Wachphase", farbe(d.rauschen_wach_kg, 0.02, 0.05))}
            ${this._tile("Streuung Zyklen", d.streuung_zyklen_kg == null ? "–" : `± ${g(d.streuung_zyklen_kg)}<small>g</small>`, "von Messung zu Messung", farbe(d.streuung_zyklen_kg, 0.03, 0.08))}
            ${this._tile("Einschwingen", ein.erster_wert_abw_kg == null ? "–" : `${g(ein.erster_wert_abw_kg)}<small>g</small>`, ein.einschwingzeit_s != null ? `ruhig nach ${ein.einschwingzeit_s} s` : "erster Wert nach Wecken", farbe(Math.abs(ein.erster_wert_abw_kg ?? 0), ein.schwelle_kg ?? 0.02, 0.1))}
            ${this._tile("Tagesgang", d.tagesgang?.amplitude_kg == null ? "–" : `${g(d.tagesgang.amplitude_kg)}<small>g</small>`, "Spitze–Spitze", farbe(d.tagesgang?.amplitude_kg, 0.03, 0.08))}
          </div>
        </div>
      </div>
      <div class="col wide">
        <div class="panel">
          <div class="hd"><div class="ttl">Verlauf</div><div class="lbl"><b class="c-cyan">${num(d.aktuell_kg, 2)}</b>&nbsp;kg brutto</div>
            ${d.verbrauch_kg_tag != null ? `<div class="lbl c-gold" style="margin-left:6px">${num(d.verbrauch_kg_tag, 2)} kg/Tag</div>` : ""}</div>
          ${this._zeitraum()}
          ${linienDiagramm([
            { punkte: d.rohverlauf || [], farbe: "#60a5fa", punkteOnly: true },
            { punkte: d.verlauf || [], farbe: "#38bdf8", flaeche: true, glow: true },
          ], { marker: this._marker(), nachkomma: 1, h: 300 })}
          <div class="legend"><span><i style="background:#38bdf8"></i>je Messzyklus</span><span><i style="background:#60a5fa;opacity:.5"></i>alle Werte</span>
            <span><i style="background:#34d399"></i>Flaschenwechsel</span><span><i style="background:#f7b733"></i>Referenz</span><span><i style="background:#a78bfa"></i>Notiz</span></div>
        </div>
        <div class="panel">
          <div class="hd"><div class="ttl">Letzte Wachphasen</div><div class="lbl">${num(d.anzahl_sitzungen, 0)} im Zeitraum</div></div>
          ${this._sitzungsTabelle(6, true)}
        </div>
      </div>
      <div class="col">
        <div class="panel">
          <div class="hd"><div class="ttl">Empfehlungen</div><div class="lbl">${this._zeitraumText()}</div></div>
          ${this._tipps()}
        </div>
        <div class="panel">
          <div class="hd"><div class="ttl">Steuerung</div></div>
          ${this._wachToggle()}
          <div class="btns" style="margin-top:12px"><button class="btn ghost" data-act="tab" data-tab="kalibrierung"><ha-icon icon="mdi:scale-balance"></ha-icon>Kalibrieren</button>
            <button class="btn ghost" data-act="tab" data-tab="protokoll"><ha-icon icon="mdi:note-plus-outline"></ha-icon>Ereignis eintragen</button></div>
        </div>
      </div>
    </div>`;
  }

  _zeitraumText() {
    const d = this._daten;
    if (!d?.von) return "";
    return `${new Date(d.von * 1000).toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit" })} – ${new Date(d.bis * 1000).toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit" })}`;
  }

  _sitzungsTabelle(max = 40, kurz = false) {
    const s = (this._daten?.sitzungen || []).slice(0, max);
    if (!s.length) return `<div class="empty">Noch keine Wachphasen im Protokoll.</div>`;
    const dauer = (x) => (x.dauer_s >= 120 ? num(x.dauer_s / 60, 0) + " min" : num(x.dauer_s, 0) + " s");
    const drift = (x) => `<td class="${Math.abs(x.drift_kg ?? 0) > 0.05 ? "c-orange" : ""}">${x.drift_kg == null ? "–" : (x.drift_kg > 0 ? "+" : "") + g(x.drift_kg) + " g"}</td>`;
    const rausch = (x) => `<td>${x.sigma_kg == null ? "–" : "± " + g(x.sigma_kg) + " g"}</td>`;
    if (kurz) return `<div class="tab-wrap"><table><thead><tr><th>Beginn</th><th>Werte</th><th>Dauer</th><th>kg</th><th>Rauschen</th><th>Drift</th></tr></thead><tbody>
      ${s.map((x) => `<tr><td>${zeit(x.start)}</td><td>${x.n}</td><td>${dauer(x)}</td><td>${num(x.median_kg, 2)}</td>${rausch(x)}${drift(x)}</tr>`).join("")}</tbody></table></div>`;
    return `<div class="tab-wrap"><table><thead><tr><th>Beginn</th><th>Werte</th><th>Dauer</th><th>Erster</th><th>Median</th><th>Rauschen</th><th>Drift</th><th>Akku</th></tr></thead><tbody>
      ${s.map((x) => `<tr><td>${zeit(x.start)}</td><td>${x.n}</td><td>${dauer(x)}</td>
        <td>${num(x.erster_kg, 2)}</td><td>${num(x.median_kg, 2)}</td>${rausch(x)}${drift(x)}<td>${x.akku_v == null ? "–" : num(x.akku_v, 2) + " V"}</td></tr>`).join("")}
      </tbody></table></div>`;
  }

  /* ---------- Reiter: Analyse */
  _analyse() {
    const d = this._daten || {};
    const ein = d.einschwingen;
    const tg = d.tagesgang || {};
    const einfl = (e, titel, einheit) => {
      if (!e) return this._tile(titel, "–", "zu wenig Daten");
      if (e.steigung == null) return this._tile(titel, "–", e.hinweis || "");
      return this._tile(titel, `${num(e.steigung * 1000, 1)}<small>g/${einheit}</small>`, `r = ${num(e.r, 2)} · ${num(e.spanne, 1)} ${einheit} Spanne`,
        Math.abs(e.r) > 0.5 && Math.abs(e.effekt_kg) > 0.05 ? "c-orange" : "c-green");
    };
    return `<div class="grid two">
      <div class="col">
        <div class="panel">
          <div class="hd"><div class="ttl">Einschwingen nach dem Aufwachen</div><div class="lbl">${ein ? `${ein.sitzungen} Wachphasen ≥ 40 s` : ""}</div></div>
          ${ein ? linienDiagramm([{ punkte: ein.kurve.filter((k) => k.abw !== null).map((k) => [k.t + 2.5, k.abw * 1000]), farbe: "#f7b733", glow: true, breite: 2.6 }],
            { einheit: "g", nachkomma: 0, band: [-ein.schwelle_kg * 1000, ein.schwelle_kg * 1000], h: 250 }) :
            `<div class="empty">Noch keine Wachphase mit mindestens 40 s. „Waage wach halten“ einschalten, 2–3 min warten, wieder ausschalten – mehrmals,
              am besten nach längerem Schlaf (kalter HX711).</div>`}
          <div class="legend"><span><i style="background:#f7b733"></i>Abweichung vom eingeschwungenen Wert (g)</span><span><i style="background:rgba(52,211,153,.4)"></i>Toleranz ± ${ein ? g(ein.schwelle_kg) : "–"} g</span></div>
          ${ein ? `<div class="tiles t3" style="margin-top:14px">
            ${this._tile("Erster Wert", `${g(ein.erster_wert_abw_kg)}<small>g</small>`, "Mittel über alle Phasen", Math.abs(ein.erster_wert_abw_kg) > ein.schwelle_kg ? "c-orange" : "c-green")}
            ${this._tile("Schlimmster", `${g(ein.erster_wert_abw_max_kg)}<small>g</small>`, "größte Abweichung")}
            ${this._tile("Ruhig nach", ein.einschwingzeit_s == null ? "–" : `${ein.einschwingzeit_s}<small>s</small>`, "innerhalb Toleranz", "c-cyan")}
          </div>` : ""}
          ${this._korrBox("Einschwingkorrektur",
            this._wert("ein_korr") === null ? "–" : `${num(this._wert("ein_korr"), 0)} g · Zeitkonstante ${num(this._wert("ein_tau"), 1)} s`,
            ein?.vorschlag ? `${num(ein.vorschlag.ein_korr, 0)} g · Zeitkonstante ${num(ein.vorschlag.ein_tau, 1)} s` : this._einHinweis(ein),
            ein?.vorschlag || null, "Einschwingkorrektur")}
        </div>
        <div class="panel">
          <div class="hd"><div class="ttl">Alle Messwerte</div><div class="lbl">${num((d.rohverlauf || []).length, 0)} Punkte</div></div>
          ${this._zeitraum()}
          ${linienDiagramm([{ punkte: d.rohverlauf || [], farbe: "#a78bfa", breite: 1.4 }], { marker: this._marker(), nachkomma: 2, h: 260 })}
        </div>
        <div class="panel">
          <div class="hd"><div class="ttl">Wachphasen</div></div>
          ${this._sitzungsTabelle(25)}
        </div>
      </div>
      <div class="col">
        <div class="panel">
          <div class="hd"><div class="ttl">Tagesgang</div><div class="lbl">${tg.amplitude_kg == null ? "" : `${g(tg.amplitude_kg)} g Spitze–Spitze`}</div></div>
          ${balkenDiagramm((tg.profil || []).map((x) => (x === null ? null : x * 1000)), { beschriftung: (i) => `${i} h`, fmt: (v) => num(v, 0) })}
          <p class="note">Abweichung vom gleitenden Tagesmittel je Uhrzeit (g). Ein deutliches Muster mittags/nachts deutet auf Temperatur oder Sonne hin.
            Braucht mindestens 2 Tage Daten.</p>
        </div>
        <div class="panel">
          <div class="hd"><div class="ttl">Einflüsse</div></div>
          <div class="tiles">
            ${einfl(d.einfluss_temperatur, "Temperatur", "K")}
            ${einfl(d.einfluss_akku, "Akkuspannung", "V")}
            ${this._tile("Ausreißer", d.ausreisser ? `${d.ausreisser.anzahl}` : "–", d.ausreisser?.anteil != null ? `${num(d.ausreisser.anteil * 100, 1)} % · > ${g(d.ausreisser.schwelle_kg)} g` : "", (d.ausreisser?.anteil ?? 0) > 0.01 ? "c-orange" : "")}
            ${this._tile("Fehlende Meldungen", d.ausfaelle ? `${d.ausfaelle.fehlende_meldungen}` : "–", d.ausfaelle ? `Takt ${num(d.ausfaelle.takt_min, 0)} min · Lücke ${num(d.ausfaelle.groesste_luecke_h, 1)} h` : "")}
            ${this._tile("Anstiege", `${d.anzahl_anstiege ?? "–"}`, "bleibend, ohne Wechsel")}
            ${this._tile("Streuung Tag", d.streuung_residuen_kg == null ? "–" : `± ${g(d.streuung_residuen_kg)}<small>g</small>`, "um das Tagesmittel")}
          </div>
          ${this._geraet.temp_entity ? "" : `<p class="note">Für den Temperatureinfluss unter <b>Einstellungen</b> (Zahnrad) einen Temperatursensor am Aufstellort wählen.</p>`}
          ${this._korrBox("Temperaturausgleich",
            this._wert("temp_k") === null ? "–" : `${num(this._wert("temp_k"), 1)} g/K · Bezug ${num(this._wert("temp_ref"), 1)} °C`
              + (this._wert("temp_fw") === null ? ` · <span class="c-orange">Waage bekommt keine Temperatur</span>` : ` · jetzt ${num(this._wert("temp_fw"), 1)} °C`),
            d.einfluss_temperatur?.vorschlag ? `${num(d.einfluss_temperatur.vorschlag.temp_k, 1)} g/K · Bezug ${num(d.einfluss_temperatur.vorschlag.temp_ref, 1)} °C` : "",
            d.einfluss_temperatur?.vorschlag || null, "Temperaturausgleich")}
          <p class="note">${this._geraet.temp_entity ? "" : `<span class="c-orange">Erst unter <b>Einstellungen</b> (Zahnrad) einen Temperatursensor wählen.</span> `}
            Die Integration schreibt die Temperatur des gewählten Sensors bei jedem Aufwachen in die Waage („Temperatur Aufstellort“).
            Bekommt sie keine neue, rechnet die Waage bis 3 h mit der zuletzt empfangenen, danach ohne Ausgleich.</p>
        </div>
        <div class="panel">
          <div class="hd"><div class="ttl">Alle Empfehlungen</div></div>
          ${this._tipps(true)}
        </div>
      </div>
    </div>`;
  }

  /* ---------- Reiter: Kalibrierung */
  _kalibrierung() {
    const k = this._daten?.kalibrierung;
    const kg = this._wert("kal_gewicht");
    return `<div class="grid two">
      <div class="col">
        <div class="panel">
          <div class="hd"><div class="ttl">Referenz erfassen</div><div class="lbl" id="l-status"></div></div>
          <ol class="steps">
            <li>Flasche herunternehmen, <b>Waage wach halten</b> einschalten.</li>
            <li>Leer: Gewicht <b>0</b> eintragen, ca. 30 s warten, „Referenz erfassen“.</li>
            <li>Bekanntes Gewicht auflegen (am besten 5–15 kg, z. B. auf der Personenwaage gewogene Wasserkanister), mittig, 30 s warten, Gewicht eintragen, erfassen.</li>
            <li>Gern weitere Gewichte – ab zwei Punkten berechnet das Panel Nullpunkt, Faktor und Linearität.</li>
          </ol>
          <div style="margin:14px 0">${this._wachToggle()}</div>
          <div class="tiles t3" style="margin-bottom:14px">
            ${this._tile("Rohwert jetzt", "–", "Median aus 7 Werten", "c-cyan", "l-roh")}
            ${this._tile("Nullpunkt", "–", "aktuell in der Waage", "", "l-offset")}
            ${this._tile("Faktor", "–", "Digits je kg", "", "l-faktor")}
          </div>
          <div class="form">
            <div class="fld"><label for="ref-kg">Gewicht auf der Waage (kg)</label><input id="ref-kg" type="number" step="0.01" min="0" value="0" style="width:170px"></div>
            <div class="fld"><label for="ref-s">Mittel über</label><select class="in" id="ref-s"><option value="20">20 s</option><option value="30" selected>30 s</option><option value="60">60 s</option></select></div>
            <button class="btn green" id="b-ref" data-act="referenz"><ha-icon icon="mdi:target"></ha-icon>Referenz erfassen</button>
          </div>
          <p class="note" id="l-refhinweis"></p>
        </div>
        <div class="panel">
          <div class="hd"><div class="ttl">Kalibrierung in der Waage</div></div>
          <p class="note" style="margin-top:0">Direkt die Knöpfe der Firmware drücken. Nullen: Waage leer. Kalibrieren: Kalibriergewicht liegt auf.</p>
          <div class="form" style="margin-top:12px">
            <div class="fld"><label for="kal-kg">Kalibriergewicht (kg)</label><input id="kal-kg" type="number" step="0.01" min="0" value="${kg ?? ""}" style="width:170px" ${this._geraet.entitaeten.kal_gewicht ? "" : "disabled"}></div>
            <button class="btn ghost" data-act="taste" data-rolle="btn_nullen" ${this._geraet.entitaeten.btn_nullen ? "" : "disabled"}><ha-icon icon="mdi:numeric-0-circle-outline"></ha-icon>Waage nullen</button>
            <button class="btn" data-act="taste" data-rolle="btn_kal" ${this._geraet.entitaeten.btn_kal ? "" : "disabled"}><ha-icon icon="mdi:scale-balance"></ha-icon>Waage kalibrieren</button>
          </div>
        </div>
      </div>
      <div class="col">
        <div class="panel">
          <div class="hd"><div class="ttl">Ergebnis</div><div class="lbl">${k ? `${k.punkte.length} Referenzpunkte` : ""}</div></div>
          ${k ? this._kalErgebnis(k) : `<div class="empty">Noch keine Referenzmessung.</div>`}
        </div>
      </div>
    </div>`;
  }

  /* Kasten „Korrektur in der Waage“: jetziger Wert, Vorschlag, Knopf zum Übernehmen */
  _korrBox(titel, aktuell, vorschlagText, werte, notiz) {
    const ent = this._geraet.entitaeten, offen = this._geraet.ausstehend || {};
    const fehlt = werte ? Object.keys(werte).filter((r) => !ent[r]) : [];
    const wartet = werte && Object.keys(werte).some((r) => r in offen);
    let knopf = "";
    if (fehlt.length) knopf = `<span class="note" style="margin:0">Neue Firmware nötig</span>`;
    else if (werte) knopf = `<button class="btn" data-act="korrektur" data-werte='${esc(JSON.stringify(werte))}' data-notiz="${esc(notiz)}">
      <ha-icon icon="mdi:upload"></ha-icon>In die Waage übernehmen</button>`;
    return `<div class="korr"><div><div class="kt">${titel}</div><div class="kw">In der Waage: <b>${aktuell}</b>
      ${vorschlagText ? `<br>Vorschlag: <em>${vorschlagText}</em>` : ""}
      ${wartet ? `<br><span class="c-orange">Wartet auf das nächste Aufwachen der Waage</span>` : ""}</div></div>${knopf}</div>`;
  }

  _kalErgebnis(k) {
    const vorschlag = k.faktor_vorschlag != null;
    return `${k.fehler_bei_24kg != null ? `<div class="empf ${Math.abs(k.fehler_bei_24kg) > 0.1 ? "warnung" : ""}"><div class="k">Fehler bei voller Flasche (24 kg)</div>
        <h3>${k.fehler_bei_24kg > 0 ? "+" : ""}${g(k.fehler_bei_24kg)} g</h3><p>${Math.abs(k.fehler_bei_24kg) > 0.1 ? "Neu kalibrieren lohnt sich." : "Kalibrierung passt."}</p></div>` : ""}
      ${vorschlag ? `<div class="tiles t3" style="margin-bottom:14px">
        ${this._tile("Nullpunkt neu", k.offset_vorschlag != null ? num(k.offset_vorschlag, 0) : "–", `jetzt ${num(k.offset_aktuell, 0)}`, "c-gold")}
        ${this._tile("Faktor neu", num(k.faktor_vorschlag, 1), `jetzt ${num(k.faktor_aktuell, 1)}`, "c-gold")}
        ${this._tile("Linearität", k.linearitaet_kg != null ? `± ${g(k.linearitaet_kg)}<small>g</small>` : "–", k.r != null ? `r = ${num(k.r, 5)}` : "", (k.linearitaet_kg ?? 0) > 0.1 ? "c-orange" : "c-green")}
      </div>` : ""}
      ${k.hinweis ? `<p class="note">${esc(k.hinweis)}</p>` : ""}
      ${vorschlag && k.offset_vorschlag != null && k.plausibel !== false ? this._korrBox("Kalibrierung",
        `Nullpunkt ${this._wert("offset") === null ? "–" : num(this._wert("offset"), 0)} · Faktor ${this._wert("faktor") === null ? "–" : num(this._wert("faktor"), 1)}`,
        `Nullpunkt ${num(k.offset_vorschlag, 0)} · Faktor ${num(k.faktor_vorschlag, 1)}${k.temp_mittel != null ? ` · Bezugstemperatur ${num(k.temp_mittel, 1)} °C` : ""}`,
        Object.assign({ offset: k.offset_vorschlag, faktor: k.faktor_vorschlag }, k.temp_mittel != null ? { temp_ref: k.temp_mittel } : {}),
        "Kalibrierung aus Referenzen") + "<div style='height:14px'></div>" : ""}
      <div class="tab-wrap"><table><thead><tr><th>Zeit</th><th>Soll</th><th>Rohwert</th><th>Gemessen</th><th>Fehler</th><th>Werte</th></tr></thead><tbody>
      ${k.punkte.map((p) => `<tr><td>${zeit(p.ts)}</td><td>${num(p.kg, 2)} kg</td><td>${num(p.roh, 0)}</td><td>${p.gemessen_kg == null ? "–" : num(p.gemessen_kg, 3) + " kg"}</td>
        <td class="${Math.abs(p.fehler_kg ?? 0) > 0.05 ? "c-orange" : "c-green"}">${p.fehler_kg == null ? "–" : (p.fehler_kg > 0 ? "+" : "") + g(p.fehler_kg) + " g"}</td><td>${p.n ?? "–"}</td></tr>`).join("")}
      </tbody></table></div>
      <p class="note">„In die Waage übernehmen“ schreibt Nullpunkt und Faktor aus allen Referenzen in die Waage (schläft sie, beim nächsten Aufwachen).
        Alternativ „Waage nullen“ und „Waage kalibrieren“ mit dem <b>größten</b> Referenzgewicht (5–15 kg statt 1 kg). Referenzen mit falschem Gewicht
        im Protokoll (CSV) löschen.</p>`;
  }

  /* ---------- Reiter: Protokoll */
  _protokoll() {
    const d = this._daten || {};
    const ev = d.ereignisse || [];
    const typen = { referenz: ["Referenz", "c-gold"], notiz: ["Notiz", "c-violet"], flaschenwechsel: ["Flaschenwechsel", "c-green"], korrektur: ["Korrektur", "c-cyan"] };
    return `<div class="grid two">
      <div class="col">
        <div class="panel">
          <div class="hd"><div class="ttl">Ereignis eintragen</div></div>
          <p class="note" style="margin-top:0">Notizen erscheinen als Markierung im Verlauf – z. B. „Waage verschoben“, „Platte nachgezogen“, „Sonne auf der Waage“, „Firmware 1.4“.
            Ein eingetragener Flaschenwechsel trennt die Auswertung, auch wenn der Sprung klein war.</p>
          <div class="fld" style="margin-top:12px"><label for="notiz">Notiz</label><textarea id="notiz" maxlength="500" placeholder="Was wurde geändert?"></textarea></div>
          <div class="btns" style="margin-top:10px"><button class="btn cyan" data-act="notiz"><ha-icon icon="mdi:note-plus-outline"></ha-icon>Notiz speichern</button>
            <button class="btn green" data-act="wechsel"><ha-icon icon="mdi:propane-tank"></ha-icon>Flaschenwechsel eintragen</button></div>
        </div>
        <div class="panel">
          <div class="hd"><div class="ttl">Ereignisse</div><div class="lbl">${ev.length}</div></div>
          ${ev.length ? `<div class="tab-wrap"><table><thead><tr><th>Zeit</th><th>Art</th><th>Wert</th><th style="text-align:left">Notiz</th></tr></thead><tbody>
            ${ev.map((e) => `<tr><td>${zeit(e.ts)}</td><td class="${(typen[e.typ] || [])[1] || ""}">${(typen[e.typ] || [e.typ])[0]}</td><td>${e.wert == null ? "" : num(e.wert, 2) + " kg"}</td>
              <td style="text-align:left;white-space:normal">${esc(e.notiz || "")}</td></tr>`).join("")}</tbody></table></div>` : `<div class="empty">Noch keine Ereignisse im Zeitraum.</div>`}
        </div>
      </div>
      <div class="col">
        <div class="panel">
          <div class="hd"><div class="ttl">Logdatei</div><div class="lbl">${num(d.anzahl_messungen, 0)} Werte</div></div>
          <div class="tiles" style="margin-bottom:14px">
            ${this._tile("Datei", esc(d.datei || this._geraet.datei || "–"), "&lt;config&gt;/propan_o_mat/")}
            ${this._tile("Zeitraum", this._zeitraumText() || "–", `${num(d.anzahl_sitzungen, 0)} Wachphasen`)}
          </div>
          <div class="btns"><button class="btn cyan" data-act="download"><ha-icon icon="mdi:download"></ha-icon>CSV herunterladen</button></div>
          <p class="note">Eine Zeile je Messwert (Rohwert, brutto, Restgas, Akku, WLAN, Temperatur) und je Ereignis. Semikolon-getrennt, Dezimalpunkt –
            in Excel über Daten → Aus Text/CSV öffnen.</p>
        </div>
        <div class="panel">
          <div class="hd"><div class="ttl">Verlauf übernehmen</div></div>
          <p class="note" style="margin-top:0">Holt ältere Werte aus dem Recorder von Home Assistant ins Protokoll (Standard: 10 Tage aufbewahrt). Doppelte Einträge werden übersprungen.</p>
          <div class="form" style="margin-top:12px">
            <div class="fld"><label for="imp-t">Tage</label><input id="imp-t" type="number" min="1" max="365" value="30" style="width:110px"></div>
            <button class="btn" data-act="import"><ha-icon icon="mdi:database-import-outline"></ha-icon>Aus Recorder übernehmen</button>
          </div>
        </div>
      </div>
    </div>`;
  }

  /* ---------- Reiter: Einstellungen */
  _einstellungen() {
    const temps = Object.values(this._hass.states).filter((s) => s.attributes?.device_class === "temperature" && s.entity_id.startsWith("sensor."))
      .sort((a, b) => (a.attributes.friendly_name || "").localeCompare(b.attributes.friendly_name || ""));
    return `<div class="grid two">
      <div class="col">${this._waagenAuswahl()}</div>
      <div class="col">
        <div class="panel">
          <div class="hd"><div class="ttl">Temperatursensor</div><div class="lbl">${esc(this._geraet.name)}</div></div>
          <div class="fld"><label for="temp">Temperatursensor am Aufstellort</label>
            <select class="in" id="temp"><option value="">– keiner –</option>${temps.map((s) => `<option value="${esc(s.entity_id)}" ${s.entity_id === this._geraet.temp_entity ? "selected" : ""}>${esc(s.attributes.friendly_name || s.entity_id)}</option>`).join("")}</select></div>
          <p class="note">Wird mit jedem Messwert gespeichert. Daraus berechnet die Analyse, wie stark die Temperatur das Gewicht verschiebt.
            Die Integration schreibt den Wert außerdem bei jedem Aufwachen in die Waage – für den Temperaturausgleich direkt im Gerät${this._geraet.entitaeten.temp_in ? "" : ` <span class="c-orange">(braucht die aktuelle Firmware mit „Temperatur Aufstellort“)</span>`}.</p>
        </div>
        ${this._diagnose()}
      </div>
    </div>`;
  }

  /* Warum es (noch) keinen Vorschlag für die Einschwingkorrektur gibt */
  _einHinweis(ein) {
    if (!this._geraet.entitaeten.t_wach) return "noch keiner – braucht die aktuelle Firmware (Sensor „Zeit seit Wecken“)";
    if (this._st("usb")?.state === "on")
      return "keiner nötig im USB-Betrieb – ohne Akku schläft die Waage nicht, es gibt kein Einschwingen nach dem Aufwachen. Messbar erst im Akkubetrieb.";
    const n = ein?.mit_wachzeit ?? 0;
    return `noch keiner – „Waage wach halten“ 2–3× für 2–3 min einschalten, am besten nach längerem Schlaf (bisher ${n} passende Wachphase${n === 1 ? "" : "n"})`;
  }

  async _waageDazu(text) {
    const k = this._kand, t = (text || "").trim().toLowerCase();
    if (!k || !t) { this._meldung("Gerätenamen eintragen oder aus der Liste wählen", true); return; }
    const frei = k.geraete.filter((g) => !(k.auswahl || []).includes(g.id));
    const treffer = frei.filter((g) => g.name.toLowerCase() === t);
    const worte = t.split(/\s+/);                                       // alle getippten Wortteile müssen vorkommen
    const teil = treffer.length ? treffer : frei.filter((g) => worte.every((w) => g.name.toLowerCase().includes(w)));
    if (teil.length !== 1) { this._meldung(teil.length ? "Mehrere Geräte passen – bitte genauer" : "Kein ESPHome-Gerät mit diesem Namen", true); return; }
    if (await this._ws({ type: "propan_o_mat/auswahl", geraete: [...(k.auswahl || []), teil[0].id] }, `${teil[0].name} hinzugefügt`)) { await this._kandLaden(); await this._geraeteLaden(); }
  }

  _diagnose() {
    const z = this._zeiten || {}, d = this._daten || {};
    const s = (ms) => (ms === undefined ? "–" : `${num(ms / 1000, 1)} s`);
    return `<div class="panel">
      <div class="hd"><div class="ttl">Ladezeiten</div><div class="lbl">Version ${PANEL_VERSION}</div></div>
      <div class="tiles t3">
        ${this._tile("Erste Anzeige", s(z.anzeige), this._ausCache ? "aus dem Speicher" : "nach dem Laden")}
        ${this._tile("Waagen", s(z.geraete), z.geraete_ha === undefined ? "Liste von HA" : `HA ${num(z.geraete_ha, 2)} s`)}
        ${this._tile("Geräteliste", s(z.kand), z.kand_ha === undefined ? "ESPHome-Geräte" : `HA ${num(z.kand_ha, 2)} s`)}
        ${this._tile("Auswertung", s(z.auswertung), d.dauer_s === undefined ? "" : `HA ${num(d.dauer_s, 1)} s${d.aus_cache ? " (zwischengespeichert)" : `, davon Lesen ${num(d.dauer_lesen_s, 1)} s`}`)}
      </div>
      ${z.kand_teile ? `<p class="note">Geräteliste in HA: Vorbereitung ${num(z.kand_teile.start, 2)} s · ${z.kand_teile.anzahl} ESPHome-Geräte
        ${num(z.kand_teile.geraete, 2)} s · Entitäten ohne Gerät ${num(z.kand_teile.ohne_geraet, 2)} s</p>` : ""}
      <p class="note">Gesamtzeit bis zur Antwort, darunter die Rechenzeit in HA. Ist die Gesamtzeit viel größer als die Zeit in HA, wartet die Anfrage auf der Verbindung (z. B. weil die App beim Öffnen gerade alle Zustände lädt).</p>
    </div>`;
  }

  _waagenAuswahl() {
    const k = this._kand;
    if (!k || k.fehler) return `<div class="panel"><div class="hd"><div class="ttl">Waagen</div></div><p class="note">Geräteliste nicht verfügbar${k?.fehler ? `: <span class="c-red">${esc(k.fehler)}</span>` : "."}
      ${k?.fehler && /unknown|unbekannt/i.test(k.fehler) ? "<br>Meist hilft ein Neustart von Home Assistant nach dem Update der Integration." : ""}</p></div>`;
    const gewaehlt = k.auswahl || [];
    const info = (id) => k.geraete.find((g) => g.id === id) || this._geraete.find((g) => g.id === id) || { id, name: id };
    const frei = k.geraete.filter((g) => !gewaehlt.includes(g.id));
    return `<div class="panel">
      <div class="hd"><div class="ttl">Waagen</div><div class="lbl">${gewaehlt.length || "keine"}</div></div>
      <div class="col" style="gap:8px">
        ${gewaehlt.map((id) => { const g = info(id); return `<div class="toggle on" style="cursor:default"><ha-icon icon="mdi:scale"></ha-icon>
          <span style="flex:1"><b>${esc(g.name)}</b><em>${esc(g.modell || "")}</em></span>
          <button class="btn ghost" data-act="waage-weg" data-id="${esc(id)}" aria-label="Entfernen"><ha-icon icon="mdi:close"></ha-icon></button></div>`; }).join("")}
      </div>
      <div class="fld" style="margin-top:${gewaehlt.length ? 14 : 0}px"><label for="waage-neu">Waage hinzufügen (ESPHome-Gerät)</label>
        <div class="form"><input class="in" id="waage-neu" list="waage-liste" autocomplete="off" placeholder="Name tippen …" style="flex:1;min-width:0">
          <button class="btn" data-act="waage-dazu"><ha-icon icon="mdi:plus"></ha-icon>Hinzufügen</button></div>
        <datalist id="waage-liste">${frei.map((g) => `<option value="${esc(g.name)}">${esc([g.modell, g.rohwert ? "PROPAN-O-MAT-Firmware" : ""].filter(Boolean).join(" · "))}</option>`).join("")}</datalist>
      </div>
      <p class="note">Zur Auswahl stehen alle ESPHome-Geräte in Home Assistant${frei.some((g) => g.rohwert) ? ", Geräte mit der PROPAN-O-MAT-Firmware zuerst" : ""}.
        ${frei.length ? "" : "Keine weiteren ESPHome-Geräte vorhanden."}</p>
    </div>`;
  }


  /* ---------- Aktionen */
  _meldung(text, fehler = false) {
    let m = this.shadowRoot.querySelector(".msg");
    if (!m) { m = document.createElement("div"); this.shadowRoot.appendChild(m); }
    m.className = "msg" + (fehler ? " err" : "");
    m.textContent = text;
    clearTimeout(this._msgT);
    this._msgT = setTimeout(() => m.remove(), fehler ? 7000 : 3500);
  }

  async _ws(msg, erfolg) {
    try {
      const r = await this._hass.callWS(msg);
      if (erfolg) this._meldung(typeof erfolg === "function" ? erfolg(r) : erfolg);
      return r;
    } catch (e) {
      this._meldung(fehlerText(e), true);
      return null;
    }
  }

  async _klick(e) {
    const el = e.target.closest("[data-act]");
    if (!el || el.disabled) return;
    const sr = this.shadowRoot, id = this._geraet?.id;
    switch (el.dataset.act) {
      case "tab":
        this._tab = el.dataset.tab;
        try { localStorage.setItem("propan_o_mat_tab", this._tab); } catch (x) { /* egal */ }
        this._render();
        if (this._tab === "einstellungen") this._kandLaden();
        break;
      case "tage":
        this._tage = Number(el.dataset.tage);
        try { localStorage.setItem("propan_o_mat_tage", this._tage); } catch (x) { /* egal */ }
        await this._auswerten();
        break;
      case "tipp":
        this._offen.has(el.dataset.titel) ? this._offen.delete(el.dataset.titel) : this._offen.add(el.dataset.titel);
        el.classList.toggle("auf");
        break;
      case "neu":
        await this._geraeteLaden();
        break;
      case "wach":
        if (this._wach) await this._hass.callService("input_boolean", this._wachAn() ? "turn_off" : "turn_on", { entity_id: this._wach });
        break;
      case "referenz": {
        const kg = parseFloat(sr.getElementById("ref-kg").value.replace(",", "."));
        if (Number.isNaN(kg) || kg < 0) { this._meldung("Gewicht eintragen", true); return; }
        const r = await this._ws({ type: "propan_o_mat/referenz", geraet: id, gewicht: kg, sekunden: Number(sr.getElementById("ref-s").value) },
          (x) => `Referenz ${num(kg, 2)} kg gespeichert: Rohwert ${num(x.roh, 0)} aus ${x.n} Werten (± ${num(x.streuung_roh, 0)})`);
        if (r) await this._auswerten();
        break;
      }
      case "taste": {
        const eid = this._geraet.entitaeten[el.dataset.rolle];
        const text = el.dataset.rolle === "btn_nullen" ? "Waage jetzt nullen? Die Waage muss leer sein (ohne Flasche)." :
          "Waage jetzt kalibrieren? Das Kalibriergewicht muss aufliegen.";
        if (!eid || !confirm(text)) return;
        if (el.dataset.rolle === "btn_kal") {
          const kg = parseFloat(sr.getElementById("kal-kg").value.replace(",", "."));
          if (!Number.isNaN(kg) && kg > 0 && this._geraet.entitaeten.kal_gewicht)
            await this._hass.callService("number", "set_value", { entity_id: this._geraet.entitaeten.kal_gewicht, value: kg });
        }
        await this._hass.callService("button", "press", { entity_id: eid });
        this._meldung("Befehl an die Waage gesendet");
        break;
      }
      case "waage-dazu":
        await this._waageDazu(sr.getElementById("waage-neu")?.value);
        break;
      case "waage-weg": {
        const g = (this._kand.auswahl || []).filter((x) => x !== el.dataset.id);
        if (await this._ws({ type: "propan_o_mat/auswahl", geraete: g }, "Entfernt")) { await this._kandLaden(); await this._geraeteLaden(); }
        break;
      }
      case "korrektur": {
        const werte = JSON.parse(el.dataset.werte);
        if (!confirm(`${el.dataset.notiz} in die Waage schreiben?\n${Object.entries(werte).map(([k, v]) => `${k} = ${v}`).join("\n")}`)) return;
        const r = await this._ws({ type: "propan_o_mat/korrektur", geraet: id, werte, notiz: el.dataset.notiz },
          (x) => (Object.keys(x.ausstehend || {}).length ? "Gespeichert – wird beim nächsten Aufwachen der Waage übertragen" : "In die Waage geschrieben"));
        if (r) await this._geraeteLaden();
        break;
      }
      case "notiz": {
        const t = sr.getElementById("notiz").value.trim();
        if (!t) { this._meldung("Notiz ist leer", true); return; }
        if (await this._ws({ type: "propan_o_mat/ereignis", geraet: id, typ: "notiz", notiz: t }, "Notiz gespeichert")) await this._auswerten();
        break;
      }
      case "wechsel":
        if (!confirm("Flaschenwechsel jetzt eintragen?")) return;
        if (await this._ws({ type: "propan_o_mat/ereignis", geraet: id, typ: "flaschenwechsel", notiz: sr.getElementById("notiz")?.value.trim() || "" }, "Flaschenwechsel eingetragen"))
          await this._auswerten();
        break;
      case "import": {
        const t = Number(sr.getElementById("imp-t").value) || 30;
        const r = await this._ws({ type: "propan_o_mat/import", geraet: id, tage: t }, (x) => `${num(x.neu, 0)} Einträge übernommen`);
        if (r) await this._auswerten();
        break;
      }
      case "download":
        await this._download();
        break;
    }
  }

  async _aenderung(e) {
    const t = e.target;
    if (t.id === "geraet") {
      this._geraet = this._geraete.find((d) => d.id === t.value) || this._geraete[0];
      this._daten = null;
      try { localStorage.setItem("propan_o_mat_geraet", this._geraet.id); } catch (x) { /* egal */ }
      await this._auswerten();
    } else if (t.id === "waage-neu") {
      const k = this._kand;                                          // aus der Liste gewählt → gleich hinzufügen
      if (k?.geraete.some((g) => g.name === t.value && !(k.auswahl || []).includes(g.id))) await this._waageDazu(t.value);
    } else if (t.id === "temp") {
      const r = await this._ws({ type: "propan_o_mat/einstellungen", geraet: this._geraet.id, temp_entity: t.value || null }, "Gespeichert");
      if (r) this._geraet.temp_entity = r.temp_entity;
    }
  }

  async _download() {
    const pfad = `/api/propan_o_mat/protokoll/${encodeURIComponent(this._geraet.id)}`;
    try {
      const res = this._hass.fetchWithAuth ? await this._hass.fetchWithAuth(pfad)
        : await fetch(pfad, { headers: { Authorization: `Bearer ${this._hass.auth.data.access_token}` } });
      if (!res.ok) throw new Error(await res.text());
      const blob = await res.blob();
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = this._daten?.datei || this._geraet.datei || "propan_o_mat.csv";
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 5000);
    } catch (e) {
      this._meldung(`Download fehlgeschlagen: ${e.message || e}`, true);
    }
  }
}

function farbe(wert, gut, schlecht) {
  if (wert === null || wert === undefined) return "";
  return wert <= gut ? "c-green" : wert <= schlecht ? "c-gold" : "c-orange";
}

/* Schrift Outfit: @font-face wirkt nur im Dokument, nicht im Shadow DOM – einmal in den <head> */
function schriftLaden() {
  if (document.getElementById("propan-o-mat-outfit")) return;
  const s = document.createElement("style");
  s.id = "propan-o-mat-outfit";
  s.textContent = `@font-face{font-family:"Outfit";font-style:normal;font-display:swap;font-weight:100 900;src:url(data:font/woff2;base64,${FONT_WOFF2}) format("woff2")}`;
  document.head.appendChild(s);
}

const FONT_WOFF2 = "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";

if (!customElements.get("propan-o-mat-panel")) customElements.define("propan-o-mat-panel", PropanOMatPanel);
