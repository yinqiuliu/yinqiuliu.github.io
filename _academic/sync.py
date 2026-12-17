"""Refresh the archive from the public profile, while preserving reviewed records."""
import json, re, sys, unicodedata
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlparse
from urllib.request import Request, urlopen
from datetime import date, datetime, timedelta, timezone

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AUTHOR = 'KCdBiSMAAAAJ'
PROFILE = 'https://scholar.google.com/citations?user='+AUTHOR+'&hl=en&sortby=pubdate&pagesize=100'
CACHED = ROOT/'_publication_cache/assets/academic/scholar.json'
SOURCE = HERE/'scholar.json'
PUBLIC = ROOT/'assets/academic/scholar.json'
SINGAPORE = timezone(timedelta(hours=8))
METRICS = {'citations':'citations','hindex':'h_index','i10index':'i10_index'}

def key(s):
    return re.sub(r'[\W_]+', '', unicodedata.normalize('NFKD',s).casefold())

# Keep withdrawn entries out of both the previous deployment cache and Scholar updates.
EXCLUDED_PAPERS = {
    'KCdBiSMAAAAJ:zA6iFVUQeVQC': 'Efficient Micro-Segmentation Generation for Wireless Network Zero-Trust Security: A Graph Diffusion-Based Approach',
}

def citation(link):
    info=urlparse(link)
    if info.path!='/citations' or info.netloc not in ('','scholar.google.com'):
        return None
    ident=parse_qs(info.query).get('citation_for_view',[''])[0]
    if re.fullmatch(re.escape(AUTHOR)+r':[a-zA-Z0-9_-]{3,100}',ident):
        return ident

def item_link(cid):
    return 'https://scholar.google.com/citations?view_op=view_citation&hl=en&user='+AUTHOR+'&citation_for_view='+cid

def local_day():
    return datetime.now(SINGAPORE).date().isoformat()

def valid_metrics(m):
    if not isinstance(m,dict) or not all(type(m.get(k)) is int and m[k]>0 for k in METRICS.values()):
        return False
    try:
        stamp=date.fromisoformat(m['as_of']).isoformat()
    except (KeyError,ValueError,TypeError):
        return False
    return (stamp==m['as_of'] and stamp<=local_day() and
            m['citations']>=max(m['h_index']**2,10*m['i10_index']))

def read_metrics(path):
    try:
        m=json.loads(path.read_text())
    except (FileNotFoundError,ValueError):
        return None
    if valid_metrics(m):
        return {k:m[k] for k in (*METRICS.values(),'as_of')}

def parse_metrics(rows):
    """Identify the lifetime column by its heading, independently of the rolling window."""
    values={}
    column=None
    for row in rows:
        cells=[key(cell) for cell in row]
        if cells.count('all')==1:
            column=cells.index('all')
        elif cells and cells[0] in METRICS and column is not None and 0<column<len(row):
            number=unicodedata.normalize('NFKC',row[column]).strip()
            if not re.fullmatch(r'[0-9]+|[0-9]{1,3}(?:[,\s][0-9]{3})+',number):
                return None
            values[METRICS[cells[0]]]=int(re.sub(r'[,\s]','',number))
    values['as_of']=local_day()
    return values if valid_metrics(values) else None

class Scholar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows=[]
        self.row=None
        self.field=''
        self.root=''
        self.person=''
        self.gray=0
        self.stats=None
        self.stat_cell=False
        self.metrics=None

    def handle_starttag(self, tag, tokens):
        a=dict(tokens)
        classes=a.get('class','').split()
        if tag=='table' and a.get('id')=='gsc_rsb_st':
            self.stats=[]
        if self.stats is not None:
            if tag=='tr':
                self.stats.append([])
            elif tag in ('td','th') and self.stats:
                self.stats[-1].append('')
                self.stat_cell=True
            return
        if a.get('id')=='gsc_prf_in':
            self.field='person'
            self.root=tag
        if tag=='tr' and 'gsc_a_tr' in classes:
            self.row={'title':'','authors':'','venue':'','year':''}
            self.gray=0
        if self.row is None: return
        if tag=='a' and 'gsc_a_at' in classes:
            self.row['cid']=citation(a.get('href',''))
            self.field='title'
            self.root=tag
        elif tag=='div' and 'gs_gray' in classes and self.gray<2:
            self.field=('authors','venue')[self.gray]
            self.gray+=1
            self.root=tag
        elif tag=='td' and 'gsc_a_y' in classes:
            self.field='year'
            self.root=tag

    def handle_endtag(self,tag):
        if self.stats is not None:
            if tag in ('td','th','tr','table'):
                self.stat_cell=False
            if tag=='table':
                self.metrics=parse_metrics(self.stats)
                self.stats=None
            return
        if tag==self.root:
            self.field=self.root=''
        if tag=='tr' and self.row is not None:
            row={k:' '.join(v.split()) for k,v in self.row.items() if v}
            if all(row.get(k) for k in ('cid','title','authors','year')):
                self.rows.append(row)
            self.row=None
            self.field=''

    def handle_data(self,data):
        if self.stat_cell: self.stats[-1][-1]+=data
        elif self.field=='person': self.person+=data
        elif self.row is not None and self.field: self.row[self.field]+=data

def download():
    # One public page. Do not bypass sign-in, CAPTCHAs or throttling.
    request=Request(PROFILE,headers={'User-Agent':'YinqiuLiuAcademicProfile/1.0 (+https://yinqiuliu.github.io/)'})
    with urlopen(request,timeout=18) as response:
        if urlparse(response.geturl()).netloc!='scholar.google.com':
            raise ValueError('Unexpected Scholar redirect')
        body=response.read(4_000_000).decode('utf-8')
    parser=Scholar()
    parser.feed(body)
    if 'yinqiuliu' not in key(parser.person) or len(parser.rows)<5:
        raise ValueError('Unexpected author or incomplete Scholar response')
    return parser.rows,parser.metrics

def venue_type(venue,known):
    s=key(venue)
    if re.search(r'under review|revision|submitted|arxiv|preprint|bioRxiv|accepted pending',venue,re.I):
        return 'Preprint','Preprint'
    for p in sorted(known,key=lambda p:-len(p['venue'])):
        if p['kind'] in ('Journal','Conference') and len(p['venue'])>=12 and key(p['venue']) in s:
            return p['kind'],p['label']
    if re.search(r'conference|proceedings|symposium|workshop|congress|infocom|globecom',venue,re.I):
        return 'Conference','Conf.'
    if re.search(r'journal|transactions|magazine|letters|communications surveys|ieee access',venue,re.I):
        return 'Journal','Journal'
    return 'Other','Scholar'

def merge(known,incoming):
    # Preserve detailed titles, expanded author names, DOIs and editorial choices.
    seen_ids={citation(r['link']) for r in known} | set(EXCLUDED_PAPERS)
    seen_titles={key(r['title']) for r in known} | {key(t) for t in EXCLUDED_PAPERS.values()}
    added=[]
    for row in incoming:
        cid=row.get('cid')
        title=row.get('title','').strip()
        year=str(row.get('year','')).strip()
        if not cid or not citation(item_link(cid)) or cid in seen_ids or not title or key(title) in seen_titles:
            continue
        if not re.fullmatch('[0-9]{4}',year) or not 2010<=int(year)<=date.today().year+2:continue
        venue=row.get('venue') or 'Google Scholar'
        if not row.get('authors') or any(len(v)>1700 for v in [title,venue,row['authors']]):continue
        kind,label=venue_type(venue,known)
        added.append(dict(title=title,authors=row['authors'],year=int(year),venue=venue,kind=kind,label=label,link=item_link(cid)))
        seen_ids.add(cid)
        seen_titles.add(key(title))
    return added+known

def run():
    # Derive each sibling at runtime so temporary builds and tests stay isolated.
    source_stats=SOURCE.with_name('metrics.json')
    public_stats=PUBLIC.with_name('metrics.json')
    old_stats=read_metrics(source_stats)
    metrics=max(filter(None,[read_metrics(CACHED.with_name('metrics.json')),old_stats,read_metrics(public_stats)]),
                key=lambda m:m['as_of'],default=None)
    original=json.loads(SOURCE.read_text())
    records=original[:]
    if CACHED.exists():
        old=json.loads(CACHED.read_text())
        if not isinstance(old,list):raise ValueError('Invalid cache')
        prior=[r for r in old if citation(r['link']) and r['link'].startswith('https://scholar.google.com/citations?')]
        records=merge(records,[dict(r,cid=citation(r['link'])) for r in prior])
    refreshed=False
    if '--refresh' in sys.argv:
        try:
            incoming,fresh_metrics=download()
            match={citation(r['link']) for r in records} & {r.get('cid') for r in incoming}
            if len(match)<3:raise ValueError('Citation identifiers do not match the archived profile')
            records=merge(records,incoming)
            if valid_metrics(fresh_metrics) and (not metrics or fresh_metrics['as_of']>=metrics['as_of']):
                metrics=fresh_metrics
            else:
                print('::warning::Scholar lifetime metrics unavailable. Keeping the last verified values.')
            refreshed=True
        except Exception as err:
            print('::warning::Scholar refresh unavailable. Retaining the existing bibliography. '+type(err).__name__)
    out=json.dumps(records,indent=1,ensure_ascii=False)+'\n'
    # In CI these files belong to the temporary checkout. No push to the source branch is required.
    PUBLIC.write_text(out)
    if records!=original:SOURCE.write_text(out)
    if metrics:
        encoded=json.dumps(metrics,indent=2)+'\n'
        public_stats.write_text(encoded)
        if metrics!=old_stats:source_stats.write_text(encoded)
    print('Records:',len(records),'refresh completed:',refreshed)

if __name__=='__main__':run()
