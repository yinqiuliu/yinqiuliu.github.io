"""Verify actual generated Jekyll pages and the assets needed for publication."""
import json
from html.parser import HTMLParser
from pathlib import Path
root=Path(__file__).resolve().parents[1]
site=root/'_site'

class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.classes=[]
        self.assets=set()
        self.ids=set()
        self.feed((site/file).read_text())
        self.close()
        for src in self.assets:
            path=site/src.lstrip('/')
            assert path.is_file() and path.stat().st_size, 'Missing site asset '+src

    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        self.classes.extend(attrs.get('class','').split())
        if attrs.get('id'):
            assert attrs['id'] not in self.ids, 'Duplicate ID '+attrs['id']
            self.ids.add(attrs['id'])
        for attr in ['src','href']:
            val=attrs.get(attr) or ''
            if val.startswith('/assets/academic/'):
                self.assets.add(val.split('?',1)[0])

home=Page('index.html')
archive=Page('publications/index.html')
cv=Page('cv/index.html')
selected=json.loads((root/'_academic/identity.json').read_text())['selected']
papers=json.loads((site/'assets/academic/scholar.json').read_text())
assert 'home' in home.ids and 'publications' in archive.ids and 'cv' in cv.ids
assert 'experience' not in home.ids and 'visits' in home.ids and 'education' in home.ids
assert home.classes.count('direction')==2 and home.classes.count('exchange')==1
assert home.classes.count('section-title')==8 and home.classes.count('scholar-card')==1
assert json.loads((site/'assets/academic/metrics.json').read_text())==json.loads((root/'_academic/metrics.json').read_text())
assert len(selected)==home.classes.count('thumb')==home.classes.count('tag')==home.classes.count('venue-metric')
assert all('/assets/academic/'+p['fig']+'.webp' in home.assets for p in selected)
assert archive.classes.count('record')==len(papers) and not any(a.endswith('.webp') for a in archive.assets)
assert {'/assets/academic/site.js','/assets/academic/site.css'} <= home.assets & archive.assets & cv.assets
print('Generated pages verified. Selected figures',len(selected),'Archive records',len(papers))
