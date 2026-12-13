(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const fmt = n => Math.round(n).toLocaleString('id-ID');
const CARDS = '.kpi, .side .card, .grid > *, .foot > *';

/* ---------- rail: tujuan + warna ungu ---------- */
const target = a => document.getElementById(a.getAttribute('href').slice(1));
function spy() {
  const links = $$('.rail a'); let on = 0, best = -Infinity;
  links.forEach((a, i) => {
    const top = target(a)?.getBoundingClientRect().top;
    if (top !== undefined && top <= innerHeight * .5 && top > best) { best = top; on = i; }
  });
  links.forEach((a, i) => a.classList.toggle('wah-on', i === on));
}
addEventListener('scroll', spy, { passive: true });

/* ---------- ambil data asli dari grafik yang sedang tampil (ikut filter) ---------- */
function series() {
  const out = { wil: [], bln: [], kat: [] };
  $$('.js-plotly-plot').filter(g => !g.closest('.portal, #g-spark')).forEach(g => (g._fullData || []).forEach(t => {
    const x = Array.from(t.x || []), y = Array.from(t.y || []), n = Array.from(t.text || []);
    if (t.type === 'bar' && t.orientation === 'h') y.forEach((l, i) => out.kat.push({ l, v: +x[i], n: +n[i] }));
    else if (t.type === 'bar') x.forEach((l, i) => out.wil.push({ l, v: +y[i], n: +n[i] }));
    else if (t.type === 'scatter' && x.length === 12 && x[0] === 'Jan') x.forEach((l, i) => out.bln.push({ l, v: +y[i] }));
  }));
  return out;
}

/* ---------- komponen portal ---------- */
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
function world(box, lenses) {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const stage = el('div', 'world'), floor = el('div', 'floor'), read = el('div', 'read'), tabs = el('div', 'lens');
  const base = lenses[0][1], towers = [];
  if (!base.length) { box.append(el('div', 'read', 'Tidak ada data pada filter ini.')); return; }
  let data = base, rz = -20, px = null, auto = !still, t0 = performance.now();
  const show = i => {
    const d = data[i];
    read.replaceChildren(el('span', '', d.l + (d.n < 3 ? ' (n<3, kurang andal)' : '')), el('strong', '', fmt(d.v)), el('small', '', 'Data sintetis. Seret untuk memutar, sentuh menara untuk angkanya.'));
    towers.forEach((t, k) => t.classList.toggle('hot', k === i));
  };
  const use = (next, btn) => {
    data = next; const max = Math.max(...data.map(d => d.v)) || 1;
    towers.forEach((t, i) => t.style.setProperty('--h', 16 + 240 * data[i].v / max + 'px'));
    $$('button', tabs).forEach(x => x.classList.toggle('on', x === btn));
    show(data.findIndex(d => d.v === Math.max(...data.map(q => q.v))));
  };
  base.forEach((d, i) => {
    const t = el('div', 'tw'), q = 2 * Math.PI * i / base.length;
    const n = base.length, kind = lenses[0][0];
    const [X, Y] = kind === 'Bulan' ? [(70 + i * 190 / n) * Math.cos(q * 1.6), (70 + i * 190 / n) * Math.sin(q * 1.6)]
      : kind === 'Kategori' ? [(i % 2 ? 120 : 240) * Math.cos(q), (i % 2 ? 120 : 240) * Math.sin(q)]
      : kind === 'Destinasi' ? [(i % 4 - 1.5) * 120, (Math.floor(i / 4) - (Math.ceil(n / 4) - 1) / 2) * 130]
      : [235 * Math.cos(q), 235 * Math.sin(q)];
    t.style.cssText = `left:${277 + X}px;top:${277 + Y}px;--w:46px;--h:0px;--c:${190 + i * 160 / base.length};--d:${.5 + i * .06}s`;
    t.append(el('i'), el('b'), el('span', '', String(d.l).replace('Wilayah ', 'W')));
    t.onpointerenter = t.onpointerdown = () => show(i);
    towers.push(t); floor.append(t);
  });
  floor.append(el('div', 'core'));
  stage.append(floor); box.append(stage, read);
  if (lenses.length > 1) {
    lenses.forEach(([name, set]) => { const x = el('button', '', name); x.onclick = () => use(set, x); tabs.append(x); });
    box.append(tabs);
  }
  stage.onpointerdown = e => { px = e.clientX; auto = false; };
  stage.onpointermove = e => { if (px !== null) { rz += (e.clientX - px) * .4; px = e.clientX; } };
  stage.onpointerup = stage.onpointerleave = stage.onpointercancel = () => px = null;
  setTimeout(() => use(base, tabs.firstChild), 80);
  (function frame(now) {
    if (!floor.isConnected) return;
    const k = still ? 1 : Math.min(1, Math.max(0, (now - t0) / 2200)), e = 1 - (1 - k) ** 4;
    if (auto) rz += .12;
    const kind = lenses[0][0], lift = kind === 'Bulan' ? (e - 1) * 900 : kind === 'Kategori' ? (1 - e) * 700 : 0;
    const a = rz - (1 - e) * (kind === 'Destinasi' ? -90 : 220), s = Math.min(1, innerWidth / 640, innerHeight / 760);
    floor.style.setProperty('--rz', a + 'deg');
    floor.style.transform = `translateY(${50 + lift}px) scale(${s}) translateZ(${(e - 1) * 2400}px) rotateX(${62 * e}deg) rotateZ(${a}deg)`;
    requestAnimationFrame(frame);
  })(t0);
}
function stars(c) {
  const g = c.getContext('2d'); c.width = innerWidth; c.height = innerHeight;
  const p = Array.from({ length: 90 }, () => [Math.random() * c.width, Math.random() * c.height, Math.random() * .5 + .1]);
  (function tick() {
    if (!c.isConnected) return;
    g.clearRect(0, 0, c.width, c.height); g.fillStyle = '#c4b5fd';
    p.forEach(s => { s[1] = (s[1] - s[2] + c.height) % c.height; g.fillRect(s[0], s[1], s[2] * 4, s[2] * 4); });
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) requestAnimationFrame(tick);
  })();
}
let portal, last;
function open(card, x, y) {
  if (portal) return;
  last = card;
  const kpi = card.matches('.kpi'), s = series();
  const title = $('.kpi-label, h3', card)?.textContent || 'Detail', t = title.toLowerCase();
  portal = el('div', 'portal'); portal.setAttribute('role', 'dialog'); portal.setAttribute('aria-modal', 'true');
  portal.style.setProperty('--x', x + 'px'); portal.style.setProperty('--y', y + 'px');
  const cv = el('canvas'), back = el('button', 'p-x', 'Kembali'), head = el('div', 'hud');
  back.onclick = close;
  head.append(el('p', 'p-title', title));
  if (kpi) head.append(el('h1', 'p-big', $('.kpi-value', card)?.textContent));
  portal.append(cv, head, back);
  const notes = $$('.findings li, .note, .insp', card);
  if (notes.length) { const n = el('div', 'notes'); notes.forEach(q => n.append(el('p', '', q.innerText))); portal.append(n); }
  const total = s.wil.map(d => ({ ...d, v: d.v * d.n }));
  const lenses = /pola spasial/.test(t) ? [['Total kunjungan', total], ['Per destinasi', s.wil]]
    : /kategori|komposisi|rating/.test(t) ? [['Kategori', s.kat]]
    : /tren|bulan|total kunjungan/.test(t) ? [['Bulan', s.bln]]
    : /total destinasi/.test(t) ? [['Destinasi', s.wil.map(d => ({ ...d, v: d.n }))]]
    : [['Per destinasi', s.wil]];
  document.body.append(portal);
  document.documentElement.style.overflow = 'hidden';
  world(portal, lenses); stars(cv); portal.offsetWidth; portal.classList.add('open'); back.focus();
}
function close() {
  if (!portal) return;
  const p = portal; portal = null; p.classList.remove('open'); document.documentElement.style.overflow = '';
  setTimeout(() => { p.remove(); last?.focus({ preventScroll: true }); }, 800);
}

document.addEventListener('click', e => {
  const a = e.target.closest('.rail a');
  if (a) { e.preventDefault(); target(a)?.scrollIntoView(); return; }
  if (!e.target.closest('#g-spark') && e.target.closest('a,button,input,label,.js-plotly-plot,.dash-dropdown,.Select,.portal')) return;
  const c = e.target.closest(CARDS); if (c) open(c, e.clientX, e.clientY);
});
addEventListener('keydown', e => {
  if (e.key === 'Escape') close();
  if (e.key === 'Enter' && e.target.matches('[data-wah]')) open(e.target, innerWidth / 2, innerHeight / 2);
});

/* layar loading: tunggu semua grafik jadi sebelum halaman dibuka */
const boot = el('div', 'boot'), pct = el('strong', '', '0%');
boot.append(el('i'), pct, el('span', '', 'Menyiapkan peta dan grafik'));
document.body.append(boot);
const started = Date.now();
const wait = setInterval(() => {
  const ids = ['g-map', 'g-spark', 'g3', 'g4', 'g5', 'g6'];
  const done = ids.filter(id => { const g = document.getElementById(id); return g && $('.js-plotly-plot', g)?._fullLayout; }).length;
  pct.textContent = Math.round(100 * done / ids.length) + '%';
  if (done < ids.length && Date.now() - started < 12000) return;
  clearInterval(wait);
  setTimeout(() => { boot.classList.add('gone'); setTimeout(() => boot.remove(), 900); }, 1200);
}, 200);

const seen = new IntersectionObserver(list => list.forEach(v => v.target.toggleAttribute('data-in', v.isIntersecting)), { threshold: .3 });
const watched = new WeakSet();

/* Dash merender belakangan: tandai kartu dan sesuaikan ukuran grafik saat muncul */
new MutationObserver(() => {
  $$('.grid > *, .foot > *').forEach(c => { if (!watched.has(c)) { watched.add(c); seen.observe(c); } });
  $$(CARDS).forEach(c => { if (!c.dataset.wah) { c.dataset.wah = 1; c.tabIndex = 0; } });
  $$('.grid .js-plotly-plot').forEach(g => {
    if (g.dataset.fit || !window.Plotly) return;
    g.dataset.fit = 1; setTimeout(() => { Plotly.relayout(g, { height: null, width: null, autosize: true }); Plotly.Plots.resize(g); spy(); }, 300);
  });
}).observe(document.documentElement, { childList: true, subtree: true });
})();
