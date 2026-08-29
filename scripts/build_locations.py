#!/usr/bin/env python3
from pathlib import Path
import csv, json, re, sys, urllib.request
ROOT=Path(__file__).resolve().parents[1]
SOURCE_URL='https://raw.githubusercontent.com/schappim/australian-postcodes/master/australian-postcodes-2026-05-27.csv'
CSV_PATH=ROOT/'data/australian-postcodes-2026-05-27.csv'
SEED_PATH=ROOT/'data/locations.seed.json'

STATE_CENTRES={
'NSW':[('Sydney',-33.8688,151.2093),('Newcastle',-32.9283,151.7817),('Wollongong',-34.4278,150.8931),('Dubbo',-32.2569,148.6011),('Wagga Wagga',-35.1082,147.3598),('Tamworth',-31.0927,150.9320),('Orange',-33.2833,149.1000),('Coffs Harbour',-30.2963,153.1135),('Broken Hill',-31.9539,141.4539)],
'VIC':[('Melbourne',-37.8136,144.9631),('Geelong',-38.1499,144.3617),('Ballarat',-37.5622,143.8503),('Bendigo',-36.7570,144.2794),('Shepparton',-36.3833,145.4000),('Mildura',-34.1842,142.1597),('Warrnambool',-38.3833,142.4833),('Traralgon',-38.1953,146.5415),('Wodonga',-36.1218,146.8881)],
'QLD':[('Brisbane',-27.4698,153.0251),('Gold Coast',-28.0167,153.4000),('Toowoomba',-27.5598,151.9507),('Rockhampton',-23.3781,150.5136),('Mackay',-21.1411,149.1860),('Townsville',-19.2589,146.8169),('Cairns',-16.9186,145.7781),('Mount Isa',-20.7256,139.4927)],
'WA':[('Perth',-31.9523,115.8613),('Albany',-35.0269,117.8837),('Bunbury',-33.3271,115.6414),('Geraldton',-28.7774,114.6146),('Kalgoorlie',-30.7489,121.4658),('Esperance',-33.8600,121.8914),('Broome',-17.9614,122.2359),('Karratha',-20.7364,116.8463),('Port Hedland',-20.3107,118.6011)],
'SA':[('Adelaide',-34.9285,138.6007),('Mount Gambier',-37.8284,140.7804),('Whyalla',-33.0333,137.5833),('Port Augusta',-32.4925,137.7658),('Port Lincoln',-34.7200,135.8600),('Murray Bridge',-35.1199,139.2735),('Victor Harbor',-35.5500,138.6167),('Coober Pedy',-29.0135,134.7544)],
'TAS':[('Hobart',-42.8821,147.3272),('Launceston',-41.4332,147.1441),('Devonport',-41.1806,146.3464),('Burnie',-41.0521,145.9069),('Ulverstone',-41.1603,146.1825),('Queenstown',-42.0805,145.5565),('St Helens',-41.3200,148.2500)],
'NT':[('Darwin',-12.4634,130.8456),('Palmerston',-12.4860,130.9833),('Katherine',-14.4652,132.2635),('Tennant Creek',-19.6497,134.1914),('Alice Springs',-23.6980,133.8807),('Nhulunbuy',-12.1825,136.7817)],
'ACT':[('Canberra',-35.2809,149.1300),('Belconnen',-35.2386,149.0669),('Gungahlin',-35.1859,149.1310),('Tuggeranong',-35.4244,149.0888)]}
STATE_BOUNDS={'NSW':(140.8,154,-37.6,-28),'VIC':(140.7,150.2,-39.4,-33.8),'QLD':(137.8,154,-29.3,-10.3),'WA':(112.5,129.2,-35.5,-13),'SA':(128.8,141.2,-38.2,-25.8),'TAS':(143.7,148.7,-43.8,-39.4),'NT':(128.7,138.2,-26.2,-10.5),'ACT':(148.7,149.5,-35.95,-35.05)}
STATE_SHAPES={
'WA':[(129,-14),(126,-14),(123,-16),(121,-19),(118,-20),(114,-22),(113,-26),(115,-30),(116,-34),(119,-35),(124,-34),(129,-32)],
'NT':[(129,-11),(138,-11),(138,-26),(129,-26)],
'SA':[(129,-26),(141,-26),(141,-38),(137,-38),(135,-35),(132,-32),(129,-32)],
'QLD':[(138,-11),(142,-11),(145,-14),(150,-22),(153.6,-28),(151,-29),(141,-29),(138,-26)],
'NSW':[(141,-29),(153.6,-28),(153.2,-32),(151.2,-35),(149,-37.5),(141,-34)],
'VIC':[(141,-34),(149,-37.5),(150,-38.5),(146,-39),(142,-38),(141,-36)],
'TAS':[(144.5,-40.7),(147.8,-40.8),(148.4,-42),(147,-43.6),(145,-43.3),(144.2,-42)],
'ACT':[(148.75,-35.15),(149.4,-35.15),(149.4,-35.85),(148.75,-35.85)]}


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

def state_page(state, items):
    by_name={}
    for r in items: by_name.setdefault(r['name'].casefold(),r)
    centres=[]
    for name,lat,lon in STATE_CENTRES.get(state,[]):
        r=by_name.get(name.casefold())
        if r: centres.append((name,lat,lon,r['url']))
    minlon,maxlon,minlat,maxlat=STATE_BOUNDS[state]
    def xy(lat,lon): return (45+(lon-minlon)/(maxlon-minlon)*610,35+(maxlat-lat)/(maxlat-minlat)*390)
    dots=''.join(f'<a class="state-map-place" href="@pathto(\'{url.strip("/")}/index\')"><circle cx="{xy(lat,lon)[0]:.1f}" cy="{xy(lat,lon)[1]:.1f}" r="6"/><text x="{xy(lat,lon)[0]+9:.1f}" y="{xy(lat,lon)[1]+4:.1f}">{name}</text></a>' for name,lat,lon,url in centres)
    outline=' '.join(f'{xy(lat,lon)[0]:.1f},{xy(lat,lon)[1]:.1f}' for lon,lat in STATE_SHAPES[state])
    featured=''.join(f'<a class="state-featured-place" href="@pathto(\'{url.strip("/")}/index\')"><strong>{name}</strong><span>Weather →</span></a>' for name,lat,lon,url in centres)
    cards=''.join(f'<a class="location-list-row" href="@pathto(\'{r["url"].strip("/")}/index\')"><strong>{r["name"]}</strong><span>{r["postcode"]}</span></a>' for r in sorted(items,key=lambda x:(x['name'],x['postcode'])))
    return f"""<main class=\"weather-app state-index\"><nav class=\"breadcrumbs\" aria-label=\"Breadcrumb\"><a href=\"@pathto('/')\">Storm</a><span>/</span><span aria-current=\"page\">{STATE_NAMES[state]}</span></nav><section class=\"state-heading\"><p class=\"eyebrow\">{state}</p><h1>{STATE_NAMES[state]} weather</h1><p class=\"location-subtitle\">Weather links across {STATE_NAMES[state]}, with room for statewide warnings and live conditions when Bureau data is connected.</p></section><section class=\"state-overview-grid\"><div class=\"state-map-card\"><div class=\"state-map-title\"><h2>{STATE_NAMES[state]} at a glance</h2><span>Major centres</span></div><svg class=\"state-map\" viewBox=\"0 0 700 460\" role=\"img\" aria-label=\"Major weather locations across {STATE_NAMES[state]}\"><polygon class=\"state-map-land\" points=\"{outline}\"/>{dots}</svg></div><div class=\"state-featured\"><h2>Major places</h2>{featured}</div></section><section class=\"state-all\"><div class=\"section-heading\"><div><p class=\"eyebrow\">All locations</p><h2>Browse by locality</h2></div><p>{len(items):,} locality and postcode weather pages in {STATE_NAMES[state]}.</p></div><div class=\"location-list\">{cards}</div></section></main>"""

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
        state_path.write_text(state_page(state,items),encoding='utf-8')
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
