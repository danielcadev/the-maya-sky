'use strict';
const el = id => document.getElementById(id);
const C = DATA.connectors, reference = new Set(DATA.sets.base55);
const all = DATA.sets.all69;
let included = new Set(reference), inspect = 23, lastScores = [];
const [low, high] = DATA.window;
const fmt = d => {
  const [y, m, a] = d.split('-');
  return Number(a)+' '+('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ')[+m-1])+' '+Number(y);
};
const list = xs => [...xs].join(', ');
const plural = (n, noun) => n+' '+noun+(n===1?'':'s');
const diff = (a,b) => [...a].filter(k=>!b.has(k)).sort((x,y)=>x-y);
function digits(n) {
  return [Math.floor(n/7200), Math.floor(n/360)%20, Math.floor(n/20)%18, n%20];
}
function graphic(w) {
  const raw = w.guthe_raw_upper, restored = w.fig1_days;
  const start = restored >= 7200 ? 0 : 1;
  const svg = el('numerals'), colors = ['#f3f8f7','#9be5d4'];
  let markup = '<title id="numericTitle">Earlier transcription '+(raw==='?'?'incomplete':raw)+' and restored count '+restored+' days</title>';
  const line = (x1,y1,x2,y2) => '<path stroke="#456276" stroke-width="1" d="M'+x1+' '+y1+'L'+x2+' '+y2+'"/>';
  const txt = (x,y,label,color,size,serif=false) =>
     '<text x="'+x+'" y="'+y+'" fill="'+color+'" text-anchor="middle" font-size="'+size+'"'+
     (serif?' font-family="Georgia,serif"':'')+'>'+label+'</text>';
  for (const [i,x] of [105,355].entries()) {
    const n = i?restored:raw;
    markup += txt(x,19,i?'Figure 1 restoration':'Guthe’s transcription',colors[i],15);
    if(n==='?') {
      markup+=txt(x,135,'?',colors[i],46,true)+txt(x,166,'Incomplete',colors[i],14);
    }
    const digs = digits(+n);
    for(let b=start; b<=3; b++) {
      const y = 32+(b-start+0.5)*186/(4-start);
      if(!i) markup+=txt(230,y+5,['× 7,200','× 360','× 20','× 1'][b],'#bad4dc',14);
      if(n==='?') continue;
      const num = digs[b], dots = num%5, bars = Math.floor(num/5);
      let top = y-((dots?10:0)+bars*10)/2;
      const old = raw==='?'?null:digits(+raw)[b];
      const mark = (extra) => i && old!==null && extra?'#ffd17c':colors[i];
      if(!num) markup+='<ellipse cx="'+x+'" cy="'+y+'" rx="21" ry="8" fill="none" stroke="'+colors[i]+'" stroke-width="3"/>';
      for(let z=0;z<dots;z++) {
        markup+='<circle cx="'+(x+(z-(dots-1)/2)*15)+'" cy="'+(top+4)+'" r="4.6" fill="'+mark(z>=old%5)+'"/>';
      }
      if(dots) top+=11;
      for(let j=0;j<bars;j++) {
        markup+='<rect x="'+(x-32)+'" y="'+(top+1+j*10)+'" width="64" height="6.6" rx="2" fill="'+mark(j>=Math.floor(old/5))+'"/>';
      }
    }
    markup+=line(x-88,30,x+88,30)+line(x-88,220,x+88,220);
    markup+=txt(x,255,n==='?'?'Unknown':(+n).toLocaleString('en-US')+' days',colors[i],26,true);
  }
  markup+=txt(230,253,raw==='?'?'':(+restored>+raw?'+':'')+(+restored-raw),'#ffd17c',21);
  svg.innerHTML=markup;
}
function read(m) {
  inspect = +m;
  const w = DATA.card[m];
  el('focus').value=String(m);
  el('scan').href='https://digital.slub-dresden.de/id280742827/'+w.slub_image;
  el('question').textContent='Was month '+m+' a warning?';
  const place = w.before_picture?'before picture '+w.before_picture:
    w.after_picture?'after picture '+w.after_picture:'inside a group of columns';
  el('caption').textContent=m===23?'Counting from either neighbor gives 679 days. The upper numeral reads 674, one bar less.':w.reading_note+'.';
  const pair = w.linear88?'Month '+w.linear88+' is 88 lunations away.':'It has no 88-month partner inside a single table.';
  el('context').textContent='Column '+w.column+' on D'+w.page+' falls '+place+'. '+pair+' '+
     (w.cases.length?'The first three 405-month blocks give one regional match on '+fmt(w.cases[0])+'.':'Of '+w.origins+' dates in the first three 405-month blocks, none has a regional solar match.');
  const tr = w.guthe_raw_upper==='?'?'The upper number is incomplete.':'Guthe transcribed the upper number as '+w.guthe_raw_upper+'.';
  el('more').innerHTML='<p>'+tr+' His edited value is '+w.guthe_edited+'. Figure 1 gives '+w.fig1_days+' days. The first day sign in Guthe’s uncorrected column reads '+w.raw_first+'.</p>'+
    '<p>The four proposed starts and the first two 405-month repetitions give '+w.origins+' distinct dates at this position. Of these, '+w.world+' have a solar eclipse somewhere on Earth. The regional check covers 14–21° N, 86–94° W and a five-minute range either side of the S5 rotation estimate.</p>'+
    '<p>Without fixing a table start, '+plural(w.lag_pairs,'pair')+' of solar eclipses '+(w.lag_pairs===1?'has':'have')+' this separation at a common northern site in 301–1900. This shows physical possibility. It cannot establish a historical warning.</p>';
  graphic(w);
  el('bandMonth').value=String(m);
  showBands();
  for(const btn of el('switches').children) btn.setAttribute('aria-current',String(+btn.dataset.m===+m));
}
function showBands(){
  phaseControls();
  const h=el('bandH').value, width=el('bandWidth').value, mode=el('bandReading').value;
  const sample=DATA.bands[[mode,h,width].join('/')], [n,q]=sample.counts[inspect];
  const both=(a,b)=>a.toLocaleString('en-US')+' of '+b.toLocaleString('en-US');
  el('dayCount').textContent=both(n,sample.all);
  el('dayFree').textContent='Selections that include month '+inspect;
  el('dayGroup').textContent=both(q,sample.regular);
  el('dayShape').textContent='Regular selections that include month '+inspect;
  el('dayRead').textContent=mode==='raw'?'Guthe leaves a sign or coefficient uncertain at months 35, 41, 106 and 111.':
    mode==='bridge'?'The neighboring columns supply 8 Caban at month 106 and 13 Chicchan at month 111. Months 35 and 41 remain open.':
    'The full edit also replaces 6 Cib with 6 Cimi at month 65.';
  const spread=+(6438-37*Number(h)).toFixed(5);
  el('separation').textContent=spread+' days of spread';
  el('arcExplain').textContent=(spread>Number(width)?'Too far apart by ':'Within the window by ')+
     +Math.abs(spread-Number(width)).toFixed(5)+' days. The calculation uses 6,438 − 37 × '+h+'.';
  el('acceptance').textContent=sample.admits+' of 55 assignments fit';
  el('pairExplain').textContent=mode==='raw'?'Six assignments have an incomplete day label and are counted as possible.':
    sample.admits===0?'Every assignment exceeds the chosen width. The conclusion requires a single template and the reconstructed lunations.':
    sample.admits===3&&width==='24.55'?'Each of the three solutions requires three 358-month steps.':
    'Changing the width or rounding the spacing changes which assignments are possible.';
}
function settings(){
  return {base:DATA.bases[el('year').value],goal:new Set(DATA.targets[el('target').value]),
    extra:{retain:405,through18:18,replace:0}[el('lifetime').value]};
}
function issuers(model,a,from,to,extra,positions){
  const steps=DATA.rules[model], cycle=steps.reduce((x,y)=>x+y,0);
  const out = new Map();
  for(let start=a+cycle*Math.floor((from-a-405)/cycle);start<to;){
    for(const step of steps) {
      for(const m of positions) {
        const k=start+m;
        if(k<from||k>to||m>step+extra) continue;
        if(!out.has(k)) out.set(k,[]);
        out.get(k).push(m);
      }
      start+=step;
    }
  }
  return out;
}
function score(model,positions,opts) {
  const warnings = new Set(issuers(model,opts.base,low,high,opts.extra,positions).keys());
  const hits=new Set([...opts.goal].filter(k=>warnings.has(k)));
  return {model,warnings,hits,n:opts.goal.size};
}

const fixed=['223','358','405'];
const models=[...fixed,'M1','M2','M3','M4','M5'];
function scoreRow(s, panel='model'){
  const h=s.hits.size, n=s.warnings.size;
  return '<tr data-'+panel+'="'+s.model+'"><th scope="row">'+s.model+'</th><td><div class="meter"><b aria-hidden="true"><i style="width:'+(h*100/s.n)+'%"></i></b><span>'+h+'</span></div></td>'+
    '<td>'+(s.n-h)+'</td><td>'+n+'</td><td>'+(n-h)+'</td><td>'+(100*h/n).toFixed(2)+'</td></tr>';
}
function cases(opts){
  el('caseHead').textContent='Start in '+el('year').value+' · '+el('lifetime').selectedOptions[0].textContent;
  el('casesBody').innerHTML=DATA.cases.map(k=>'<tr><th scope="row">'+fmt(DATA.dates[k])+'</th>'+
    fixed.map(j=>{
      const source=issuers(j,opts.base,k,k,opts.extra,all).get(k)||[];
      return '<td>'+(source.length?source.sort((a,b)=>a-b).map(m=>
         '<span class="position'+(included.has(m)?' on':'')+'" aria-label="Month '+m+
         (included.has(m)?' included':' excluded')+'">'+m+'</span>').join(''):'—')+'</td>';
    }).join('')+'</tr>').join('');
}
function detail(){
  const model=el('detail').value, opts=settings();
  const now=score(model,included,opts), prior=score(model,reference,opts);
  const add=diff(now.hits,prior.hits), drop=diff(prior.hits,now.hits);
  const extra=diff(now.warnings,prior.warnings), lost=diff(prior.warnings,now.warnings);
  el('delta').textContent=extra.length||lost.length ?
    plural(extra.length,'warning month')+' added, '+lost.length+' removed. Matches gained '+add.length+' · lost '+drop.length+'.':
    'The warning months match the reference schedule. The same solar eclipses are covered.';
  function dates(ks,title) {
    return ks.length?'<p><strong>'+title+'</strong></p>'+ks.map(k=>'<span>'+fmt(DATA.dates[k])+'</span>').join(''):'';
  }
  el('changed').innerHTML=dates(add,'New matches')+dates(drop,'Lost matches');
  const retain=el('lifetime').value==='retain';
  el('aliasTitle').textContent=model==='405'?'No overlap at 405':retain?'One month, two issuers':'The overlap ends early';
  const rhs=model==='223'?246:381;
  el('equation').textContent=model==='405'?'405 + 23 = 428':model==='223'?'223 + 23 = 246':'358 + 23 = 381';
  el('explain').textContent=model==='405'?'A 405-month restart leaves no overlap. A new month 23 falls after the older table ends.':
    !retain?'The older table ends too early to issue the later position after this step. Month 23 can still be used in the new table.':
    model.startsWith('M')?'In four of five steps, 23 shares an alert with 381. After a short step, its partner is 246.':
    'Month 23 in a new table and month '+rhs+' in the older one refer to the same lunation. Including both costs the same as choosing either alone.';
  el('demo').textContent='Compare 23 and '+rhs+' together';
  el('demo').hidden=!retain||model==='405'||model.startsWith('M');
}
function render(){
  const opts=settings();
  for(const b of el('switches').children){
    const on=included.has(+b.dataset.m);
    b.setAttribute('aria-pressed',String(on));
    b.querySelector('span').textContent=on?'✓':'+';
  }
  el('count').textContent=included.size+' of 69 active';
  const removed=diff(reference,included);
  el('notes').textContent=(removed.length?'Omitted reference months include '+list(removed)+'. ':'The 55 reference months remain active. ')+
    'The gold underline marks the column being inspected above.';
  const key=el('target').value;
  const hint=key==='world'?'The NASA catalog includes solar eclipses anywhere on Earth.':
    key.startsWith('region')?'Somewhere in 14–21° N, 86–94° W with S5 ±300 s and the Sun at or above 0°. The location and rotation can vary by event.':
    'At Chichén Itzá, Uxmal, Tulum or Cozumel with S5 rotation and the Sun at or above 3°.';
  el('targetNote').textContent=opts.goal.size+' solar eclipses qualify. '+hint+(key.includes('25')||key.includes('50')?' Percentages refer to solar disk area.':'');
  lastScores=models.map(j=>score(j,included,opts));
  el('fixed').innerHTML=lastScores.slice(0,3).map(s=>scoreRow(s)).join('');
  el('mixed').innerHTML=lastScores.slice(3).map(s=>scoreRow(s)).join('');
  detail();
  cases(opts);
  showCopan();
}
function updatePreset() {
  el('preset').value=Object.keys(DATA.sets).find(t=>{
    const s=DATA.sets[t];return s.length===included.size && s.every(m=>included.has(m));
  })||'custom';
}
function move(d) {
  const idx=(C.indexOf(inspect)+d+C.length)%C.length;
  read(C[idx]);
}
function toggle(m) {
  if(included.has(m)) included.delete(m);else included.add(m);
  updatePreset();read(m);render();
}
function reset() {
  loadShort('55');
  el('cpOrigin').value=DATA.copan.first;el('cpKind').value='lunar';el('cpOffset').value='0';
  el('year').value='1116';el('target').value='north';el('lifetime').value='retain';
  el('bandReading').value='bridge';el('bandWidth').value='23.55';el('bandH').value='173.30906';
  el('detail').value='358';included=new Set(reference);updatePreset();read(23);render();
}
function saveCsv() {
  const header='start,target,lifetime,months,model,events,warnings,hits,missed,unmatched,hits_per_100';
  const rows=lastScores.map(s=>[el('year').value,el('target').value,el('lifetime').value,
    '"'+[...included].sort((a,b)=>a-b).join(' ')+'"',s.model,s.n,s.warnings.size,s.hits.size,
    s.n-s.hits.size,s.warnings.size-s.hits.size,(100*s.hits.size/s.warnings.size).toFixed(5)].join(','));
  const url=URL.createObjectURL(new Blob([[header,...rows,''].join('\n')],{type:'text/csv'}));
  const a=document.createElement('a');a.href=url;a.download='the-maya-sky-1151-1500.csv';a.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}
for(const m of C){
  const opt=new Option('m'+m+' · D'+DATA.card[m].page,m);
  el('focus').add(opt);
  el('bandMonth').add(new Option('Month '+m,m));
  const btn=document.createElement('button');
  btn.setAttribute('aria-label','Include month '+m);btn.dataset.m=m;
  btn.innerHTML='<span aria-hidden="true"></span>'+m;
  btn.addEventListener('click',()=>toggle(m));
  el('switches').append(btn);
}
el('bandMonth').onchange=()=>read(+el('bandMonth').value);
for(const id of ['bandReading','bandH','bandWidth']) el(id).onchange=showBands;
for(const btn of document.querySelectorAll('[data-test]')) btn.onclick=()=>{
  included=new Set(DATA.sets[btn.dataset.test]);updatePreset();render();
  el('preset').focus({preventScroll:true});el('compare').scrollIntoView();
};
el('focus').onchange=()=>read(+el('focus').value);
el('prev').onclick=()=>move(-1);el('next').onclick=()=>move(1);
el('preset').onchange=()=>{included=new Set(DATA.sets[el('preset').value]);render();};
for(const k of ['year','target','lifetime']) el(k).onchange=render;
el('detail').onchange=detail;el('reset').onclick=reset;el('csv').onclick=saveCsv;
el('demo').onclick=()=>{
  included=new Set([...reference,23,el('detail').value==='223'?246:381]);updatePreset();read(23);render();
};
el('showmixed').onclick=()=>{
  const on=el('mixed').hidden;
  el('mixed').hidden=!on;el('mixednote').hidden=!on;
  el('showmixed').setAttribute('aria-expanded',String(on));
  el('showmixed').textContent=on?'Hide five mixed phases':'Show five mixed phases';
};

const cp = DATA.copan;
function cpForecast(a, type, sel) {
  const [start,end]=cp.windows[type];
  return fixed.map(model=>{
    const warnings=issuers(model,a,start,end,405,sel);
    const hits=new Set(cp[type].filter(k=>warnings.has(k)));
    return {model,hits,warnings,n:cp[type].length};
  });
}
function showCopan(){
  const a=+el('cpOrigin').value, type=el('cpKind').value, offset=+el('cpOffset').value;
  const [k,date,linked,other]=cp.starts.find(s=>s[0]===a);
  const scores=cpForecast(a+offset,type,included);
  el('cpRows').innerHTML=scores.map(s=>scoreRow(s,'copan')).join('');
  const perfect=scores.filter(s=>s.hits.size===s.n);
  const special=(a===cp.first && !offset && type==='lunar');
  const kind=type==='endpoints'?'printed group endpoints':type==='solar'?'solar opportunities':'lunar opportunities';
  const span=type.includes('-')?type.replace(/^0/,'').replace('-','–'):'Jan 601 to May 802';
  el('cpNote').textContent=cp[type].length+' '+kind+' at Copán · '+included.size+
    ' active positions · '+fmt(date)+(offset===0?'':offset===1?' plus one month':' minus one month')+
    ' · '+span+(type==='endpoints'?'. The printed sample is incomplete. Unmatched warnings cannot be classified as false alarms.':'');
  // Count matches for all earlier lunar origins using residues, independently of the issuer lists.
  const totals=[223,358].map(step=>{
    const counts=Array(step).fill(0);
    for(const goal of cp[type]) counts[(goal%step+step)%step]++;
    const residues=[...new Set([...included].map(m=>m%step))];
    return cp.starts.map(([start])=>residues.reduce((n,m)=>n+counts[((start+offset+m)%step+step)%step],0));
  });
  const greater=totals[0].filter((n,i)=>n>totals[1][i]).length;
  const less=totals[0].filter((n,i)=>n<totals[1][i]).length;
  const tie=cp.starts.length-greater-less;
  el('cpCompare').textContent='Across all 250 lunar starts with these settings, 223 has more hits at '+
    greater+' starts and 358 at '+less+'. They tie at '+tie+'.';
  show503();
  const matches=[linked,other].filter(Boolean).join(' ').split(' ').filter(Boolean).map(Number).sort((x,y)=>x-y);
  el('cpEarly').textContent='From '+fmt(date)+', before any shift, '+
    (matches.length?'local lunar eclipses fall at '+plural(matches.length,'connecting position')+' ('+list(matches)+').':'none of the fourteen positions has a local lunar match.');
  el('cpCase').textContent=special?
    'The total lunar eclipse at month 23 stays below the horizon at Copán in all five samples. '+(
      included.has(65)?'Month 65 covers 29 May 793 under 223.':'Month 65 is the only available position for 29 May 793 under 223.'):
    perfect.length?'Full coverage for this start is possible with '+list(perfect.map(s=>s.model))+'. A match by month leaves the calendar day untested.':
    'The early comparison always uses lunar eclipses. Changing the target or shifting the start affects the later test only.';
}
function show503(){
  const pick=['base55','band5','band6'].find(t=>included.size===DATA.sets[t].length && DATA.sets[t].every(m=>included.has(m)));
  const tag=pick||'band5';
  const label={base55:'Reference 55',band5:'Swap five',band6:'Swap six'}[tag];
  const sel=new Set(DATA.sets[tag]), seen=new Set(cp.case503);
  const heads=[...sel].filter(m=>!sel.has(m<=6?m+399:m-6));
  const covered=cp.case503.filter(m=>sel.has(m)).length;
  const matched=heads.filter(m=>seen.has(m)).length;
  el('cp503note').textContent=(pick?'':'Separate example · ')+label+' · '+covered+' of 36 eclipses covered · '+matched+' of 9 group starts occupied';
  el('cp503heads').innerHTML=heads.map(m=>'<span class="'+(seen.has(m)?'found':'absent')+'">'+m+
    '<span class="sr">'+(seen.has(m)?' matched':' missed')+'</span></span>').join('');
  el('cp503test').textContent=({base55:'The reference misses 23, 158, 246, 293 and 381. It passes the joint test twice later, in 1186 and 1240.',
    band5:'This is the only one of the three readings to pass both tests in 503. It never passes both in the later comparison.',
    band6:'The first month of the third group moves to 111. No local umbral eclipse qualifies there. This reading has no joint match in the later comparison.'})[tag];
  for(const b of document.querySelectorAll('[data-503]')) b.setAttribute('aria-pressed',String(b.getAttribute('data-503')===tag));
}
for(const b of document.querySelectorAll('[data-503]')) b.onclick=()=>{
  el('cpOrigin').value=cp.first+2500;el('cpKind').value='lunar';el('cpOffset').value='0';
  included=new Set(DATA.sets[b.getAttribute('data-503')]);updatePreset();read(23);render();
};
for(const [k,d] of cp.starts) el('cpOrigin').add(new Option(fmt(d),k));
for(const id of ['cpOrigin','cpKind','cpOffset']) el(id).onchange=showCopan;
for(const btn of document.querySelectorAll('[data-epoch]')) btn.onclick=()=>{
  el('cpOrigin').value=cp.first+(+btn.dataset.epoch);showCopan();
};
el('cpBase').onclick=()=>{included=new Set(reference);updatePreset();render();};
el('cp65').onclick=()=>{included=new Set([...reference,65]);updatePreset();read(65);render();};
const missingAllowed=new Set([35,41,106,111]);
const phaseOrder=[17,23,111,152,158,246,287,293,381,65,71,200,206,335];
function offsetForDay(m,mode,spacing){
  const w=DATA.dayOffsets[mode][m];
  if(!w) return null;
  const cycle=26000000, val=w[1]*100000-w[0]*spacing;
  return ((val%cycle+cycle+cycle/2)%cycle)-cycle/2;
}
function chosenAt(mode,spacing,width,mid,free){
  const selected=new Set();
  for(const m of all){
    const x=offsetForDay(m,mode,spacing);
    if(x===null?free.has(m):2*Math.abs(x-mid)<=width) selected.add(m);
  }
  return selected;
}
function phaseControls(){
  const mode=el('bandReading').value, d=DATA.dayOffsets[mode];
  const w=Math.round(+el('bandWidth').value*100000)/2;
  el('center').min=-w;el('center').max=w;
  const missing=all.filter(m=>!d[m]);
  el('freeDays').hidden=missing.length===0;
  el('freeButtons').replaceChildren();
  for(const m of missing){
    const label=document.createElement('label'), box=document.createElement('input');
    box.type='checkbox';box.checked=missingAllowed.has(m);box.value=m;
    box.onchange=()=>{if(box.checked)missingAllowed.add(m);else missingAllowed.delete(m);drawPhase();};
    label.append(box,' '+m);el('freeButtons').append(label);
  }
  drawPhase();
}
function drawPhase(){
  const mode=el('bandReading').value,mid=+el('center').value;
  const h=Math.round(+el('bandH').value*100000), w=Math.round(+el('bandWidth').value*100000);
  const chosen=chosenAt(mode,h,w,mid,missingAllowed);
  const label=(mid>0?'+':'')+(mid/100000).toFixed(5);
  el('centerValue').textContent=label;
  el('center').setAttribute('aria-valuetext',label+' days');
  const n=C.filter(m=>chosen.has(m)).length;
  el('phaseTitle').textContent=chosen.size+' active positions including '+plural(n,'connector');
  el('phaseMonths').innerHTML=phaseOrder.map(m=>'<span class="'+(chosen.has(m)?'included':'')+
    '" aria-label="Month '+m+(chosen.has(m)?' active':' inactive')+'">'+m+'</span>').join('');
  const span=Math.abs(offsetForDay(23,mode,h)-offsetForDay(65,mode,h))/100000;
  el('phaseTest').textContent='For months 23 and 65, the closest shared span is '+span.toFixed(5)+
    ' days using '+(mode==='edited'?'6 Cimi':'6 Cib')+' at 65. '+(span>w/100000?'They cannot fit together.':'The width permits this pair.');
  const opts={base:DATA.bases[el('phaseYear').value],goal:new Set(DATA.targets.north),extra:405};
  el('phaseRows').innerHTML=fixed.map(model=>{
    const s=score(model,chosen,opts), hits=s.hits.size, alerts=s.warnings.size;
    return '<tr><th scope="row">'+model+'</th><td>'+hits+'</td><td>'+alerts+'</td><td>'+(100*hits/alerts).toFixed(2)+'</td></tr>';
  }).join('');
  return chosen;
}
function loadShort(label){
  el('bandReading').value='bridge';el('bandWidth').value='23.55';el('bandH').value='173.30906';
  el('phaseYear').value=label==='45'?'1116':'1083';
  missingAllowed.clear();
  for(const m of [35,41,106,111]) if(label!=='45'||m!==35) missingAllowed.add(m);
  el('center').value=({55:-267000,50:-635000,45:605000})[label];
  showBands();
}
for(const b of document.querySelectorAll('[data-short]')) b.onclick=()=>loadShort(b.dataset.short);
el('center').oninput=drawPhase;
el('phaseYear').onchange=drawPhase;
el('applyPhase').onclick=()=>{
  included=drawPhase();el('year').value=el('phaseYear').value;
  el('target').value='north';el('lifetime').value='retain';updatePreset();render();
  el('preset').focus({preventScroll:true});el('compare').scrollIntoView();
};

reset();
