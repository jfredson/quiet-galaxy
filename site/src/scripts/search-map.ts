// Draws the map at /searched/. Everything comes from the JSON the page carries (data/search-map.json).
// Distances are in kiloparsecs from the galaxy's center, seen from above, with the Sun straight below it.
interface Arm { kink_deg: number; kink_kpc: number; pitch_before: number; pitch_after: number; drawn: number[] }
interface Stop {
  id: string; like: string; strength: string; reach_pc: number | null; reach: string; kind: string; who: string; share: string;
  found: string; limit: string; note?: string; paper: string; source: string; source_name: string;
}
interface Data { arms: Arm[]; sun: number; ly: number; nearest: number; first: number; stops: Stop[]; extra: Stop[] }

const BG = '#05070a', TEXT = '#e8ecf1', MUTED = '#98a2ae', ICE = '#a6d4ea', SILVER = '#aeb4cf', GREEN = '#8fcdb4';
const TAU = Math.PI * 2, GALAXY = 13.8; // how much of the galaxy the widest view shows, in kiloparsecs from its center

export function start() {
  const root = document.getElementById('qmap'), raw = document.getElementById('qm-data');
  if (!root || !raw) return;
  root.hidden = false;
  run(root, JSON.parse(raw.textContent!));
}

function run(root: HTMLElement, D: Data) {
  const canvas = document.getElementById('qm-canvas') as HTMLCanvasElement, g = canvas.getContext('2d')!;
  const panel = document.getElementById('qm-panel')!, slider = document.getElementById('qm-strength') as HTMLInputElement;
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  let size = 0, now: Stop = D.stops[D.first], near = false;

  // ---- the galaxy, made once
  let seed = 1961; const rnd = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
  const bell = () => Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(TAU * rnd());
  const at = (r: number, deg: number): [number, number] => [-r * Math.sin((deg * Math.PI) / 180), r * Math.cos((deg * Math.PI) / 180)];
  const armR = (m: Arm, d: number) => m.kink_kpc * Math.exp(((m.kink_deg - d) * Math.PI / 180) * Math.tan(((d < m.kink_deg ? m.pitch_before : m.pitch_after) * Math.PI) / 180));
  const fade = (r: number) => Math.max(0, Math.min(1, (16 - r) / 7));
  const dots: { x: number; y: number; r: number; c: string; o: number }[] = [];
  const add = (p: [number, number], r: number, c: string, o: number) => dots.push({ x: p[0], y: p[1], r, c, o });
  for (let i = 0; i < 2600; i++) { const r = -3.6 * Math.log(rnd() * rnd() + 1e-6); if (r < 15.5) add(at(r, rnd() * 360), 0.3 + rnd() ** 4 * 0.8, SILVER, (0.1 + rnd() * 0.3) * fade(r)); }
  for (const m of D.arms) {
    const [a, b] = m.drawn;
    for (let i = 0; i < (b - a) * 9; i++) {
      const d = a + rnd() * (b - a), r = armR(m, d) + bell() * 0.36, ends = Math.min(1, (d - a) / 45, (b - d) / 45);
      if (r > 2.6 && r < 16 && rnd() < ends) add(at(r, d), 0.35 + rnd() ** 5 * 1.5, rnd() < 0.55 ? TEXT : ICE, (0.2 + rnd() * 0.6) * fade(r) * (0.25 + 0.75 * ends));
    }
  }
  for (let i = 0; i < 1300; i++) {
    const u = bell() * 1.9, v = bell() * 0.62; if (Math.abs(u) > 4.6) continue;
    add([-(u * 0.5 + v * 0.866), u * 0.866 - v * 0.5], 0.4 + rnd() ** 4, TEXT, 0.25 + rnd() * 0.5);
  }
  const sky = Array.from({ length: 170 }, () => [rnd(), rnd(), 0.3 + rnd() ** 3, 0.08 + rnd() * 0.35]);

  // ---- the view: a scale, and where on the canvas the Sun stands. Moving both evenly keeps the Sun in sight.
  interface View { k: number; x: number; y: number }
  function target(): View {
    const wide: View = { k: size / 2 / GALAXY, x: size / 2, y: 0 };
    wide.y = size / 2 + D.sun * wide.k;
    if (!near || now.reach_pc === null) return wide;
    if (now.kind === 'line') return wide; // it runs to the center, so the widest view already fits it
    // Never closer than the nearest star, so there is always something to measure against.
    const show = Math.max(now.reach_pc / 1000, (D.nearest / D.ly / 1000) * 1.02), k = (size * 0.4) / show;
    return k <= wide.k ? wide : { k, x: size / 2, y: size / 2 };
  }
  let view: View = { k: 1, x: 0, y: 0 }, from = view, to = view, began = 0, moving = 0;
  function go(jump = false) {
    from = { ...view }; to = target(); cancelAnimationFrame(moving);
    if (jump || calm.matches || (from.k === to.k && from.x === to.x && from.y === to.y)) { view = to; paint(); return; }
    began = performance.now();
    const time = 500 + 220 * Math.abs(Math.log10(to.k / from.k));
    const step = (t: number) => {
      const u = Math.min(1, Math.max(0, (t - began) / time)), e = u * u * (3 - 2 * u);
      view = { k: from.k * (to.k / from.k) ** e, x: from.x + (to.x - from.x) * e, y: from.y + (to.y - from.y) * e };
      paint();
      if (u < 1) moving = requestAnimationFrame(step);
    };
    moving = requestAnimationFrame(step);
  }

  const px = (x: number, y: number): [number, number] => [view.x + x * view.k, view.y + (y - D.sun) * view.k];
  function words(t: string, x: number, y: number, c: string, align: CanvasTextAlign = 'left', bold = 600) {
    g.font = `${bold} ${size < 480 ? 13 : 14.5}px ui-sans-serif, system-ui, -apple-system, sans-serif`;
    const w = g.measureText(t).width, l = align === 'center' ? w / 2 : align === 'right' ? w : 0;
    x = Math.min(size - 8 - (w - l), Math.max(8 + l, x)); // keep every word on the canvas
    g.textAlign = align; g.lineJoin = 'round'; g.lineWidth = 4; g.strokeStyle = BG; g.strokeText(t, x, y); g.fillStyle = c; g.fillText(t, x, y);
  }
  function ring(r: number, c: string, dash: number[], fill: number, line = 1) {
    g.beginPath(); g.arc(view.x, view.y, r, 0, TAU); g.globalAlpha = fill; g.fillStyle = c; g.fill();
    g.globalAlpha = line; g.setLineDash(dash); g.strokeStyle = c; g.lineWidth = 1.8; g.stroke(); g.setLineDash([]); g.globalAlpha = 1;
  }

  function paint() {
    if (!size) return;
    g.globalAlpha = 1; g.fillStyle = BG; g.fillRect(0, 0, size, size);
    g.fillStyle = TEXT;
    for (const [x, y, r, o] of sky) { g.globalAlpha = o; g.beginPath(); g.arc(x * size, y * size, r, 0, TAU); g.fill(); }
    const c = px(0, 0), glow = 4.6 * view.k;
    if (c[1] > -glow) {
      const s = g.createRadialGradient(c[0], c[1], 0, c[0], c[1], glow);
      s.addColorStop(0, 'rgba(255,248,230,.5)'); s.addColorStop(0.25, 'rgba(200,216,228,.16)'); s.addColorStop(1, 'rgba(166,212,234,0)');
      g.globalAlpha = 1; g.fillStyle = s; g.fillRect(0, 0, size, size);
    }
    const grow = Math.min(2, Math.max(0.75, size / 700) * Math.max(1, (view.k * 2 * GALAXY / size) ** 0.25));
    for (const d of dots) {
      const [x, y] = px(d.x, d.y); if (x < -3 || y < -3 || x > size + 3 || y > size + 3) continue;
      g.globalAlpha = d.o; g.fillStyle = d.c; g.beginPath(); g.arc(x, y, d.r * grow, 0, TAU); g.fill();
    }
    g.globalAlpha = 1;

    const nearest = (D.nearest / D.ly / 1000) * view.k, whole = view.k <= (size / 2 / GALAXY) * 1.001;
    const r = now.reach_pc === null ? 0 : (now.reach_pc / 1000) * view.k;
    if (now.kind === 'line') {
      g.strokeStyle = GREEN; g.lineWidth = 2.4; g.beginPath(); g.moveTo(view.x, view.y); g.lineTo(c[0], c[1]); g.stroke();
    } else if (now.kind !== 'outside') {
      if (nearest > 24) { ring(nearest, MUTED, [2, 5], 0); words('The nearest star', view.x, view.y - nearest + 22, MUTED, 'center'); }
      // The shorter reaches inside this one, faintly, for comparison.
      let last = r;
      for (const s of [...D.stops, ...D.extra].filter((s) => s.kind !== 'none' && s.reach_pc !== null && s.reach_pc < (now.reach_pc ?? 0)).sort((a, b) => b.reach_pc! - a.reach_pc!)) {
        const q = (s.reach_pc! / 1000) * view.k; if (r <= 60 || q < 20 || q > last - 24) continue;
        ring(q, MUTED, [], 0, 0.45); words(s.reach, view.x, view.y - q - 7, MUTED, 'center'); last = q;
      }
      if (r >= 0.4) ring(r, GREEN, now.kind === 'passing' && r > 12 ? [7, 6] : [], r > 12 ? 0.12 : 1);
    }
    g.fillStyle = '#fff6dc'; g.beginPath(); g.arc(view.x, view.y, r > 12 || now.kind === 'line' || now.kind === 'outside' ? 3 : 1.2, 0, TAU); g.fill();
    // A small mark round the Sun when what is drawn there is too small to notice.
    if (r <= 12 && nearest <= 24) { g.globalAlpha = 0.85; g.strokeStyle = TEXT; g.lineWidth = 1.2; g.beginPath(); g.arc(view.x, view.y, Math.max(11, r + 5), 0, TAU); g.stroke(); g.globalAlpha = 1; }
    if (whole) words('You are here', view.x - Math.max(18, r < 60 ? r + 11 : 18), view.y + 5, TEXT, 'right', 700);
    else words('Sun', view.x, view.y + 21, TEXT, 'center');
    if (r > 40 && now.kind !== 'line') words(now.reach, view.x, view.y - r + (view.y - r < 14 ? 40 : -9), GREEN, 'center', 700);
    if (now.kind === 'line') words(now.reach.split(', ')[0], c[0] + 14, (c[1] + view.y) / 2, GREEN, 'left', 700);
    if (now.kind === 'outside') words('This search was far off the map, in other galaxies', size / 2, 28, GREEN, 'center', 700);

    // The scale bar: the largest round number that fits in a quarter of the map.
    const lyPx = view.k / (1000 * D.ly), room = (size * 0.27) / lyPx, p = 10 ** Math.floor(Math.log10(room)), n = [5, 2, 1].find((m) => m * p <= room)! * p;
    const y = size - 18, x1 = 16 + n * lyPx;
    g.strokeStyle = MUTED; g.lineWidth = 1.6; g.beginPath(); g.moveTo(16, y); g.lineTo(x1, y); g.moveTo(16, y - 5); g.lineTo(16, y + 5); g.moveTo(x1, y - 5); g.lineTo(x1, y + 5); g.stroke();
    words(`${n.toLocaleString('en-US')} light-year${n === 1 ? '' : 's'}`, 16, y - 12, MUTED);
  }

  // ---- the words beside the map, and the controls
  const el = (tag: string, cls: string, text: string) => { const e = document.createElement(tag); if (cls) e.className = cls; e.textContent = text; return e; };
  function say() {
    const extra = D.extra.includes(now), out: HTMLElement[] = [el('h2', '', now.like)];
    if (now.strength) out.push(el('p', 'small', now.strength));
    const reach = el('p', '', ''); reach.append(el('span', 'lab', extra || now.kind === 'outside' ? 'How far it looked' : 'We would have heard it from'), el('span', 'big', now.reach)); out.push(reach);
    const who = el('p', '', now.who + '. '); if (now.share) who.append(now.share); out.push(who, el('p', '', now.found));
    const lim = el('p', '', ''); lim.append(el('span', 'lab', 'What that rules out'), now.limit); out.push(lim);
    if (now.note) out.push(el('p', 'small', now.note));
    const src = el('p', 'small', 'Source: '), a = el('a', '', now.source_name) as HTMLAnchorElement; a.href = now.source; a.rel = 'noopener'; src.append(a); out.push(src);
    panel.replaceChildren(...out);
    back.hidden = !extra;
    slider.setAttribute('aria-valuetext', `${D.stops[+slider.value].like}, ${D.stops[+slider.value].strength}`);
    root.querySelectorAll<HTMLElement>('[data-extra]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.extra === now.id)));
    // A search that ran to the center, or right off the map, has nothing to zoom in on.
    const fixed = now.kind === 'line' || now.kind === 'outside', close = near && !fixed;
    root.querySelectorAll<HTMLButtonElement>('[data-view]').forEach((b) => { const n = b.dataset.view === 'near'; b.setAttribute('aria-pressed', String(n === close)); b.disabled = n && fixed; });
  }
  const back = document.getElementById('qm-back')!;
  const pick = (s: Stop) => { now = s; say(); go(); };
  slider.addEventListener('input', () => pick(D.stops[+slider.value]));
  back.addEventListener('click', () => { slider.focus(); pick(D.stops[+slider.value]); }); // focus moves first, because the button then hides
  // Pressing a chosen search again, or moving the slider, goes back to the transmitters.
  root.querySelectorAll<HTMLElement>('[data-extra]').forEach((b) => b.addEventListener('click', () => pick(now.id === b.dataset.extra ? D.stops[+slider.value] : D.extra.find((s) => s.id === b.dataset.extra)!)));
  root.querySelectorAll<HTMLElement>('[data-view]').forEach((b) => b.addEventListener('click', () => { near = b.dataset.view === 'near'; say(); go(); }));

  function fit() {
    const w = canvas.clientWidth, d = Math.min(2, devicePixelRatio || 1);
    if (!w) return;
    size = w; canvas.width = canvas.height = Math.round(w * d); g.setTransform(d, 0, 0, d, 0, 0); go(true);
  }
  slider.value = String(D.first); // a browser may restore the last position on reload
  say(); fit();
  new ResizeObserver(fit).observe(canvas);
}
