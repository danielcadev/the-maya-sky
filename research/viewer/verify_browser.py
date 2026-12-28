"""Optional browser checks. Requires local Playwright and Chrome or Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
import os
import shutil

ROOT=Path(__file__).resolve().parents[1]
browser=os.environ.get('CHROME_BIN') or shutil.which('google-chrome') or shutil.which('chromium')
if not browser:
    raise RuntimeError('Select a local Chromium executable with CHROME_BIN.')
errors=[]
net=[]
with sync_playwright() as engine:
    b=engine.chromium.launch(executable_path=browser,headless=True,args=['--disable-gpu','--disable-background-networking','--disable-sync','--no-first-run'])
    page=b.new_page(viewport={'width':1390,'height':940},offline=True)
    page.on('pageerror',lambda e:errors.append(e))
    page.on('request',lambda x:net.append(x.url) if not x.url.startswith('file:') else None)
    page.goto(Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'explore.html').resolve().as_uri())
    page.set_default_timeout(5000)
    assert page.locator('#date').inner_text()=='12 July 1200'
    assert page.locator('#area').inner_text()=='6.26% covered'
    assert '17 warning months' in page.locator('#blockFinding').inner_text()
    assert 'exactly the same' in page.locator('#blockFinding').inner_text()
    page.locator('#rate').select_option('173.30906')
    assert '45 warning months' in page.locator('#blockFinding').inner_text()
    assert '3 eclipses' in page.locator('#blockFinding').inner_text()
    page.locator('#terminal').select_option('free')
    assert page.locator('#blockRows tr').last.locator('td').nth(2).inner_text()=='589'
    page.locator('#rate').select_option('173.31000')
    page.locator('#terminal').select_option('forced')
    page.locator('#jump').click()
    assert page.locator('#date').inner_text()=='4 April 1410'
    page.locator('#jump').click()
    page.locator('#site').select_option('Chichen')
    assert '5.55%' in page.locator('#area').inner_text()
    page.locator('#sky').select_option('area50')
    assert page.locator('#jump').is_hidden() and '53 events' in page.locator('#insight').inner_text()
    page.locator('#sky').select_option('primary')
    page.locator('#year').select_option('1116')
    assert page.locator('#jump').is_hidden()
    page.locator('#year').select_option('1083')
    page.locator('#readDays').click()
    assert page.locator('#dayRows tr').count()==8
    page.locator('#trace summary').click()
    assert page.locator('#traceRows a').count()>=1
    page.locator('#paired summary').click()
    assert '40,964' in page.locator('#pairedText').inner_text()
    page.locator('a[href="#station65"]').click()
    assert page.url.endswith('#station65')
    assert page.locator('.counts65 strong').all_inner_texts()==[
        '1,918 days','1,919 days','1,920 days']
    assert '1,919.960333' in page.locator('.counts65').inner_text()
    page.locator('#math65 summary').click()
    assert page.locator('#math65 p').first.is_visible()
    assert '130 days' in page.locator('#math65').inner_text()
    page.locator('#g23').select_option('223')
    assert 'Keep both · Match' in page.locator('#case').inner_text()
    for width in [320,390,590,640,770,900,1170,1390]:
        page.set_viewport_size({'width':width,'height':900})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
    print('Passed controls, layouts and direct navigation checks',flush=True)
    page.locator('#orders').scroll_into_view_if_needed()
    out=page.evaluate('''()=>{
      let casesChecked=0, ordersChecked=0, e1048=0, sitesChecked=0
      for (let sky of Object.keys(DATA.sets)) {
        $('sky').value=sky
        for (let y of Object.keys(DATA.starts)) for(let mask of ['intended','all']) for(let p of ['retain','replace']) {
          $('year').value=y
          $('mask').value=mask
          $('policy').value=p
          refresh()
          for (let i=0;i<cases.length;i++){
            index=i
            trace()
            casesChecked++
            if(y==='1083' && mask==='intended' && p==='retain'){
              choose(i)
              for(const view of cases[i][2]){
                $('site').value=view[0]
                showSite()
                const m=$('moon'), box=$('discs').viewBox.baseVal
                if(m.cx.baseVal.value+m.r.baseVal.value>box.x+box.width||m.cy.baseVal.value-m.r.baseVal.value<0||box.x>11) throw Error('Clipped disc')
                sitesChecked++
              }
            }
          }
        }
      }
      for(let y of Object.keys(DATA.starts)) for(let p of ['retain','replace']) for(let v of $('list').options) for(let ph of $('phase').options){
        $('end').value=y
        $('pastPolicy').value=p
        $('list').value=v.value
        $('phase').value=ph.value
        orders()
        if($('orderRows').children.length!==3||$('paired').hidden)throw Error('Wrong order family')
        ordersChecked++
      }
      for(const row of DATA.suffix){
        $('caseYear').value=row.end
        for(const n of [23,24,25])$('g'+n).value=row['gap_'+n]
        example()
        if(!$('case').innerText.includes(number(row.orders))) throw Error('Suffix count failure')
        e1048++
      }
      return [casesChecked,sitesChecked,ordersChecked,e1048]
    }''')
    print('Traces, projected pairs, order views and suffixes:',out,'outside requests',net,'errors',errors,flush=True)
    assert not errors and not net
    b.close()
