"""Generate Jekyll layouts or an offline, single-file preview. Python 3.9+."""
from pathlib import Path
from html import escape as h
import re, base64, sys, json
from functools import lru_cache
from hashlib import sha256
from collections import Counter
from datetime import date
from urllib.parse import urlparse

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
FILES=ROOT/'assets'/'academic'
PREVIEW='--preview' in sys.argv
profile=json.loads((HERE/'identity.json').read_text())
research_focus='Internet of Agents'
records=json.loads((HERE/'scholar.json').read_text())
icons=json.loads((HERE/'icons.json').read_text())
venue_metrics=json.loads((HERE/'venue_metrics.json').read_text())
scholar='https://scholar.google.com/citations?user=KCdBiSMAAAAJ&hl=en'
github='https://github.com/Lancelot1998'
email='yinqiu.liu@ntu.edu.sg'
email_display=email.replace('@','[AT]')
email_href='mailto:'+email.replace('@','&#64;')
brand='''<span class="netai" aria-hidden="true"><svg viewBox="0 0 27 27" fill="none"><path d="M4 23V4L23 23V4" stroke="currentColor" stroke-width="4.2" stroke-linejoin="round"/><g fill="#008ea8" stroke="#fff" stroke-width="1.1"><circle cx="4" cy="23" r="4"/><circle cx="23" cy="4" r="4"/></g></svg>et<span>AI</span></span>'''
def icon(key):
    return f'<svg class="ic {key}" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">{icons[key]}</svg>'
def heading(section,title,level=2):
    symbol=icons['sections'][section]
    return f"""<h{level} class="section-title"><svg class="section-icon" aria-hidden="true" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">{symbol}</svg>{h(title)}</h{level}>"""

# The connector stays between the articles when the layout stacks on small screens.
exchange="""<div class="exchange" role="img" aria-label="AI agents optimize networks, and networks help agents coordinate.">
<svg viewBox="0 0 152 84" fill="none" aria-hidden="true">
<g color="var(--teal)"><circle cx="7" cy="30" r="4" fill="currentColor"/><path d="M7 30C40 3 108 3 138 25" stroke="currentColor"/><path d="M147 31 129 27 138 15Z" fill="currentColor"/></g>
<g color="var(--blue)" transform="rotate(180 76 42)"><circle cx="7" cy="30" r="4" fill="currentColor"/><path d="M7 30C40 3 108 3 138 25" stroke="currentColor"/><path d="M147 31 129 27 138 15Z" fill="currentColor"/></g>
</svg></div>"""
@lru_cache(None)
def asset(key):
    path=FILES/(key+'.webp')
    assert path.is_file() and path.parent==FILES
    if PREVIEW:
        return 'data:image/webp;base64,'+base64.b64encode(path.read_bytes()).decode()
    url='/assets/academic/'+path.name
    # Version the figures that replaced presentation slides at the same URL.
    if key in ('seed','covert'):
        url+='?v='+sha256(path.read_bytes()).hexdigest()[:12]
    return url
def dest(key):
    if PREVIEW:return '#'+key
    if key=='about':return '/#top'
    if key in ('cv','publications'):return '/'+key+'/'
    return '/#'+key
def external(link,label,cls='',arr=True):
    assert urlparse(link).scheme=='https'
    return f'<a class="{cls}" href="{h(link)}" target="_blank" rel="noopener noreferrer">{h(label)}'+(' '+icon('up') if arr else '')+'</a>'
def role_note(p):
    key=p.get('link','').rsplit(':',1)[-1]
    role=profile['roles'].get(key)
    return f' <span class="authorship">({h(role)})</span>' if role else ''
def authors(p):
    return h(p['authors']).replace('Yinqiu Liu','<b>Yinqiu Liu</b>'+role_note(p))
def direction(r):
    return f"""<article class="direction"><a href="#paper-{r['paper']}"><img src="{asset('agents')}" alt="" width="230" height="230"><h3>{h(r['title'])}</h3></a><p>{h(r['summary'])}</p></article>"""
def research_intro():
    term=h(research_focus)
    return h(profile['intro'][1]).replace(term,f'<strong>{term}</strong>')
more=f'<a class="more" href="{dest("publications")}">All publications {icon("right")}</a>'
menu=[('about','About'),('news','News'),('research','Research'),('education','Education'),
      ('selected','Publications'),('service','Service'),('honors','Honors')]
def header():
    return f'''<a class="skip" href="#main">Skip to content</a><header><div class="shell head">
<a class="brand" aria-label="NetAI · Yinqiu Liu" href="{dest('about')}">{brand} Yinqiu Liu</a>
<nav aria-label="Main navigation"><div class="navlinks" id="navlinks">''' + ''.join(f'<a href="{dest(k)}" data-for="{k if k!="selected" else "publications"}">{v}</a>' for k,v in menu)+f'''</div>
<a class="cv-link" href="{dest('cv')}" data-for="cv">CV {icon('up')}</a>
<button type="button" id="open-search" aria-label="Search site" title="Search site (/)" aria-haspopup="dialog" aria-controls="site-search">{icon('search')}</button>
<button id="menu" aria-label="Open navigation" aria-expanded="false" aria-controls="navlinks">{icon('menu')}</button></nav></div></header>'''
def scholar_card():
    metrics=json.loads((HERE/'metrics.json').read_text())
    stamp=date.fromisoformat(metrics['as_of']).strftime('%d %b %Y')
    fields=[('citations','Citations'),('h_index','h-index'),('i10_index','i10-index')]
    counts=''.join(f'<span><b>{metrics[key]:,}</b>{label}</span>' for key,label in fields)
    return f"""<a class="scholar-card" target="_blank" rel="noopener noreferrer" href="{h(scholar)}" title="Google Scholar · All-time metrics as of {stamp}">
<span class="scholar-title">{icon('school')} Google Scholar {icon('up')}</span>
<span class="scholar-counts">{counts}</span></a>"""
def aside():
    return f'''<aside aria-label="Yinqiu Liu">
<div class="photo"><img src="{asset('portrait')}" alt="Yinqiu Liu at UCLA" fetchpriority="high"></div>
<div><div class="name"><b>Yinqiu Liu</b><span lang="zh-Hans">刘寅秋</span></div>
<strong class="role">Research Fellow</strong><p class="affil">College of Computing and Data Science<br>Nanyang Technological University<br>Singapore</p></div>
{scholar_card()}
<div class="contact"><a href="{email_href}">{icon('mail')} {email_display}</a>
<a target="_blank" rel="noopener noreferrer" href="{github}">{icon('github')} GitHub</a></div></aside>'''
def mentor_name(logo,name):
    honors=profile['mentor_honors'].get(logo,[])
    if not honors:return h(name)
    return h(name)+' <span class="credentials">('+h(', '.join(honors))+')</span>'
def school_mark(logo):
    if logo=='skku':
        # The first and last non-white pixels are x=10..136 and y=15..143.
        return (f'<svg class="skku" aria-hidden="true" viewBox="10 15 127 129" overflow="hidden">'
                f'<image href="{asset(logo)}" width="143" height="161"/></svg>')
    return f'<img class="{logo}" loading="lazy" src="{asset(logo)}" alt="">'

def schools(key,title,anchor):
    rows=[]
    for logo,place,degree,host,dates,city,url in profile[key]:
        label={'education':'Advisor · ','visits':'Host · '}[key]
        rows.append(f'''<li class="school">{school_mark(logo)}
<div><h3>{external(url,place,arr=False)}</h3><p>{h(degree)}</p><span class="mentor">{label}{mentor_name(logo,host)}</span></div>
<div class="loc"><time>{h(dates)}</time><span>{h(city)}</span></div></li>''')
    return f'<section data-tab="education" id="{anchor}">{heading(key,title)}<ul class="schools">'+''.join(rows)+'</ul></section>'
def metric_text(p):
    # A Scholar label can match several venues, including workshops. Use the full name.
    venue=p['venue'].strip()
    if venue in venue_metrics['ccf_a'].get(p['kind'],[]):
        return 'CCF A'
    if p['kind']=='Journal' and venue in venue_metrics['jif']:
        return 'IF '+venue_metrics['jif'][venue]
    return ''

def metric_badge(p):
    metric=metric_text(p)
    if not metric:return ''
    note=(f"China Computer Federation, Class A (edition {venue_metrics['ccf_edition']})"
          if metric=='CCF A' else f"{venue_metrics['jif_year']} Journal Impact Factor")
    return f' <span class="venue-metric" title="{h(note)}">{h(metric)}</span>'

def venue_line(p):
    name=p['venue'].strip()
    year=str(p['year'])
    # Scholar can include the date in the venue string.
    if not re.search(r'(?<!\d)'+re.escape(year)+r'(?!\d)',name):
        name+=', '+year
    if p.get('status')=='Major revision':
        name='Preprint submitted to '+name
    return h(name)

def paper(p):
    preprint=p['kind']=='Preprint'
    label=p['label'] if p['label'].startswith('ACM ') else ('arXiv' if preprint else 'IEEE '+p['label'])
    links=''.join(external(p[k],txt) for k,txt in [('doi','DOI'),('arxiv','arXiv'),('link','Scholar')] if p.get(k))
    fig=p['fig']
    title=external(p.get('doi') or p.get('arxiv') or p['link'],p['title'],arr=False) if p.get('link') else h(p['title'])
    actions=f'<div class="actions">{links}</div>' if links else ''
    return f'''<article class="paper" id="paper-{fig}" data-venue="{h(p['label'])}">
<button class="thumb" aria-label="Enlarge figure for {h(p['title'])}" data-figure="art-{fig}"><img id="art-{fig}" src="{asset(fig)}" loading="lazy" alt="{h(p['caption'])}" data-credit="{h(p['source'])}"><span>Enlarge {icon('plus')}</span></button>
<div><div class="meta"><span class="tag">{h(label)}</span>{metric_badge(p)}</div>
<h3>{title}</h3><p class="authors">{authors(p)}</p><p class="venue">{venue_line(p)}</p>{actions}</div></article>'''
services=[
 ('2026–present','Editor, Intelligent Networking and Computing (iNECT)'),
 ('2026','Lead chair, IEEE GLOBECOM workshop on agentic AI for wireless networks'),
 ('2026','Lead organizer, IEEE WCNC Young Professionals program'),
 ('2026','Moderator, IEEE ICC Young Professionals panel'),
 ('2025','Moderator, IEEE GLOBECOM Young Professionals panel'),
 ('Reviewing','Reviewer for the NWO Open Technology Programme (Dutch Research Council), IET book proposals, and 50+ IEEE/ACM journals and conferences.')]
honors=profile['honors']
def honor_list(cv=False):
    prefix='cv-' if cv and PREVIEW else ''
    blocks=[]
    for year in sorted(honors,reverse=True):
        items=[]
        for award in honors[year]:
            name=award['title']
            label=external(award['url'],name,'award-source',arr=False) if award.get('url') else h(name)
            if award.get('featured'):
                label=f'<strong>{label}</strong>'
            items.append(f'<li id="{prefix}honor-{h(award["id"])}">{label}</li>')
        blocks.append(f'<div class="honor-year"><h3>{h(year)}</h3><ul>{"".join(items)}</ul></div>')
    return (f'<section id="{prefix}honors" data-tab="honors">'+heading('honors','Honors and awards')+
            '<div class="honor-list">'+''.join(blocks)+'</div></section>')
news=profile['news']+[
 ('Jun 2026','I moderated the IEEE ICC Young Professionals panel on language models and agentic AI in wireless networks.'),
 ('Apr 2026','I organized the IEEE WCNC Young Professionals program.'),
 ('Aug 2025','I received the IEEE Vehicular Technology Society Student Scholarship Award.')]
news_links=[('SEED','paper-seed'),('IEEE GLOBECOM workshop','service'),
            ('Stanford–Elsevier list of the world’s top 2% of scientists','honors'),
            ('IEEE Signal Processing Society Scholarship','honors')]
def rows(items,limit=0):
    result=''
    for n,(date,label) in enumerate(items):
        extra=' class="extra" hidden' if limit and n>=limit else ''
        text=h(label)
        if items is news:
            for term,target in news_links:
                if term in label:
                    text=text.replace(h(term),f'<a href="#{target}">{h(term)}</a>')
        if label.startswith('Editor, '):
            text='Editor, '+external('https://www.oaepublish.com/inect',label[len('Editor, '):])
        result+=f'<li{extra}><time>{h(date)}</time><span>{text}</span></li>'
    return '<ul class="rows">'+result+'</ul>'
def venue_control():
    venues=sorted({p['label'] for p in profile['selected']},key=str.casefold)
    options=''.join(f'<option value="{h(v)}">{h(v)}</option>' for v in venues)
    return f"""<div id="venue-control" hidden>
    <select id="venue-filter" aria-label="Filter selected publications by venue" aria-controls="selected-list"><option value="">All venues</option>{options}</select>
    <span id="venue-status" class="sr-only" role="status"></span></div>"""
def home():
    intro=h(profile['intro'][0]).replace('Nanyang Technological University',external('https://www.ntu.edu.sg/','Nanyang Technological University',arr=False))
    return f'''<div id="home" class="home">{aside()}<div class="bodycol">
<section data-tab="about" id="about">{heading('about','About Me',1)}
<p>{intro} {research_intro()} {h(profile['intro'][2])}</p>
<p>{h(profile['intro'][3])}</p></section>
<section data-tab="news" id="news"><div class="sectionhead">{heading('news','News')}<button id="more-news" aria-expanded="false" aria-controls="news-list"><span>More news</span> {icon('down')}</button></div><div id="news-list">{rows(news,4)}</div></section>
<section data-tab="research" id="research">{heading('research','Research interests')}
<div class="directions">{exchange.join(direction(r) for r in profile['directions'])}</div></section>
{schools('education','Education','education')}
{schools('visits','Research visits','visits')}
<section data-tab="publications" id="selected"><div class="sectionhead">{heading('selected','Selected publications')}<div class="pub-tools">{venue_control()}{more}</div></div>
<div class="papers" id="selected-list">{''.join(paper(p) for p in profile['selected'])}</div>
<a class="more" href="{dest('publications')}">Browse all records {icon('right')}</a></section>
<section data-tab="service" id="service">{heading('service','Academic service')}{rows(services)}</section>
{honor_list()}</div>
<dialog aria-labelledby="figure-name" id="viewer"><div class="toolbar"><b id="figure-label"></b><button aria-label="Close figure" id="close-figure" autofocus>{icon('close')}</button></div>
<figure><img id="large" alt=""><figcaption><b id="figure-name"></b><span id="figure-paper"></span></figcaption></figure></dialog></div>'''
def record_id(record):
    return 'record-'+record['link'].rsplit(':',1)[-1]

def search_index():
    # Section jumps first, followed by one target per publication, preferring
    # the illustrated homepage entry when it also exists in the archive.
    def terms(items):
        return ' '.join(' '.join(row) for row in items)
    sections=[
        ('about','About Me','Yinqiu Liu · 刘寅秋',' '.join(profile['intro'])),
        ('news','News','Recent updates',terms(news)),
        ('research','Research interests',research_focus,' '.join(r['title']+' '+r['summary'] for r in profile['directions'])),
        ('education','Education','Degrees and advisors',terms(profile['education'])),
        ('visits','Research visits','Visiting appointments and hosts',terms(profile['visits'])),
        ('selected','Selected publications','Papers and figures',''),
        ('service','Academic service','Editorial work, conferences and reviewing',terms(services)),
        ('honors','Honors and awards','Scholarships, competitions and travel grants','recognition'),
        ('publications','All publications','Search the full list','papers bibliography'),
        ('cv','CV','Curriculum vitae','resume')]
    entries=[dict(title=title,detail=detail,url=dest(key),terms=extra) for key,title,detail,extra in sections]
    seen=set()
    for p in profile['selected']+records:
        cid=p.get('link','')
        if cid and cid in seen:continue
        seen.add(cid)
        if 'fig' in p:
            url=dest('paper-'+p['fig'])
        else:
            url=('' if PREVIEW else dest('publications'))+'#'+record_id(p)
        entries.append(dict(title=p['title'],url=url,detail=f"{p['label']} · {p['year']}",
                            terms=' '.join([p['authors'],p['venue'],metric_text(p) if 'fig' in p else '']).strip()))
    for year in sorted(honors,reverse=True):
        for award in honors[year]:
            entries.append(dict(title=award['title'],url=dest('honor-'+award['id']),
                                detail=f"Honors · {year}",terms=award.get('keywords','')))
    return json.dumps(entries,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')

def search_dialog():
    return f"""<dialog id="site-search" aria-labelledby="search-title">
<div class="toolbar"><b id="search-title">Search this site</b><button type="button" id="close-search" aria-label="Close search">{icon('close')}</button></div>
<div class="site-query-wrap">{icon('search')}<input id="site-query" type="search" autofocus autocomplete="off" aria-label="Search by paper, author or topic" placeholder="Search by paper, author or topic"></div>
<span id="search-status" role="status"></span><ul id="site-results"></ul></dialog>
<script type="application/json" id="site-index">{search_index()}</script>"""

def archive_venue(r):
    label=r['label']
    if r['kind']=='Preprint' and label=='Preprint' and r['venue'].lower().startswith('arxiv'):
        label='arXiv'
    kind=f" <small>{h(r['kind'])}</small>" if label!=r['kind'] else ''
    return f'<span class="venue-label">{h(label)}</span>{kind}'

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
            group.append(f'''<li class="record" id="{record_id(r)}" data-kind="{r['kind']}" data-year="{y}"><div>{archive_venue(r)}</div>
<div><h3>{external(r['link'],r['title'],arr=False)}</h3> <p class="authors">{authors(r)}</p> <p class="venue">{h(r['venue'])}</p></div>{icon('up')}</li>''')
        groups.append(f'<section class="yearblock"><h2>{y}</h2><ul class="group">'+''.join(group)+'</ul></section>')
    return f'''<div class="wide" id="publications"><div class="sectionhead">{heading('selected','Publications',1)}{external(scholar,'Google Scholar')}</div>
<p id="count" role="status" aria-live="polite" data-original="{count}">{count}</p>
<div class="filters" role="search"><label>{icon('search')}<input id="query" type="search" placeholder="Search by title, author or venue" aria-label="Search publications" autocomplete="off"></label>
<label><select aria-label="Year" id="year"><option value="">All years</option>{years_menu}</select>{icon('down')}</label>
<label><select aria-label="Type" id="kind"><option value="">All types</option>{kinds}</select>{icon('down')}</label></div>
<p id="empty" hidden>No publications match these filters. <button id="reset">Clear filters</button></p>
{''.join(groups)}<p class="subtle">Source · {external(scholar,'Google Scholar')} &nbsp;·&nbsp; Bibliographic details from {external('https://dblp.org/pid/239/3478.html','DBLP')} and publisher records.</p></div>'''
def cv():
    entries=''
    for k,t in [('education','Education'),('visits','Research visits')]:
        entries+=heading(k,t)+'<ul class="rows">'
        for logo,place,degree,mentor,dates,_,_ in profile[k]:
            entries+=f'<li><time>{h(dates)}</time><span>{h(degree)} · {h(place)} · {mentor_name(logo,mentor)}</span></li>'
        entries+='</ul>'
    items=''.join('<li>'+ (external(p['link'],p['title'],arr=False) if p.get('link') else h(p['title']))+'. <i>'+venue_line(p)+'</i>'+role_note(p)+'.</li>' for p in profile['selected'])
    return f'''<div id="cv" class="wide"><div class="sectionhead"><h1>Yinqiu Liu <span lang="zh-Hans">刘寅秋</span></h1><button class="print" id="print">{icon('print')} Print / PDF</button></div>
<p class="subtle">Research Fellow · Nanyang Technological University, Singapore<br><a href="{email_href}">{email_display}</a> · {external(scholar,'Google Scholar')}</p>
{heading('research','Research')}<p>{research_intro()}</p><p>{' '.join(h(r['summary']) for r in profile['directions'])}</p>
{entries}{heading('selected','Selected publications and preprints')}<ol>{items}</ol>{more}
{heading('service','Academic service')}{rows(services)}{honor_list(cv=True)}</div>'''
def page(key):
    title={'home':'Yinqiu Liu | Nanyang Technological University','publications':'Publications | Yinqiu Liu','cv':'Academic CV | Yinqiu Liu','preview':'Yinqiu Liu | Nanyang Technological University'}[key]
    if PREVIEW:
        css='<style>'+(FILES/'site.css').read_text()+'</style>'
        js='<script>'+(FILES/'site.js').read_text()+'</script>'
        body=home()+archive()+cv()
    else:
        css='<link rel="stylesheet" href="/assets/academic/site.css?v=16">'
        js='<script src="/assets/academic/site.js?v=9"></script>'
        body={'home':home,'publications':archive,'cv':cv}[key]()
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="theme-color" content="#006688">
<meta name="description" content="Yinqiu Liu is a Research Fellow at Nanyang Technological University studying the {h(research_focus)}.">
{css}</head>
<body id="top" data-page="{key}">{header()}
<main class="shell" id="main">{body}</main>
<footer class="shell"><span>© Yinqiu Liu &nbsp;·&nbsp; Singapore</span><span class="footerlinks"><a class="toplink" href="#" onclick="window.scrollTo(0,0);return false">Back to top ↑</a></span></footer>{search_dialog()}{js}</body></html>'''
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
