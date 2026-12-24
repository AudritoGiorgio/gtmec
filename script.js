{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const EN = JSON.parse($('#en').textContent), IT = { title: document.title };
$$('[data-t]').forEach(e => { IT[e.dataset.t] = e.innerHTML; });
const name = e => e.tagName === 'IMG' ? 'alt' : 'aria-label';
$$('[data-a]').forEach(e => { if (!e.dataset.a.startsWith('-') && isNaN(e.dataset.a)) IT[e.dataset.a] = e.getAttribute(name(e)); });
let lang = 'it', step = 2;

// hero: one step at a time, from drawing to metal
const pics = $$('.pic > div'), btns = $$('#row button');
const load = () => $$('.pic [data-src]').forEach(i => { i.src = i.dataset.src; i.removeAttribute('data-src'); });
function show(n) {
  if (!pics.length) return;
  load(); step = n;
  const names = EN.steps[lang === 'en' ? 1 : 0];
  pics.forEach((d, i) => d.classList.toggle('on', i === n));
  btns.forEach((b, i) => { b.classList.toggle('done', i <= n); b.setAttribute('aria-pressed', i === n); b.setAttribute('aria-label', names[i]); });
  $('#txt').textContent = names[n];
}
btns.forEach((b, i) => b.addEventListener('click', () => show(i)));
if (pics.length) addEventListener('load', load);

// language
function setLang(l) {
  lang = l; document.documentElement.lang = l;
  const D = l === 'en' ? EN : IT;
  $$('[data-t]').forEach(e => { e.innerHTML = D[e.dataset.t]; });
  $$('[data-a]').forEach(e => { if (D[e.dataset.a]) e.setAttribute(name(e), D[e.dataset.a]); });
  document.title = D.title;
  $$('.lang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === l));
  show(step);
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

// sectors: the point runs along the weld to the sector in use; on touch screens it follows the scroll
const hover = matchMedia('(hover: hover)');
const ring = $('.sectors'), arc = $$('.on-arc'), says = $$('.say');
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

// on scroll: solid header, and the sector in view on touch screens
let queued = false;
function draw() {
  queued = false;
  head.classList.toggle('on', scrollY > 40);
  if (ring && !hover.matches) {
    const q = arc.map(a => Math.abs(a.getBoundingClientRect().top - innerHeight * .62));
    pick(q.indexOf(Math.min(...q)));
  }
}
const ask = () => { if (!queued) { queued = true; requestAnimationFrame(draw); } };
addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask);
draw();
}
