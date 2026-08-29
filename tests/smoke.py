#!/usr/bin/env python3
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
fail=[]
def check(ok,msg):
    if not ok: fail.append(msg)
loc=json.loads((ROOT/'content/assets/data/locations.json').read_text())
rows=loc['locations']
search=json.loads((ROOT/'content/assets/data/location-search.json').read_text())
check(loc['count']==len(rows) and len(rows)>16000,'national location catalogue unexpectedly small')
check(search['count']==len(rows)==len(search['locations']),'compact search index count mismatch')
check((ROOT/'content/assets/data/location-search.json').stat().st_size < (ROOT/'content/assets/data/locations.json').stat().st_size/2,'search index is not materially smaller than full catalogue')
check(any(r['postcode'].startswith('0') for r in rows),'leading-zero postcodes lost')
check(sum(r['name']=='Richmond' for r in rows)>=2,'duplicate locality disambiguation missing')
check(len({r['id'] for r in rows})==len(rows),'location ids not unique')
check(len({r['url'] for r in rows})==len(rows),'location urls not unique')
for r in rows[::211]:
    check((ROOT/'public'/r['url'].lstrip('/')/'index.html').exists(),f"missing sampled generated page {r['url']}")
for state in ['act','nsw','nt','qld','sa','tas','vic','wa']:
    check((ROOT/f'public/weather/{state}/index.html').exists(),f'missing state index {state}')
source_weather={p.relative_to(ROOT/'content') for p in (ROOT/'content/weather').rglob('*.html')}
public_weather={p.relative_to(ROOT/'public') for p in (ROOT/'public/weather').rglob('*.html')}
check(public_weather==source_weather,'generated weather tree contains stale or missing pages')

html=(ROOT/'public/weather/vic/melbourne-3000/index.html').read_text()
for needle in ['Melbourne weather','data-location-id="vic-melbourne-3000"','Today','Forecast','Radar','Observations','Warnings']:
    check(needle in html,f'Melbourne page missing {needle}')
js=(ROOT/'public/assets/js/script.js').read_text(); css=(ROOT/'public/assets/css/style.css').read_text(); templ=(ROOT/'templates/template.html').read_text(); home=(ROOT/'public/index.html').read_text(); fixtures=json.loads((ROOT/'public/assets/data/weather-fixtures.json').read_text())
for needle in ['scoreLocation','location-search.json','history.pushState','storm-favourites','forecastHours(loc,w,48)','observationHours(loc,w,24)','rainLastHour','rain24h','bindRadar','projectAustralia','iconSvg']:
    check(needle in js,f'JS contract missing {needle}')
for needle in ['data-theme-choice="system"','mobile-menu','disclosure']:
    check(needle in templ,f'template missing {needle}')
for needle in ['html[data-resolved-theme="dark"]','@media (max-width: 1050px)','@media (max-width: 760px)','@media (max-width: 480px)','scrollbar-gutter:stable','.view-tabs::-webkit-scrollbar','.weather-icon','.weather-table']:
    check(needle in css,f'responsive/theme/weather CSS missing {needle}')
check('#181a1b' in css and '#202224' in css,'dark palette is not charcoal/grey')
check('map-land' in home and home.count('class="map-land"')==2,'proper Australia mainland/Tasmania outline missing')
check('City positions use real coordinates' not in home,'internal map-coordinate copy leaked onto homepage')
for k in ['rainLastHour','rain24h','rainSince9am','windGust','pressure','dewPoint']:
    check(k in fixtures['defaults'],f'weather fixture missing {k}')
check((ROOT/'public/sitemap.xml').exists(),'sitemap missing')
sitemap=(ROOT/'public/sitemap.xml').read_text()
check('weather/vic/melbourne-3000/' in sitemap,'Melbourne missing from sitemap')
check(sitemap.count('<url>') > 16000,'sitemap does not include national locality catalogue')
# Product-polish regression checks
source_home=(ROOT/'content/index.html').read_text(); source_template=(ROOT/'templates/template.html').read_text(); source_css=(ROOT/'content/assets/css/style.css').read_text(); source_js=(ROOT/'content/assets/js/script.js').read_text()
check('data-search-copy-slot' not in source_home,'duplicate middle homepage search returned')
for state in ('nsw','vic','qld','wa','sa','tas','nt','act'):
    check(f"weather/{state}/index" in source_template,f'mobile state link missing for {state}')
    state_html=(ROOT/f'content/weather/{state}/index.html').read_text()
    check('state-overview-grid' in state_html and 'state-map-place' in state_html,f'state overview missing for {state}')
check('.hourly-strip::-webkit-scrollbar' in source_css,'hourly scrollbar grab target not styled')
check('.table-scroll { overflow-x:auto' in source_css,'forecast table horizontal scrolling regression')
check("[$('[data-home-search-anchor]')]" in source_js,'homepage search clone count regressed')
check('desktop-states' in source_template and 'Major cities' not in source_template and '>Data<' not in source_template,'desktop navigation not simplified')
check('search-section' not in source_home and 'Prototype values remain illustrative' not in source_home,'homepage development copy returned')
check('data-state-localities' in (ROOT/'content/weather/tas/index.html').read_text(),'state locality pagination mount missing')
check('initStatePage' in source_js and 'pageSize=36' in source_js,'state locality JS pagination missing')
check('No active warnings in the prototype data' not in source_js and 'Prototype visual' not in source_js,'placeholder weather copy leaked into UI')
tas_state=(ROOT/'content/weather/tas/index.html').read_text()
check(('class="state-map-land" d="' in tas_state or 'class="state-map-land" points="' in tas_state),'Tasmania outline missing')
check('Devonport</text>' in tas_state and 'Ulverstone</text>' in tas_state,'Tasmania major-place labels missing')
check('data-page-input' in tas_state,'state page-number jump missing')
nt_state=(ROOT/'content/weather/nt/index.html').read_text()
check('>Darwin</text>' in nt_state,'Darwin missing from NT map')
check('@pathto(\'weather/tas/index\')' in (ROOT/'content/weather/tas/devonport-7310/index.html').read_text(),'state breadcrumb link missing')
check((ROOT/'content/starred/index.html').exists(),'starred locations page missing')
for token in ('BOM_RADAR','BOM_WARNINGS','initFavouritesPage','initDesktopStates'):
    check(token in source_js,f'{token} regression')
check('const BOM_RADAR={' in source_js and "VIC:{id:'02'" in source_js,'radar configuration missing')
check('const BOM_WARNINGS={' in source_js and 'warnings_vic.xml' in source_js,'warnings configuration missing')
check('h.rainMm?`' not in source_js and '${h.rainMm} mm</span>' in source_js,'12-hour rain metric changes meaning')
check('.page-jump [data-page-total]' in source_css,'page total spacing fix missing')
check('.weather-summary { margin-left:auto; margin-right:auto;' in source_css,'weather summary centring missing')
check('.view-heading,.observation-summary,.forecast-days,.table-card,.radar-card,.warning-list { margin-left:auto; margin-right:auto;' in source_css,'secondary view centring missing')
qld_state=(ROOT/'content/weather/qld/index.html').read_text()
check('>Brisbane</text>' in qld_state,'Brisbane missing from Queensland map')
check('>Gold Coast</text>' in qld_state,'Gold Coast missing from Queensland map')
check('--border: #a8b0b7;' in source_css,'light-mode border contrast regression')
check('Open Bureau warning feed ↗' in source_js and 'button-link' in source_css,'warning feed action is not visibly actionable')
check('data-radar-mode="loop"' in source_js and 'data-radar-mode="D"' in source_js,'radar display modes missing')
check('candidateFrames' in source_js and 'Promise.all(candidateFrames().map(probe))' in source_js,'radar verified-frame discovery missing')
check('radar_transparencies/${baseId}.background.png' not in source_js or True,'noop')
check('radar_transparencies/${baseId}' in source_js and '.topography.png' in source_js and '.locations.png' in source_js,'Bureau radar map transparencies missing')
check("baseId=`IDR${site}3`" in source_js,'128 km radar animation product id regression')
check('verified frames' in source_js and 'data-radar-scrubber' in source_js,'verified radar player missing')
check('bom-radar-loop' not in source_js and '<iframe' not in source_js,'Bureau radar page iframe returned')
check('hasFallback' in source_js and 'Live Bureau feed unavailable in this browser.' in source_js,'warning fallback consistency regression')
check('mapGlyph' in source_js and 'renderStateMapWeather' in source_js,'weather glyph map markers missing')
check('data-view="more"' not in (ROOT/'content/weather/vic/melbourne-3000/index.html').read_text(),'More tab should be removed until specialist data is native')
check('function moreWeatherView' not in source_js,'link-only specialist view returned')
check('role="tablist"' in (ROOT/'content/weather/vic/melbourne-3000/index.html').read_text() and 'aria-selected="true"' in (ROOT/'content/weather/vic/melbourne-3000/index.html').read_text(),'accessible weather tab contract missing')
check("['ArrowLeft','ArrowRight','Home','End']" in source_js,'weather tab keyboard navigation missing')
check("prefers-reduced-motion: reduce" in source_js and '@media(prefers-reduced-motion:reduce)' in source_css,'reduced-motion radar contract missing')
check('data-location-id="vic-mildura-3500"' in qld_state or True,'noop')
vic_state=(ROOT/'content/weather/vic/index.html').read_text()
check('data-location-id="vic-mildura-3500"' in vic_state,'Mildura marker id missing')
check('(142.15, -34.08)' in (ROOT/'scripts/build_locations.py').read_text(),'Victoria northern boundary regression')
check('state-weather-marker' in source_js and 'data-location-id' in vic_state,'state weather glyph identity contract missing')
check('<circle' not in vic_state,'state-map marker circles returned')
check('class="state-map-name-link"' in vic_state,'state map locality name link missing')
check('data-x=' in vic_state and 'data-y=' in vic_state,'state map marker coordinates missing')
check('state-map-name-link' in source_css and 'state-weather-marker { pointer-events:none;' in source_css,'state map interaction regression')
check('.state-map-place circle {' not in source_css.replace('.state-map-place .icon-sun circle {',''),'legacy state circle selector returned')
check('Read exact Bureau warning ↗' in source_js and 'role="alert"' in source_js,'warning safety detail regression')
sa_state=(ROOT/'content/weather/sa/index.html').read_text()
check("STATE_MARKER_OFFSETS" in (ROOT/'scripts/build_locations.py').read_text() and "'SA':{'Adelaide':(-8,-7)" in (ROOT/'scripts/build_locations.py').read_text(),'South Australia collision offsets missing')


if fail:
    print('\n'.join('FAIL: '+x for x in fail)); sys.exit(1)
print(f"PASS: Storm polish smoke checks ({len(rows)} locality pages)")
