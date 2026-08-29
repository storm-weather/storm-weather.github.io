#!/usr/bin/env python3
from pathlib import Path
import csv, json, re, sys, urllib.request
ROOT=Path(__file__).resolve().parents[1]
SOURCE_URL='https://raw.githubusercontent.com/schappim/australian-postcodes/master/australian-postcodes.csv'
FULL_CSV_PATH=ROOT/'data/australian-postcodes.csv'
DATED_CSV_PATH=ROOT/'data/australian-postcodes-2026-05-27.csv'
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
STATE_CENTRE_ALIASES={'QLD':{'Brisbane':'Brisbane City','Gold Coast':'Surfers Paradise'}}
STATE_LABELS={
'QLD':{'Brisbane':(-12,-10),'Gold Coast':(-12,18),'Toowoomba':(-12,6)},
'SA':{'Adelaide':(-14,-8),'Mount Gambier':(12,6),'Whyalla':(13,12),'Port Augusta':(-13,-9),'Port Lincoln':(-13,7),'Murray Bridge':(13,4),'Victor Harbor':(13,15),'Coober Pedy':(12,5)},
'TAS':{'Burnie':(10,-8),'Ulverstone':(10,17),'Devonport':(10,-12),'Launceston':(10,5),'St Helens':(10,5),'Queenstown':(10,5),'Hobart':(10,5)},
'NT':{'Darwin':(10,-8),'Palmerston':(10,17),'Katherine':(10,5),'Tennant Creek':(10,5),'Alice Springs':(10,5),'Nhulunbuy':(10,5)}
}
STATE_MARKER_OFFSETS={
'SA':{'Adelaide':(-8,-7),'Whyalla':(8,8),'Port Augusta':(-7,-7),'Murray Bridge':(10,1),'Victor Harbor':(-2,10)}
}

STATE_BOUNDS={'NSW':(140.8,154,-37.6,-28),'VIC':(140.7,150.2,-39.4,-33.8),'QLD':(137.8,154,-29.3,-10.3),'WA':(112.5,129.2,-35.5,-13),'SA':(128.8,141.2,-38.2,-25.8),'TAS':(143.7,148.7,-43.8,-39.4),'NT':(128.7,138.2,-26.2,-10.5),'ACT':(148.7,149.5,-35.95,-35.05)}
STATE_SHAPES={'WA': [(125.08818, -32.72931),
        (124.22446, -32.96007),
        (124.02666, -33.48094),
        (123.65744, -33.88973),
        (122.8135, -33.9161),
        (122.18054, -34.00181),
        (121.29704, -33.82379),
        (120.57838, -33.92929),
        (119.89268, -33.97544),
        (119.29928, -34.50949),
        (119.00918, -34.46334),
        (118.50809, -34.74685),
        (118.02678, -35.06333),
        (117.29492, -35.02377),
        (116.62241, -35.02377),
        (115.56748, -34.38422),
        (115.02683, -34.19961),
        (115.04661, -33.62599),
        (115.5477, -33.48754),
        (115.71253, -33.25677),
        (115.67957, -32.90073),
        (115.80484, -32.20185),
        (115.69275, -31.61504),
        (115.1587, -30.59968),
        (114.99387, -30.03266),
        (115.04002, -29.45904),
        (114.64442, -28.8129),
        (114.61805, -28.5162),
        (114.1763, -28.1206),
        (114.05103, -27.336),
        (113.47741, -26.54481),
        (113.33895, -26.11625),
        (113.7807, -26.5514),
        (113.43785, -25.62175),
        (113.93894, -25.91185),
        (114.23564, -26.30086),
        (114.21586, -25.78658),
        (113.72136, -25.00198),
        (113.62246, -24.6855),
        (113.3917, -24.38221),
        (113.50379, -23.8086),
        (113.70818, -23.55805),
        (113.84664, -23.05696),
        (113.73455, -22.47675),
        (114.14993, -21.75809),
        (114.22245, -22.51631),
        (114.65102, -21.83061),
        (115.46199, -21.49436),
        (115.94989, -21.06579),
        (116.71471, -20.70316),
        (117.16306, -20.62404),
        (117.43997, -20.74931),
        (118.23117, -20.3735),
        (118.83775, -20.26141),
        (118.9894, -20.04383),
        (119.25313, -19.95153),
        (119.80696, -19.9779),
        (120.85529, -19.6812),
        (121.40254, -19.23945),
        (121.65308, -18.7054),
        (122.23988, -18.19771),
        (122.28604, -17.79552),
        (122.31241, -17.25487),
        (123.0113, -16.40434),
        (123.43327, -17.26806),
        (123.86183, -17.07026),
        (123.50579, -16.59555),
        (123.81568, -16.11424),
        (124.25743, -16.32522),
        (124.3827, -15.56699),
        (124.92335, -15.0725),
        (125.1673, -14.68349),
        (125.66839, -14.51207),
        (125.68817, -14.22856),
        (126.12333, -14.34724),
        (126.14311, -14.09669),
        (126.58486, -13.95164),
        (127.06617, -13.81977),
        (127.80461, -14.27471),
        (128.35845, -14.86811),
        (128.98481, -14.8747),
        (129.0, -14.87689),
        (129.0, -31.73905),
        (128.23977, -31.9513),
        (127.10573, -32.28097),
        (126.1497, -32.21503)],
 'NT': [(129.62436, -14.96701),
        (129.40678, -14.41976),
        (129.88809, -13.62198),
        (130.33643, -13.35824),
        (130.18479, -13.1077),
        (130.61995, -12.53408),
        (131.22653, -12.18464),
        (131.73421, -12.30332),
        (132.57815, -12.11211),
        (132.55837, -11.60443),
        (131.82652, -11.27477),
        (132.35398, -11.12972),
        (133.0199, -11.37367),
        (133.55396, -11.78904),
        (134.3913, -12.03959),
        (134.68141, -11.94069),
        (135.30118, -12.25057),
        (135.88139, -11.96047),
        (136.2572, -12.04618),
        (136.49456, -11.85498),
        (136.9495, -12.34947),
        (136.68577, -12.89012),
        (136.30336, -13.29231),
        (135.9605, -13.32528),
        (136.07918, -13.72747),
        (135.78249, -14.22196),
        (135.42645, -14.71646),
        (135.49897, -14.99997),
        (136.29676, -15.54721),
        (137.06818, -15.87029),
        (137.58245, -16.21314),
        (138.0, -16.5579),
        (138.0, -26.0),
        (129.0, -26.0),
        (129.0, -14.87689)],
 'SA': [(140.64174, -38.01712),
        (139.989, -37.40395),
        (139.80439, -36.64572),
        (139.57362, -36.13804),
        (139.08572, -35.73585),
        (138.1231, -35.61057),
        (138.44617, -35.12926),
        (138.20881, -34.38422),
        (137.72091, -35.07652),
        (136.83082, -35.26113),
        (137.35169, -34.70729),
        (137.50333, -34.12708),
        (137.89234, -33.63918),
        (137.81322, -32.90073),
        (136.99565, -33.75127),
        (136.36929, -34.09412),
        (135.98688, -34.8919),
        (135.20887, -34.47653),
        (135.24184, -33.94907),
        (134.61548, -33.2238),
        (134.08801, -32.84799),
        (134.27262, -32.61722),
        (132.99353, -32.01064),
        (132.28805, -31.98427),
        (131.32543, -31.49636),
        (129.53865, -31.58867),
        (129.0, -31.73905),
        (129.0, -26.0),
        (141.0, -26.0),
        (141.0, -38.12509)],
 'QLD': [(138.30112, -16.80653),
         (138.58463, -16.80653),
         (139.1055, -17.06367),
         (139.26374, -17.37355),
         (140.21317, -17.70981),
         (140.8725, -17.36696),
         (141.0703, -16.8329),
         (141.27469, -16.39115),
         (141.39996, -15.83732),
         (141.70325, -15.04613),
         (141.56479, -14.55822),
         (141.63732, -14.26812),
         (141.51864, -13.7011),
         (141.65051, -12.94287),
         (141.84171, -12.73848),
         (141.69007, -12.40881),
         (141.92743, -11.87476),
         (142.11863, -11.32751),
         (142.145, -11.044),
         (142.51423, -10.66819),
         (142.79774, -11.15609),
         (142.86367, -11.78245),
         (143.11422, -11.90772),
         (143.16037, -12.3231),
         (143.523, -12.83738),
         (143.59553, -13.3978),
         (143.56256, -13.76044),
         (143.92519, -14.54504),
         (144.56474, -14.16922),
         (144.8944, -14.59119),
         (145.37571, -14.98679),
         (145.27022, -15.42854),
         (145.4878, -16.28566),
         (145.63944, -16.78675),
         (145.88999, -16.90543),
         (146.16031, -17.76256),
         (146.06141, -18.27683),
         (146.38448, -18.95594),
         (147.47238, -19.4834),
         (148.17786, -19.95812),
         (148.85037, -20.39328),
         (148.71851, -20.63064),
         (149.29212, -21.26359),
         (149.68113, -22.34489),
         (150.07672, -22.12072),
         (150.48551, -22.55587),
         (150.72946, -22.40423),
         (150.90088, -23.45915),
         (151.60636, -24.07892),
         (152.07449, -24.45474),
         (152.85249, -25.26571),
         (153.13601, -26.07009),
         (153.16238, -26.64371),
         (153.08985, -27.26348),
         (153.57116, -28.10742),
         (153.56737, -28.16428),
         (152.8, -28.5),
         (151.6, -29.0),
         (148.0, -29.0),
         (145.0, -29.0),
         (141.0, -29.0),
         (141.0, -26.0),
         (138.0, -26.0),
         (138.0, -16.5579)],
 'NSW': [(153.51182, -28.99751),
         (153.3404, -29.45904),
         (153.07007, -30.34913),
         (153.08985, -30.92275),
         (152.89205, -31.64142),
         (152.4503, -32.55129),
         (151.71186, -33.03919),
         (151.34263, -33.8172),
         (151.01297, -34.3117),
         (150.71627, -35.17542),
         (150.32727, -35.66991),
         (150.07672, -36.42155),
         (149.94486, -37.10725),
         (149.9976, -37.42373),
         (149.42399, -37.77317),
         (149.0, -37.78564),
         (149.0, -36.0),
         (147.7, -36.0),
         (146.5, -35.8),
         (145.2, -35.2),
         (143.5, -34.7),
         (141.0, -34.0),
         (141.0, -29.0),
         (145.0, -29.0),
         (148.0, -29.0),
         (151.6, -29.0),
         (153.56467, -28.20478)],
 'VIC': [(149.42399, -37.77317),
         (148.30313, -37.80614),
         (147.38007, -38.22151),
         (146.92513, -38.60392),
         (146.31855, -39.03249),
         (145.4878, -38.59074),
         (144.87462, -38.41931),
         (145.03286, -37.89844),
         (144.48562, -38.08305),
         (143.60871, -38.80831),
         (142.74499, -38.53799),
         (142.17797, -38.37975),
         (141.60435, -38.30723),
         (141.0, -38.12509),
         (141.0, -34.0),
         (141.45, -34.12),
         (142.15, -34.08),
         (142.65, -34.18),
         (143.15, -34.42),
         (143.65, -34.85),
         (144.15, -35.12),
         (144.75, -35.36),
         (145.25, -35.62),
         (145.85, -35.86),
         (146.45, -36.02),
         (147.05, -36.08),
         (147.7, -36.0),
         (149.0, -36.0),
         (149.86108, -37.50689)],
 'TAS': [(147.68995, -40.80608), (148.28994, -40.87861), (148.36247, -42.0654), (148.01962, -42.40825), (147.91413, -43.21263), (147.56468, -42.93571), (146.87239, -43.6346), (146.6614, -43.58185), (146.04823, -43.54888), (145.43505, -42.69176), (145.29659, -42.03243), (144.71638, -41.16212), (144.74276, -40.70718), (145.39549, -40.79289), (146.3647, -41.13574), (146.90535, -40.99728), (147.68995, -40.80608)],
 'ACT': [(149.45, -35.95), (149.45, -35.1), (148.75, -35.1), (148.75, -35.95)]}

STATE_NAMES={'ACT':'Australian Capital Territory','NSW':'New South Wales','NT':'Northern Territory','QLD':'Queensland','SA':'South Australia','TAS':'Tasmania','VIC':'Victoria','WA':'Western Australia'}

def slugify(s):
    s=s.lower().replace('&',' and ')
    return re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',s)).strip('-')

def titlecase(s):
    return ' '.join(x if x in {'NSW','ACT','NT','QLD','SA','TAS','VIC','WA'} else x.capitalize() for x in s.split())

def load_rows():
    if '--refresh' in sys.argv:
        try:
            FULL_CSV_PATH.parent.mkdir(parents=True,exist_ok=True)
            urllib.request.urlretrieve(SOURCE_URL, FULL_CSV_PATH)
        except Exception as e:
            print(f'warning: could not refresh locality source: {e}', file=sys.stderr)
    rows=[]
    csv_path=FULL_CSV_PATH if FULL_CSV_PATH.exists() and FULL_CSV_PATH.stat().st_size>1000 else DATED_CSV_PATH
    if csv_path.exists() and csv_path.stat().st_size>1000:
        with csv_path.open(newline='',encoding='utf-8-sig') as f:
            for raw in csv.DictReader(f):
                r={str(k).lower():v for k,v in raw.items()}
                if r.get('category') and r['category']!='Delivery Area': continue
                lat_raw=(r.get('lat') or '').strip(); lon_raw=(r.get('lon') or r.get('lan') or '').strip()
                try: lat=float(lat_raw) if lat_raw and float(lat_raw)!=0 else None
                except ValueError: lat=None
                try: lon=float(lon_raw) if lon_raw and float(lon_raw)!=0 else None
                except ValueError: lon=None
                rows.append({'name':titlecase(r['suburb'].strip()),'state':r['state'].strip(),'postcode':r['postcode'].zfill(4),'lat':lat,'lon':lon,'source':csv_path.name})
    else:
        for name,state,postcode,lat,lon in json.loads(SEED_PATH.read_text()):
            rows.append({'name':name,'state':state,'postcode':postcode,'lat':lat,'lon':lon,'source':'seed-fallback'})
    # Backfill well-known centres when the dated snapshot has no coordinates.
    centre_lookup={}
    for state, centres in STATE_CENTRES.items():
        aliases=STATE_CENTRE_ALIASES.get(state,{})
        for display,lat,lon in centres:
            centre_lookup[(state,display.casefold())]=(lat,lon)
            centre_lookup[(state,aliases.get(display,display).casefold())]=(lat,lon)
    for row in rows:
        if row.get('lat') is None or row.get('lon') is None:
            coords=centre_lookup.get((row['state'],row['name'].casefold()))
            if coords: row['lat'],row['lon']=coords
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
  <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="@pathto('/')">Storm</a><span>/</span><a href="@pathto('weather/{r['state'].lower()}/index')">{STATE_NAMES[r['state']]}</a><span>/</span><span aria-current="page">{r['name']}</span></nav>
  <section class="location-heading">
    <div><p class="eyebrow">{r['state']} {r['postcode']}</p><h1>{r['name']} weather</h1><p class="location-subtitle">Current conditions, today at a glance and the next seven days.</p></div>
    <button class="icon-button favourite-button" type="button" data-favourite aria-label="Add {r['name']} to favourites"><span aria-hidden="true">☆</span></button>
  </section>
  <div class="view-tabs" role="tablist" aria-label="{r['name']} weather views">
    <button class="view-tab is-active" role="tab" aria-controls="weather-view" data-view="today" aria-selected="true" tabindex="0">Today</button>
    <button class="view-tab" role="tab" aria-controls="weather-view" data-view="forecast" aria-selected="false" tabindex="-1">Forecast</button>
    <button class="view-tab" role="tab" aria-controls="weather-view" data-view="radar" aria-selected="false" tabindex="-1">Radar</button>
    <button class="view-tab" role="tab" aria-controls="weather-view" data-view="observations" aria-selected="false" tabindex="-1">Observations</button>
    <button class="view-tab" role="tab" aria-controls="weather-view" data-view="warnings" aria-selected="false" tabindex="-1">Warnings</button>
  </div>
  <section id="weather-view" class="weather-view" role="tabpanel" tabindex="-1" aria-live="polite">
    <div class="weather-loading"><span class="loading-pulse"></span><div><strong>Loading {r['name']} weather</strong><span>Preparing the latest forecast.</span></div></div>
  </section>
  <noscript><div class="notice-card">Storm needs JavaScript to load live weather. This page still provides a stable link for {r['name']}, {r['state']} {r['postcode']}.</div></noscript>
</main>'''

def state_page(state, items):
    by_name={}
    for r in items: by_name.setdefault(r['name'].casefold(),r)
    centres=[]
    for name,lat,lon in STATE_CENTRES.get(state,[]):
        lookup=STATE_CENTRE_ALIASES.get(state,{}).get(name,name)
        r=by_name.get(lookup.casefold())
        if not r:
            candidates=[x for x in items if x['name'].casefold().startswith(lookup.casefold())]
            if candidates: r=min(candidates,key=lambda x: abs((x.get('lat') or lat)-lat)+abs((x.get('lon') or lon)-lon))
        if r: centres.append((name,lat,lon,r['url']))
    shape=STATE_SHAPES[state]
    minlon=min(lon for lon,lat in shape); maxlon=max(lon for lon,lat in shape)
    minlat=min(lat for lon,lat in shape); maxlat=max(lat for lon,lat in shape)
    width,height,pad=700,460,34
    sx=(width-2*pad)/(maxlon-minlon or 1); sy=(height-2*pad)/(maxlat-minlat or 1); scale=min(sx,sy)
    mapw=(maxlon-minlon)*scale; maph=(maxlat-minlat)*scale
    ox=(width-mapw)/2; oy=(height-maph)/2
    def xy(lat,lon):
        return (ox+(lon-minlon)*scale, oy+(maxlat-lat)*scale)
    outline=' '.join(f'{xy(lat,lon)[0]:.1f},{xy(lat,lon)[1]:.1f}' for lon,lat in shape)
    state_shape=f'<polygon class="state-map-land" points="{outline}"/>'
    if state=='TAS':
        pts=[xy(lat,lon) for lon,lat in shape]
        mids=[((pts[i][0]+pts[(i+1)%len(pts)][0])/2,(pts[i][1]+pts[(i+1)%len(pts)][1])/2) for i in range(len(pts))]
        d=f'M {mids[-1][0]:.1f},{mids[-1][1]:.1f} '+ ' '.join(f'Q {pts[i][0]:.1f},{pts[i][1]:.1f} {mids[i][0]:.1f},{mids[i][1]:.1f}' for i in range(len(pts)))+' Z'
        state_shape=f'<path class="state-map-land" d="{d}"/>'
    dot_parts=[]
    for name,lat,lon,url in centres:
        x,y=xy(lat,lon)
        mx,my=STATE_MARKER_OFFSETS.get(state,{}).get(name,(0,0)); x+=mx; y+=my
        dx,dy=STATE_LABELS.get(state,{}).get(name,(9,4)); anchor='end' if dx<0 else 'start'
        location_id='/'.join(url.strip('/').split('/')[1:]).replace('/','-')
        dot_parts.append(f'<g class="state-map-place" data-location-id="{location_id}" data-location-name="{name}" data-x="{x:.1f}" data-y="{y:.1f}"><g data-state-weather-marker aria-hidden="true"></g><a class="state-map-name-link" href="@pathto(\'{url.strip("/")}/index\')"><text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{anchor}">{name}</text></a></g>')
    dots=''.join(dot_parts)
    featured=''.join(f'<a class="state-featured-place" href="@pathto(\'{url.strip("/")}/index\')"><strong>{name}</strong><span>Weather →</span></a>' for name,lat,lon,url in centres)
    return f"""<main class=\"weather-app state-index\" data-state-index=\"{state}\"><nav class=\"breadcrumbs\" aria-label=\"Breadcrumb\"><a href=\"@pathto('/')\">Storm</a><span>/</span><span aria-current=\"page\">{STATE_NAMES[state]}</span></nav><section class=\"state-heading\"><p class=\"eyebrow\">{state}</p><h1>{STATE_NAMES[state]} weather</h1></section><section class=\"state-overview-grid\"><div class=\"state-map-card\"><div class=\"state-map-title\"><h2>{STATE_NAMES[state]} at a glance</h2><span>Major centres</span></div><svg class=\"state-map\" viewBox=\"0 0 700 460\" role=\"img\" aria-label=\"Major weather locations across {STATE_NAMES[state]}\">{state_shape}{dots}</svg></div><div class=\"state-featured\"><h2>Major places</h2>{featured}</div></section><section class=\"state-all\"><div class=\"section-heading\"><div><p class=\"eyebrow\">All locations</p><h2>Browse by locality</h2></div><p>{len(items):,} localities and postcodes</p></div><div class=\"location-list paged-location-list\" data-state-localities aria-live=\"polite\"></div><div class=\"location-pagination\" data-state-pagination hidden><button type=\"button\" data-page-prev>← Previous</button><label class=\"page-jump\">Page <input type=\"number\" min=\"1\" step=\"1\" inputmode=\"numeric\" data-page-input aria-label=\"Go to locality page\"> <span data-page-total></span></label><button type=\"button\" data-page-next>Next →</button></div></section></main>"""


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
      {'name':'assets/data/weather-fixtures','title':'weather fixtures','content-ext':'.json','output-ext':'.json'},
      {'name':'starred/index','title':'Starred locations | Storm','template':'templates/template.html'}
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
    (ROOT/'content/assets/data/location-search.json').write_text(json.dumps({'count':len(rows),'locations':[[r['name'],r['state'],r['postcode'],r['url'],r.get('lat'),r.get('lon')] for r in rows]},separators=(',',':')),encoding='utf-8')
    # Static sitemap is generated alongside the page catalogue. Replace the host only if Storm moves domains.
    urls=['https://storm-weather.github.io/']+[f"https://storm-weather.github.io/weather/{s.lower()}/" for s in sorted(by_state)]+[f"https://storm-weather.github.io{r['url']}" for r in rows]
    sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls)+'</urlset>\n'
    (ROOT/'content/sitemap.xml').write_text(sitemap,encoding='utf-8')
    tracked.append({'name':'sitemap','title':'sitemap','content-ext':'.xml','output-ext':'.xml','template':''})
    cfg={'tracked':tracked}
    (ROOT/'.nift/tracked.json').write_text(json.dumps(cfg,indent=2)+'\n')
    print(f'generated {len(rows)} locality pages')
if __name__=='__main__': main()
