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

// sectors: the point runs along the weld to the sector in use. It follows the scroll; the mouse and the keyboard can choose too
const run = $('.run'), ring = $('.sectors'), arc = $$('.on-arc'), says = $$('.say');
function pick(n) {
  if (arc[n].classList.contains('on')) return;
  [arc, says].forEach(l => l.forEach((e, i) => e.classList.toggle('on', i === n)));
  ring.style.setProperty('--at', arc[n].dataset.a);
}
arc.forEach((li, n) => {
  li.addEventListener('pointerenter', e => { if (e.pointerType !== 'touch') pick(n); });
  li.addEventListener('focusin', () => pick(n));
});

// services: the cut opens the photo in use
const svc = $$('.svc');
svc.forEach(li => {
  const on = () => svc.forEach(s => s.classList.toggle('on', s === li));
  li.addEventListener('pointerenter', e => { if (e.pointerType !== 'touch') on(); });
  li.addEventListener('focusin', on);
});

// the sector for this scroll position: a quarter of the way each while the section holds still, otherwise the name nearest the reading line
function step() {
  const way = run.offsetHeight - ring.offsetHeight;
  if (way > 4) return Math.max(0, Math.min(3, Math.floor((ring.getBoundingClientRect().top - run.getBoundingClientRect().top) / way * 4)));
  const q = arc.map(a => Math.abs(a.getBoundingClientRect().top - innerHeight * .62));
  return q.indexOf(Math.min(...q));
}

// on scroll: solid header, and the sector in view
let queued = false, now = 0;
function draw() {
  queued = false;
  head.classList.toggle('on', scrollY > 40);
  if (ring) {
    const n = step();
    if (n !== now) pick(now = n);
  }
}
const ask = () => { if (!queued) { queued = true; requestAnimationFrame(draw); } };
addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask);
draw();
}
