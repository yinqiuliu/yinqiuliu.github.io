"""Generate Jekyll layouts or an offline, single-file preview. Python 3.9+."""
from pathlib import Path
from html import escape as h
import re, base64, sys, json
from functools import lru_cache
from collections import Counter
from urllib.parse import urlparse

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
FILES=ROOT/'assets'/'academic'
PREVIEW='--preview' in sys.argv
profile=json.loads((HERE/'identity.json').read_text())
records=json.loads((HERE/'scholar.json').read_text())
icons=json.loads((HERE/'icons.json').read_text())
scholar='https://scholar.google.com/citations?user=KCdBiSMAAAAJ&hl=en'
github='https://github.com/Lancelot1998'
email='yinqiu.liu@ntu.edu.sg'
brand='''<svg viewBox="0 0 43 45" aria-hidden="true" fill="#006688"><path d="M6 39 13 17 32 7 38 33 13 17" fill="none" stroke="#006688" stroke-width="2"/><circle cx="6" cy="39" r="5.8" fill="#009bad"/><circle cx="13" cy="17" r="5.8"/><circle cx="32" cy="7" r="5.8" fill="#009bad"/><circle cx="37" cy="33" r="5.8"/></svg>'''
def icon(key):
    return f'<svg class="ic {key}" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">{icons[key]}</svg>'
@lru_cache(None)
def asset(key):
    path=FILES/(key+'.webp')
    assert path.is_file() and path.parent==FILES
    return ('data:image/webp;base64,'+base64.b64encode(path.read_bytes()).decode()) if PREVIEW else '/assets/academic/'+path.name
def dest(key):
    if PREVIEW:return '#'+key
    if key=='about':return '/#top'
    if key in ('cv','publications'):return '/'+key+'/'
    return '/#'+key
def external(link,label,cls='',arr=True):
    assert urlparse(link).scheme=='https'
    return f'<a class="{cls}" href="{h(link)}" target="_blank" rel="noopener noreferrer">{h(label)}'+(' '+icon('up') if arr else '')+'</a>'
def authors(p):
    return h(p['authors']).replace('Yinqiu Liu','<b>Yinqiu Liu</b>')
more=f'<a class="more" href="{dest("publications")}">All publications {icon("right")}</a>'
menu=[('about','About'),('research','Research'),('education','Education'),('publications','Publications'),('service','Service')]
def header():
    return f'''<a class="skip" href="#main">Skip to content</a><header><div class="shell head">
<a class="brand" href="{dest('about')}">{brand} Yinqiu Liu</a>
<nav aria-label="Main navigation"><div class="navlinks" id="navlinks">''' + ''.join(f'<a href="{dest(k)}" data-for="{k}">{v}</a>' for k,v in menu)+f'''</div>
<a class="cv-link" href="{dest('cv')}" data-for="cv">CV {icon('up')}</a>
<button id="menu" aria-label="Open navigation" aria-expanded="false" aria-controls="navlinks">{icon('menu')}</button></nav></div></header>'''
def aside():
    return f'''<aside aria-label="Yinqiu Liu">
<div class="photo"><img src="{asset('portrait')}" alt="Yinqiu Liu at UCLA" fetchpriority="high"></div>
<div><div class="name"><b>Yinqiu Liu</b><span lang="zh-Hans">刘寅秋</span></div>
<strong class="role">Researcher</strong><p class="affil">College of Computing and Data Science<br>Nanyang Technological University<br>Singapore</p></div>
<div class="contact"><a href="mailto:{email}">{icon('mail')} {email}</a>
<a target="_blank" rel="noopener noreferrer" href="{h(scholar)}">{icon('school')} Google Scholar</a>
<a target="_blank" rel="noopener noreferrer" href="{github}">{icon('github')} GitHub</a></div></aside>'''
def schools(key,title,anchor):
    rows=[]
    for logo,place,degree,host,dates,city,url in profile[key]:
        label={'education':'Advisor · ','visits':'Host · ','positions':''}[key]
        rows.append(f'''<li class="school"><img class="{logo}" loading="lazy" src="{asset(logo)}" alt="">
<div><h3>{external(url,place,arr=False)}</h3><p>{h(degree)}</p><span class="mentor">{label}{h(host)}</span></div>
<div class="loc"><time>{h(dates)}</time><span>{h(city)}</span></div></li>''')
    return f'<section data-tab="education" id="{anchor}"><h2>{title}</h2><ul class="schools">'+''.join(rows)+'</ul></section>'
def paper(p):
    preprint=p['kind']=='Preprint'
    label='arXiv' if preprint else 'IEEE '+p['label']
    links=''.join(external(p[k],txt) for k,txt in [('doi','DOI'),('arxiv','arXiv'),('link','Scholar')] if p.get(k))
    fig=p['fig']
    title=external(p.get('doi') or p.get('arxiv') or p['link'],p['title'],arr=False) if p.get('link') else h(p['title'])
    act=links or f'<button data-figure="art-{fig}">View figure</button>'
    return f'''<article class="paper" id="paper-{fig}">
<button class="thumb" aria-label="Enlarge figure for {h(p['title'])}" data-figure="art-{fig}"><img id="art-{fig}" src="{asset(fig)}" loading="lazy" alt="{h(p['caption'])}" data-credit="{h(p['source'])}"><span>Enlarge {icon('plus')}</span></button>
<div><div class="meta"><span class="tag {p['kind'].lower()}">{h(label)}</span><span>{p['year']} &nbsp;·&nbsp; {h(p.get('status',p['kind']))}</span></div>
<h3>{title}</h3><p class="authors">{authors(p)}</p><p class="venue">{h(p['venue'])}</p><div class="actions">{act}</div></div></article>'''
services=[
 ('2026','Lead chair, IEEE GLOBECOM workshop on agentic AI for wireless networks'),
 ('2026','Lead organizer, IEEE WCNC Young Professionals program'),
 ('2026','Moderator, IEEE ICC Young Professionals panel'),
 ('2025','Moderator, IEEE GLOBECOM Young Professionals panel'),
 ('Reviewing','Reviewer for IEEE Communications Surveys & Tutorials, IEEE JSAC, IEEE TMC and IEEE TIFS.')]
honors=[('2026','IEEE Signal Processing Society Scholarship'),
 ('2026','Outstanding Paper Award, IEEE CBDCom'),
 ('2025','IEEE Vehicular Technology Society Student Scholarship Award'),
 ('2025','Best Paper Awards at IEEE WCSP, IEEE AIoTC and IEEE IWCMC'),
 ('2025','First place, IEEE ComSoc SPCC Student Competition'),
 ('2024','Silver Award, IEEE ComSoc SocMeta Student Competition'),
 ('2020','First-Class Outstanding Undergraduate Thesis, Jiangsu Province, China')]
news=profile['news']+[
 ('Jun 2026','I moderated the IEEE ICC Young Professionals panel on language models and agentic AI in wireless networks.'),
 ('Apr 2026','I organized the IEEE WCNC Young Professionals program.'),
 ('Aug 2025','I received the IEEE Vehicular Technology Society Student Scholarship Award.')]
def rows(items,limit=0):
    result=''
    for n,(date,label) in enumerate(items):
        extra=' class="extra" hidden' if limit and n>=limit else ''
        result+=f'<li{extra}><time>{h(date)}</time><span>{h(label)}</span></li>'
    return '<ul class="rows">'+result+'</ul>'
def home():
    intro=h(profile['intro'][0]).replace('Nanyang Technological University',external('https://www.ntu.edu.sg/','Nanyang Technological University',arr=False))
    intro2=h(profile['intro'][1]).replace('digital twins','<strong>digital twins</strong>')
    return f'''<div id="home" class="home">{aside()}<div class="bodycol">
<section data-tab="about" id="about"><h1>About me</h1><p>{intro}</p><p>{intro2}</p></section>
<section data-tab="research" id="research"><h2>Research interests</h2>
<div class="interests"><img src="{asset('research')}" width="2172" height="724" alt="An agent network, a shipyard beside its digital twin, and a wireless base station">
<div class="topics"><a href="#paper-jsac">Agentic AI</a><a href="#paper-seed">Digital twins</a><a href="#paper-ton">Wireless networks</a></div></div></section>
<section data-tab="research" id="news"><div class="sectionhead"><h2>News</h2><button id="more-news" aria-expanded="false" aria-controls="news-list"><span>More news</span> {icon('down')}</button></div><div id="news-list">{rows(news,4)}</div></section>
{schools('education','Education','education')}
{schools('visits','Research visits','visits')}
{schools('positions','Research experience','experience')}
<section data-tab="publications" id="selected"><div class="sectionhead"><h2>Selected publications</h2>{more}</div>
<div class="papers">{''.join(paper(p) for p in profile['selected'])}</div>
<a class="more" href="{dest('publications')}">Browse all {len(records)} records {icon('right')}</a></section>
<section data-tab="service" id="service"><h2>Academic service</h2>{rows(services)}</section>
<section data-tab="service" id="honors"><h2>Selected honors</h2>{rows(honors)}</section></div>
<dialog aria-labelledby="figure-name" id="viewer"><div class="toolbar"><b id="figure-label"></b><button aria-label="Close figure" id="close-figure" autofocus>{icon('close')}</button></div>
<figure><img id="large" alt=""><figcaption><b id="figure-name"></b><span id="figure-paper"></span></figcaption></figure></dialog></div>'''
def archive():
    years=sorted(set(r['year'] for r in records),reverse=True)
    count=f'{len(records)} records &nbsp; / &nbsp; {min(years)} – {max(years)}'
    years_menu=''.join(f'<option>{y}</option>' for y in years)
    kinds=''.join(f'<option value="{k}">{label}</option>' for k,label in [('Journal','Journals'),('Conference','Conferences'),('Preprint','Preprints'),('Other','Other')] if any(r['kind']==k for r in records))
    groups=[]
    for y in years:
        group=[]
        for r in records:
            if r['year']!=y:continue
            assert r['kind'] in ('Journal','Conference','Preprint','Other') and isinstance(y,int)
            assert urlparse(r['link']).netloc=='scholar.google.com'
            group.append(f'''<li class="record" data-kind="{r['kind']}" data-year="{y}"><div><strong>{h(r['label'])}</strong> <small>{r['kind']}</small></div>
<div><h3>{external(r['link'],r['title'],arr=False)}</h3> <p class="authors">{authors(r)}</p> <p class="venue">{h(r['venue'])}</p></div>{icon('up')}</li>''')
        groups.append(f'<section class="yearblock"><h2>{y}</h2><ul class="group">'+''.join(group)+'</ul></section>')
    return f'''<div class="wide" id="publications"><div class="sectionhead"><h1>Publications</h1>{external(scholar,'Google Scholar')}</div>
<p id="count" role="status" aria-live="polite" data-original="{count}">{count}</p>
<div class="filters" role="search"><label>{icon('search')}<input id="query" type="search" placeholder="Search by title, author or venue" aria-label="Search publications" autocomplete="off"></label>
<label><select aria-label="Year" id="year"><option value="">All years</option>{years_menu}</select>{icon('down')}</label>
<label><select aria-label="Type" id="kind"><option value="">All types</option>{kinds}</select>{icon('down')}</label></div>
<p id="empty" hidden>No publications match these filters. <button id="reset">Clear filters</button></p>
{''.join(groups)}<p class="subtle">Source · {external(scholar,'Google Scholar')} &nbsp;·&nbsp; Bibliographic details from {external('https://dblp.org/pid/239/3478.html','DBLP')} and publisher records.</p></div>'''
def cv():
    entries=''
    for k,t in [('positions','Research experience'),('education','Education'),('visits','Research visits')]:
        entries+=f'<h2>{t}</h2>'+rows([(d,degree+' · '+place+' · '+mentor) for _,place,degree,mentor,d,_,_ in profile[k]])
    items=''.join('<li>'+ (external(p['link'],p['title'],arr=False) if p.get('link') else h(p['title']))+'. <i>'+h(p['venue'])+'</i>, '+str(p['year'])+(' · Accepted' if p.get('status') else '')+'.</li>' for p in profile['selected'])
    return f'''<div id="cv" class="wide"><div class="sectionhead"><h1>Yinqiu Liu <span lang="zh-Hans">刘寅秋</span></h1><button class="print" id="print">{icon('print')} Print / PDF</button></div>
<p class="subtle">Research Fellow · Nanyang Technological University, Singapore<br><a href="mailto:{email}">{email}</a> · {external(scholar,'Google Scholar')}</p>
<h2>Research</h2><p>{h(profile['intro'][0])} {h(profile['intro'][1])}</p>
{entries}<h2>Selected publications and preprints</h2><ol>{items}</ol>{more}
<h2>Academic service</h2>{rows(services)}<h2>Selected honors</h2>{rows(honors)}</div>'''
def page(key):
    title={'home':'Yinqiu Liu | Nanyang Technological University','publications':'Publications | Yinqiu Liu','cv':'Academic CV | Yinqiu Liu','preview':'Yinqiu Liu | Nanyang Technological University'}[key]
    if PREVIEW:
        css='<style>'+(FILES/'site.css').read_text()+'</style>'
        js='<script>'+(FILES/'site.js').read_text()+'</script>'
        body=home()+archive()+cv()
    else:
        css='<link rel="stylesheet" href="/assets/academic/site.css">'
        js='<script src="/assets/academic/site.js"></script>'
        body={'home':home,'publications':archive,'cv':cv}[key]()
    base='https://yinqiuliu.github.io' if PREVIEW else ''
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="theme-color" content="#006688">
<meta name="description" content="Yinqiu Liu, researcher at Nanyang Technological University. Agentic AI, digital twins and wireless networks.">
{css}</head>
<body id="top" data-page="{key}">{header()}
<main class="shell" id="main">{body}</main>
<footer class="shell"><span>© Yinqiu Liu &nbsp;·&nbsp; Singapore</span><span class="footerlinks"><a href="{base}/teaching/">Teaching</a><a href="{base}/projects/">Projects</a><a href="{base}/repositories/">Repositories</a><a class="toplink" href="#" onclick="window.scrollTo(0,0);return false">Back to top ↑</a></span></footer>{js}</body></html>'''
if __name__=='__main__':
    if PREVIEW:
        Path(sys.argv[sys.argv.index('--preview')+1]).write_text(page('preview'))
    else:
        for key in ('home','publications','cv'):
            html=page(key)
            # Keep Scholar text literal when Liquid interprets theme layouts.
            html=html.replace('{%','&#123;%').replace('{{','&#123;{')
            (ROOT/'_layouts'/('academic_'+key+'.html')).write_text('---\n---\n'+html+'\n')
    print('Profile',len(profile['selected']),'selected works,',len(records),'Scholar records',dict(Counter(r['kind'] for r in records)))
