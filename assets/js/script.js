(()=>{'use strict';
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const state={locations:null,fixtures:null,locationPromise:null,activeSearch:-1};
const asset=(file)=>{const script=$('script[src*="assets/js/script"]');if(!script)return `/assets/data/${file}`;return new URL(`../data/${file}`,script.src).href};
const BOM_WARNINGS={
  NSW:'https://www.bom.gov.au/fwo/IDZ00054.warnings_nsw.xml',
  VIC:'https://www.bom.gov.au/fwo/IDZ00059.warnings_vic.xml',
  QLD:'https://www.bom.gov.au/fwo/IDZ00056.warnings_qld.xml',
  WA:'https://www.bom.gov.au/fwo/IDZ00060.warnings_wa.xml',
  SA:'https://www.bom.gov.au/fwo/IDZ00057.warnings_sa.xml',
  TAS:'https://www.bom.gov.au/fwo/IDZ00058.warnings_tas.xml',
  NT:'https://www.bom.gov.au/fwo/IDZ00055.warnings_nt.xml',
  ACT:'https://www.bom.gov.au/fwo/IDZ00085.warnings_act.xml'
};
const AU_BOUNDS={minLon:113.33895307826242,maxLon:153.56946902894418,minLat:-43.6345972633621,maxLat:-10.668185723516686,width:760,height:560,pad:30};
function projectAustralia(lon,lat){const b=AU_BOUNDS,s=Math.min((b.width-2*b.pad)/(b.maxLon-b.minLon),(b.height-2*b.pad)/(b.maxLat-b.minLat));return {x:b.pad+(lon-b.minLon)*s,y:b.height-b.pad-(lat-b.minLat)*s}}
const RADAR_STATE_CENTRES={ACT:[-35.2809,149.13],NSW:[-32.8,147.0],NT:[-19.5,133.3],QLD:[-22.2,144.5],SA:[-30.0,135.7],TAS:[-42.0,146.6],VIC:[-36.9,144.3],WA:[-25.7,121.6]};
const major=[
  {id:'wa-perth-6000',name:'Perth',state:'WA',url:'/weather/wa/perth-6000/',lat:-31.9523,lon:115.8613},
  {id:'nt-darwin-city-0800',name:'Darwin',state:'NT',url:'/weather/nt/darwin-city-0800/',lat:-12.4634,lon:130.8456},
  {id:'sa-adelaide-5000',name:'Adelaide',state:'SA',url:'/weather/sa/adelaide-5000/',lat:-34.9285,lon:138.6007},
  {id:'vic-melbourne-3000',name:'Melbourne',state:'VIC',url:'/weather/vic/melbourne-3000/',lat:-37.8136,lon:144.9631},
  {id:'tas-hobart-7000',name:'Hobart',state:'TAS',url:'/weather/tas/hobart-7000/',lat:-42.8821,lon:147.3272},
  {id:'act-canberra-2600',name:'Canberra',state:'ACT',url:'/weather/act/canberra-2600/',lat:-35.2809,lon:149.1300},
  {id:'nsw-sydney-2000',name:'Sydney',state:'NSW',url:'/weather/nsw/sydney-2000/',lat:-33.8688,lon:151.2093},
  {id:'qld-brisbane-city-4000',name:'Brisbane',state:'QLD',url:'/weather/qld/brisbane-city-4000/',lat:-27.4698,lon:153.0251}
];
function resolvedTheme(choice){return choice==='system'?(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'):choice}
function applyTheme(choice,persist=true){document.documentElement.dataset.theme=choice;document.documentElement.dataset.resolvedTheme=resolvedTheme(choice);$$('[data-theme-choice]').forEach(b=>b.classList.toggle('is-active',b.dataset.themeChoice===choice));if(persist)try{localStorage.setItem('storm-theme',choice)}catch{}}
function initTheme(){let choice='system';try{choice=localStorage.getItem('storm-theme')||'system'}catch{}applyTheme(choice,false);$$('[data-theme-choice]').forEach(b=>b.addEventListener('click',()=>applyTheme(b.dataset.themeChoice)));matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change',()=>{if(document.documentElement.dataset.theme==='system')applyTheme('system',false)})}
function initDesktopStates(){const details=$('.desktop-states');if(!details)return;document.addEventListener('click',e=>{if(details.open&&!details.contains(e.target))details.open=false});document.addEventListener('keydown',e=>{if(e.key==='Escape')details.open=false})}
function initMenu(){const btn=$('.menu-button'),menu=$('#mobile-menu');if(!btn||!menu)return;const desktopSearch=$('.header-inner>.global-search'),slot=$('.mobile-search-slot');let placeholder=null;function open(){placeholder=document.createComment('search-slot');desktopSearch?.before(placeholder);if(desktopSearch)slot.append(desktopSearch);menu.hidden=false;btn.setAttribute('aria-expanded','true');btn.setAttribute('aria-label','Close navigation');document.body.classList.add('menu-open');$('#storm-search',menu)?.focus()}function close(){if(placeholder&&desktopSearch){placeholder.replaceWith(desktopSearch);placeholder=null}menu.hidden=true;btn.setAttribute('aria-expanded','false');btn.setAttribute('aria-label','Open navigation');document.body.classList.remove('menu-open');btn.focus()}btn.addEventListener('click',()=>menu.hidden?open():close());menu.addEventListener('click',e=>{if(e.target.closest('a'))close()});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!menu.hidden)close()})}
function escapeHtml(v){return String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function normalize(v){return (v||'').toLowerCase().normalize('NFKD').replace(/[^a-z0-9 ]+/g,' ').replace(/\s+/g,' ').trim()}
async function loadLocations(){if(state.locations)return state.locations;if(state.locationPromise)return state.locationPromise;state.locationPromise=fetch(asset('location-search.json')).then(r=>{if(!r.ok)throw new Error(`location catalogue ${r.status}`);return r.json()}).then(d=>state.locations=(d.locations||[]).map(r=>({name:r[0],state:r[1],postcode:r[2],url:r[3],lat:r[4],lon:r[5]}))).catch(err=>{state.locationPromise=null;throw err});return state.locationPromise}
function scoreLocation(loc,q){const n=normalize(loc.name),stateCode=loc.state.toLowerCase(),pc=loc.postcode;if(!q)return 0;if(pc===q)return 130;if(pc.startsWith(q)&&/^\d+$/.test(q))return 115;if(n===q)return 110;if(`${n} ${stateCode}`===q)return 108;if(n.startsWith(q))return 92;if(`${n} ${stateCode}`.startsWith(q))return 88;if(n.includes(q))return 65;const words=q.split(' ');if(words.every(w=>n.includes(w)||stateCode===w||pc.startsWith(w)))return 56;return 0}
function resultsFor(query){const q=normalize(query);if(q.length<2||!state.locations)return [];return state.locations.map(l=>[scoreLocation(l,q),l]).filter(x=>x[0]>0).sort((a,b)=>b[0]-a[0]||a[1].name.localeCompare(b[1].name)||a[1].state.localeCompare(b[1].state)||a[1].postcode.localeCompare(b[1].postcode)).slice(0,14).map(x=>x[1])}
function bindSearch(root){const input=$('input',root),results=$('.search-results',root);if(!input||!results)return;let loading=false;async function ensure(){if(state.locations)return true;if(loading)return false;loading=true;results.hidden=false;results.innerHTML='<div class="search-result"><span><strong>Loading locations…</strong><span>Town, suburb and postcode catalogue</span></span></div>';try{await loadLocations();return true}catch(err){console.error('Storm location search unavailable',err);results.innerHTML=`<div class="search-result"><span><strong>Search unavailable</strong><span>${location.protocol==='file:'?'Serve Storm over HTTP for location search.':'The local catalogue could not be loaded.'}</span></span></div>`;return false}finally{loading=false}}async function render(){if(!(await ensure()))return;const found=resultsFor(input.value);state.activeSearch=-1;results.innerHTML=found.length?found.map((l,i)=>`<button type="button" class="search-result" role="option" data-i="${i}" data-url="${l.url}" aria-selected="false"><span><strong>${escapeHtml(l.name)}</strong><span>${l.state} ${l.postcode}</span></span><span>→</span></button>`).join(''):'<div class="search-result"><span><strong>No matching place</strong><span>Try a suburb, town, state or postcode.</span></span></div>';results.hidden=false;input.setAttribute('aria-expanded','true')}input.addEventListener('focus',()=>{if(input.value.length>=2)render();else loadLocations().catch(()=>{})});input.addEventListener('input',render);input.addEventListener('keydown',e=>{const items=$$('.search-result[data-url]',results);if(e.key==='ArrowDown'&&items.length){e.preventDefault();state.activeSearch=Math.min(state.activeSearch+1,items.length-1)}else if(e.key==='ArrowUp'&&items.length){e.preventDefault();state.activeSearch=Math.max(state.activeSearch-1,0)}else if(e.key==='Enter'&&state.activeSearch>=0){e.preventDefault();location.href=items[state.activeSearch].dataset.url;return}else if(e.key==='Escape'){results.hidden=true;input.setAttribute('aria-expanded','false');return}else{return}items.forEach((el,i)=>el.setAttribute('aria-selected',String(i===state.activeSearch)));items[state.activeSearch]?.scrollIntoView({block:'nearest'})});results.addEventListener('click',e=>{const item=e.target.closest('[data-url]');if(item)location.href=item.dataset.url});document.addEventListener('click',e=>{if(!root.contains(e.target)){results.hidden=true;input.setAttribute('aria-expanded','false')}})}
function cloneSearchIntoHome(){const source=$('.header-inner>.global-search');if(!source)return;[$('[data-home-search-anchor]')].forEach(slot=>{if(!slot)return;const clone=source.cloneNode(true),input=$('input',clone),results=$('.search-results',clone),id=`storm-search-${Math.random().toString(36).slice(2,8)}`;input.id=id;results.id=`${id}-results`;input.setAttribute('aria-controls',results.id);slot.append(clone);bindSearch(clone)})}
function conditionKey(condition=''){const c=condition.toLowerCase();if(/thunder|storm/.test(c))return'storm';if(/rain|shower|drizzle/.test(c))return'rain';if(/fog|mist/.test(c))return'fog';if(/cloud|overcast/.test(c))return'cloud';if(/clear|sun/.test(c))return'sun';return'partly'}
function iconSvg(condition,label=''){const key=conditionKey(condition),aria=label?`role="img" aria-label="${escapeHtml(label)}"`:'aria-hidden="true"';if(key==='sun')return `<svg class="weather-icon icon-sun" ${aria} viewBox="0 0 48 48"><circle cx="24" cy="24" r="9" fill="currentColor"/><g stroke="currentColor" stroke-width="3" stroke-linecap="round"><path d="M24 4v6M24 38v6M4 24h6M38 24h6M9.8 9.8l4.3 4.3M33.9 33.9l4.3 4.3M38.2 9.8l-4.3 4.3M14.1 33.9l-4.3 4.3"/></g></svg>`;if(key==='storm')return `<svg class="weather-icon icon-storm" ${aria} viewBox="0 0 48 48"><path d="M14 34h22a8 8 0 0 0 1-15.9A13 13 0 0 0 12.3 15 9.5 9.5 0 0 0 14 34Z" fill="none" stroke="currentColor" stroke-width="3"/><path d="M24 34l-4 8h6l-2 4 9-11h-6l2-1Z" fill="currentColor"/></svg>`;if(key==='rain')return `<svg class="weather-icon icon-rain" ${aria} viewBox="0 0 48 48"><path d="M14 31h22a8 8 0 0 0 1-15.9A13 13 0 0 0 12.3 12 9.5 9.5 0 0 0 14 31Z" fill="none" stroke="currentColor" stroke-width="3"/><g stroke="currentColor" stroke-width="3" stroke-linecap="round"><path d="M16 37l-2 5M25 37l-2 5M34 37l-2 5"/></g></svg>`;if(key==='fog')return `<svg class="weather-icon icon-cloud" ${aria} viewBox="0 0 48 48"><path d="M14 27h22a8 8 0 0 0 1-15.9A13 13 0 0 0 12.3 8 9.5 9.5 0 0 0 14 27Z" fill="none" stroke="currentColor" stroke-width="3"/><g stroke="currentColor" stroke-width="3" stroke-linecap="round"><path d="M9 34h30M13 41h22"/></g></svg>`;if(key==='cloud')return `<svg class="weather-icon icon-cloud" ${aria} viewBox="0 0 48 48"><path d="M14 35h22a8 8 0 0 0 1-15.9A13 13 0 0 0 12.3 16 9.5 9.5 0 0 0 14 35Z" fill="currentColor" opacity=".9"/></svg>`;return `<svg class="weather-icon" ${aria} viewBox="0 0 48 48"><g class="icon-sun" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><circle cx="18" cy="17" r="7" fill="currentColor" stroke="none"/><path d="M18 4v4M18 26v4M5 17h4M27 17h4M8.8 7.8l2.8 2.8M24.4 23.4l2.8 2.8M27.2 7.8l-2.8 2.8"/></g><path class="icon-cloud" d="M16 38h21a7 7 0 0 0 .8-13.9A11.5 11.5 0 0 0 16 21.3 8.4 8.4 0 0 0 16 38Z" fill="currentColor"/></svg>`}

function mapGlyph(condition,x,y){
  const key=conditionKey(condition),cls=`map-weather-glyph icon-${key}`,tx=Number(x),ty=Number(y);
  if(key==='sun')return `<g class="${cls}" transform="translate(${tx} ${ty})" aria-hidden="true"><circle r="6" fill="currentColor"/><g stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M0-13v4M0 9v4M-13 0h4M9 0h4M-9-9l3 3M6 6l3 3M9-9L6-6M-6 6l-3 3"/></g></g>`;
  if(key==='rain')return `<g class="${cls}" transform="translate(${tx} ${ty})" aria-hidden="true"><path d="M-8 3h16a6 6 0 0 0 .8-11.9A9.5 9.5 0 0 0-9-11a7 7 0 0 0 1 14Z" fill="none" stroke="currentColor" stroke-width="2.4"/><g stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M-6 8l-2 5M0 8l-2 5M6 8l-2 5"/></g></g>`;
  if(key==='storm')return `<g class="${cls}" transform="translate(${tx} ${ty})" aria-hidden="true"><path d="M-8 2h16a6 6 0 0 0 .8-11.9A9.5 9.5 0 0 0-9-12a7 7 0 0 0 1 14Z" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M1 3l-4 7h4l-2 5 8-9H3l2-3Z" fill="currentColor"/></g>`;
  if(key==='fog')return `<g class="${cls}" transform="translate(${tx} ${ty})" aria-hidden="true"><path d="M-8-2h16a6 6 0 0 0 .8-11.9A9.5 9.5 0 0 0-9-16a7 7 0 0 0 1 14Z" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M-10 5h20M-7 11h14" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></g>`;
  return `<g class="${cls}" transform="translate(${tx} ${ty})" aria-hidden="true"><path d="M-8 5h16a6 6 0 0 0 .8-11.9A9.5 9.5 0 0 0-9-9a7 7 0 0 0 1 14Z" fill="currentColor"/></g>`;
}

function weatherFor(id){
  const d=state.fixtures?.defaults||{},explicit=state.fixtures?.cities?.[id];
  if(explicit)return {...d,...explicit};
  const rnd=seeded(id+'weather'),conditions=['Mostly sunny','Partly cloudy','Cloudy','Possible shower','Showers'];
  const condition=conditions[Math.floor(rnd()*conditions.length)],rainy=/shower|rain/i.test(condition);
  const temperature=Math.round((d.temperature||18)+(rnd()-.5)*12);
  const min=Math.round(temperature-4-rnd()*3),max=Math.round(temperature+3+rnd()*4);
  return {...d,condition,temperature,feelsLike:Math.round(temperature-(rnd()*3)),min,max,
    rainChance:rainy?Math.round(35+rnd()*55):Math.round(5+rnd()*28),
    rainMin:rainy?Math.round(rnd()*5)/10:0,rainMax:rainy?Math.round((.5+rnd()*4)*10)/10:Math.round(rnd()*4)/10,
    windSpeed:Math.round(8+rnd()*28),windGust:Math.round(18+rnd()*35),humidity:Math.round(38+rnd()*50),
    uv:Math.round(2+rnd()*9),warnings:[]};
}
function seeded(id){let h=2166136261;for(const c of id){h^=c.charCodeAt(0);h=Math.imul(h,16777619)}return()=>((h=Math.imul(h^h>>>15,2246822519))>>>0)/4294967295}
function forecastHours(loc,w,count=48){const rnd=seeded(loc.id+'forecast'),base=new Date();base.setMinutes(0,0,0);const conditions=[w.condition,'Partly cloudy','Cloudy',w.rainChance>45?'Possible shower':'Mostly sunny'];return Array.from({length:count},(_,i)=>{const d=new Date(base.getTime()+i*3600000),dayCycle=Math.sin(((d.getHours()-7)/24)*Math.PI*2),rainWave=Math.max(0,Math.sin((i+3)/5));const chance=Math.round(Math.max(3,Math.min(95,w.rainChance*.45+rainWave*w.rainChance*.8+(rnd()-.5)*12)));const mm=chance>35?Math.max(0,Math.round((rainWave*(w.rainMax||2)*.42+rnd()*.35)*10)/10):0;return {date:d,time:i===0?'Now':d.toLocaleTimeString('en-AU',{hour:'numeric'}),temp:Math.round((w.temperature||18)+dayCycle*3+(rnd()-.5)*1.5),feels:Math.round((w.feelsLike||16)+dayCycle*2.4),condition:conditions[Math.floor(rnd()*conditions.length)],rainChance:chance,rainMm:mm,humidity:Math.round(Math.max(30,Math.min(98,(w.humidity||60)-dayCycle*9+(rnd()-.5)*8))),wind:Math.round((w.windSpeed||15)+(rnd()-.5)*10),gust:Math.round((w.windGust||w.windSpeed+12)+(rnd()-.5)*12)}})}
function observationHours(loc,w,count=24){const rnd=seeded(loc.id+'observations'),base=new Date();base.setMinutes(0,0,0);return Array.from({length:count},(_,i)=>{const d=new Date(base.getTime()-(count-1-i)*3600000),cycle=Math.sin(((d.getHours()-7)/24)*Math.PI*2),rain=i>count-5?Math.max(0,Math.round(((w.rainLastHour||0)*(.3+rnd()))*10)/10):Math.max(0,Math.round((rnd()<.16?rnd()*.8:0)*10)/10);return {date:d,time:d.toLocaleTimeString('en-AU',{hour:'numeric'}),temp:Math.round((w.temperature||18)+cycle*3+(rnd()-.5)),feels:Math.round((w.feelsLike||16)+cycle*2),humidity:Math.round(Math.max(30,Math.min(99,(w.humidity||60)-cycle*8+(rnd()-.5)*5))),wind:Math.round((w.windSpeed||15)+(rnd()-.5)*8),gust:Math.round((w.windGust||w.windSpeed+12)+(rnd()-.5)*10),rainMm:rain,pressure:Math.round(((w.pressure||1015)+(rnd()-.5)*2)*10)/10}})}
function dailyForecast(loc,w){const rnd=seeded(loc.id+'days'),out=[];for(let i=0;i<7;i++){const d=new Date();d.setDate(d.getDate()+i);const chance=Math.round(Math.max(3,Math.min(95,w.rainChance+(rnd()-.5)*35)));const possible=chance>30?Math.round((rnd()*(w.rainMax||3)+.1)*10)/10:0;out.push({name:i===0?'Today':i===1?'Tomorrow':d.toLocaleDateString('en-AU',{weekday:'long'}),condition:i===0?w.condition:chance>60?'Showers':chance>30?'Possible shower':rnd()>.45?'Partly cloudy':'Mostly sunny',min:Math.round(w.min+(rnd()-.5)*3),max:Math.round(w.max+(rnd()-.5)*4),rainChance:chance,rainMm:possible})}return out}
function rainSentence(w){if(w.rainChance>=70)return'Rain is likely - keep an eye on the timing.';if(w.rainChance>=40)return'Showers are possible through the day.';if(w.rainChance>=20)return'A shower is possible, but much of the day should stay dry.';return'Rain is unlikely today.'}
function todayView(loc,w){const hours=forecastHours(loc,w,12),days=dailyForecast(loc,w),warning=(w.warnings||[])[0];return `${warning?`<a class="warning-banner" href="#warnings" data-warning-link><strong>⚠ ${escapeHtml(warning.title)}</strong><span>${escapeHtml(warning.summary||warning.text)} →</span></a>`:''}<div class="weather-summary"><section class="now-card"><div class="now-top"><div class="current-weather-icon">${iconSvg(w.condition,w.condition)}</div><div><div class="current-temp">${w.temperature}°</div><p class="condition">${escapeHtml(w.condition)}</p><p class="muted">Feels like ${w.feelsLike}° · updated ${escapeHtml(w.updated||'recently')}</p></div><div class="today-range">${w.max}°<br><span class="muted">${w.min}°</span></div></div></section><div class="summary-side"><section class="rain-card"><p class="eyebrow">Rain</p><h2>${rainSentence(w)}</h2><p class="muted">${w.rainChance}% chance · ${w.rainMin}${w.rainMax!==w.rainMin?`–${w.rainMax}`:''} mm forecast today</p><div class="rain-numbers"><div class="rain-number"><strong>${w.rainLastHour??0} mm</strong><span>last hour</span></div><div class="rain-number"><strong>${w.rain24h??0} mm</strong><span>past 24 hours</span></div><div class="rain-number"><strong>${w.rainSince9am??0} mm</strong><span>since 9 am</span></div></div></section><div class="metric-grid"><div class="detail-card"><span>Wind</span><strong>${w.windDirection} ${w.windSpeed} km/h</strong></div><div class="detail-card"><span>Gust</span><strong>${w.windGust||w.windSpeed+12} km/h</strong></div><div class="detail-card"><span>Humidity</span><strong>${w.humidity}%</strong></div><div class="detail-card"><span>UV</span><strong>${w.uv} ${w.uv>=8?'Very high':w.uv>=6?'High':w.uv>=3?'Moderate':'Low'}</strong></div></div></div></div><section class="hourly-section"><h2>Next 12 hours</h2><div class="hourly-strip">${hours.map(h=>`<div class="hour"><span>${h.time}</span>${iconSvg(h.condition)}<strong>${h.temp}°</strong><span class="rain-mm" title="${h.rainChance}% chance of rain" aria-label="${h.rainMm} millimetres, ${h.rainChance}% chance of rain">${h.rainMm} mm</span></div>`).join('')}</div></section><section class="daily-section"><h2>7-day outlook</h2><div class="daily-list">${days.map(d=>`<div class="day-row"><strong>${d.name}</strong>${iconSvg(d.condition)}<span class="rain">${d.rainChance}% · ${d.rainMm} mm</span><span>${d.min}°</span><strong>${d.max}°</strong></div>`).join('')}</div></section>`}
function forecastView(loc,w){const rows=forecastHours(loc,w,48),groups=[];for(let i=0;i<rows.length;i+=24)groups.push(rows.slice(i,i+24));const total=rows.reduce((s,h)=>s+h.rainMm,0).toFixed(1),wettest=rows.reduce((a,b)=>a.rainMm>b.rainMm?a:b),temps=rows.map(h=>h.temp);return `<div class="view-heading"><div><p class="eyebrow">48 hours</p><h2>Hourly forecast</h2><p>Temperature, feels-like, rainfall, humidity and wind without hiding the millimetres.</p></div></div><section class="observation-summary forecast-summary"><div class="observation-stats"><div><span>Forecast rain</span><strong>${total} mm</strong></div><div><span>Wettest hour</span><strong>${wettest.rainMm} mm · ${wettest.time}</strong></div><div><span>Temperature range</span><strong>${Math.min(...temps)}° – ${Math.max(...temps)}°</strong></div><div><span>Peak gust</span><strong>${Math.max(...rows.map(h=>h.gust))} km/h</strong></div></div></section><div class="forecast-days">${groups.map((g,gi)=>`<section><div class="forecast-day-title">${gi===0?'Today into tomorrow':'Following 24 hours'}</div><div class="table-card"><div class="table-scroll"><table class="weather-table"><thead><tr><th>Time</th><th>Weather</th><th>Temp</th><th>Feels</th><th>Rain</th><th>Chance</th><th>Humidity</th><th>Wind</th><th>Gust</th></tr></thead><tbody>${g.map(h=>`<tr><td class="time-cell">${h.time}</td><td><div class="condition-cell">${iconSvg(h.condition)}<span>${escapeHtml(h.condition)}</span></div></td><td>${h.temp}°</td><td>${h.feels}°</td><td class="rain-cell">${h.rainMm} mm</td><td>${h.rainChance}%</td><td>${h.humidity}%</td><td>${h.wind} km/h</td><td>${h.gust} km/h</td></tr>`).join('')}</tbody></table></div></div></section>`).join('')}</div>`}
function observationsView(loc,w){const rows=observationHours(loc,w,24),rain=rows.reduce((s,r)=>s+r.rainMm,0).toFixed(1),temps=rows.map(r=>r.temp);return `<div class="view-heading"><div><p class="eyebrow">Past 24 hours</p><h2>Hourly observations</h2><p>Observed conditions are kept distinct from the forecast for ${escapeHtml(loc.name)}.</p></div></div><section class="observation-summary"><h2>${escapeHtml(w.station||`${loc.name} observation station`)}</h2><div class="observation-stats"><div><span>Last hour</span><strong>${w.rainLastHour??rows.at(-1).rainMm} mm rain</strong></div><div><span>Past 24 hours</span><strong>${w.rain24h??rain} mm rain</strong></div><div><span>24 h low / high</span><strong>${Math.min(...temps)}° / ${Math.max(...temps)}°</strong></div><div><span>Highest gust</span><strong>${Math.max(...rows.map(r=>r.gust))} km/h</strong></div></div><div class="observation-stats secondary-observation-stats"><div><span>Pressure</span><strong>${w.pressure||1015} hPa</strong></div><div><span>Dew point</span><strong>${w.dewPoint??Math.round(w.temperature-5)}°</strong></div><div><span>Since 9 am</span><strong>${w.rainSince9am??0} mm rain</strong></div><div><span>Station</span><strong>${escapeHtml(w.station||'Nearby station')}</strong></div></div></section><div class="table-card"><div class="table-scroll"><table class="weather-table"><thead><tr><th>Time</th><th>Temp</th><th>Feels</th><th>Humidity</th><th>Wind</th><th>Gust</th><th>Rain</th><th>Pressure</th></tr></thead><tbody>${rows.slice().reverse().map(h=>`<tr><td class="time-cell">${h.time}</td><td>${h.temp}°</td><td>${h.feels}°</td><td>${h.humidity}%</td><td>${h.wind} km/h</td><td>${h.gust} km/h</td><td class="rain-cell">${h.rainMm} mm</td><td>${h.pressure} hPa</td></tr>`).join('')}</tbody></table></div></div>`}
const STORM_RADAR={
  leafletJs:['https://unpkg.com/leaflet@1.9.4/dist/leaflet.js','https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js'],
  leafletCss:'https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.css',
  wmts:'https://api.bom.gov.au/apikey/v1/mapping/timeseries/wmts',
  basemapLight:'https://api.bom.gov.au/apikey/v1/mapping/basemaps/basemap_default/MapServer/tile/{z}/{y}/{x}?blankTile=false',
  basemapDark:'https://api.bom.gov.au/apikey/v1/mapping/basemaps/basemap_dark/MapServer/tile/{z}/{y}/{x}?blankTile=false',
  matrixSet:'GoogleMapsCompatible_BoM',
  matrix:[
    {tlx:11584952,tly:34168990.685578,w:1,h:1},{tlx:11584952,tly:14131482.342789,w:1,h:1},
    {tlx:11584952,tly:4112728.171395,w:1,h:1},{tlx:11584952,tly:4112728.171395,w:2,h:2},
    {tlx:11584952,tly:1608039.628546,w:3,h:3},{tlx:11584952,tly:355695.357122,w:6,h:5},
    {tlx:11584952,tly:-270476.778591,w:11,h:9},{tlx:11584952,tly:-583562.846447,w:22,h:17},
    {tlx:11584952,tly:-740105.880375,w:43,h:33}
  ],
  layers:{
    rain_rate:{id:'atm_surf_air_precip_rate_1hr_total_mm_h',name:'Rain rate',unit:'mm/h',step:5,lag:5,frames:9,legend:'rain'},
    reflectivity:{id:'atm_surf_air_precip_reflectivity_dbz',name:'Reflectivity',unit:'dBZ',step:5,lag:10,frames:9,legend:'rain'},
    accumulation_1hr:{id:'atm_surf_air_precip_accumulation_1hr_total_mm',name:'Rain - past hour',unit:'mm',step:5,lag:5,frames:9,legend:'amount'},
    accumulation_24hr:{id:'atm_surf_air_precip_accumulation_24hr_total_mm',name:'Rain - past 24 hours',unit:'mm',step:1440,lag:0,anchor:9,frames:7,legend:'amount'}
  }
};
const STORM_TRANSPARENT='data:image/gif;base64,R0lGODlhAQABAAD/ACwAAAAAAQABAAACADs=';
let leafletPromise=null;
function loadLeaflet(){
  if(window.L)return Promise.resolve(window.L);
  if(leafletPromise)return leafletPromise;
  leafletPromise=new Promise((resolve,reject)=>{
    if(!document.querySelector('link[data-storm-leaflet]')){const link=document.createElement('link');link.rel='stylesheet';link.href=STORM_RADAR.leafletCss;link.dataset.stormLeaflet='';document.head.append(link)}
    const existing=document.querySelector('script[data-storm-leaflet]');
    if(existing){existing.addEventListener('load',()=>resolve(window.L),{once:true});existing.addEventListener('error',reject,{once:true});return}
    const urls=[...STORM_RADAR.leafletJs];function attempt(){const url=urls.shift();if(!url){reject(new Error('Leaflet failed to load'));return}const script=document.createElement('script');script.src=url;script.defer=true;script.dataset.stormLeaflet='';script.onload=()=>resolve(window.L);script.onerror=()=>{script.remove();attempt()};document.head.append(script)}attempt()
  });return leafletPromise;
}
function radarTimestamp(layer,base=new Date()){
  const d=new Date(base);d.setUTCSeconds(0,0);
  if(layer.step>=1440){d.setUTCMinutes(0,0,0);d.setUTCHours(layer.anchor??0);if(d>base)d.setUTCDate(d.getUTCDate()-1)}
  else {d.setTime(d.getTime()-layer.lag*60000);const mins=d.getUTCHours()*60+d.getUTCMinutes(),snap=Math.floor(mins/layer.step)*layer.step;d.setUTCHours(Math.floor(snap/60),snap%60,0,0)}
  return d;
}
function radarTimestamps(layer){const end=radarTimestamp(layer),out=[];for(let i=layer.frames-1;i>=0;i--){out.push(new Date(end.getTime()-i*layer.step*60000).toISOString().replace(/\.000Z$/,'Z'))}return out}
function radarTileOffset(z){const info=STORM_RADAR.matrix[z];if(!info)return null;const half=20037508.342789244,world=half*2,span=world/Math.pow(2,z),xf=(info.tlx+half)/span,yf=(half-info.tly)/span,xOffset=Math.round(xf),yOffset=Math.round(yf);return {xOffset,yOffset,xShiftPx:(xf-xOffset)*256,yShiftPx:(yf-yOffset)*256,width:info.w,height:info.h}}
function radarTileUrl(layer,z,col,row,time){return `${STORM_RADAR.wmts}?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=${encodeURIComponent(layer.id)}&STYLE=default&FORMAT=image/png&TILEMATRIXSET=${STORM_RADAR.matrixSet}&TILEMATRIX=${z}&TILEROW=${row}&TILECOL=${col}&time=${encodeURIComponent(time)}`}
function probeRadarTime(layer,time){return new Promise(resolve=>{const test=new Image();let done=false;const finish=ok=>{if(done)return;done=true;resolve(ok)};test.onload=()=>finish(test.naturalWidth>1&&test.naturalHeight>1);test.onerror=()=>finish(false);test.src=radarTileUrl(layer,0,0,0,time);setTimeout(()=>finish(false),1800)})}
async function verifiedRadarTimes(layer){let times=radarTimestamps(layer),availability=await Promise.all(times.map(t=>probeRadarTime(layer,t))),valid=times.filter((_,i)=>availability[i]);if(valid.length>=Math.min(3,times.length))return valid;const shifted=times.map(t=>new Date(Date.parse(t)-layer.step*60000).toISOString().replace(/\.000Z$/,'Z')),shiftOk=await Promise.all(shifted.map(t=>probeRadarTime(layer,t)));valid=shifted.filter((_,i)=>shiftOk[i]);return valid.length?valid:times}
function radarView(loc){
  return `<div class="view-heading"><div><p class="eyebrow">Radar</p><h2>Rain around ${escapeHtml(loc.name)}</h2><p class="view-intro">Interactive national Bureau radar with rain intensity and accumulation layers.</p></div></div>
  <section class="radar-card wmts-radar-card">
    <div class="radar-layer-tabs" role="group" aria-label="Radar layer">
      <button class="radar-layer is-active" type="button" data-radar-wmts="rain_rate">Rain rate</button>
      <button class="radar-layer" type="button" data-radar-wmts="reflectivity">Reflectivity</button>
      <button class="radar-layer" type="button" data-radar-wmts="accumulation_1hr">Past hour</button>
      <button class="radar-layer" type="button" data-radar-wmts="accumulation_24hr">Past 24 hours</button>
    </div>
    <div class="storm-radar-map" data-storm-radar-map role="application" aria-label="Interactive rain radar map for ${escapeHtml(loc.name)}"></div>
    <div class="radar-player wmts-player">
      <button type="button" class="radar-control" data-radar-prev aria-label="Previous radar frame">←</button>
      <button type="button" class="radar-control radar-play" data-radar-play aria-pressed="false">▶ Play</button>
      <button type="button" class="radar-control" data-radar-next aria-label="Next radar frame">→</button>
      <input class="radar-scrubber" data-radar-scrubber type="range" min="0" max="0" value="0" step="1" aria-label="Radar time">
      <time class="radar-time" data-radar-time>Loading…</time>
    </div>
    <div class="radar-legend" data-radar-legend><div class="radar-legend-head"><strong data-radar-legend-title>Rain rate · mm/h</strong><span>Light → Heavy</span></div><div class="radar-gradient" aria-hidden="true"></div></div>
    <div class="radar-status"><span class="status-dot" aria-hidden="true"></span><span data-radar-status>Connecting to Bureau radar…</span></div>
  </section>`;
}
function bindRadar(root){
  const mapEl=$('[data-storm-radar-map]',root),buttons=$$('[data-radar-wmts]',root),scrub=$('[data-radar-scrubber]',root),play=$('[data-radar-play]',root),prev=$('[data-radar-prev]',root),next=$('[data-radar-next]',root),time=$('[data-radar-time]',root),status=$('[data-radar-status]',root),legendTitle=$('[data-radar-legend-title]',root);
  if(!mapEl)return;const app=$('.weather-app[data-location-id]'),stateCode=app?.dataset.state||'',fallback=RADAR_STATE_CENTRES[stateCode]||[-25.3,133.8],rawLat=Number(app?.dataset.lat),rawLon=Number(app?.dataset.lon),lat=Number.isFinite(rawLat)&&rawLat!==0?rawLat:fallback[0],lon=Number.isFinite(rawLon)&&rawLon!==0?rawLon:fallback[1];
  let map=null,base=null,overlay=null,labels=null,marker=null,localityHits=null,localityLocations=[],currentKey='rain_rate',times=[],index=0,timer=null,token=0,disposed=false,themeObserver=null;
  const stop=()=>{if(timer){clearInterval(timer);timer=null}play.textContent='▶ Play';play.setAttribute('aria-pressed','false')};
  function formatTime(value,layer){const d=new Date(value);return layer.step>=1440?d.toLocaleDateString('en-AU',{weekday:'short',day:'numeric',month:'short'}):d.toLocaleTimeString('en-AU',{hour:'numeric',minute:'2-digit'})}
  function makeBomLayer(L,layer,timeValue){const Tile=L.TileLayer.extend({
    getTileUrl(coords){const o=radarTileOffset(coords.z);if(!o)return STORM_TRANSPARENT;const col=coords.x-o.xOffset,row=coords.y-o.yOffset;if(col<0||row<0||col>=o.width||row>=o.height)return STORM_TRANSPARENT;return radarTileUrl(layer,coords.z,col,row,timeValue)},
    createTile(coords,done){const tile=document.createElement('img');tile.alt='';tile.decoding='async';const o=radarTileOffset(coords.z);if(o){tile.style.marginLeft=`${o.xShiftPx}px`;tile.style.marginTop=`${o.yShiftPx}px`}const url=this.getTileUrl(coords);tile.onload=()=>done(null,tile);tile.onerror=()=>{tile.src=STORM_TRANSPARENT;done(null,tile)};tile.src=url;return tile}
  });return new Tile('',{tileSize:256,minZoom:3,maxZoom:13,maxNativeZoom:8,opacity:.78,pane:'radarPane',updateWhenIdle:false,keepBuffer:2})}
  function paint(){if(disposed||!map||!times.length)return;index=Math.max(0,Math.min(index,times.length-1));scrub.value=String(index);const layer=STORM_RADAR.layers[currentKey],next=makeBomLayer(window.L,layer,times[index]);next.addTo(map);if(overlay)map.removeLayer(overlay);overlay=next;time.textContent=formatTime(times[index],layer)}
  function start(){if(times.length<2)return;stop();play.textContent='❚❚ Pause';play.setAttribute('aria-pressed','true');timer=setInterval(()=>{index=index>=times.length-1?0:index+1;paint()},900)}
  async function select(key){const my=++token;stop();currentKey=key;const layer=STORM_RADAR.layers[key];buttons.forEach(b=>b.classList.toggle('is-active',b.dataset.radarWmts===key));status.textContent=`Finding current ${layer.name.toLowerCase()} frames…`;times=await verifiedRadarTimes(layer);if(disposed||my!==token)return;index=times.length-1;scrub.max=String(Math.max(0,times.length-1));scrub.value=String(index);scrub.disabled=times.length<2;play.disabled=times.length<2;prev.disabled=times.length<2;next.disabled=times.length<2;legendTitle.textContent=`${layer.name} · ${layer.unit}`;status.textContent=`${times.length} Bureau ${times.length===1?'frame':'frames'} · drag or zoom the map`;paint();if(times.length>1&&!matchMedia('(prefers-reduced-motion: reduce)').matches)start()}
  loadLeaflet().then(L=>{
    if(disposed||!mapEl.isConnected)return;
    map=L.map(mapEl,{zoomControl:true,minZoom:3,maxZoom:13,attributionControl:true,preferCanvas:true});
    map.createPane('radarPane');map.getPane('radarPane').style.zIndex='350';
    map.createPane('placeLabels');map.getPane('placeLabels').style.zIndex='525';map.getPane('placeLabels').style.pointerEvents='none';
    base=L.tileLayer(STORM_RADAR.basemapLight,{maxZoom:13,maxNativeZoom:10,attribution:'© Bureau of Meteorology'}).addTo(map);base.bringToBack();
    labels=L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager_only_labels/{z}/{x}/{y}.png',{
      subdomains:'abcd',pane:'placeLabels',maxZoom:20,maxNativeZoom:20,
      attribution:'© OpenStreetMap contributors © CARTO'
    }).addTo(map);
    map.createPane('localityHits');map.getPane('localityHits').style.zIndex='560';
    localityHits=L.layerGroup().addTo(map);
    function paintLocalityHits(){
      if(disposed||!map||!localityHits)return;
      localityHits.clearLayers();
      const zoom=map.getZoom();if(zoom<7)return;
      const bounds=map.getBounds().pad(.12),centre=map.getCenter(),currentPath=location.pathname.replace(/index\.html$/,''),limit=zoom>=11?160:zoom>=9?100:55;
      const candidates=localityLocations.filter(l=>{
        const la=Number(l.lat),lo=Number(l.lon);
        return Number.isFinite(la)&&Number.isFinite(lo)&&la!==0&&lo!==0&&bounds.contains([la,lo])&&l.url!==currentPath;
      }).sort((a,b)=>{
        const da=(Number(a.lat)-centre.lat)**2+(Number(a.lon)-centre.lng)**2;
        const db=(Number(b.lat)-centre.lat)**2+(Number(b.lon)-centre.lng)**2;
        return da-db||a.name.localeCompare(b.name)||a.postcode.localeCompare(b.postcode);
      }).slice(0,limit);
      const seen=new Set();
      candidates.forEach(l=>{
        const key=`${Number(l.lat).toFixed(4)},${Number(l.lon).toFixed(4)},${l.name}`;
        if(seen.has(key))return;seen.add(key);
        const hit=L.marker([Number(l.lat),Number(l.lon)],{
          pane:'localityHits',
          keyboard:true,
          riseOnHover:true,
          title:`${l.name} weather`,
          icon:L.divIcon({className:'radar-locality-hit',html:'<span aria-hidden="true"></span>',iconSize:[34,34],iconAnchor:[17,17]})
        });
        hit.bindPopup(`<div class="radar-locality-popup"><strong>${escapeHtml(l.name)}</strong><span>${escapeHtml(l.state)} ${escapeHtml(l.postcode)}</span><a href="${escapeHtml(l.url)}">View ${escapeHtml(l.name)} weather →</a></div>`,{closeButton:true,offset:[0,-8],className:'storm-radar-popup'});
        hit.addTo(localityHits);
      });
    }
    map.on('moveend zoomend',paintLocalityHits);
    loadLocations().then(locations=>{if(disposed)return;localityLocations=locations;paintLocalityHits()}).catch(()=>{});
    marker=L.circleMarker([lat,lon],{radius:6,weight:3,fillOpacity:1}).addTo(map);
    marker.bindTooltip(app?.dataset.locationName||'Selected location',{direction:'top',permanent:true,offset:[0,-8],className:'radar-selected-label'});
    map.setView([lat,lon],8);
    setTimeout(()=>{if(!disposed)map.invalidateSize()},0);
    select(currentKey)
  }).catch(err=>{if(disposed)return;console.error(err);status.textContent='Interactive radar could not load. Check your connection and reload.';mapEl.innerHTML='<div class="radar-load-error">Radar map unavailable.</div>'});
  buttons.forEach(b=>b.addEventListener('click',()=>select(b.dataset.radarWmts)));play.addEventListener('click',()=>timer?stop():start());prev.addEventListener('click',()=>{stop();if(times.length){index=index<=0?times.length-1:index-1;paint()}});next.addEventListener('click',()=>{stop();if(times.length){index=index>=times.length-1?0:index+1;paint()}});scrub.addEventListener('input',()=>{stop();index=Number(scrub.value);paint()});
  return ()=>{disposed=true;++token;stop();if(map){map.remove();map=null}}
}
function warningCards(items){
  return (items||[]).map(x=>`<article class="warning-card"><div class="warning-meta"><span>${escapeHtml(x.type||'Weather warning')}</span><span>${escapeHtml(x.updated||'Updated recently')}</span></div><h3>${escapeHtml(x.title)}</h3><p>${escapeHtml(x.text||x.summary||'')}</p></article>`).join('');
}
function warningsView(loc,w){
  const url=BOM_WARNINGS[loc.state],fallback=w.warnings||[];
  return `<div class="view-heading warning-heading"><div><p class="eyebrow">Warnings</p><h2>${escapeHtml(loc.name)} warnings</h2></div>${url?`<a class="bom-source-link button-link" href="${url}" target="_blank" rel="noopener">Open Bureau warning feed ↗</a>`:''}</div>
  <div class="warning-list" data-live-warnings data-has-fallback="${fallback.length?'true':'false'}" aria-live="polite">
    ${fallback.length?warningCards(fallback):`<article class="warning-card none"><h3>Checking current Bureau warnings…</h3><p>The official state warning feed is being checked now.</p></article>`}
  </div>`;
}
async function loadLiveWarnings(root,stateCode){
  const url=BOM_WARNINGS[stateCode],box=$('[data-live-warnings]',root);
  if(!url||!box)return;
  const fallback=box.innerHTML,hasFallback=box.dataset.hasFallback==='true';
  try{
    const r=await fetch(url,{cache:'no-store'});
    if(!r.ok)throw new Error(r.status);
    const xml=new DOMParser().parseFromString(await r.text(),'application/xml');
    const items=[...xml.querySelectorAll('item')];
    if(items.length){
      box.innerHTML=items.map(i=>{
        const title=i.querySelector('title')?.textContent||'Weather warning',link=i.querySelector('link')?.textContent||'',date=i.querySelector('pubDate')?.textContent||'',
          raw=i.querySelector('description')?.textContent||'',tmp=document.createElement('div');tmp.innerHTML=raw;
        const description=(tmp.textContent||'').replace(/\s+/g,' ').trim(),status=/cancel/i.test(title)?'Cancelled / updated':'Active Bureau warning';
        return `<article class="warning-card" role="alert"><div class="warning-meta"><span>⚠ ${status}</span><span>${escapeHtml(date)}</span></div><h3>${escapeHtml(title)}</h3>${description?`<p>${escapeHtml(description)}</p>`:''}<div class="warning-actions">${link?`<a class="inline-action-link" href="${escapeHtml(link)}" target="_blank" rel="noopener">Read exact Bureau warning ↗</a>`:''}<a class="inline-action-link" href="${url}" target="_blank" rel="noopener">Official state warning feed ↗</a></div></article>`;
      }).join('');
    }else if(hasFallback){
      box.innerHTML=`<div class="feed-status-note" role="status">The browser reached the Bureau feed but it returned no readable warning items. Showing Storm's current warning data below.</div>${fallback}`;
    }else{
      box.innerHTML=`<article class="warning-card none"><h3>No active warnings in the current state feed</h3><p><a class="inline-action-link" href="${url}" target="_blank" rel="noopener">Check the Bureau warning feed ↗</a></p></article>`;
    }
  }catch(err){
    const note=`<div class="feed-status-note" role="status"><strong>Live Bureau feed unavailable in this browser.</strong> <a class="inline-action-link" href="${url}" target="_blank" rel="noopener">Open the official warning feed ↗</a></div>`;
    box.innerHTML=hasFallback?note+fallback:`${note}<article class="warning-card none"><h3>Warning status could not be confirmed</h3><p>Use the official Bureau feed above for the current warning status.</p></article>`;
  }
}
function renderHomepage(){
  const map=$('[data-map-cities]'),grid=$('[data-major-cities]');
  if(!map||!grid||!state.fixtures)return;
  map.innerHTML=major.map(loc=>{
    const w=weatherFor(loc.id),anchor=loc.name==='Perth'||loc.name==='Darwin'?'start':'end',dx=anchor==='start'?18:-18,{x,y}=projectAustralia(loc.lon,loc.lat);
    return `<a class="map-city" href="${loc.url}" aria-label="${loc.name}, ${w.temperature} degrees, ${escapeHtml(w.condition)}">${mapGlyph(w.condition,x,y)}<text x="${(x+dx).toFixed(1)}" y="${(y-4).toFixed(1)}" text-anchor="${anchor}">${loc.name}</text><text class="temp" x="${(x+dx).toFixed(1)}" y="${(y+15).toFixed(1)}" text-anchor="${anchor}">${w.temperature}°</text></a>`;
  }).join('');
  grid.innerHTML=major.map(loc=>{const w=weatherFor(loc.id);return `<a class="city-card" href="${loc.url}">${iconSvg(w.condition,w.condition)}<div><h3>${loc.name}</h3><p>${escapeHtml(w.condition)} · ${w.min}° / ${w.max}°</p></div><span class="temperature">${w.temperature}°</span></a>`}).join('');
}
function renderStateMapWeather(){
  $$('.state-map-place').forEach(place=>{
    const id=place.dataset.locationId,x=Number(place.dataset.x),y=Number(place.dataset.y),mount=$('[data-state-weather-marker]',place);
    if(!id||!mount||!Number.isFinite(x)||!Number.isFinite(y))return;
    const w=weatherFor(id);
    mount.innerHTML=mapGlyph(w.condition,x,y);
    const name=place.dataset.locationName||$('text',place)?.textContent||'Location',link=$('.state-map-name-link',place);
    if(link)link.setAttribute('aria-label',`${name} weather, ${w.temperature} degrees, ${w.condition}`);
  });
}
function initStatePage(){const page=$('[data-state-index]'),list=$('[data-state-localities]'),pager=$('[data-state-pagination]');if(!page||!list||!pager)return;const code=page.dataset.stateIndex,pageSize=36,input=$('[data-page-input]',pager),total=$('[data-page-total]',pager),prev=$('[data-page-prev]',pager),next=$('[data-page-next]',pager);let items=[],current=0;function paint(){const pages=Math.max(1,Math.ceil(items.length/pageSize));current=Math.max(0,Math.min(current,pages-1));const rows=items.slice(current*pageSize,current*pageSize+pageSize);list.innerHTML=rows.map(l=>`<a class="location-list-row" href="${l.url}"><strong>${escapeHtml(l.name)}</strong><span>${l.postcode}</span></a>`).join('');input.value=String(current+1);input.max=String(pages);total.textContent=`of ${pages}`;prev.disabled=current===0;next.disabled=current>=pages-1;pager.hidden=pages<=1}loadLocations().then(all=>{items=all.filter(l=>l.state===code).sort((a,b)=>a.name.localeCompare(b.name)||a.postcode.localeCompare(b.postcode));paint()}).catch(()=>{list.innerHTML='<div class="notice-card">Locality list unavailable.</div>'});prev.addEventListener('click',()=>{current--;paint()});next.addEventListener('click',()=>{current++;paint()});input.addEventListener('change',()=>{const n=Number(input.value);if(Number.isFinite(n)){current=n-1;paint()}})}

function initLocationPage(){const app=$('.weather-app[data-location-id]');if(!app||!state.fixtures)return;const loc={id:app.dataset.locationId,name:app.dataset.locationName,state:app.dataset.state,postcode:app.dataset.postcode,lat:app.dataset.lat,lon:app.dataset.lon},w=weatherFor(loc.id),target=$('#weather-view'),render={today:todayView,forecast:forecastView,radar:radarView,observations:observationsView,warnings:warningsView};let viewCleanup=null;function show(view,push=false){if(!render[view])view='today';viewCleanup?.();viewCleanup=null;$$('.view-tab').forEach(b=>{const active=b.dataset.view===view;b.classList.toggle('is-active',active);active?(b.setAttribute('aria-selected','true'),b.setAttribute('tabindex','0')):(b.setAttribute('aria-selected','false'),b.setAttribute('tabindex','-1'))});target.setAttribute('aria-label',`${loc.name} ${view} weather`);target.innerHTML=render[view](loc,w);if(view==='radar')viewCleanup=bindRadar(target)||null;if(view==='warnings')loadLiveWarnings(target,loc.state);$('[data-warning-link]',target)?.addEventListener('click',e=>{e.preventDefault();show('warnings',true)});if(push){history.pushState({view},'',location.pathname+(view==='today'?'':`#${view}`));target.focus?.({preventScroll:true})}}const warningTab=$('.view-tab[data-view="warnings"]');if(warningTab&&(w.warnings||[]).length)warningTab.textContent=`Warnings (${w.warnings.length})`;show(location.hash.slice(1)||'today');const tabs=$$('.view-tab');tabs.forEach(b=>b.addEventListener('click',()=>show(b.dataset.view,true)));$('.view-tabs')?.addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;e.preventDefault();const current=Math.max(0,tabs.indexOf(document.activeElement));let next=e.key==='Home'?0:e.key==='End'?tabs.length-1:e.key==='ArrowRight'?(current+1)%tabs.length:(current-1+tabs.length)%tabs.length;tabs[next].focus();show(tabs[next].dataset.view,true)});addEventListener('popstate',()=>show(location.hash.slice(1)||'today'));const fav=$('[data-favourite]');if(fav){let ids=[];try{ids=JSON.parse(localStorage.getItem('storm-favourites')||'[]')}catch{}const paint=()=>{const active=ids.includes(loc.id);fav.firstElementChild.textContent=active?'★':'☆';fav.setAttribute('aria-label',`${active?'Remove':'Add'} ${loc.name} ${active?'from':'to'} favourites`)};paint();fav.addEventListener('click',()=>{ids=ids.includes(loc.id)?ids.filter(x=>x!==loc.id):[loc.id,...ids].slice(0,20);try{localStorage.setItem('storm-favourites',JSON.stringify(ids))}catch{}paint()})}}
function initFavouritesPage(){const page=$('[data-favourites-page]'),box=$('[data-favourites-list]');if(!page||!box)return;let ids=[];try{ids=JSON.parse(localStorage.getItem('storm-favourites')||'[]')}catch{}if(!ids.length){box.innerHTML='<article class="notice-card favourites-empty"><h2>No starred locations yet</h2><p>Use the star on any weather page to keep favourite places here.</p></article>';return}loadLocations().then(all=>{const byId=new Map(all.map(x=>{const parts=x.url.split('/').filter(Boolean);return [[parts[1],parts[2]].join('-'),x]}));const rows=ids.map(id=>byId.get(id)).filter(Boolean);box.innerHTML=rows.length?rows.map(l=>`<a class="favourite-location-card" href="${l.url}"><div><strong>${escapeHtml(l.name)}</strong><span>${l.state} ${l.postcode}</span></div><span>Weather →</span></a>`).join(''):'<article class="notice-card"><h2>No starred locations found</h2></article>'})}
async function loadFixtures(){try{const r=await fetch(asset('weather-fixtures.json'));if(!r.ok)throw new Error(`fixtures ${r.status}`);state.fixtures=await r.json()}catch(err){console.error('Storm fixture data unavailable',err);state.fixtures={defaults:{condition:'Partly cloudy',temperature:18,feelsLike:17,min:11,max:22,rainChance:20,rainMin:0,rainMax:1,rainLastHour:0,rain24h:0,rainSince9am:0,windDirection:'W',windSpeed:15,windGust:25,humidity:60,uv:4,updated:'recently',warnings:[]},cities:{}}}}
async function boot(){initTheme();initMenu();initDesktopStates();$$('[data-location-search]').forEach(bindSearch);cloneSearchIntoHome();await loadFixtures();renderHomepage();renderStateMapWeather();initStatePage();initLocationPage();initFavouritesPage();document.addEventListener('keydown',e=>{if(e.key==='/'&&!/input|textarea/i.test(document.activeElement?.tagName||'')){e.preventDefault();$('#storm-search')?.focus()}})}
document.readyState==='loading'?document.addEventListener('DOMContentLoaded',boot):boot();
})();
