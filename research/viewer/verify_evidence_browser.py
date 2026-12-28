"""Optional offline browser QA. Requires Playwright and an installed Chromium browser."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import csv,os,shutil,sys

ROOT=Path(__file__).resolve().parents[1]
browser=os.environ.get('CHROME_BIN') or shutil.which('google-chrome') or shutil.which('chromium')
if not browser:
    raise RuntimeError('Set CHROME_BIN to the local Chromium executable.')
errors,requests=[],[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=browser,headless=True,
                        args=['--disable-gpu','--disable-sync','--disable-background-networking','--no-first-run'])
    p=b.new_page(viewport={'width':1290,'height':850},offline=True)
    p.on('pageerror',lambda err:errors.append(str(err)))
    p.on('request',lambda x:requests.append(x.url) if not x.url.startswith('file:') else None)
    p.set_default_timeout(5000)
    p.goto(Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'evidence.html').resolve().as_uri())
    loc=p.locator
    assert loc('#area').inner_text()=='45.34%' and loc('#time').inner_text()=='17:17:10'
    loc('#minute').press('Home')
    assert loc('#time').inner_text()=='16:17:26'
    loc('#peak').click()
    assert loc('#time').inner_text()=='17:17:10'
    assert loc('#remaining').inner_text().startswith('4,851 ')
    loc('#policy2').select_option('through18')
    assert loc('#remaining').inner_text().startswith('1,771 ') and loc('#policy').input_value()=='through18'
    loc('#policy2').select_option('replace')
    assert loc('#remaining').inner_text().startswith('0 ')
    loc('#policy').select_option('retain')
    loc('#dates input[value="919"]').check()
    assert loc('#remaining').inner_text().startswith('0 ') and 'conflict' in loc('#impossible').inner_text()
    loc('#dates input[value="919"]').uncheck()
    loc('#dates input[value="994"]').check()
    assert loc('#remaining').inner_text().startswith('6 ')
    loc('#dates input[value="994"]').uncheck()
    loc('#anchor').select_option('1116')
    assert loc('#remaining').inner_text().startswith('53,130 ') and loc('#anchor2').input_value()=='1116'
    loc('#launches input[value="790"]').check()
    assert loc('#remaining').inner_text().startswith('18,876 ')
    loc('#launches input[value="797"]').check()
    assert loc('#remaining').inner_text().startswith('0 ')
    loc('#try931').click()
    assert loc('#remaining').inner_text().startswith('2,907 ') and loc('#anchor').input_value()=='1083'
    loc('#launches input[value="1018"]').check()
    assert loc('#remaining').inner_text().startswith('2,907 ')
    loc('#launches input[value="797"]').check()
    assert loc('#remaining').inner_text().startswith('1,365 ')
    loc('#reset').click()
    loc('#anchor2').select_option('1116')
    loc('#dates input[value="1048"]').check()
    loc('#test').select_option('area50')
    assert '0 of 164' in loc('#phaseTitle').inner_text()
    loc('#phaseRows button[aria-label="Month 153"]').click()
    assert loc('#traceTitle').inner_text()=='Month 153'
    loc('#test').select_option('overlap')
    assert '9 August 994' in loc('#traceDates').inner_text()
    loc('#h2').select_option('8')
    assert loc('#horizon').input_value()=='8'
    loc('#anchor2').select_option('1043')
    assert loc('#dates input[value="1048"]').is_disabled()
    loc('#reset').click()
    assert loc('#remaining').inner_text().startswith('53,130 ')
    assert loc('#pictureTitle').inner_text().startswith('5 of 10')
    loc('#pictureMode').select_option('picture1')
    assert loc('#pictureTitle').inner_text().startswith('0 of 9')
    loc('#picturesList button').nth(1).click()
    assert 'column 13' in loc('#pictureDetail').inner_text()
    loc('#pictureMode').select_option('base')
    loc('#seed').select_option('1156-11-14')
    assert loc('#pictureTitle').inner_text().startswith('5 of 10')
    loc('#dayRule').select_option('exception')
    assert loc('#dayTitle').inner_text().startswith('6 of 6') and '89 / 90' in loc('#dayBars').inner_text()
    loc('#dayRule').select_option('sunset')
    loc('#shift').select_option('-1')
    assert '43 / 51' in loc('#dayBars').inner_text()
    loc('#dayRule').select_option('M1')
    loc('#shift').select_option('0')
    assert '90 / 90' in loc('#dayBars').inner_text()
    loc('#dayRule').select_option('lunar')
    assert loc('#cycleControl').is_visible() and loc('#dayTitle').inner_text().startswith('6 of 6')
    assert '11,960' in loc('#dayInfo').inner_text() and '6,586' in loc('#dayInfo').inner_text()
    loc('#cycleB').press('Home')
    assert '11,959' in loc('#dayInfo').inner_text() and not loc('#dayTitle').inner_text().startswith('6 of 6')
    assert loc('#trioTitle').inner_text()=='10 Sep 1048 only'
    loc('#trioSlack').select_option('1')
    assert loc('#trioTitle').inner_text()=='8 Sep 1048 – 12 Sep 1048'
    loc('#trioMiss').click()
    assert loc('#trioTitle').inner_text()=='9 Sep 1048 only'
    loc('#trioFail').click()
    assert loc('#trioTitle').inner_text()=='No common calendar'
    loc('#trioFixed').click()
    assert loc('#trioTitle').inner_text()=='9 Sep 1048 – 10 Sep 1048'
    loc('#trioB').select_option('32')
    assert loc('#trioTitle').inner_text()=='10 Sep 1048 only'
    assert loc('#trioA option[value="32"]').evaluate('opt=>opt.disabled')
    with (ROOT/'results/evidence/date_triples.csv').open() as table:
        triples=[[int(w[k]) if w[k] else None for k in
                 ('first','second','third','low','high','relaxed_low','relaxed_high')]
                 for w in csv.DictReader(table)]
    assert len(triples)==5984
    checked=p.evaluate('''cases=>{
        let n=0
        for(const [a,b,c,x,y,u,v] of cases){
            for(const [tol,lo,hi] of [[0,x,y],[1,u,v]]){
                const pair=dayRange([c,a,b],tol)
                if(lo===null?pair!==null:!pair||pair[0]!==lo||pair[1]!==hi) throw Error([a,b,c,tol,lo,hi,pair])
                n++
            }
        }
        return n
    }''',triples)
    assert checked==11968
    print('All three-date ranges agree with explicit enumeration',checked)
    for width in [320,360,390,450,560,650,670,721,768,850,910,1110,1290,1490]:
        p.set_viewport_size({'width':width,'height':880})
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
    counts=p.evaluate("""()=>{
        let comparisons=0, scenarios=0, days=0, points=0, pictures=0, launches=0
        for (const [key,list] of Object.entries(DATA.sample)) {
            for (const [years,expected] of Object.entries(list)){
                const actual=countOrders(DATA.tests[key],years.split(' ').map(Number)).n
                if(actual!==expected)throw Error([key,years,actual,expected].join(' '))
                comparisons++
            }
        }
        for(const [yr,conditions,total,...matches] of DATA.orderChecks){
            const dates=conditions.map(y=>DATA.launch[yr][y])
            if(countOrders({},[],dates).n!==total)throw Error('Launch count '+yr+' '+conditions)
            launches++
            const policies=['retain','replace','through18']
            for(let i=0;i<3;i++){
                if(matches[i]===null)continue
                const test=DATA.tests[yr+'/'+policies[i]]
                if(countOrders(test,[1048],dates).n!==matches[i])throw Error('Launch and warning '+yr+' '+conditions)
                launches++
            }
        }
        for(const [name,[total,groups,missed,keep,events,hits]] of Object.entries(DATA.phase)){
            const marks=Object.fromEntries(DATA.offsets[name.split('/')[1]].map(([x,v])=>[x,v]))
            const captures=hits.map((_,i)=>events.filter(([x])=>marks[x].includes(i+1)))
            if(new Set(captures.map(v=>JSON.stringify(v))).size!==groups)throw Error('Group count '+name)
            const covers=captures.map((v,i)=>v.length===events.length?i+1:null).filter(Boolean).join(' ')
            if(covers!==keep)throw Error('Survival '+name)
            for(let i=0;i<5;i++){
                if(total-missed-events.length+captures[i].length!==hits[i])throw Error('Phase hits '+name)
            }
            scenarios++
        }
        for(const [key,[summit,dt,duration,series]] of Object.entries(DATA.sky)){
            const [site,clock,h]=key.split('/')
            Object.assign(state,{site,rotation:clock,horizon:h});sky()
            if(+$('minute').value!==summit)throw Error('Slider '+key)
            for(const j of [0,summit,144]){
                $('minute').value=j;disk()
                if($('time').textContent!==labelClock(series[j][0]))throw Error('Time '+key)
                if($('area').textContent!==(series[j][4]/1e4).toFixed(2)+'%')throw Error('Area '+key)
                points++
            }
        }
        for (const [name,[records,totals]] of Object.entries(DATA.days)){
            const [reading,rule]=name.split('/')
            const lunar=rule.startsWith('lunar')
            $('dayRule').value=lunar?'lunar':rule
            if(lunar)$('cycleB').value=rule.substring(5)
            $('dayReading').value=reading
            for(const [shift,values] of Object.entries(totals)){
                $('shift').value=shift;showDays()
                const matches=records.filter(z=>z[2].some(d=>Math.abs(d+Number(shift))<=1)).length
                if(matches!==values[0]||document.querySelectorAll('#dayRows .pass').length!==matches)throw Error('Day '+name)
                days++
            }
        }
        for (const [seed,modes] of Object.entries(DATA.pictures)){
            for(const mode of Object.keys(modes)){
                $('seed').value=seed;$('pictureMode').value=mode;showPictures()
                for(const tile of $('picturesList').children){
                    tile.click()
                    if(!$('pictureDetail').textContent.includes('column'))throw Error('Missing detail')
                    pictures++
                }
            }
        }
        return [comparisons,scenarios,points,days,pictures,launches]
    }""")
    assert counts==[93,6480,324,610,140,832],counts
    b.close()
    assert not errors and not requests,(errors,requests)
    print('Offline browser passed 14 widths, order samples, phase scenarios, time points, day cases, picture cells and launch tests',counts)

