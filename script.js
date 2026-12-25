{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const EN = JSON.parse($('#en').textContent), IT = { title: document.title };
$$('[data-t]').forEach(e => { IT[e.dataset.t] = e.innerHTML; });
const name = e => e.tagName === 'IMG' ? 'alt' : 'aria-label';
$$('[data-a]').forEach(e => { if (!e.dataset.a.startsWith('-') && isNaN(e.dataset.a)) IT[e.dataset.a] = e.getAttribute(name(e)); });
let lang = 'it';

// hero: the plant builds itself in a loop, once all its images are ready; it rests while it is out of view
const plant = $('.pic');
if (plant) {
  const wait = ms => new Promise(f => setTimeout(f, ms));
  const seen = new Promise(f => document.hidden ? document.addEventListener('visibilitychange', f, { once: true }) : f());
  Promise.race([Promise.all($$('img', plant).map(i => i.decode().catch(() => {}))), wait(8000)]).then(() => seen).then(() => plant.classList.add('go'));
  new IntersectionObserver(([e]) => plant.classList.toggle('rest', !e.isIntersecting)).observe(plant);
}

// language
function setLang(l) {
  lang = l; document.documentElement.lang = l;
  const D = l === 'en' ? EN : IT;
  $$('[data-t]').forEach(e => { e.innerHTML = D[e.dataset.t]; });
  $$('[data-a]').forEach(e => { if (D[e.dataset.a]) e.setAttribute(name(e), D[e.dataset.a]); });
  document.title = D.title;
  $$('.lang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === l));
  try { localStorage.setItem('gtmec-lang', l); } catch {}
}
$$('.lang button').forEach(b => b.addEventListener('click', () => setLang(b.dataset.l)));
try { if (localStorage.getItem('gtmec-lang') === 'en') setLang('en'); } catch {}

// menu on small screens
const head = $('header'), menu = $('#menu');
const open = v => { head.classList.toggle('open', v); menu.setAttribute('aria-expanded', v); };
menu.addEventListener('click', () => open(!head.classList.contains('open')));
$$('header nav a').forEach(a => a.addEventListener('click', () => open(false)));
addEventListener('keydown', e => { if (e.key === 'Escape') open(false); });

// sectors and services: the scroll goes through them one by one; the mouse and the keyboard can choose too
const follows = [];
let mx, my;
function group(items, choose, line) {
  if (!items.length) return;
  const run = items[0].closest('.run'), pin = run.firstElementChild, last = items.length - 1;
  let now = 0;
  const box = e => e.getBoundingClientRect();
  const at = p => Math.max(0, Math.min(last, Math.floor(p * items.length)));
  // held still: an equal share of the way each. In a row: how far the section has passed. One under the other: the nearest to the reading line
  function step() {
    const way = run.offsetHeight - pin.offsetHeight;
    if (way > 4) return at((box(pin).top - box(run).top) / way);
    const tops = items.map(e => box(e).top);
    if (tops[0] === tops[last]) return at((innerHeight - box(run).top) / (innerHeight + run.offsetHeight));
    const far = items.map(e => Math.abs(box(e).top + box(e).height / 2 - innerHeight * line));
    return far.indexOf(Math.min(...far));
  }
  follows.push(() => { const n = step(); if (n !== now) choose(now = n); });
  items.forEach((li, n) => {
    // only a mouse that really moves: parts that slide under a still pointer do not count
    li.addEventListener('pointermove', e => {
      if (e.pointerType === 'touch' || (e.screenX === mx && e.screenY === my)) return;
      mx = e.screenX; my = e.screenY; choose(n);
    });
    li.addEventListener('focusin', () => choose(n));
  });
}
const mark = (list, n) => list.forEach((e, i) => e.classList.toggle('on', i === n));

// the point runs along the weld to the sector in use
const arc = $$('.on-arc'), says = $$('.say');
group(arc, n => { mark(arc, n); mark(says, n); $('.sectors').style.setProperty('--at', arc[n].dataset.a); }, .62);

// the cut opens the photo of the service in use
const svc = $$('.svc');
group(svc, n => mark(svc, n), .5);

// company facts: the scroll draws the dimensions from the first to the last. Once the first has begun, if the scroll stops the drawing goes on by itself
const facts = $('.facts');
if (facts && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const items = [...facts.children], size = items.length;
  const box = e => e.getBoundingClientRect(), keep = v => Math.max(0, Math.min(1, v));
  const inRow = () => box(items[0]).top === box(items[size - 1]).top;
  // where the scroll has brought the drawing, from 0 to 1
  const reached = () => inRow() ? keep((innerHeight * .8 - box(facts).top) / (innerHeight * .45)) : keep((innerHeight * .85 - box(facts).top) / facts.offsetHeight);
  // how far it may go by itself: all of a row, or the facts at least half in view when they are one under the other
  const limit = () => inRow() ? 1 : items.filter(e => box(e).top + box(e).height / 2 < innerHeight).length / size;
  let done = 0, speed = 0, before = 0, moved = 0, busy = false;
  const show = () => items.forEach((e, i) => e.style.setProperty('--q', keep(done * size - i).toFixed(4)));
  function go(now) {
    const dt = Math.min(.05, (now - before) / 1000), gap = reached() - done;
    before = now;
    let want = Math.max(0, Math.min(1.2, gap * 6));
    const rest = now - moved > 160, left = limit() - done, alone = done > 0 && box(facts).bottom > 0 && left > .001;
    if (rest && alone) want = Math.max(want, Math.min(.3, left * 5 + .02));
    speed += (want - speed) * (1 - Math.exp(-dt * 8));
    done = Math.min(1, done + speed * dt);
    if (rest && !alone && gap <= .001) { speed = 0; busy = false; }
    if (done > .999) { facts.classList.remove('draws'); items.forEach(e => e.style.removeProperty('--q')); removeEventListener('scroll', wake); removeEventListener('resize', wake); return; }
    show();
    if (busy) requestAnimationFrame(go);
  }
  function wake() {
    moved = performance.now();
    if (!busy) { busy = true; before = moved; requestAnimationFrame(go); }
  }
  if (reached() < 1) {
    facts.classList.add('draws'); show(); wake();
    addEventListener('scroll', wake, { passive: true }); addEventListener('resize', wake);
  }
}

// Settori page: the scroll welds one bead down the page. What is welded stays; each component lights up when the arc reaches it
const stage = $('.stage');
if (stage && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const bead = $('.bead', stage), spark = $('.spark', stage), jobs = $$('.job', stage);
  let points = [], size = 0, width = 0, want = 0, done = 0, before = 0, busy = false;
  // the visible path as a list of points, in pixels of the page
  function measure() {
    if (stage.clientWidth === width) return;
    const part = size ? done / size : 0;
    width = stage.clientWidth;
    const line = $$('svg', stage).find(e => getComputedStyle(e).display !== 'none'), path = $("path", line), k = width / line.viewBox.baseVal.width;
    const total = path.getTotalLength();
    points = Array.from({ length: 601 }, (_, i) => { const p = path.getPointAtLength(total * i / 600); return [p.x * k, p.y * k]; });
    size = points[600][1]; done = part * size;
  }
  // the place on the path at a height of the page, and the direction there
  function place(y) {
    let a = 0, b = points.length - 1;
    while (b - a > 1) { const m = (a + b) >> 1; if (points[m][1] <= y) a = m; else b = m; }
    const [p, q] = [points[a], points[b]], u = (y - p[1]) / (q[1] - p[1]);
    return [p[0] + (q[0] - p[0]) * u, (q[0] - p[0]) / (q[1] - p[1])];
  }
  function show() {
    // the bead ends square to its direction: a short slanted cut around the arc, level elsewhere
    const [x, slope] = place(done), h = width > 760 ? 24 : 16, d = Math.min(3, Math.abs(slope)) * Math.sign(slope) * h;
    bead.style.clipPath = `polygon(0 -20px,100% -20px,100% ${done - d}px,${x + h}px ${done - d}px,${x - h}px ${done + d}px,0 ${done + d}px)`;
    spark.style.transform = `translate(${x}px,${done}px)`;
    jobs.forEach(e => { if (!e.classList.contains('lit') && done > e.offsetTop + e.offsetHeight * .16) e.classList.add('lit'); });
  }
  function go(now) {
    const dt = Math.min(.05, (now - before) / 1000);
    before = now;
    done += (want - done) * (1 - Math.exp(-dt * 7));
    if (want - done < .5) { done = want; busy = false; }
    if (done >= size) { stage.classList.remove('welding'); bead.style.clipPath = ''; return; }
    show();
    if (busy) requestAnimationFrame(go);
  }
  function follow() {
    measure();
    if (!stage.classList.contains('welding')) return;
    const r = stage.getBoundingClientRect(), foot = document.documentElement.scrollHeight - innerHeight - scrollY;
    // the arc keeps to a line at two thirds of the screen; at the end of the page the weld is whole
    want = Math.max(done, Math.min(size, foot < 4 ? size : innerHeight * .66 - r.top));
    if (!busy) { busy = true; before = performance.now(); requestAnimationFrame(go); }
  }
  stage.classList.add('welding'); follows.push(follow);
}

// Servizi page. One value for each scene follows the scroll, a little softened
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, keep = v => Math.max(0, Math.min(1, v));
const part = (p, a, b) => { const v = keep((p - a) / (b - a)); return v * v * (3 - 2 * v); };
function glide(where, show) {
  let now = null, want = 0, before = 0, busy = false;
  function go(time) {
    const dt = Math.min(.05, (time - before) / 1000);
    before = time;
    now += (want - now) * (1 - Math.exp(-dt * 8));
    if (Math.abs(want - now) < .0004) { now = want; busy = false; }
    show(now);
    if (busy) requestAnimationFrame(go);
  }
  follows.push(() => {
    want = where();
    if (now === null) return show(now = want);
    if (now !== want && !busy) { busy = true; before = performance.now(); requestAnimationFrame(go); }
  });
}

// the pipe closes, the argon enters, the weld appears
const joint = $('.joint');
if (joint && !calm) {
  const [first, second] = $$('.tell', joint), [prep, purge] = $$('ol', joint), light = (list, n) => [...list.children].forEach((e, i) => e.classList.toggle('on', i === n));
  joint.classList.add('plays');
  glide(() => keep(-joint.getBoundingClientRect().top / (joint.offsetHeight - innerHeight)), p => {
    const at = p > .6 ? 3 : p > .5 ? 2 : p > .36 ? 1 : 0, set = (k, v) => joint.style.setProperty('--' + k, v.toFixed(4));
    set('close', part(p, .02, .15)); set('tack', part(p, .145, .165)); set('open', part(p, .23, .34)); set('gas', part(p, .36, .6));
    const enter = part(p, .6, .67), leave = part(p, .83, .89);
    set('in', enter - leave); set('arc-on', part(p, .67, .685) - part(p, .81, .825)); set('weld', part(p, .68, .82)); set('shut', part(p, .88, .97));
    first.classList.toggle('gone', p > .21); prep.classList.toggle('gone', p > .21);
    second.classList.toggle('off', p < .24); purge.classList.toggle('off', p < .24);
    light(prep, p < .05 ? 0 : p < .13 ? 1 : 2); light(purge, at);
  });
}

// the parts of the torch light up one after the other; the mouse can choose one
const torch = $('.torch');
if (torch) {
  const spots = $$('g', torch), parts = $$('.parts li', torch), shot = $('.view', torch), choose = n => { mark(spots, n); mark(parts, n); };
  let now = -1;
  follows.push(() => {
    const r = shot.getBoundingClientRect(), n = Math.floor(keep((innerHeight * .75 - r.top - r.height * .3) / (innerHeight * .75)) * 6.99) - 1;
    if (n !== now) choose(now = n);
  });
  parts.forEach((e, n) => e.addEventListener('pointerenter', () => choose(n)));
}

// the electrode goes once around the tube
const turn = $('.turn');
if (turn && !calm) glide(() => { const r = turn.getBoundingClientRect(); return keep((innerHeight * .72 - r.top) / (innerHeight * .72)); }, p => {
  turn.style.setProperty('--a', `${(p * 360).toFixed(2)}deg`);
  turn.style.setProperty('--lit', (part(p, .005, .03) - part(p, .97, .995)).toFixed(3));
});

// the finishes clean the pipe from left to right
const clean = $('.finish .tube');
if (clean && !calm) glide(() => { const r = clean.getBoundingClientRect(); return keep((innerHeight * .88 - r.top - r.height / 2) / (innerHeight * .4)); }, p => clean.style.setProperty('--done', p.toFixed(4)));

// Contatti page: the weld runs once, by itself, from the top of the page to the workshop
const where = $('.where');
if (where && !calm) {
  const arts = $$('.way', where).map(e => { const path = $('.run', e); return { path, size: path.getTotalLength(), tip: $('.tip', e) }; }), time = 4200;
  let start = 0;
  const show = p => {
    arts.forEach(a => { a.path.style.strokeDashoffset = 1 - p; const q = a.path.getPointAtLength(a.size * p); a.tip.setAttribute('transform', `translate(${q.x.toFixed(1)} ${q.y.toFixed(1)})`); });
  };
  const go = now => {
    start ||= now;
    const x = Math.min(1, (now - start) / time);
    show(x < .5 ? 2 * x * x : 1 - 2 * (1 - x) * (1 - x));
    if (x < 1) requestAnimationFrame(go); else where.classList.remove('runs');
  };
  where.classList.add('runs'); show(0);
  addEventListener('load', () => requestAnimationFrame(go));
}

// on scroll: solid header, and the sector or service in view
let queued = false;
function draw() {
  queued = false;
  head.classList.toggle('on', scrollY > 40);
  follows.forEach(f => f());
}
const ask = () => { if (!queued) { queued = true; requestAnimationFrame(draw); } };
addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask);
draw();
}
