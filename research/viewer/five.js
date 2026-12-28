'use strict';
const el = id => document.getElementById(id);
const data = JSON.parse(el('data').textContent);
const [lo, hi] = data.bounds;
const hints = {
  solar_north: 'Solar overlap at Chichén Itzá, Uxmal, Tulum or Cozumel. The Sun must be at least 3° high. Earth rotation follows the S5 estimate.',
  solar_area25: 'At least 25% of the Sun’s apparent area covered at one or more of the four sites, with a 3° horizon and S5 rotation.',
  region: 'Any geometric overlap somewhere inside 14–21° N, 86–94° W, including water. Rotation can vary by ±300 seconds around S5 for each event.',
  lunar_Copan: 'Umbral lunar eclipses with the Moon above the horizon at Copán in at least one of five samples. Assign the event to the preceding new moon.',
  solar_world: 'All solar eclipses in the NASA catalog for these lunations, even if invisible throughout the Maya region.'
};
const mod = (m,n) => (m % n+n) % n;
let selected = 358;

function renderTable(list) {
  const counts = [];
  el('map').innerHTML = ['I','II','III'].map((id,i) => {
    const months = Array.from({length:7},(_,j) => 70+135*i+6*j);
    const count = months.filter(m=>list.has(m)).length;
    counts.push(count);
    const cells = months.map(m => {
      const on = list.has(m), ghost = m===70 || m===205;
      const status = (ghost?'unlisted, ':'written, ')+(on?'selected':'left out');
      return `<div class="cell ${on && list.has(m+6)?'link':''}"><span class="${ghost?'ghost ':''}${on?'on':''}" title="Month ${m} · ${status}" aria-label="Month ${m}, ${status}" role="img">${m}</span></div>`;
    }).join('');
    return `<div class="track"><b>${id}</b>${cells}<b class="${count===5?'five':''}" aria-label="${count} in the run">${count}</b></div>`;
  }).join('');
  const base = el('reading').value==='base55', added=el('add').checked;
  el('size').textContent=list.size + ' selected';
  el('before').innerHTML = '<strong>'+counts.join(' / ')+'.</strong> ' + (added?
    'Both gaps are filled by assumption. All three rows now have equal length.'+
    (base?' In the reference list this is a sensitivity test only.':'') :
    base?'Keeping 106 and 241 gives six in each of the first two rows. Month 340 makes the third row one longer.':
    'The two fives start at 76 and 211. A written month at 340 extends the third run to six. Try adding the two unlisted months.');
  let n=0;
  for (let m=23;list.has(m);m+=6) n++;
  const periodic=[...list].every(m=>list.has(mod(m+134,405)+1));
  el('role').innerHTML = '<strong>' + (n?`Month 23 starts a run of ${n}.`:'Month 23 is off.')+'</strong> '+
    (periodic?'The entire list now repeats every 135 months. A 405-month replay gives the same warnings as three short copies.':
    'It sits in a different group from the rows above. '+
    (list.has(23)!==!base?'This edit changes only membership. It does not refit the date window.':'The date constraint links the groups.'));
}

function score(list,rule,target,year,policy) {
  const months = [...list].filter(m=>m<=rule+data.grace[policy]);
  const warned = new Set();
  for (let b=data.anchors[year];b<hi;b+=rule) {
    for (const m of months) if(b+m>=lo && b+m<=hi) warned.add(b+m);
  }
  const hits = target.reduce((s,k)=>s+Number(warned.has(k)),0);
  const phases = new Set(months.map(m=>mod(m-1,rule)+1));
  const has = m=>phases.has(mod(m-1,rule)+1);
  const lengths = [...phases].sort((a,b)=>a-b).filter(m=>!has(m-6)).map(m=>{
    let n=1;
    while(has(m+6*n)) n++;
    return n;
  });
  return {rule,hits,alerts:warned.size,rate:100*hits/warned.size,lengths,
          other:months.filter(m=>m!==23 && mod(m-23,rule)===0)};
}

function replay(list) {
  const key = el('target').value, year = el('year').value, policy = el('retention').value;
  const target = data.targets[key];
  el('measure').textContent=target.length+' modeled opportunities. '+hints[key];
  const scores = data.rules.map(r=>score(list,r,target,year,policy));
  scores.forEach(({rule,hits,alerts,rate,lengths})=>{
    const row = el('r'+rule);
    row.classList.toggle('chosen',rule===selected);
    row.querySelector('button').setAttribute('aria-pressed',rule===selected);
    row.querySelector('.cover').innerHTML=`<span><i style="width:${100*hits/target.length}%"></i></span>${hits} / ${target.length}`;
    row.querySelector('.alerts').textContent=alerts;
    row.querySelector('.rate').textContent=rate.toFixed(2);
    row.querySelector('.exact').textContent=lengths.filter(n=>n===5).length;
    row.dataset.hits=hits;
  });
  const best = key => scores.filter(q=>q[key]===Math.max(...scores.map(s=>s[key]))).map(q=>q.rule).join(' and ');
  const h=best('hits'),r=best('rate');
  el('rank').innerHTML=(h===r?`<strong>${h}</strong> leads on both matches and hits per 100 alerts.`:
    `Most matches at <strong>${h}</strong>. Most hits per 100 alerts at <strong>${r}</strong>.`)+
    ' Choose a restart number to inspect its runs.';
  const q=scores.find(s=>s.rule===selected);
  const other = new Set(list);
  if(list.has(23)) other.delete(23); else other.add(23);
  const toggle=score(other,selected,target,year,policy);
  el('caption').textContent='Run lengths for a '+selected+'-month restart';
  el('chain').innerHTML=q.lengths.map(n=>`<span class="${n===5?'five':''}">${n}</span>`).join('');
  const added=Math.abs(q.alerts-toggle.alerts),hits=Math.abs(q.hits-toggle.hits);
  el('cost').innerHTML=`<strong>With 23 versus without it, ${added} additional ${added===1?'warning':'warnings'} and ${hits} additional ${hits===1?'hit':'hits'}.</strong> `+
    (q.other.length ? `Month ${q.other[0]} of the previous table already covers the same phase. ${q.other[0]} − ${selected} = 23.` :
     'No surviving entry in the previous table duplicates month 23.')+
    ` In the selected schedule, ${target.length-q.hits} opportunities are missed and ${q.alerts-q.hits} warnings have no match.`;
  el('cost').dataset.added=added;
  el('cost').dataset.hits=hits;
}

function refresh() {
  const list=new Set(data.lists[el('reading').value]);
  if(el('m23').checked) list.add(23); else list.delete(23);
  if(el('add').checked) {list.add(70);list.add(205);}
  renderTable(list);
  replay(list);
  let yes=0;
  el('examples').innerHTML=data.dates.map(d=>{
    const on=list.has(Number(d.month405));
    yes+=Number(on);
    return `<tr class="${on?'match':''}"><td>${d.julian}</td><td>${d.name}</td><td>${d.month405}</td><td>${on?'Yes':'No'}</td></tr>`;
  }).join('');
  el('familyHits').textContent=yes+' of 8 lie on a selected position in the 405-month replay. Every date is the middle day of its corresponding three-day set, including dates at positions left out.';
}

el('comparison').innerHTML=data.rules.map(r=>`<div id="r${r}" class="row"><button type="button" aria-label="Inspect ${r} months">${r}</button><div class="cover"></div><span class="alerts"></span><span class="rate"></span><span class="exact"></span></div>`).join('');
for(const r of data.rules) el('r'+r).querySelector('button').onclick=()=>{selected=r;refresh();};
el('dates').textContent='Local Gregorian dates at Uxmal in the reconstruction are '+data.madrid.join(', ')+'.';
el('reading').onchange=()=>{el('m23').checked=data.lists[el('reading').value].includes(23);el('add').checked=false;refresh();};
for(const key of ['m23','add','year','retention','target']) el(key).onchange=refresh;
el('reset').onclick=()=>{
  for(const key of ['reading','year','retention','target']) el(key).value={reading:'band6',year:'1116',retention:'retain',target:'solar_north'}[key];
  el('m23').checked=true;
  el('add').checked=false;
  selected=358;
  refresh();
};
refresh();

function madridCases(){
  const tol=Number(el('error').value),season=el('season').value,strict=el('consecutive').checked;
  const cases=data.candidates.filter(([,err,consecutive,pop,distance])=>
    err<=tol && (!strict||consecutive) && (season==='off'||(pop&&distance<=Number(season))));
  el('mc').textContent=cases.length+' of '+(strict?60:301)+' candidate sequences';
  el('years').innerHTML=cases.length?cases.map(([year])=>'<span>'+year+'</span>').join(''):'No matching years';
}
function lunarTest(){
  const site=el('site').value,minimum=Number(el('mag').value),peak=el('peak').checked;
  const year=el('experiment').value,early=year==='755',height=Number(el('height').value);
  const keep=new Set(data.lunar[year].filter(([s,,m,p,a])=>s===site&&m>=minimum&&(peak?p:a)>height).map(v=>v[1]));
  el('lunarIntro').textContent=early?
    'Start near 9.16.4.10.8 in November 755. Look for the five starting at 76, then at 211. A third test at 299 comes from a different grouping of Copán eclipses. The last two starts are 88 lunations apart.':
    'Take the last proposed Madrid eclipse as a new start. This assumption was chosen after a search. The conjunction 23 months later falls on 2 Manik under correlation 584283. A slight lunar eclipse follows 16 civil days later.';
  const passed=[];
  el('lunar').innerHTML=(early?[70,205,293]:[70,205]).map((start,i)=>{
    const ms=Array.from({length:7},(_,j)=>start+6*j);
    const n=ms.slice(1,6).filter(m=>keep.has(m)).length;
    if(n===5&&!keep.has(start)&&!keep.has(start+36)) passed.push(start+6);
    const cells=ms.map((m,j)=>'<div class="cell'+(j===0||j===6?' edge':'')+'"><span class="'+(keep.has(m)?'on':'')+
      '" aria-label="Month '+m+(keep.has(m)?', passes':', fails')+'" role="img">'+m+'</span></div>').join('');
    return '<div class="lrow"><b>'+['I','II','III'][i]+'</b>'+cells+'<b>'+n+'/5</b></div>';
  }).join('');
  el('lunarNote').textContent=(passed.length?'Exact runs start at '+passed.join(' and ')+'. ':'No row is an exact five. ')+
    (early?'No solar or umbral eclipse at month 23. Month 106 '+(keep.has(106)?'passes':'fails')+
    ' and month 194 '+(keep.has(194)?'passes':'fails')+' the lunar test.':
    'Month 23 '+(keep.has(23)?'passes':'fails')+' at magnitude 0.0212. The second row misses at least 223 and 229.');
  el('jump').textContent='Try '+year+' with the reference solar list ↑';
}
function returns(){
  el('returns').innerHTML=data.returns[el('era').value].map(tr=>'<tr>'+tr.map(n=>'<td>'+n+'</td>').join('')+'</tr>').join('');
}
for(const key of ['error','season','consecutive']) el(key).onchange=madridCases;
for(const key of ['experiment','mag','site','peak','height']) el(key).onchange=lunarTest;
el('era').onchange=returns;
el('jump').onclick=()=>{
  el('year').value=el('experiment').value;
  el('reading').value='base55';
  el('retention').value='retain';
  el('target').value='solar_north';
  selected=405;
  el('reading').onchange();
  el('year').focus({preventScroll:true});
  el('restarts').scrollIntoView();
};
function copanOrders(){
  const D=+el('cycleDays').value, flex=+el('shortDays').value, column=el('day65').checked?5:4;
  const values=[0,0], fmt=n=>n.toLocaleString('en-US');
  el('orderRows').innerHTML=[38,39,40,41,42].map(n=>{
    const cells=[1,0].map(i=>{
      const k=data.copan.find(row=>row[0]===D && row[1]===flex && row[2]===i && row[3]===n)[column];
      values[i]+=k;
      return '<td>'+fmt(k)+'</td>';
    });
    return '<tr><td>'+n+'</td>'+cells.join('')+'</tr>';
  }).join('');
  const [without,with23]=values;
  el('orderNote').textContent=without?
    fmt(without)+' arrangements omit 23. Allowing 147 days removes the requirement for a boundary there.':
    with23?'All '+fmt(with23)+' fits have a boundary at 23. Each reaches day 679 there but gets to 65 one day early.':
    (D===6585?'No fit. The calendar falls at least one day short between the panel 2 and Stela A residues.':
    'No fit. The 39-group layouts reach 65 on day 1,918. Try allowing 147 days.');
}
for(const key of ['cycleDays','shortDays','day65']) el(key).onchange=copanOrders;
function resetWitnesses(){
  el('cycleDays').value='6586';
  el('shortDays').value='0';
  el('day65').checked=false;
  copanOrders();
  for(const key of ['error','season','site','mag','era','experiment','height'])
    el(key).value={error:'2',season:'off',site:'Copan',mag:'0',era:'all',experiment:'755',height:'0'}[key];
  el('consecutive').checked=false;
  el('peak').checked=false;
  madridCases();
  lunarTest();
  returns();
}
el('reset').addEventListener('click',resetWitnesses);
resetWitnesses();
function revealSection(){
  const node=document.getElementById(location.hash.slice(1));
  if(node && node.tagName==='DETAILS') node.open=true;
}
window.addEventListener('hashchange',revealSection);
revealSection();
