// Optional reproduction of the JSEX *date lists*, from the hash-checked NASA source.
// Supply NASA/JSEX/{program,SEm0099,SE0001,...,SE1401}.js in work/. No network.
const fs=require('fs'),vm=require('vm'),crypto=require('crypto')
const hashes=Object.fromEntries(
  ['data/evidence/jsex_sources.csv','data/restarts/sources.csv'].flatMap(file=>
    fs.readFileSync(file,'utf8').trim().split(/\r?\n/).slice(1)
    .filter(x=>x.includes('/JSEX/')).map(line=>{
      const [url,hash]=line.split(',')
      return [url.split('/').at(-1),hash]
    })))
function source(name){
  const file=['work/','work/evidence/'].map(d=>d+name).find(x=>fs.existsSync(x))
  const body=fs.readFileSync(file)
  if(crypto.createHash('sha256').update(body).digest('hex')!==hashes[name])throw Error(name)
  return body.toString('utf8')
}
const ctx={document:{createTextNode:t=>t}}
vm.createContext(ctx)
vm.runInContext(source('program.js'),ctx)
const sites={
  USAC:[18,-90.5], Palenque:[17.483,-92.05],
  PiedrasNegras:[17+10/60+6/3600,-91-15/60-34/3600],
  LaVenta:[18+5/60+42/3600,-94-2/60-38/3600]
}
const deg=Math.PI/180
function date(raw){
  const [yy,mm,dd]=raw.split('-')
  return [yy.padStart(4,'0'),String(ctx.month.indexOf(mm)+1).padStart(2,'0'),dd].join('-')
}
let total=0
console.log('catalog_tt,jd_tt,site,local_date,ut_date,magnitude,altitude,visibility_code')
for(const century of ['m0099',...Array.from({length:15},(_,i)=>String(i*100+1).padStart(4,'0'))]){
  const lines=source('SE'+century+'.js').split(/\r?\n/)
  for(let i=0;i<lines.length;i++){
    const match=lines[i].match(/^\/\/\s*(\d+)\s+(\d+)\s+(\d+)\s*$/)
    if(!match)continue
    const d=match.slice(1).map((x,j)=>x.padStart(j?2:4,'0')).join('-')
    const el=lines.slice(i+1,i+9).join('').replace(/\s/g,'').replace(/,$/,'').split(',').map(Number)
    if(el.length!==28||el.some(x=>!Number.isFinite(x)))throw Error(d)
    total++
    for(const [site,[lat,lon]] of Object.entries(sites)){
      const u=Math.atan(0.99664719*Math.tan(lat*deg))
      ctx.obsvconst=[lat*deg,-lon*deg,0,6,.99664719*Math.sin(u),Math.cos(u),0]
      ctx.getall(el)
      if(ctx.mid[39]<=0)continue
      const local=date(ctx.getdate(el,ctx.mid))
      ctx.obsvconst[3]=0
      console.log([d,el[0],site,local,date(ctx.getdate(el,ctx.mid)),ctx.mid[37].toFixed(8),
                   (ctx.mid[32]/deg).toFixed(6),ctx.mid[40]].join(','))
    }
  }
}
console.error('Catalog solar eclipses, astronomical years 0-1500',total)
