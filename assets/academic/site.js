'use strict';
(() => {
  const one = (q, root = document) => root.querySelector(q);
  const many = (q, root = document) => Array.from(root.querySelectorAll(q));
  const menu = one('#menu'), links = one('.navlinks');
  function toggle(active) {
    links.classList.toggle('open', active);
    menu.setAttribute('aria-expanded', String(active));
    menu.setAttribute('aria-label', active ? 'Close navigation' : 'Open navigation');
  }
  menu.addEventListener('click', () => toggle(!links.classList.contains('open')));
  document.addEventListener('click', e => { if (!menu.contains(e.target)) toggle(false); });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && links.classList.contains('open')) {toggle(false); menu.focus();}
  });
  const home = one('#home'), pubs = one('#publications'), cv = one('#cv');
  const page = document.body.dataset.page;
  const blocks = many('.bodycol section[data-tab]');
  function current(tab) {
    many('nav a').forEach(a => {
      if(a.dataset.for === tab) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    });
  }
  function follow() {
    if (!home || home.hidden) return;
    let name = 'about';
    const top = one('header').offsetHeight + Math.min(190, innerHeight * .21);
    for (const el of blocks) if (el.getBoundingClientRect().top <= top) name = el.dataset.tab;
    current(name);
  }
  function route() {
    const hash = location.hash.slice(1);
    const view = page === 'preview' ? (['publications','cv'].includes(hash) ? hash : 'home') : page;
    for (const el of [home, pubs, cv]) if (el) el.hidden = el.id !== view;
    const title = {home:'Yinqiu Liu | Nanyang Technological University', publications:'Publications | Yinqiu Liu', cv:'Academic CV | Yinqiu Liu'};
    document.title = title[view];
    if (view === 'home') follow(); else current(view);
    if (page === 'preview' && hash) {
      const target = document.getElementById(hash);
      if (target && view === 'home' && hash !== 'about') target.scrollIntoView({behavior:'instant'});
      else window.scrollTo({top:0,behavior:'instant'});
    }
  }
  window.addEventListener('hashchange', route);
  window.addEventListener('scroll', follow, {passive:true});
  route();
  if (home) {
    one('#more-news').addEventListener('click', e => {
      const button = e.currentTarget;
      const expanded = button.getAttribute('aria-expanded') !== 'true';
      button.setAttribute('aria-expanded', String(expanded));
      one('span', button).textContent = expanded ? 'Less news' : 'More news';
      one('svg', button).style.transform = expanded ? 'rotate(180deg)' : '';
      many('#news .extra').forEach(n => n.hidden = !expanded);
    });
    const dialog = one('dialog');
    many('[data-figure]').forEach(btn => btn.addEventListener('click', () => {
      const thumb = document.getElementById(btn.dataset.figure);
      one('#large').src = thumb.currentSrc || thumb.src;
      one('#large').alt = thumb.alt;
      one('#figure-label').textContent = thumb.dataset.credit;
      one('#figure-name').textContent = thumb.alt;
      one('#figure-paper').textContent = one('h3', thumb.closest('article')).textContent;
      dialog.showModal();
    }));
    one('#close-figure').onclick = () => dialog.close();
    dialog.addEventListener('click', e => {
      if(e.target !== dialog) return;
      const r = dialog.getBoundingClientRect();
      if(e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close();
    });
    dialog.addEventListener('close', () => one('#large').removeAttribute('src'));
  }
  if (cv) one('#print').addEventListener('click', () => window.print());
  if (!pubs) return;
  const normalize = s => s.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g,'').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
  const search = one('#query'), year = one('#year'), kind = one('#kind'), chunks = many('.yearblock');
  const data = many('.record').map(el => ({ el, text:normalize(el.textContent+' '+el.dataset.year), year:el.dataset.year, kind:el.dataset.kind }));
  function filter() {
    const terms = normalize(search.value).split(' ').filter(Boolean);
    let n = 0;
    for (const r of data) {
      r.el.hidden = !!((year.value && year.value !== r.year) || (kind.value && kind.value !== r.kind) || !terms.every(t => r.text.includes(t)));
      if (!r.el.hidden) n++;
    }
    chunks.forEach(section => section.hidden = !one('.record:not([hidden])', section));
    one('#empty').hidden = n !== 0;
    one('#count').textContent = !terms.length && !year.value && !kind.value ? one('#count').dataset.original : n+' of '+data.length+' records';
  }
  search.addEventListener('input', filter);
  [year,kind].forEach(el => el.addEventListener('change', filter));
  one('#reset').addEventListener('click', () => {search.value = year.value = kind.value = ''; filter();search.focus();});
  filter();
})();
