#!/usr/bin/env python3
from pathlib import Path
import csv, json, re, sys, urllib.request
ROOT=Path(__file__).resolve().parents[1]
SOURCE_URL='https://raw.githubusercontent.com/schappim/australian-postcodes/master/australian-postcodes-2026-05-27.csv'
CSV_PATH=ROOT/'data/australian-postcodes-2026-05-27.csv'
SEED_PATH=ROOT/'data/locations.seed.json'
STATE_NAMES={'ACT':'Australian Capital Territory','NSW':'New South Wales','NT':'Northern Territory','QLD':'Queensland','SA':'South Australia','TAS':'Tasmania','VIC':'Victoria','WA':'Western Australia'}

def slugify(s):
    s=s.lower().replace('&',' and ')
    return re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',s)).strip('-')

def titlecase(s):
    return ' '.join(x if x in {'NSW','ACT','NT','QLD','SA','TAS','VIC','WA'} else x.capitalize() for x in s.split())

def load_rows():
    if '--refresh' in sys.argv:
        try:
            CSV_PATH.parent.mkdir(parents=True,exist_ok=True)
            urllib.request.urlretrieve(SOURCE_URL, CSV_PATH)
        except Exception as e:
            print(f'warning: could not refresh locality source: {e}', file=sys.stderr)
    rows=[]
    if CSV_PATH.exists() and CSV_PATH.stat().st_size>1000:
        with CSV_PATH.open(newline='',encoding='utf-8-sig') as f:
            for r in csv.DictReader(f):
                if r.get('category') and r['category']!='Delivery Area': continue
                rows.append({'name':titlecase(r['suburb'].strip()),'state':r['state'].strip(),'postcode':r['postcode'].zfill(4),'lat':None,'lon':None,'source':'australian-postcodes-2026-05-27'})
    else:
        for name,state,postcode,lat,lon in json.loads(SEED_PATH.read_text()):
            rows.append({'name':name,'state':state,'postcode':postcode,'lat':lat,'lon':lon,'source':'seed-fallback'})
    # dedupe exact postcode/name/state, stable
    seen=set(); out=[]
    for r in rows:
        key=(r['name'].casefold(),r['state'],r['postcode'])
        if key in seen: continue
        seen.add(key)
        base=slugify(r['name'])
        r['slug']=base
        r['state_slug']=r['state'].lower()
        r['id']=f"{r['state'].lower()}-{base}-{r['postcode']}"
        r['url']=f"/weather/{r['state'].lower()}/{base}-{r['postcode']}/"
        out.append(r)
    return out

def page(r):
    return f'''<main class="weather-app" data-location-id="{r['id']}" data-location-name="{r['name']}" data-state="{r['state']}" data-postcode="{r['postcode']}" data-lat="{'' if r['lat'] is None else r['lat']}" data-lon="{'' if r['lon'] is None else r['lon']}">
  <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="@pathto('/')">Storm</a><span>/</span><span>{STATE_NAMES[r['state']]}</span><span>/</span><span aria-current="page">{r['name']}</span></nav>
  <section class="location-heading">
    <div><p class="eyebrow">{r['state']} {r['postcode']}</p><h1>{r['name']} weather</h1><p class="location-subtitle">Current conditions, today at a glance and the next seven days.</p></div>
    <button class="icon-button favourite-button" type="button" data-favourite aria-label="Add {r['name']} to favourites"><span aria-hidden="true">☆</span></button>
  </section>
  <div class="view-tabs" role="navigation" aria-label="{r['name']} weather views">
    <button class="view-tab is-active" data-view="today" aria-current="page">Today</button>
    <button class="view-tab" data-view="forecast">Forecast</button>
    <button class="view-tab" data-view="radar">Radar</button>
    <button class="view-tab" data-view="observations">Observations</button>
    <button class="view-tab" data-view="warnings">Warnings</button>
  </div>
  <section id="weather-view" class="weather-view" aria-live="polite">
    <div class="weather-loading"><span class="loading-pulse"></span><div><strong>Loading {r['name']} weather</strong><span>Preparing the latest forecast.</span></div></div>
  </section>
  <noscript><div class="notice-card">Storm needs JavaScript to load live weather. This page still provides a stable link for {r['name']}, {r['state']} {r['postcode']}.</div></noscript>
</main>'''

def main():
    rows=load_rows()
    content=ROOT/'content/weather'
    if content.exists():
        import shutil; shutil.rmtree(content)
    tracked=[
      {'name':'/','title':'Storm - Australian weather','template':'templates/template.html'},
      {'name':'assets/css/style','title':'style','content-ext':'.css','output-ext':'.css'},
      {'name':'assets/js/script','title':'script','content-ext':'.js','output-ext':'.js'},
      {'name':'assets/data/locations','title':'locations','content-ext':'.json','output-ext':'.json'},
      {'name':'assets/data/location-search','title':'location search','content-ext':'.json','output-ext':'.json'},
      {'name':'assets/data/weather-fixtures','title':'weather fixtures','content-ext':'.json','output-ext':'.json'}
    ]
    by_state={}
    for r in rows:
        by_state.setdefault(r['state'],[]).append(r)
        p=ROOT/'content'/r['url'].lstrip('/')/'index.html'; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(page(r),encoding='utf-8')
        name=r['url'].strip('/')+'/index'
        tracked.append({'name':name,'title':f"{r['name']} weather & forecast | Storm",'template':'templates/template.html'})
    for state, items in sorted(by_state.items()):
        state_path=ROOT/'content/weather'/state.lower()/'index.html'; state_path.parent.mkdir(parents=True,exist_ok=True)
        cards=''.join(f'<a class="location-list-row" href="@pathto(\'{r["url"].strip("/")}/index\')"><strong>{r["name"]}</strong><span>{r["postcode"]}</span></a>' for r in sorted(items,key=lambda x:(x['name'],x['postcode'])))
        state_path.write_text(f'<main class="weather-app state-index"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="@pathto(\'/\')">Storm</a><span>/</span><span aria-current="page">{STATE_NAMES[state]}</span></nav><p class="eyebrow">{state}</p><h1>{STATE_NAMES[state]} weather</h1><p class="location-subtitle">Browse Storm weather pages by locality and postcode.</p><div class="location-list">{cards}</div></main>',encoding='utf-8')
        tracked.append({'name':f'weather/{state.lower()}/index','title':f'{STATE_NAMES[state]} weather | Storm','template':'templates/template.html'})
    (ROOT/'content/assets/data/locations.json').write_text(json.dumps({'generated_from':rows[0]['source'] if rows else 'none','count':len(rows),'locations':rows},separators=(',',':')),encoding='utf-8')
    (ROOT/'content/assets/data/location-search.json').write_text(json.dumps({'count':len(rows),'locations':[[r['name'],r['state'],r['postcode'],r['url']] for r in rows]},separators=(',',':')),encoding='utf-8')
    # Static sitemap is generated alongside the page catalogue. Replace the host only if Storm moves domains.
    urls=['https://storm-weather.github.io/']+[f"https://storm-weather.github.io/weather/{s.lower()}/" for s in sorted(by_state)]+[f"https://storm-weather.github.io{r['url']}" for r in rows]
    sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls)+'</urlset>\n'
    (ROOT/'content/sitemap.xml').write_text(sitemap,encoding='utf-8')
    tracked.append({'name':'sitemap','title':'sitemap','content-ext':'.xml','output-ext':'.xml','template':''})
    cfg={'tracked':tracked}
    (ROOT/'.nift/tracked.json').write_text(json.dumps(cfg,indent=2)+'\n')
    print(f'generated {len(rows)} locality pages')
if __name__=='__main__': main()
