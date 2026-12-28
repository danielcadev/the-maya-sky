"""Optional CPU-only local QA. Needs an existing Playwright and Chromium installation."""
import csv
import os
from pathlib import Path
import shutil
import tempfile
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CHROME = os.environ.get('CHROME_BIN') or shutil.which('google-chrome') or shutil.which('chromium')
if not CHROME:
    raise RuntimeError('Set CHROME_BIN to an existing Chromium executable.')


def rows(name):
    with (ROOT / 'results' / 'roles' / (name+'.csv')).open() as f:
        yield from csv.DictReader(f)


def check():
    errors = []
    compared = 0
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, headless=True,
                               args=['--disable-gpu', '--disable-sync', '--disable-background-networking',
                                     '--no-first-run'])
        page = b.new_page(viewport={'width': 1290, 'height': 880}, offline=True)
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.on('request', lambda req: errors.append(req.url) if not req.url.startswith('file:') else None)
        page.set_default_timeout(5000)
        page.goto((ROOT / 'stations.html').as_uri())
        loc = page.locator
        assert '23' in loc('#question').inner_text() and '674' in loc('#numerals').text_content()
        assert loc('#switches button').count() == 14
        for v in [320, 390, 600, 760, 981, 1160, 1290]:
            page.set_viewport_size({'width': v, 'height': 900})
            assert page.evaluate('document.documentElement.scrollWidth') == v
        def phase_hits():
            return list(map(int,loc('#phaseRows tr td:nth-child(2)').all_inner_texts()))
        assert loc('#phaseTitle').inner_text().startswith('55 active')
        assert phase_hits()==[74,119,89]
        loc('[data-short="50"]').click()
        assert phase_hits()==[45,94,95]
        loc('[data-short="45"]').click()
        assert phase_hits()==[114,103,44]
        loc('#applyPhase').click()
        assert loc('#count').inner_text()=='45 of 69 active'
        loc('#bandReading').select_option('edited')
        assert '26.83658' in loc('#phaseTest').inner_text() and loc('#freeDays').is_hidden()
        loc('#center').press('Home')
        assert loc('#centerValue').inner_text()=='-11.77500'
        loc('#reset').click()
        assert loc('#dayCount').inner_text()=='2 of 3'
        assert loc('#dayGroup').inner_text()=='0 of 1'
        assert loc('#acceptance').inner_text().startswith('0 of 55')
        def cp_hits():
            return list(map(int, loc('#cpRows .meter span').all_inner_texts()))
        assert loc('#cpOrigin option').count()==250
        assert cp_hits()==[178,114,1] and '109 starts' in loc('#cpCompare').inner_text()
        loc('#cp65').click()
        assert cp_hits()[0]==179 and '358' in loc('[data-copan="223"]').inner_text()
        loc('#cpBase').click()
        loc('#cpKind').select_option('solar')
        assert cp_hits()==[20,63,35]
        loc('#cpKind').select_option('lunar')
        loc('#cpOffset').select_option('-1')
        assert cp_hits()==[0,18,157]
        loc('#cpOffset').select_option('0')
        loc('[data-epoch="135"]').click()
        assert cp_hits()[0]==179 and '6 connecting' in loc('#cpEarly').inner_text()
        loc('[data-epoch="669"]').click()
        assert cp_hits()[0]==178
        loc('[data-503="base55"]').click()
        assert cp_hits()==[177,144,79] and loc('#cp503heads .found').count()==7
        loc('[data-503="band6"]').click()
        assert loc('#cp503heads .found').count()==8
        loc('[data-503="band5"]').click()
        assert cp_hits()==[170,159,97] and loc('#cp503heads .found').count()==9
        loc('#cpKind').select_option('0803-1150')
        assert cp_hits()==[193,295,26]
        loc('#cpKind').select_option('1151-1500')
        assert cp_hits()==[76,281,0]
        loc('#cpKind').select_option('endpoints')
        assert cp_hits()==[54,38,14]
        loc('#reset').click()
        loc('#cpKind').select_option('endpoints')
        assert cp_hits()==[56,14,0]
        loc('#reset').click()
        computed = page.evaluate("""() => Object.fromEntries(cp.starts.flatMap(([a])=>
          ['lunar','solar'].map(t=>[[a,t].join('/'),
          cpForecast(a,t,reference).map(v=>[v.hits.size,v.warnings.size])])))""")
        for x in rows('copan_all_origins'):
            if x['lunar_origin']=='1':
                assert computed[x['origin']+'/'+x['target']]==[
                    [int(x['hits_'+m]),int(x['warnings_'+m])] for m in ('223','358','405')]
                compared+=3
        assert compared==1500
        late = page.evaluate("""() => {
          const q={};
          for(const origin of [cp.first,cp.first+2500]) {
            for (const t of ['0803-1150','1151-1500','1501-1900']) {
              for(const sel of ['base55','band5','band6','all69']) {
                for(const s of cpForecast(origin,t,DATA.sets[sel])){
                  q[[origin,t,sel,s.model].join('/')]=[s.hits.size,s.warnings.size];
                }
              }
            }
          }
          return q;
        }""")
        for w in rows('transfer_lunar_scores'):
            if w['sample']!='any0' or w['origin_k'] not in ('-21010','-18510'):
                continue
            key='/'.join(w[k] for k in ('origin_k','period','selection','rule'))
            assert late.pop(key)==[int(w['hits']),int(w['warnings'])]
            compared+=1
        assert not late
        loc('#bandReading').select_option('raw')
        assert loc('#dayCount').inner_text()=='1,540 of 1,708'
        assert loc('#acceptance').inner_text().startswith('6 of 55')
        loc('#bandReading').select_option('bridge')
        loc('#bandWidth').select_option('24.55')
        assert loc('#acceptance').inner_text().startswith('3 of 55')
        loc('#bandWidth').select_option('25.55')
        loc('#bandH').select_option('173.31')
        assert 'Within' in loc('#arcExplain').inner_text()
        loc('#calendar summary').click()
        loc('[data-test=band6]').click()
        assert loc('#preset').input_value()=='band6'
        assert loc('#casesBody tr:first-child .on').count()==1
        loc('#reset').click()
        loc('#showmixed').click()
        assert loc('#mixed').is_visible() and loc('#scores tbody tr').count() == 8
        loc('#next').click()
        assert '65' in loc('#question').inner_text()
        assert loc('#count').inner_text() == '55 of 69 active'
        loc('#prev').click()
        loc('#switches button[data-m="23"]').press('Space')
        assert '1494' in loc('#changed').inner_text()
        assert '606' in loc('[data-model="358"]').inner_text()
        loc('#demo').click()
        assert loc('#count').inner_text() == '57 of 69 active'
        assert '606' in loc('[data-model="358"]').inner_text()
        loc('#lifetime').select_option('replace')
        assert loc('#demo').is_hidden()
        loc('#reset').click()
        loc('#year').select_option('1043')
        assert loc('#casesBody tr:first-child .position').all_inner_texts() == ['65'] * 3
        loc('#switches button[data-m="65"]').click()
        assert loc('#casesBody tr:first-child .on').count() == 3
        loc('#focus').select_option('158')
        assert 'Incomplete' in loc('#numerals').text_content() and '1194' in loc('#context').inner_text()
        loc('#target').select_option('region25')
        assert loc('#targetNote').inner_text().startswith('101 solar')
        for tag in loc('#preset option').evaluate_all('xs=>xs.filter(x=>!x.disabled).map(x=>x.value)'):
            loc('#preset').select_option(tag)
            assert page.evaluate('included.size===DATA.sets[el("preset").value].length')
        loc('#reset').click()
        with page.expect_download() as download:
            loc('#csv').click()
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp)/'comparison.csv'
            download.value.save_as(f)
            with f.open() as src:
                exported = list(csv.DictReader(src))
            assert [int(x['hits']) for x in exported[:3]] == [112,122,80] and len(exported)==8
        # Compare two independent implementations for every named station reading.
        computed = page.evaluate("""() => {
          const found={};
          const selections={...DATA.sets};
          for(const m of C) selections['plus'+m]=[...reference,m];
          for(const [year,base] of Object.entries(DATA.bases)) {
            for(const [life,extra] of Object.entries({retain:405,through18:18,replace:0})) {
              for(const model of models) for(const [tag,sel] of Object.entries(selections)) {
                const pred=issuers(model,base,low,high,extra,sel);
                for(const [target,ks] of Object.entries(DATA.targets)){
                  found[[year,life,model,tag,target].join('/')] =
                      [pred.size,ks.filter(k=>pred.has(k)).length];
                }
              }
            }
          }
          return found;
        }""")
        for x in rows('scores'):
            if x['period']!='1151-1500' or x['target'] not in ('north','area25','area50','world'):
                continue
            key='/'.join(x[f] for f in ('anchor','lifetime','model','selection','target'))
            assert computed[key]==[int(x['alerts']),int(x['hits'])],key
            compared+=1
        for x in rows('sweep'):
            if x['threshold']=='0.21':
                continue
            key='/'.join([x['anchor'],'retain',x['model'],x['selection'],
                          {'0.0':'region','0.25':'region25','0.5':'region50'}[x['threshold']]])
            assert computed[key]==[int(x['alerts']),int(x['hits'])],key
            compared+=1
        # Recalculate every variable-size reading at the primary width and spacing.
        trial=[]
        for row in rows('capacity_forecasts'):
            if row['spacing']!='173.30906' or row['width']!='23.55':
                continue
            trial.append([row['reading'],row['anchor'],round(float(row['center_example'])*1e5),
                          list(map(int,row['added'].split())),list(map(int,row['removed'].split())),
                          [[int(row['hits'+m]),int(row['warnings'+m])] for m in ('223','358','405')]])
        assert len(trial)==2756
        extra=page.evaluate("""cases => {
          for(const [mode,year,c,add,drop,answer] of cases){
            const expected=new Set([...reference,...add].filter(m=>!drop.includes(m)));
            const keep=chosenAt(mode,17330906,2355000,c,expected);
            if(keep.size!==expected.size||[...keep].some(m=>!expected.has(m))) throw Error('positions');
            const opts={base:DATA.bases[year],goal:new Set(DATA.targets.north),extra:405};
            for(let i=0;i<fixed.length;i++){
              const s=score(fixed[i],keep,opts);
              if(s.hits.size!==answer[i][0]||s.warnings.size!==answer[i][1]) throw Error('phase scores');
            }
          }
          return 3*cases.length;
        }""",trial)
        compared+=extra
        b.close()
    assert not errors,errors
    print(compared,'JS/Python comparisons, 7 widths, keyboard, presets and download checked offline.')


if __name__ == '__main__':
    check()
