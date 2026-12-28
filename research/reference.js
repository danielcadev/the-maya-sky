const fs=require('fs'),vm=require('vm'),hash=require('crypto').createHash('sha256')
let p=fs.readFileSync('work/program.js','utf8')
if(hash.update(p).digest('hex')!='9676f7922ced83c47fc088af5b8f53f7f51cc13563e527ee53910c54ed61c881') throw Error('Unexpected JSEX version')
let c={document:{createTextNode:x=>x}}
vm.createContext(c)
vm.runInContext(p,c)
let sites={Chichen:[20.68,-88.57],Uxmal:[20.36,-89.77],Tulum:[20.21,-87.43],Cozumel:[20.50,-86.95]}
console.log("nasa_date,site,magnitude,altitude,area")
const restarts=process.argv.includes('--restarts')
const source=name=>fs.readFileSync('data/'+name+'.csv','utf8').trim().split('\n').slice(1)
const rows=restarts
 ?source('transfer').map(row=>row.replace(/^([^,]+,[^,]+),[^,]+,/, '$1,'))
   .concat(source('restarts/extra_elements').filter(row=>row.slice(0,4)>='1501'))
 :source('nasa')
for(let row of rows){
 let [date,k,...e]=row.split(',')
 for(let [s,[lat,lon]] of Object.entries(sites)){
  let r=Math.PI/180,u=Math.atan(0.99664719*Math.tan(lat*r))
  c.obsvconst=[lat*r,-lon*r,0,0,.99664719*Math.sin(u),Math.cos(u),0]
  c.getall(e.map(Number))
  if(c.mid[32]/r>(restarts?4:1)&&c.mid[37]>0)console.log([date,s,c.mid[37],c.mid[32]/r,c.getcoverage()].join(','))
 }
}
