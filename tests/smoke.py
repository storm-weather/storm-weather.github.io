#!/usr/bin/env python3
from pathlib import Path
import json,re,sys
ROOT=Path(__file__).resolve().parents[1]
fail=[]
def check(ok,msg):
    if not ok: fail.append(msg)
loc=json.loads((ROOT/'content/assets/data/locations.json').read_text())
rows=loc['locations']
check(loc['count']==len(rows) and len(rows)>=70,'location catalogue unexpectedly small')
check(any(r['postcode'].startswith('0') for r in rows),'leading-zero postcodes lost')
check(sum(r['name']=='Richmond' for r in rows)>=2,'duplicate locality disambiguation fixture missing')
check(len({r['id'] for r in rows})==len(rows),'location ids not unique')
check(len({r['url'] for r in rows})==len(rows),'location urls not unique')
for r in rows:
    check((ROOT/'public'/r['url'].lstrip('/')/'index.html').exists(),f"missing generated page {r['url']}")
for state in ['act','nsw','nt','qld','sa','tas','vic','wa']:
    check((ROOT/f'public/weather/{state}/index.html').exists(),f'missing state index {state}')
html=(ROOT/'public/weather/vic/melbourne-3000/index.html').read_text()
for needle in ['Melbourne weather','data-location-id="vic-melbourne-3000"','Today','Forecast','Radar','Observations','Warnings']:
    check(needle in html,f'Melbourne page missing {needle}')
js=(ROOT/'public/assets/js/script.js').read_text(); css=(ROOT/'public/assets/css/style.css').read_text(); templ=(ROOT/'templates/template.html').read_text()
for needle in ['scoreLocation','postcode','history.pushState','storm-favourites','.dataset.view']:
    check(needle in js,f'JS contract missing {needle}')
for needle in ['data-theme-choice="system"','mobile-menu','disclosure']:
    check(needle in templ,f'template missing {needle}')
for needle in ['html[data-resolved-theme="dark"]','@media(max-width:1050px)','@media(max-width:760px)','@media(max-width:430px)','scrollbar-gutter:stable']:
    check(needle in css,f'responsive/theme CSS missing {needle}')
check('#181a1b' in css and '#202224' in css,'dark palette is not charcoal/grey')
check((ROOT/'public/sitemap.xml').exists(),'sitemap missing')
sitemap=(ROOT/'public/sitemap.xml').read_text()
check('weather/vic/melbourne-3000/' in sitemap,'Melbourne missing from sitemap')
if fail:
    print('\n'.join('FAIL: '+x for x in fail)); sys.exit(1)
print(f"PASS: Storm smoke checks ({len(rows)} prototype locality pages)")
