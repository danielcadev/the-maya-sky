'use strict'
const $=id=>document.getElementById(id)
const put=(id,value)=>{$(id).textContent=value}
const choice=(id,value)=>$(id).value===value
const number=n=>Number(n).toLocaleString('en-US')
const names={Chichen:'Chichén Itzá',Uxmal:'Uxmal',Tulum:'Tulum',Cozumel:'Cozumel'}
const months=['January','February','March','April','May','June','July','August','September','October','November','December']
const format=d=>{const [y,m,a]=d.split('-').map(Number);return a+' '+months[m-1]+' '+y}
const span=a=>Math.min(...a)===Math.max(...a)?String(a[0]):Math.min(...a)+'–'+Math.max(...a)
const metric=(n,i)=>(n>>i)&1
const splits=m=>m>>3!==0 && m>>3!==31
const options=(id,pairs)=>$(id).replaceChildren(...pairs.map(([v,t])=>new Option(t,v)))
const label=i=>i<3?DATA.rules[i]+' lunations':'M'+(i-2)
let cases=[],bits=[],totals=[],index=0,changes=[],cell=7
options('sky',Object.entries(DATA.sets).map(([id,val])=>[id,val[0]]))

function refresh(){
  const old=cases[index]?.[0] ?? -9888
  const [title,selected,results]=DATA.sets[$('sky').value]
  cases=selected
  const result=results[[$('year').value,$('mask').value,$('policy').value].join('-')]
  bits=result[0]
  totals=result[1]
  changes=bits.flatMap((value,i)=>splits(value)?[i]:[])
  const previous=cases.findIndex(e=>e[0]===old)
  index=previous>=0?previous:(changes[0]??0)
  $('slider').max=cases.length-1
  $('jump').disabled=changes.length===0
  put('nEvents',cases.length+' eclipses in date order')
  put('first',format(cases[0][1]))
  put('last',format(cases.at(-1)[1]))
  const tags=['','', '', '1st','2nd','3rd','4th','5th']
  $('names').innerHTML='<div>Restart</div>'+DATA.rules.map((key,i)=>'<div><b>'+key+'</b><small>'+(i<3?'months':tags[i]+' short')+'</small></div>').join('')
  $('values').innerHTML='<div><span>Hits</span><span>Alerts</span></div>'+totals.map(row=>'<div><span>'+row[0]+'</span><span>'+row[1]+'</span></div>').join('')
  const sets=new Set(DATA.rules.slice(3).map((r,i)=>bits.map(n=>metric(n,i+3)).join('')))
  const m=totals.slice(3).map(row=>row[0])
  const info=changes.length===0?'All five phases capture the same events.':changes.length+' of '+cases.length+' events distinguish the five mixed phases, giving '+sets.size+' distinct hit sets.'
  put('insight','The fixed 358-month rule matches '+totals[1][0]+' events, compared with '+totals[0][0]+' for 405 and '+totals[2][0]+' for 223. The mixed schedules match '+span(m)+'. '+info)
  put('budget','If each row kept '+totals[0][3]+' alerts chosen uniformly, expected hits would be '+totals[0][2].toFixed(1)+' for 405, '+totals[1][2].toFixed(1)+' for 358, '+totals[2][2].toFixed(1)+' for 223 and '+span(totals.slice(3).map(x=>Number(x[2].toFixed(1))))+' for the mix. This compares cost without fitting the dates.')
  const late=choice('sky','late')
  const curve=late||choice('sky','NASA')?'NASA':'S5'
  put('skyNotes',title+'. '+curve+' ΔT. The solar center must be at least '+(choice('sky','horizon8')?8:3)+'° high during overlap. '+(choice('sky','area50')?'At least half of the solar area must be covered at a qualifying site. ':'')+(late?'This is a later numerical stress test with no inferred continuation of the manuscript. ':'')+'Alerts include months without a regional eclipse. The 55-station classification comes from a modern reconstruction.')
  draw()
  choose(index)
  updateDays()
  blocks()
}

function draw(){
  const width=Math.max($('rail').clientWidth,cases.length*6)
  const row=31
  const height=8*row+36
  cell=width/cases.length
  const dot=Math.min(4,cell*.37)
  $('strip').style.width=width+'px'
  let body=''
  const mx=i=>(i+.5)*cell
  const count=Math.max(2,Math.floor(width/120))
  for(let n=0;n<count;n++){
    const i=Math.round(n*(cases.length-1)/(count-1))
    const anchor=n===0?'start':(n===count-1?'end':'middle')
    body+='<text x="'+mx(i)+'" y="14" font-size="12" text-anchor="'+anchor+'" fill="#b8cfdb">'+cases[i][1].slice(0,4)+'</text>'
  }
  body+='<path d="M0 119H'+width+'" fill="none" stroke="#3e5d70"/>'
  bits.forEach((value,i)=>{
    for(let j=0;j<8;j++){
      const y=26+row*(j+.5)+(j>=3?10:0)
      body+='<circle cx="'+mx(i)+'" cy="'+y+'" r="'+dot+'" '+(metric(value,j)?'fill="#ffd17c"':'fill="none" stroke="#7995a9" stroke-width="1"')+'/>'
    }
  })
  $('dots').setAttribute('viewBox','0 0 '+width+' '+height)
  $('dots').innerHTML=body
  mark()
}

function mark(){
  const rail=$('rail')
  const x=cell*(index+.5)
  $('marker').style.left=x+'px'
  $('marker').style.width=(cell+.2)+'px'
  if(x<rail.scrollLeft+cell || x>rail.scrollLeft+rail.clientWidth-cell) rail.scrollLeft=x-rail.clientWidth/2
}

function choose(i){
  index=(i+cases.length)%cases.length
  const [k,date,sites]=cases[index]
  put('date',format(date))
  put('where','Event '+(index+1)+' of '+cases.length+' · Lunation '+k)
  $('slider').value=index
  $('slider').setAttribute('aria-valuetext',format(date))
  options('site',sites.map(([s])=>[s,names[s]]))
  showSite()
  trace()
  const hits=DATA.rules.filter((r,j)=>metric(bits[index],j))
  const phases=hits.filter(z=>z.startsWith('M'))
  put('selectStatus',splits(bits[index])?'The mixed phases disagree':phases.length?'All five mixed phases match':'All five mixed phases miss')
  put('selectedDesc',hits.length===0?'No schedule here warns for this eclipse.':hits.length===8?'All eight schedules warn in this month.':'Matched by '+hits.join(', ')+'.')
  put('jump',changes.length===1?'Show the phase difference':'Next phase difference ('+changes.length+')')
  mark()
}

function showSite(){
  const sites=cases[index][2]
  const [id,area,alt,radius,distance]=sites.find(a=>a[0]===$('site').value)
  const mid=(11+Math.max(143,77+60*(distance+radius)))/2
  $('discs').setAttribute('viewBox',(mid-139)+' 0 278 150')
  for(const key of ['moon','shadow']){
    $(key).setAttribute('cx',77+60*distance)
    $(key).setAttribute('r',60*radius)
  }
  put('area',(100*area).toFixed(2)+'% covered')
  put('alt','Sun at '+alt.toFixed(1)+'° · '+(sites.length===1?'1 site in sample':sites.length+' qualifying sites'))
}
function trace(){
  const [k,date]=cases[index]
  const century=100*Math.floor((+date.slice(0,4)-1)/100)+1
  const url='https://eclipse.gsfc.nasa.gov/SEcat5/SE'+century+'-'+(century+99)+'.html'
  $('traceNote').innerHTML='<a href="'+url+'">'+format(date)+'</a> · NASA lunation '+k+'. Each row starts counting again from its own table base.'
  const entries=[]
  DATA.rules.forEach((rule,i)=>{
    let base=DATA.starts[$('year').value],j=0,match=false
    while(base<k){
      const gap=i<3?Number(rule):j%5===i-3?223:358
      const offset=k-base
      if(offset<=405 && (choice('policy','retain')||offset<=gap)){
        const station=DATA.stations[offset]
        const ok=station && (choice('mask','all')||station[3]==='I')
        if(ok) match=true
        let column='Gap'
        if(station){
          const sheet=parseInt(station[1],10)+3
          column='<a href="https://digital.slub-dresden.de/id280742827/'+sheet+'">'+station[0]+' · D'+station[1]+'</a>'
        }
        entries.push([rule,offset,column,station?number(station[2]):'—',ok?'Yes':station?'Excluded':'No'])
      }
      j++
      base+=gap
    }
    if(Number(match)!==metric(bits[index],i)) throw Error('Trace disagrees with the score')
  })
  renderTable('traceRows',entries)
}
function blocks(){
  const selected=w=>choice('year',w.start)&&choice('rate',w.nodal_days)&&choice('terminal',w.terminal)
  const group=DATA.blocks.filter(selected)
  const pairs=DATA.blockPairs.filter(selected)
  const [series,metrics]=DATA.sets.primary[2][$('year').value+'-intended-retain']
  const direct=series.filter(v=>metric(v,0)&&!metric(v,1)).length
  const other=series.filter(v=>!metric(v,0)&&metric(v,1)).length
  const rows=[['Fixed 358',...metrics[1].slice(0,2),'—','—'],['Fixed Dresden 405',...metrics[0].slice(0,2),direct,other]]
  for(const row of group){
    const pair=pairs.find(w=>w.mode===row.mode)
    rows.push([row.mode==='frozen'?'Repeat first ranked list':'Recompute each block',row.hits,row.warnings,pair.only_block,pair.only_ref])
  }
  renderTable('blockRows',rows)
  const pair=pairs.find(w=>w.mode==='regenerated')
  const changed=Number(pair.only_block_alerts)+Number(pair.only_ref_alerts)
  const cross=Number(pair.only_block)+Number(pair.only_ref)
  put('blockSample','Base '+$('year').value+' · 127 regional eclipses in 1151–1500, S5 ΔT, 3° horizon. Only the candidate start carries over from the controls above. Fixed 358 retains overlaps.')
  put('blockFinding','Recomputing a 405-month list and restarting at 358 differ on '+changed+' warning months. '+(cross===0?'They capture exactly the same eclipses.':'They disagree on '+cross+(cross===1?' eclipse.':' eclipses.'))+' The fixed 405 result depends on reusing a list unchanged. This counterfactual cannot identify a historical correction procedure.')
}
function updateDays(){
  const group=DATA.days.filter(w=>choice('year',w.start)&&choice('policy',w.policy))
  const rows=DATA.rules.map((rule,i)=>{
    const trio=group.filter(w=>w.rule===rule)
    const day=name=>trio.find(w=>w.clock===name).day_hits
    return [label(i),trio[0].month_hits,day('literal'),day('rounded'),day('mean')]
  })
  put('dayIntro','Start in '+$('year').value+' and '+(choice('policy','retain')?'keep both tables':'retire the old table')+'. This separate check uses the 55 intended stations, 127 regional events in 1151–1500, S5 ΔT, a 3° horizon and zero initial date shift.')
  renderTable('dayRows',rows)
}
function renderTable(id,rows){
  $(id).innerHTML=rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')
}

function orders(){
  const matches=w=>choice('pastPolicy',w.policy)&&choice('end',w.end)
  const group=DATA.orders.filter(w=>matches(w)&&choice('list',w.target))
  const title={periodic:'One fixed phase',blocks:'One short step per block of five',free:'Any order'}
  put('orderIntro',group[0].events+' target eclipses fall strictly between '+format(group[0].first_new_moon)+' and the candidate start in '+group[0].end+'. The endpoints are excluded. All orders use the 55 intended stations.')
  renderTable('orderRows',group.map(w=>[title[w.family],number(w.orders),span([+w.worst_hits,+w.best_hits]),w.distinct_capture_sets,number(w.perfect)]))
  const proxy=choice('list','linear_area')
  put('orderNote','Two orders have the same hit set only if they match exactly the same eclipses. '+
    (proxy?'The area proxy requires an obscured fraction of at least 0.25 + 0.69 × altitude / 90 at peak. It is an illustrative model.':
    choice('list','S5')?'The northern four-site sample uses S5 and a 3° horizon, including small partial overlaps.':'The lists come from modern reconstructions. They are related and contain some different dates.'))
  const pair=DATA.examples.find(w=>matches(w)&&choice('phase',w.phase))
  const ties=DATA.ties.find(w=>matches(w)&&choice('phase',w.phase))
  $('paired').hidden=!pair
  if(!pair) return
  put('pairedText',number(ties.same_capture_and_last_gap)+' of '+number(ties.eligible)+' orders ending in the same step match this set of '+pair.hits+' events with '+number(pair.warnings)+' warnings. The two examples differ in '+pair.changed_warning_months+' warning months.')
  const line=(text,indices)=>{
    const set=indices.split(' ').map(Number)
    return '<div>'+text+' · Short steps at '+set.join(', ')+'</div><div class="track" aria-hidden="true">'+Array.from({length:25},(_,j)=>set.includes(j+1)?'<span class="short" style="flex:223"></span>':'<span style="flex:358"></span>').join('')+'</div>'
  }
  $('paths').innerHTML=line('Periodic',pair.periodic_short_steps)+line('Alternative',pair.alternative_short_steps)
}

function example(){
  const row=DATA.suffix.find(w=>choice('caseYear',w.end)&&[23,24,25].every(i=>choice('g'+i,w['gap_'+i])))
  const m=[row.newest_month,row.prior_month,row.older_month].map(Number).filter(x=>x>0&&x<=405)
  const hit=row.intended_months
  const describe=(label,flag)=>'<strong>'+label+' · '+(+flag?'Match':'Miss')+'</strong>'
  $('case').innerHTML=describe('Keep both',row.retain)+' &nbsp; / &nbsp; '+describe('Retire old',row.replace)+
    '<p>The eclipse is '+row.distance+' lunations before the endpoint. Its month in the newest active table is '+m[0]+(m.length>1?', and in the preceding table it is '+m[1]:'')+'. '+
    (hit.includes(' ')?'Both months are intended stations.':hit?'Month '+hit+' is an intended station.':'No active table has an intended station for this month.')+'</p>'+
    '<p>'+number(row.orders)+' of the 53,130 orders end with these three steps.</p>'
}

for(const key of ['rate','terminal']) $(key).onchange=blocks
for(const key of ['year','mask','policy','sky']) $(key).onchange=refresh
for(const key of ['list','pastPolicy','end','phase']) $(key).onchange=orders
for(const key of ['g23','g24','g25','caseYear']) $(key).onchange=example
$('site').onchange=showSite
$('next').onclick=()=>choose(index+1)
$('back').onclick=()=>choose(index-1)
$('jump').onclick=()=>choose(changes.find(i=>i>index)??changes[0])
$('strip').onclick=e=>choose(Math.min(cases.length-1,Math.max(0,Math.floor((e.clientX-$('strip').getBoundingClientRect().left)/cell))))
$('slider').oninput=e=>choose(+e.target.value)
$('readDays').onclick=()=>{
  const hidden=$('dayData').hidden=!$('dayData').hidden
  put('readDays',hidden?'Compare day counts':'Hide day counts')
  $('readDays').setAttribute('aria-expanded',String(!hidden))
}
refresh()
orders()
example()
new ResizeObserver(draw).observe($('rail'))
