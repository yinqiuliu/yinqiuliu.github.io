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
    if (e.key !== '/' || e.defaultPrevented || e.isComposing || e.ctrlKey || e.metaKey || e.altKey ||
        e.target.isContentEditable || e.target.closest('input,textarea,select') || one('dialog[open]')) return;
    e.preventDefault();
    one('#open-search').click();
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
    if (window.scrollY <= 1) return current('about');
    if (blocks.length && window.scrollY + innerHeight >= document.documentElement.scrollHeight - 2)
      return current(blocks[blocks.length - 1].dataset.tab);
    let name = 'about';
    const top = one('header').offsetHeight + 60;
    for (const el of blocks) if (el.getBoundingClientRect().top <= top) name = el.dataset.tab;
    current(name);
  }
  const venue = one('#venue-filter'), papers = many('.paper[data-venue]');
  function filterPapers() {
    let count = 0;
    for (const paper of papers) {
      paper.hidden = !!venue.value && paper.dataset.venue !== venue.value;
      if (!paper.hidden) count++;
    }
    one('#venue-status').textContent = count + ' of ' + papers.length + ' selected publications';
    follow();
  }
  function revealPaper(hash) {
    if (!venue || !hash.startsWith('paper-')) return;
    const target = papers.find(p => p.id === hash);
    if (target && target.hidden) {
      venue.value = '';
      filterPapers();
      target.scrollIntoView({behavior:'instant'});
    }
  }
  if (venue) {
    one('#venue-control').hidden = false;
    venue.addEventListener('change', filterPapers);
    filterPapers();
    // Clicking the same fragment twice does not dispatch a second hashchange.
    many('a[href^="#paper-"]').forEach(a => a.addEventListener('click', e => {
      if (a.hash === location.hash && !(e.ctrlKey || e.metaKey || e.shiftKey || e.altKey))
        revealPaper(a.hash.slice(1));
    }));
  }
  const normalize = s => s.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g,'').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
  const search = one('#query'), year = one('#year'), kind = one('#kind'), chunks = many('.yearblock');
  const data = many('.record').map(el => ({ el, text:normalize(el.textContent+' '+el.dataset.year+' '+el.dataset.kind), year:el.dataset.year, kind:el.dataset.kind }));
  function route() {
    const hash = location.hash.slice(1);
    const record = hash.startsWith('record-');
    const previewView = record || hash === 'publications' ? 'publications' : hash === 'cv' ? 'cv' : 'home';
    const view = page === 'preview' ? previewView : page;
    for (const el of [home, pubs, cv]) if (el) el.hidden = el.id !== view;
    const title = {home:'Yinqiu Liu | Nanyang Technological University', publications:'Publications | Yinqiu Liu', cv:'Academic CV | Yinqiu Liu'};
    document.title = title[view];
    if (view === 'home') revealPaper(hash);
    const target = hash && document.getElementById(hash);
    if (view === 'publications' && record && target) {
      if (target.hidden) resetArchive();
      target.scrollIntoView({behavior:'instant'});
    } else if (page === 'preview' && hash) {
      if (target && view === 'home' && hash !== 'about') target.scrollIntoView({behavior:'instant'});
      else window.scrollTo({top:0,behavior:'instant'});
    }
    if (view === 'home') follow(); else current(view);
  }
  window.addEventListener('hashchange', route);
  window.addEventListener('scroll', follow, {passive:true});
  if (pubs) filter();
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
    const dialog = one('#viewer');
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
  function resetArchive() {
    search.value = year.value = kind.value = '';
    filter();
  }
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
  if (pubs) {
    search.addEventListener('input', filter);
    [year,kind].forEach(el => el.addEventListener('change', filter));
    one('#reset').addEventListener('click', () => {resetArchive();search.focus();});
  }

  const dialog = one('#site-search'), input = one('#site-query'), list = one('#site-results');
  const index = JSON.parse(one('#site-index').textContent).map(item => ({
    ...item, heading:normalize(item.title), text:normalize([item.title, item.detail, item.terms].join(' '))
  }));
  function showResults() {
    const query = normalize(input.value);
    const words = query.split(' ').filter(Boolean);
    const matches = index.filter(item => words.every(word => item.text.includes(word)));
    // Enter opens the first hit. Prefer the named work to mentions in News or Research.
    function priority({heading}) {
      if (heading === query) return 0;
      if (heading.startsWith(query)) return 1;
      if (heading.includes(query)) return 2;
      if (words.every(word => heading.includes(word))) return 3;
      return 4;
    }
    if (query) matches.sort((a, b) => priority(a) - priority(b));
    const n = matches.length;
    one('#search-status').textContent = !words.length ? 'Jump to a section' :
      !n ? 'No results. Try a different name or keyword.' :
      n > 10 ? 'Showing the first 10 of ' + n + ' results' : n + (n === 1 ? ' result' : ' results');
    list.replaceChildren();
    for (const item of matches.slice(0, words.length ? 10 : 8)) {
      const li = document.createElement('li'), link = document.createElement('a');
      const title = document.createElement('span'), detail = document.createElement('small');
      title.textContent = item.title;
      detail.textContent = item.detail;
      link.href = item.url;
      link.addEventListener('click', e => {
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
        dialog.close();
        if (link.hash && link.hash === location.hash && link.pathname === location.pathname) route();
      });
      link.append(title, detail);
      li.append(link);
      list.append(li);
    }
    list.scrollTop = 0;
  }
  one('#open-search').addEventListener('click', () => {
    toggle(false);
    input.value = '';
    showResults();
    dialog.showModal();
    input.focus();
    input.select();
  });
  one('#close-search').addEventListener('click', () => dialog.close());
  input.addEventListener('input', showResults);
  input.addEventListener('keydown', e => {
    if (e.key !== 'Enter' || e.isComposing) return;
    e.preventDefault();
    const first = one('a', list);
    if (first) first.click();
  });
})();
