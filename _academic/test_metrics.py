"""Offline tests for the profile totals and the publication build's last-good cache."""
import json
from contextlib import redirect_stdout
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch, MagicMock
import sync

TABLE='''<table id="gsc_rsb_st"><thead><tr><th></th><th>All</th><th>Since 2021</th></tr></thead>
<tbody><tr><td><a>Citations</a></td><td class="gsc_rsb_std">4,321</td><td>4200</td></tr>
<tr><td><a>h-index</a></td><td><span>31</span></td><td>30</td></tr>
<tr><td>i10-index</td><td>55</td><td>51</td></tr></tbody></table>'''

def check():
    with patch.object(sync,'datetime',wraps=datetime) as clock:
        clock.now.side_effect=lambda tz:datetime(2026,1,1,16,tzinfo=timezone.utc).astimezone(tz)
        assert sync.local_day()=='2026-01-02'
    totals=dict(citations=4321,h_index=31,i10_index=55,as_of=sync.local_day())
    for html,expected in [
        (TABLE,totals),
        (TABLE.replace('4,321','4&#8239;321'),totals),
        (TABLE.replace('All','Since 2020'),None),
        (TABLE.replace('4,321','—'),None),
        (TABLE.replace('gsc_rsb_st','other'),None),
        (TABLE.replace('4,321','102'),None),
        (TABLE.replace('i10-index','Other'),None)]:
        parser=sync.Scholar()
        parser.feed(html)
        assert parser.metrics==expected, parser.metrics
    assert sync.parse_metrics([['','Since 2021','All'],['Citations','10','4321'],
                              ['h-index','1','31'],['i10-index','1','55']])==totals
    old=dict(totals,citations=3000,as_of='2020-01-01')
    last=dict(totals,citations=3567,as_of='2021-01-01')
    fixture=json.loads(sync.SOURCE.read_text())[:5]
    rows=''.join('<tr class="gsc_a_tr"><td><a class="gsc_a_at" href="'+r['link']+
                 '">Example</a><div class="gs_gray">Y Liu</div></td><td class="gsc_a_y">2020</td></tr>'
                 for r in fixture)
    page='<div id="gsc_prf_in">Yinqiu Liu</div>'+TABLE+'<table>'+rows+'</table>'
    with TemporaryDirectory() as tmp:
        src,out,cache=[Path(tmp)/d/'scholar.json' for d in ('src','out','cache')]
        for p in (src,out,cache):
            p.parent.mkdir()
            p.write_text(json.dumps(fixture))
        src_m,out_m,cache_m=[p.with_name('metrics.json') for p in (src,out,cache)]
        def attempt(expected,html=None,cached=last):
            src_m.write_text(json.dumps(old))
            cache_m.write_text(json.dumps(cached))
            out_m.unlink(missing_ok=True)
            response=MagicMock()
            response.__enter__.return_value=response
            response.geturl.return_value=sync.PROFILE
            if html is False:
                response.read.side_effect=TimeoutError
            elif html:
                response.read.return_value=html.encode()
            args=['sync.py']+(['--refresh'] if html is not None else [])
            with patch.multiple(sync,SOURCE=src,PUBLIC=out,CACHED=cache),patch.object(sys,'argv',args), \
                 patch.object(sync,'urlopen',return_value=response) as fetch,redirect_stdout(StringIO()):
                sync.run()
                assert fetch.call_count==(0 if html is None else 1)
            assert json.loads(src_m.read_text())==json.loads(out_m.read_text())==expected
            assert json.loads(out.read_text())==fixture
        attempt(last)
        attempt(old,cached=dict(last,as_of='2019-01-01'))
        attempt(old,cached=dict(last,citations=-1))
        attempt(last,False)
        attempt(last,page.replace('Yinqiu Liu','Other Author'))
        attempt(last,page.replace('4,321','N/A'))
        attempt(last,page.replace(sync.AUTHOR+':',sync.AUTHOR+':different'))
        attempt(totals,page)
    print('Scholar lifetime totals, single request, profile validation, Singapore date and cache checks passed.')

if __name__=='__main__':check()
