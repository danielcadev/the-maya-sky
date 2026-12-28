"""Optional CPU-only offline browser tests. Use existing Chromium and Playwright."""
import csv
from itertools import product
import os
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CHROME = os.environ.get('CHROME_BIN') or shutil.which('google-chrome') or shutil.which('chromium')
SHOTS = os.environ.get('FIVE_SHOTS')
RULES = ('223','358','405')
TARGETS = ('solar_north','solar_area25','region','solar_world','lunar_Copan')
TAGS = ('base55','band5','band6','upper3')


def rows(name):
    with (ROOT / 'results' / 'five' / (name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def check():
    errors, compared, tests = [],0,0
    actual = {(w['list'],w['anchor'],w['retention'],w['target'],w['rule']): w
              for w in rows('forecasts')+rows('handoff_scores')+rows('epoch_scores') if w['period']=='1151-1500'}
    marginal = {(w['list'],w['anchor'],w['retention'],w['rule']): w for w in rows('marginal23')+rows('handoff_marginal')+rows('epoch_marginal')}
    groups = {}
    for w in rows('streams'):
        groups.setdefault((w['list'],w['retention'],w['rule']),[]).append(int(w['length']))
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME,headless=True,
                               args=['--disable-gpu','--disable-background-networking','--disable-sync','--no-first-run'])
        p = b.new_page(viewport={'width':1280,'height':900},offline=True)
        p.on('pageerror',lambda err:errors.append(str(err)))
        p.on('request',lambda req: errors.append(req.url) if not req.url.startswith('file:') else None)
        p.set_default_timeout(4500)
        p.goto((ROOT/'five.html').as_uri())
        loc = p.locator
        assert not errors,errors
        def take(name):
            if SHOTS:
                Path(SHOTS).mkdir(exist_ok=True,parents=True)
                p.screenshot(path=str(Path(SHOTS)/(name+'.png')))
        take('desk')
        loc('#orders summary').click()
        for width in (320,390,768,1024,1280):
            p.set_viewport_size({'width':width,'height':903})
            assert p.evaluate('document.documentElement.scrollWidth')==width
            loc('#orders').evaluate('e=>e.scrollIntoView()')
            if width in (390,1280):
                take('orders'+str(width))
        for d,flex,tie in product(['6585','6586'],['0','1'],[False,True]):
            loc('#cycleDays').select_option(d)
            loc('#shortDays').select_option(flex)
            loc('#day65').set_checked(tie)
            counts = [r for r in rows('period_short_days') if r['days']==d and r['allow147']==flex]
            results = [int(v.replace(',','')) for v in loc('#orderRows td').all_inner_texts()]
            want = 'match_day1919' if tie else 'dated'
            for j in range(5):
                assert results[3*j:3*j+3]==[j+38,int(counts[j+5][want]),int(counts[j][want])]
        loc('#orders summary').click()
        loc('#reset').click()
        assert '7,920' in loc('#orderNote').text_content()
        loc('#monuments summary').click()
        assert 'Stela A' in loc('#monuments').inner_text()
        loc('#monuments summary').click()
        loc('#restarts').evaluate('e=>e.scrollIntoView()')
        take('replay')
        loc('#family summary').click()
        loc('#family').evaluate('e=>e.scrollIntoView()')
        take('family')
        loc('#family summary').click()
        p.evaluate('window.scrollTo(0,0)')
        for width in (320,360,380,390,414,478,570,680,681,735,820,890,1024,1280):
            p.set_viewport_size({'width':width,'height':903})
            assert p.evaluate('document.documentElement.scrollWidth')==width,width
            if width in [320,390]:
                take('mobile'+str(width))
                loc('#restarts').evaluate('e=>e.scrollIntoView()')
                take('small-replay'+str(width))
                p.evaluate('window.scrollTo(0,0)')
        assert loc('.track .on').count()==16 and loc('#examples tr.match').count()==8
        loc('#add').check()
        assert loc('.track .on').count()==18 and '135 months' in loc('#role').inner_text()
        loc('#m23').uncheck()
        assert loc('#examples tr.match').count()==6 and '135 months' not in loc('#role').inner_text()
        loc('#reset').click()
        assert loc('.track .on').count()==16 and loc('#examples tr.match').count()==8
        assert loc('#mc').inner_text().startswith('9 of 301')
        loc('#consecutive').check()
        assert loc('#mc').inner_text().startswith('2 of 60')
        loc('#season').select_option('0')
        assert loc('#mc').inner_text().startswith('0 of 60')
        loc('#season').select_option('1')
        assert loc('#years').inner_text()=='924'
        loc('#handoff').evaluate('e=>e.scrollIntoView()')
        take('755')
        assert '211 and 299' in loc('#lunarNote').inner_text() and loc('#lunar .on').count()==14
        loc('#height').select_option('3')
        assert '106 fails' in loc('#lunarNote').inner_text()
        loc('#mag').select_option('0.25')
        assert 'No row' in loc('#lunarNote').inner_text()
        loc('#height').select_option('0')
        loc('#mag').select_option('0')
        loc('#jump').click()
        assert [loc('#r'+v).get_attribute('data-hits') for v in RULES]==['0','34','80']
        loc('#experiment').select_option('926')
        loc('#handoff').evaluate('e=>e.scrollIntoView()')
        take('handoff')
        assert loc('#lunar .on').count()==9 and 'passes' in loc('#lunarNote').inner_text()
        loc('#mag').select_option('0.05')
        assert 'fails' in loc('#lunarNote').inner_text()
        loc('#cosmos summary').click()
        assert loc('#returns tr td:last-child').all_inner_texts()==['62','36','0']
        loc('#era').select_option('central')
        assert loc('#returns tr td:last-child').all_inner_texts()==['19','10','0']
        for width in (320,390,700,1280):
            p.set_viewport_size({'width':width,'height':900})
            assert p.evaluate('document.documentElement.scrollWidth')==width,width
            if width==390:
                loc('#handoff').evaluate('e=>e.scrollIntoView()')
                take('handoff-small')
        loc('#jump').click()
        assert [loc('#r'+v).get_attribute('data-hits') for v in RULES]==['17','81','90']
        loc('#reset').click()
        for tag,year,policy in product(TAGS,('755','926','1083','1116'),('retain','through18','replace')):
            loc('#reading').select_option(tag)
            loc('#year').select_option(year)
            loc('#retention').select_option(policy)
            for target in TARGETS:
                loc('#target').select_option(target)
                sample=p.eval_on_selector_all('#comparison .row',"""els=>els.map(el=>[
                    el.dataset.hits,...['alerts','rate','exact'].map(c=>el.querySelector('.'+c).textContent)])""")
                for rule,s in zip(RULES,sample,strict=True):
                    w=actual[tag,year,policy,target,rule]
                    exp=groups[tag,policy,rule]
                    assert (w['hits'],w['warnings'],str(exp.count(5)))==(s[0],s[1],s[3]),(w,s)
                    assert abs(float(s[2])-float(w['hits_per100']))<0.00501
                    compared+=1
                if target=='solar_north':
                    for rule in RULES:
                        loc('#r'+rule+' button').click()
                        m=marginal[tag,year,policy,rule]
                        assert loc('#cost').get_attribute('data-hits')==m['hits_north']
                        assert loc('#cost').get_attribute('data-added')==m['changed_warnings']
                        assert list(map(int,loc('#chain span').all_inner_texts()))==groups[tag,policy,rule]
                        tests+=1
            loc('#reset').click()
        # Check every edited case, including switches used together, by a separate
        # periodic lookup on absolute lunation numbers in the browser.
        edits=p.evaluate("""() => {
          let checks=0;
          for(const [tag,f] of Object.entries(data.lists)) for(const m23 of [true,false])
          for(const add of [true,false]) for(const year of Object.keys(data.anchors))
          for(const policy of Object.keys(data.grace)) for(const [target,T] of Object.entries(data.targets)) {
            el('reading').value=tag; el('m23').checked=m23; el('add').checked=add;
            el('retention').value=policy; el('target').value=target; el('year').value=year;
            refresh();
            for(const r of data.rules){
              const s=[...f.filter(m=>m!==23),...(m23?[23]:[]),...(add?[70,205]:[])];
              const residues=new Set(s.filter(m=>m<=r+data.grace[policy]).map(m=>m%r));
              const ok=k=>residues.has((k-data.anchors[year])%r);
              const n=T.filter(ok).length;
              let total=0;
              for(let k=lo;k<=hi;k++) if(ok(k)) total++;
              const e=el('r'+r);
              if(n!==Number(e.dataset.hits)||total!==Number(e.querySelector('.alerts').textContent))
                throw Error([tag,year,m23,add,r,target,policy].join(' '));
              checks++;
            }
          }
          return checks;
        }""")
        p.goto((ROOT/'five.html').as_uri()+'#orders')
        loc('#orderRows').wait_for(state='visible')
        assert not errors,errors
        b.close()
    print('8 calendar settings,',compared,'CSV score checks,',tests,'run and marginal checks,',edits,'direct replay comparisons. No remote requests.')


if __name__ == '__main__':
    check()
