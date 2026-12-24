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
