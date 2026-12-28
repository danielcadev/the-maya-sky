'use strict'
const $=id=>document.getElementById(id)
const nf=n=>Number(n).toLocaleString('en-US')
const date=(d,short=false)=>{
 const [y,m,day]=d.split('-').map(Number)
 const month='January February March April May June July August September October November December'.split(' ')[m-1]
 return day+' '+(short?month.slice(0,3):month)+' '+y
}
const names={
 site:{Chichen:'Chichén Itzá',Uxmal:'Uxmal',Tulum:'Tulum',Cozumel:'Cozumel',USAC:'18° N, 90.5° W',PocoUinic:'Poco Uinic'},
 rotation:{S5:'S5 spline',NASA:'NASA ΔT','S5-300':'S5 − 300 s','S5-120':'S5 − 120 s','S5+120':'S5 + 120 s','S5+300':'S5 + 300 s'},
 horizon:{0:'0°',3:'3°',8:'8°'},
 anchor:{1043:'1043',1076:'1076',1083:'1083',1116:'1116'},
 policy:{retain:'Keep to the end',through18:'Keep 18 months',replace:'Retire at reset'},
 period:{'0356-1500':'356–1500','0356-1042':'356–1042','1043-1148':'1043–1148','1149-1150':'1149–1150','1151-1500':'1151–1500'},
 test:{overlap:'Any overlap',area25:'At least 25% area',area50:'At least 50% area',linear_area:'Area at peak vs height',linear_magnitude:'Magnitude vs height',any_linear_area:'Area at any time vs height'}
}
const defaults={site:'Chichen',rotation:'S5',horizon:'3',anchor:'1083',policy:'retain',period:'0356-1500',test:'overlap'}
const state={...defaults}
let selected=734
const wanted=new Set([1048])
const restarts=new Set()
const labelClock=n=>[Math.floor(n/3600),Math.floor(n/60)%60,n%60].map(x=>String(x).padStart(2,'0')).join(':')
const width=480
const xy=p=>[238+p[1]*.00124,181-p[2]*.00124]
const set=(id,obj)=>Object.entries(obj).forEach(([a,b])=>$(id).setAttribute(a,b))
const group=()=>state.anchor+'/'+state.policy
const phaseKey=()=>[group(),state.period,state.rotation,state.horizon,state.test].join('/')
const getSky=()=>DATA.sky[[state.site,state.rotation,state.horizon].join('/')]
const pg=(p,a)=>[width*(p[0]-a[0][0])/(a.at(-1)[0]-a[0][0]),55-p[4]*.000096]
const keyName=n=>['M1','M2','M3','M4','M5'][n]
for(const control of document.querySelectorAll('select:not([data-local])')){
 const key=control.dataset.sync||control.id
 for(const [value,title] of Object.entries(names[key])) control.add(new Option(title,value))
 control.value=state[key]
 control.onchange=()=>{
   state[key]=control.value
   for(const c of document.querySelectorAll('select:not([data-local])'))if((c.dataset.sync||c.id)===key)c.value=state[key]
   if(['site','rotation','horizon'].includes(key))sky()
   if(key!=='site')phases()
   if(['anchor','policy'].includes(key))orders()
 }
}
$('ticks').innerHTML=Array.from({length:72},(_,i)=>'<line x1="238" y1="47" x2="238" y2="'+(i%6===0?38:43)+'" transform="rotate('+i*5+' 238 181)" stroke="'+(i%6===0?'#84acba':'#506b81')+'"/>').join('')
function disk(){
 const [, , ,a]=getSky()
 const p=a[+$('minute').value], [cx,cy]=xy(p), [x,y]=pg(p,a)
 const time=labelClock(p[0])
 set('moon',{cx,cy,r:p[3]*.00124})
 set('center',{cx,cy})
 set('cursor',{d:'M'+x+' 1V56'})
 set('dot',{cx:x,cy:y})
 const area=(p[4]/10000).toFixed(2)+'%'
 $('area').textContent=area
 $('time').textContent=time
 $('alt').textContent=(Math.max(0,p[5])/10000).toFixed(2)+'°'
 $('az').textContent=(p[6]/10000).toFixed(2)+'°'
 $('timeLabel').textContent='10 September 1048'
 $('skySite').textContent=names.site[state.site]
 $('minute').setAttribute('aria-valuetext',time+' local mean time, '+area+' covered')
 $('diskTitle').textContent=names.site[state.site]+' at '+time+', '+area+' of the Sun covered'
}
function sky(){
 const [idx,dt,length,a]=getSky()
 $('minute').max=a.length-1
 $('minute').value=idx
 const path='M'+a.map(p=>xy(p).join(',')).join(' L')
 const curve='M'+a.map(p=>pg(p,a).join(',')).join(' L')
 set('path',{d:path})
 set('insidePath',{d:path})
 set('curve',{d:curve})
 set('ribbon',{d:curve+' L480 55 L0 55 Z'})
 $('start').textContent=labelClock(a[0][0])
 $('end').textContent=labelClock(a.at(-1)[0])
 $('duration').textContent='At ΔT = '+nf(dt)+' s, the overlap lasts '+length.toFixed(1)+' minutes above the selected cutoff. The peak covers '+(a[idx][4]/10000).toFixed(2)+'% at '+labelClock(a[idx][0])+'.'
 disk()
}
$('minute').oninput=disk
$('peak').onclick=()=>{$('minute').value=getSky()[0];disk()}
const activeLabel=s=>s.split(' ').map(x=>x.endsWith('-')?x.slice(0,-1)+' gap':x).join(' + ')
function phases(){
 const [n,groups,m,keep,events,hits]=DATA.phase[phaseKey()]
 const example=DATA.offsets[state.policy]
 if(!example.some(([x])=>x===selected))selected=example[0][0]
 const nsets=groups===1?'one capture pattern':groups+' capture patterns'
 $('criteria').textContent=state.test.includes('linear')?'The height rule sets a threshold of 25% at the horizon, rising to 94% at the zenith. It is a modern test of sensitivity.':''
 $('phaseTitle').textContent=n===0?'No qualifying events':events.length+' of '+n+(n===1?' event':' events')+(events.length===1?' separates':' separate')+' the phases'
 $('phaseTitle').textContent+=n?' · '+nsets:''

 const survivors=keep?keep.split(' ').map(x=>'M'+x).join(', '):''
 const verdict=events.length===0?'All five phases agree on every event.':keep?'The phases covering every separating event are '+survivors+'.':'No phase covers all the separating events.'
 const additional=m?nf(m)+(m===1?' event is missed by all five phases.':' events are missed by all five phases.'):'There are no shared misses.'
 $('common').textContent=n?verdict+' '+additional+' Total matches from M1 to M5 are '+hits.join(', ')+'.':'Select another period or visibility test.'
 $('phaseRows').innerHTML=example.map(([x,v])=>{
   const cells=Array.from({length:5},(_,i)=>'<td><span role="img" class="'+(v.includes(i+1)?'yes':'')+'" aria-label="'+(v.includes(i+1)?'Warning':'No warning')+'"></span></td>')
   return '<tr data-offset="'+x+'"><td><button type="button" aria-pressed="'+(x===selected)+'" aria-label="Month '+x+'">'+nf(x)+'</button></td>'+cells.join('')+'<td>'+events.filter(t=>t[0]===x).length+'</td></tr>'
 }).join('')
 for(const tr of $('phaseRows').rows)tr.onclick=()=>{
    selected=+tr.dataset.offset
    for(const row of $('phaseRows').rows)row.querySelector('button').setAttribute('aria-pressed',+row.dataset.offset===selected)
    trace()
 }
 trace()
 const sub=DATA.calendar[group()]
 $('sepTitle').textContent='September 1048 from the '+state.anchor+' base'
 let total=0
 $('sepPhases').innerHTML=Array.from({length:5},(_,i)=>{
    const rule=keyName(i),[active,hit]=sub[rule]
    total+=hit
    return '<div class="sepItem '+(hit?'hit':'')+'"><strong>'+rule+'</strong><span>'+activeLabel(active)+'</span></div>'
 }).join('')
 const word=total===5?'All five phases warn for this month.':total===0?'All five phases miss this month.':total+' of five phases warn for this month.'
 const fixed=['405','358','223'].filter(x=>sub[x][1])
 const text='None of the three fixed steps covers it.'
 $('sepText').textContent=word+' '+(fixed.length?'Fixed steps covering this month include '+fixed.join(' and ')+' lunations.':text)+' This comparison uses the date directly, regardless of period or visibility filter.'
}
function trace(){
 const [,v,marks]=DATA.offsets[state.policy].find(([x])=>x===selected)
 const series=DATA.phase[phaseKey()][4].filter(([x])=>x===selected)
 $('traceTitle').textContent='Month '+nf(selected)
 $('traceDates').textContent=series.length?series.map(row=>date(row[1])).join(' · '):'No qualifying eclipse falls at this offset in the selected sample.'
 $('tracePhases').innerHTML=marks.map((words,i)=>'<div><b>M'+(i+1)+'</b><span>'+activeLabel(words)+'</span>'+(v.includes(i+1)?'<strong>Warning</strong>':'<span>No warning</span>')+'</div>').join('')
}
function countOrders(tests,years,launches=[]){
 const low=Array(5).fill(0),high=Array(5).fill(20),impossible=[],picked=[]
 for(const id of years){
   const [d,status,first,l,s]=tests[id]
   if(status==='outside')continue
   picked.push([d,status,first,l,s])
   if(status==='never')impossible.push(d)
   if(status==='variable'){
     if(first==='L')low[s-1]=Math.max(low[s-1],l)
     else high[s-1]=Math.min(high[s-1],l-1)
   }
 }
 // A launch is a vertex in the grid of long and short steps.
 // The short steps before it have at most i preceding long steps, the rest at least i.
 for(const [d,longAfter,shortAfter] of launches){
   if(longAfter===undefined){impossible.push(d);continue}
   const i=20-longAfter,j=5-shortAfter
   for(let t=0;t<5;t++){
     if(t<j)high[t]=Math.min(high[t],i)
     else low[t]=Math.max(low[t],i)
   }
 }
 for(let j=1;j<5;j++)low[j]=Math.max(low[j-1],low[j])
 for(let j=3;j>=0;j--)high[j]=Math.min(high[j+1],high[j])
 let counts=Array(21).fill(0)
 counts[0]=1
 for(let i=0;i<5;i++){
   let running=0
   counts=counts.map((v,j)=>{running+=v;return j>=low[i]&&j<=high[i]?running:0})
 }
 return {n:impossible.length?0:counts.reduce((a,b)=>a+b,0),low,high,picked,impossible}
}
function orders(){
 const tests=DATA.tests[group()]
 const years=[790,1048,919,932,994,1008,1034,713,767,823,980]
 $('dates').innerHTML=years.map(year=>{
   const t=tests[year]
   const missing=t[1]==='outside'
   if(missing)wanted.delete(year)
   return '<label><input type="checkbox" value="'+year+'" '+(wanted.has(year)?'checked ':'')+(missing?'disabled ':'')+'>'+date(t[0],true)+'</label>'
 }).join('')
 for(const item of $('dates').querySelectorAll('input'))item.onchange=()=>{
    if(item.checked)wanted.add(+item.value)
    else wanted.delete(+item.value)
    summary()
 }
 const options=DATA.launch[state.anchor]
 $('launches').innerHTML=Object.entries(options).map(([y,[d]])=>
   '<label><input type="checkbox" value="'+y+'" '+(restarts.has(+y)?'checked ':'')+'>'+date(d,true)+'</label>').join('')
 for(const item of $('launches').querySelectorAll('input'))item.onchange=()=>{
    if(item.checked)restarts.add(+item.value)
    else restarts.delete(+item.value)
    summary()
 }
 summary()
}
function summary(){
 const launch=[...restarts].sort((a,b)=>a-b).map(y=>DATA.launch[state.anchor][y])
 const {n,low,high,picked,impossible}=countOrders(DATA.tests[group()],wanted,launch)
 $('remaining').textContent=nf(n)+' of 53,130 orders remain'
 const alerts=picked.map(([d,status,first,l,s])=>{
   const req=status==='never'?'No order contains this warning.':status==='always'?'Every order contains this warning.':'Short step '+s+' must come '+(first==='S'?'before':'after')+' long step '+l+'.'
   return '<p><b>'+date(d,true)+'</b> &nbsp;'+req+'</p>'
 }).join('')
 const starts=launch.map(([d,l,s])=>{
   const phrase=l===undefined?'No sequence can start a table here.':
     'The remaining sequence must contain '+l+' long and '+s+' short steps.'
   return '<p><b>Restart '+date(d,true)+'</b> &nbsp;'+phrase+'</p>'
 }).join('')
 $('formula').innerHTML=(alerts+starts)||'<p>Select a warning or restart date to test it.</p>'
 $('impossible').textContent=impossible.length?'At least one date rules out every order on its own.':n===0?'The selected constraints conflict.':state.anchor==='1043'?'1048 falls outside the interval ending in 1043.':''
 $('bars').innerHTML=low.map((v,i)=>{
   const label=!n?'None':v===high[i]?v:v+'–'+high[i]
   return '<div class="bar"><span>Short '+(i+1)+'</span><div class="track" aria-hidden="true">'+Array.from({length:21},(_,x)=>'<i class="'+(n&&x>=v&&x<=high[i]?'ok':'')+'"></i>').join('')+'</div><strong>'+label+'</strong></div>'
 }).join('')
}
$('reset').onclick=()=>{wanted.clear();restarts.clear();orders()}
$('try931').onclick=()=>{
 wanted.clear();wanted.add(1048)
 restarts.clear();restarts.add(931)
 $('anchor2').value='1083';$('anchor2').onchange()
 $('policy2').value='retain';$('policy2').onchange()
 $('orders').scrollIntoView({block:'start'})
}
sky()
phases()
orders()

function showDays(){
 const rule=$('dayRule').value, shift=+$('shift').value
 const lunar=rule==='lunar', b=+$('cycleB').value
 $('cycleControl').hidden=!lunar
 $('cycleLabel').value=b
 const [records,scores]=DATA.days[$('dayReading').value+'/'+(lunar?'lunar'+b:rule)]
 const [small,extra,total]=scores[shift]
 const fixed=rule==='literal'?'6,586':'6,585'
 const f=n=>Math.floor((1447*n+b)/49)
 const description=lunar?'Step 20 lasts '+nf(f(-1655)-f(-1878))+' days. The same calendar gives '+nf(f(405))+' days for 405 lunations starting in 1116.':
 rule==='exception'?'Only step 20 lasts 6,586 days. The four other short steps last 6,585 days. Long steps last 10,572.':
 rule.startsWith('M')||rule==='literal'?'Every short step lasts '+fixed+' days. Every long step lasts 10,572 days.':
 'Durations come from successive modeled lunar dates at Chichén Itzá under S5. This changes several steps. It uses information from later dates.'
 $('dayInfo').textContent=description
 $('dayRows').innerHTML=records.map(([d,m,offsets])=>{
   const diff=offsets.map(x=>x+shift).sort((a,b)=>Math.abs(a)-Math.abs(b))[0]
   const ok=Math.abs(diff)<=1
   const residual=diff===0?'0':(diff>0?'+':'−')+Math.abs(diff)
   return '<tr><td>'+date(d,true)+'</td><td>'+nf(m)+'</td><td>'+residual+'</td><td class="'+(ok?'pass':'fail')+'">'+(ok?'Yes':'No')+'</td></tr>'
 }).join('')
 $('dayTitle').textContent=small+' of 6 dates match'
 const bars=[['Selected dates',small,6],['Other large eclipses',extra,51],['Combined sample',total,90]]
 $('dayBars').innerHTML=bars.map(([name,k,n])=>'<div><span>'+name+'</span><b>'+k+' / '+n+'</b></div><div class="rail"><i style="width:'+k/n*100+'%"></i></div>').join('')
 const fits=Object.entries(scores).filter(([,s])=>s[0]===6).map(([x])=>+x).sort((a,b)=>a-b)
 const shifts=fits.map(q=>q===0?'0':q>0?'+'+q:'−'+(-q))
 $('dayAdvice').textContent=(fits.length?'Shifts fitting all six in the tested range are '+shifts.join(', ')+'.':'No tested shift fits all six.')+
  (rule==='exception'?' This correction was chosen after inspecting the errors.':rule==='M5'?' The 981 to 1010 interval is three days too short.':rule==='sunset'?' Compare one day earlier with no shift.':'')
}
$('cycleB').oninput=showDays
for(const id of ['dayRule','dayReading','shift'])$(id).onchange=showDays
showDays()
let tile=0
function showPictures(){
 const seed=$('seed').value, mode=$('pictureMode').value
 const items=DATA.pictures[seed][mode]
 const n=items.filter(c=>c[2]==='match').length
 $('pictureTitle').textContent=n+' of '+(mode==='base'?10:9)+' later dates match a local eclipse'
 $('picturesList').innerHTML=items.map((item,i)=>{
  const [,delay,status]=item
  const message=status==='given'?'Start':status==='match'?'Match':'Miss'
  return '<button type="button" class="'+status+'" aria-pressed="'+(i===tile)+'"><b>'+String(i+1).padStart(2,'0')+'</b><span>+'+nf(delay)+'</span><strong>'+message+'</strong></button>'
 }).join('')
 for(const [i,el] of Array.from($('picturesList').children).entries())el.onclick=()=>{
   tile=i
   for(const c of $('picturesList').children)c.setAttribute('aria-pressed',String(c===el))
   describePicture()
 }
 describePicture()
 $('pictureTest').textContent=mode==='base'?'Across 4,464 alternative day orders preserving the table structure and both restart positions, 336 reach five future matches at the 1048 start. With 525 starts to choose from, 2,464 do so somewhere.':'The first picture is supplied. Counting it adds one point automatically. Across 540 starting eclipses, 12 reach six points including the start.'
}
function describePicture(){
 const items=DATA.pictures[$('seed').value][$('pictureMode').value]
 const [col,delay,status,d,diff]=items[tile]
 const result=status==='given'?'This is the supplied starting eclipse. It earns no point.':
 status==='match'?'The eclipse of '+date(d)+' matched '+(diff==='0'?'on the exact local day.':'within one day.'):
 d?'The global eclipse of '+date(d)+' gives no local match in the tested window.':'There is no cataloged solar eclipse in this lunation.'
 $('pictureDetail').textContent='Picture '+(tile+1)+' · column '+col+' · '+nf(delay)+' days after the start. '+result
}
for(const key of Object.keys(DATA.pictures).sort())$('seed').add(new Option(date(key),key))
$('seed').value='1048-09-10'
for(const name of ['seed','pictureMode'])$(name).onchange=showPictures
showPictures()

const trioInputs=['trioA','trioB','trioC'].map($)
const presets={trioBase:[0,32,33],trioFixed:[0,16,33],trioMiss:[1,8,17],trioFail:[0,12,14]}
function dayRange(indices,tol){
 // Project the intersection of the three day intervals to a later lunation.
 const pts=indices.map(i=>DATA.earlier[i]).sort((a,b)=>b[1]-a[1])
 let lp=29,lq=1,hp=30,hq=1
 for(let i=0;i<2;i++)for(let j=i+1;j<3;j++){
   const n=pts[i][1]-pts[j][1],d=pts[i][2]-pts[j][2],margin=1+2*tol
   if((d-margin)*lq>lp*n){lp=d-margin;lq=n}
   if((d+margin)*hq<hp*n){hp=d+margin;hq=n}
 }
 if(lp*hq>=hp*lq)return null
 return [Math.max(...pts.map(([,lag,d])=>Math.floor(lag*lp/lq)-d-tol)),
         Math.min(...pts.map(([,lag,d])=>Math.ceil(lag*hp/hq)-d+tol))]
}
function shortJulian(offset){
 const c=2104093+offset+32082,d=Math.floor((4*c+3)/1461)
 const e=c-Math.floor(1461*d/4),m=Math.floor((5*e+2)/153)
 const day=e-Math.floor((153*m+2)/5)+1,month=m+3-12*Math.floor(m/10)
 const year=d-4800+Math.floor(m/10)
 return date([year,month,day].join('-'),true)
}
function displayTrio(){
 const picks=trioInputs.map(el=>+el.value).sort((a,b)=>a-b)
 for (const el of trioInputs)for(const opt of el.options){
   opt.disabled=picks.includes(+opt.value)&&el.value!==opt.value
 }
 for (const [id,opts] of Object.entries(presets)){
   $(id).setAttribute('aria-pressed',String(picks.join()===opts.join()))
 }
 const pair=dayRange(picks,+$('trioSlack').value)
 const [lo,hi]=pair||[1,-1]
 const ok=lo<=0&&hi>=0
 $('trioTitle').textContent=!pair?'No common calendar':lo===hi?shortJulian(lo)+' only':shortJulian(lo)+' – '+shortJulian(hi)
 $('trioRange').innerHTML=Array.from({length:7},(_,j)=>{
   const x=j-3, possible=pair&&(x===-3?lo<=x:x===3?hi>=x:lo<=x&&hi>=x)
   return '<span class="'+(possible?'allowed ':'')+(x===0?'target':'')+'">'+(x===-3?'≤7':x===3?'13+':10+x)+'</span>'
 }).join('')
 const outcome=!pair?'The three input dates cannot share a constant mean month under this tolerance.':
   lo===hi?ok?'Every compatible calendar gives the eclipse day.':'Every compatible calendar misses the eclipse day.':
   nf(hi-lo+1)+' possible days. '+(ok?'The eclipse day is one of them.':'The eclipse day falls outside this range.')
 $('trioResult').textContent=outcome+' Gold marks 10 September. The end cells include earlier and later dates.'
}
for(const el of trioInputs){
 DATA.earlier.forEach(([label,n],i)=>el.add(new Option(date(label,true)+' · '+nf(n)+' mo.',i)))
 el.onchange=displayTrio
}
$('trioSlack').onchange=displayTrio
for (const [id,opts] of Object.entries(presets)){
 $(id).onclick=()=>{
   trioInputs.forEach((el,i)=>{el.value=opts[i]})
   $('trioSlack').value=0
   displayTrio()
 }
}
$('trioBase').click()
