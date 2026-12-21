from pathlib import Path
import json, base64, sys, re
from hashlib import sha256
from html.parser import HTMLParser
from urllib.parse import urlsplit
import sync, build
from tempfile import TemporaryDirectory
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

class Checker(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.links=[]
        self.images=[]
        self.tags=[]
        self.schools=0
    def handle_starttag(self,t,a):
        a=dict(a)
        if 'id' in a:
            assert a['id'] not in self.ids,a['id']
            self.ids.add(a['id'])
        if t=='a': self.links.append(a['href'])
        if t=='img' and a.get('src'):self.images.append(a['src'])
        if t=='image' and a.get('href'):self.images.append(a['href'])
        self.tags.extend(a.get('class','').split())
        if t=='li' and 'school' in a.get('class','').split():self.schools+=1

def check():
    a=build.records
    assert len({sync.citation(p['link']) for p in a})==len(a) and all(sync.citation(p['link']) for p in a)
    index=json.loads(build.search_index())
    assert len({item['url'] for item in index})==len(index)
    for label in ('INFOCOM','ToN','TMC','JSAC','TIFS','SCIS'):
        assert build.metric_text(next(r for r in a if r['label']==label))=='CCF A'
    for label,value in [('COMST','IF 50.6'),('CSUR','IF 30.4')]:
        assert build.metric_text(next(r for r in a if r['label']==label))==value
    assert not any(build.metric_text(r) for r in a if r['kind']=='Preprint')
    assert not build.metric_text(dict(kind='Conference',label='INFOCOM',venue='IEEE INFOCOM Workshops'))
    assert not build.metric_text(dict(kind='Journal',label='WCM',venue='IEEE Wireless Communications Letters'))
    assert build.venue_line(dict(venue='IEEE Example, 2025',year=2025))=='IEEE Example, 2025'
    awards=[a for group in build.honors.values() for a in group]
    award_ids={'honor-'+a['id'] for a in awards}
    assert len(awards)==len(award_ids)
    assert {'/#'+k for k in award_ids}<={item['url'] for item in index}
    for year in ['2024','2023']:
        assert any('Honorary Mention' in row['title'] for row in build.honors[year])
        assert any('SNTC' in row['title'] for row in build.honors[year])
    assert {'honor-wcsp','honor-iwcmc','honor-apple','honor-icc-student'}<=award_ids
    targets={k:Checker() for k in ('home','publications','cv')}
    for k,c in targets.items():
        page=build.page(k)
        c.feed(page)
        assert {'site-query','site-index','site-search','open-search','close-search','site-results'}<=c.ids
        if k!='publications':assert 'World’s Top 2% Scientists, Stanford University and Elsevier' in page
        assert 'NetAI' in page and 'Research Fellow' in page
        assert 'IEEE AIoTC' not in page and 'shipyard' not in page.lower() and 'researcher' not in page.lower()
        assert all((build.ROOT/urlsplit(f).path.lstrip('/')).read_bytes()[8:12]==b'WEBP' for f in c.images)
        assert all((not link.startswith('#') or len(link)==1 or link[1:] in c.ids) for link in c.links)
        assert c.tags.count('section-title')==c.tags.count('section-icon')=={'home':8,'publications':1,'cv':6}[k]
        if k in ('home','cv'):
            assert 'honors' in c.ids and award_ids<=c.ids
            assert c.tags.count('honor-year')==len(build.honors)
            assert build.honor_list(cv=k=='cv') in page
            assert 'NWO Open Technology Programme' in page and 'Intelligent Networking and Computing (iNECT)' in page
            assert 'IEEE Life Fellow' in page and 'Chinese Academy of Engineering' in page
            assert 'Major revision' not in page

            assert 'mailto:'+build.email in c.links and build.email.replace('@','[AT]') in page
        if k=='home':
            about=page.split('id="about">',1)[1].split('</section>',1)[0]
            assert all(build.h(line) in about for line in build.profile['intro'][2:])
            assert 'My research focuses on the <strong>Internet of Agents</strong>.' in about
            assert all('<p>'+build.h(r['summary'])+'</p>' in page for r in build.profile['directions'])
            assert {'venue-filter','venue-control','selected-list','venue-status'}<=c.ids
            assert page.count('data-venue=')==len(build.profile['selected'])
            assert all(f'<option value="{p["label"]}">' in page for p in build.profile['selected'])
            assert page.index('id="news"')<page.index('id="research"')
            assert c.tags.count('exchange')==c.tags.count('scholar-card')==1
            for p in build.profile['selected']:
                card=page.split('id="paper-'+p['fig']+'"',1)[1].split('</article>',1)[0]
                meta=card.split('<div class="meta">',1)[1].split('</div>',1)[0]
                assert build.metric_badge(p) and build.metric_badge(p) in meta
                assert meta.count('<span')==2 and not re.search(r'>(Journal|Conference)</span>',meta)
                assert str(p['year']) not in re.sub('<[^>]+>','',meta)
                assert '<p class="venue">'+build.venue_line(p)+'</p>' in card
            assert 'IEEE Conference on Computer Communications, 2027</p>' in page
            metrics=json.loads((build.HERE/'metrics.json').read_text())
            assert sync.valid_metrics(metrics) and build.scholar in c.links
            assert all(f"<b>{metrics[key]:,}</b>" in page for key in ('citations','h_index','i10_index'))

            assert 'Browse all records' in page
            assert 'View figure' not in page and '<div class="actions"></div>' not in page
            assert page.count('class="tag"')==page.count('data-figure=')==len(build.profile['selected'])
            assert 'id="paper-dwm"' not in page and '<strong class="role">Research Fellow</strong>' in page
            assert all('id="paper-'+r['paper']+'"' in page for r in build.profile['directions'])
            assert c.tags.count('thumb')==c.tags.count('tag')==len(build.profile['selected'])
            assert c.schools==len(build.profile['education'])+len(build.profile['visits'])
            assert page.count('viewBox="10 15 127 129"')==1
            assert c.images.count('/assets/academic/skku.webp')==1
            for fig in ('seed','covert'):
                version=sha256((build.FILES/(fig+'.webp')).read_bytes()).hexdigest()[:12]
                assert f'/assets/academic/{fig}.webp?v={version}' in c.images
            assert 'experience' not in c.ids and c.tags.count('direction')==len(build.profile['directions'])
            assert c.tags.count('authorship')==sum(bool(build.role_note(p)) for p in build.profile['selected'])
        if k=='cv':
            assert 'My research focuses on the <strong>Internet of Agents</strong>.' in page
            assert not re.search(r' · (Journal|Conference)\b',page)
            assert all('<i>'+build.venue_line(p)+'</i>' in page for p in build.profile['selected'])
        if k=='publications':
            for r in a:
                row=page.split('id="'+build.record_id(r)+'"',1)[1].split('</li>',1)[0]
                assert build.archive_venue(r) in row
                if r['kind']!=r['label'] or r['venue'].lower().startswith('arxiv'):
                    assert '<small>'+r['kind']+'</small>' in row
                assert '>'+r['kind']+'</span> <small>'+r['kind']+'</small>' not in row
            assert 'class="tag"' not in page
            assert 'kind' in c.ids and page.count('data-kind=')==len(a)
            assert c.tags.count('venue-label')==len(a)
            assert 'venue-metric' not in c.tags
            assert c.tags.count('yearblock')==len({r['year'] for r in a})
            assert all('<p class="venue">'+build.h(r['venue'])+'</p>' in page for r in a)
            assert not c.images and c.tags.count('record')==len(a)
    for item in index:
        path,_,fragment=item['url'].partition('#')
        page_key={'/':'home','/cv/':'cv','/publications/':'publications'}[path]
        assert not fragment or fragment in targets[page_key].ids,item['url']
    sid=sync.AUTHOR
    html='<div id="gsc_prf_in">Yinqiu Liu</div><table><tr class="gsc_a_tr"><td class="gsc_a_t"><a class="gsc_a_at" href="/citations?view_op=view_citation&amp;citation_for_view='+sid+'%3AexampleABC">Title &amp; demo</a><div class="gs_gray">Y Liu, A Example</div><div class="gs_gray">IEEE Transactions on Mobile Computing<span>, 2026</span></div></td><td class="gsc_a_y"><span>2026</span></td></tr></table>'
    parser=sync.Scholar()
    parser.feed(html)
    assert parser.person=='Yinqiu Liu' and len(parser.rows)==1
    combined=sync.merge(a,parser.rows*2)
    assert len(combined)==len(a)+1 and combined[0]['title']=='Title & demo' and combined[0]['label']=='TMC'
    assert sync.merge(combined,parser.rows)==combined
    assert sync.merge(a,[dict(parser.rows[0],cid='wrong:abc')])==a
    assert sync.merge(a,[dict(parser.rows[0],title=a[0]['title'])])==a
    for cid,title in sync.EXCLUDED_PAPERS.items():
        assert all(sync.citation(r['link'])!=cid and sync.key(r['title'])!=sync.key(title) for r in a)
        # Scholar can change the metadata or re-index a paper under a different ID.
        assert sync.merge(a,[dict(parser.rows[0],cid=cid)])==a
        assert sync.merge(a,[dict(parser.rows[0],title=title.upper())])==a
    with TemporaryDirectory() as tmp:
        src=Path(tmp)/'source.json'
        src.write_text(json.dumps(a))
        cache=Path(tmp)/'published.json'
        out=Path(tmp)/'output.json'
        withdrawn=[dict(combined[0],link=sync.item_link(cid),title=title)
                   for cid,title in sync.EXCLUDED_PAPERS.items()]
        cache.write_text(json.dumps(combined+withdrawn))
        with patch.multiple(sync,SOURCE=src,PUBLIC=out,CACHED=cache),patch.object(sync,'download',side_effect=OSError),patch.object(sys,'argv',['sync.py','--refresh']):
            with redirect_stdout(StringIO()) as capture:
                sync.run()
            assert 'Retaining the existing bibliography' in capture.getvalue()
            assert json.loads(out.read_text())==combined
    print('Static layout, image, archive, author, duplicate and connection failure checks passed.')
if __name__=='__main__':check()
