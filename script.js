{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const EN = JSON.parse($('#en').textContent), IT = { title: document.title };
$$('[data-t]').forEach(e => { IT[e.dataset.t] = e.innerHTML; });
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
  $('#lab').textContent = lang === 'en' ? (n ? `Step ${n} of 4.` : 'Start.') : (n ? `Passo ${n} di 4.` : 'Partenza.');
  $('#txt').textContent = names[n];
}
btns.forEach((b, i) => b.addEventListener('click', () => show(i)));
if (pics.length) addEventListener('load', load);

// language
function setLang(l) {
  lang = l; document.documentElement.lang = l;
  const D = l === 'en' ? EN : IT;
  $$('[data-t]').forEach(e => { e.innerHTML = D[e.dataset.t]; });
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

// sectors: the green point runs along the weld to the sector in use; on touch screens it follows the scroll
const calm = matchMedia('(prefers-reduced-motion: reduce)'), hover = matchMedia('(hover: hover)');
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

// parts drift with the pointer, near ones more than far ones
$$('.sector').forEach(area => {
  let tx = 0, ty = 0, x = 0, y = 0, on = false;
  const step = () => {
    x += (tx - x) * .09; y += (ty - y) * .09;
    area.style.setProperty('--mx', x.toFixed(4)); area.style.setProperty('--my', y.toFixed(4));
    on = Math.abs(tx - x) + Math.abs(ty - y) > .002;
    if (on) requestAnimationFrame(step);
  };
  const go = (a, b) => { tx = a; ty = b; if (!on) { on = true; requestAnimationFrame(step); } };
  area.addEventListener('pointermove', e => {
    if (e.pointerType === 'touch' || calm.matches) return;
    const r = area.getBoundingClientRect();
    go((e.clientX - r.left) / r.width * 2 - 1, (e.clientY - r.top) / r.height * 2 - 1);
  });
  area.addEventListener('pointerleave', () => go(0, 0));
});

// projects: the plant and its detail move at different speeds
const work = $('.work');
let queued = false;
function draw() {
  queued = false;
  head.classList.toggle('on', scrollY > 40);
  if (ring && !hover.matches) {
    const q = arc.map(a => Math.abs(a.getBoundingClientRect().top - innerHeight * .62));
    pick(q.indexOf(Math.min(...q)));
  }
  if (!work || calm.matches) return;
  const r = work.getBoundingClientRect(), q = (r.top + r.height / 2 - innerHeight / 2) / innerHeight;
  if (Math.abs(q) < 1.2) work.style.setProperty('--q', (Math.max(-1, Math.min(1, -q))).toFixed(3));
}
const ask = () => { if (!queued) { queued = true; requestAnimationFrame(draw); } };
addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask);
draw();
}
