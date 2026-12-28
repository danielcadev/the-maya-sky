"""Build a self-contained reading and comparison tool. No remote assets."""
import json

from copan_transfer import FIRST, LO, LAST
from lunar_transfer import PERIODS
from role_bands import COL, names, ordinal
from role_models import MODELS, MILESTONES, window
from role_evidence import C, OUT, SELECT, p, r, sky, targets


def build():
    folder = p.ROOT / 'viewer'
    registers = {int(w['month']):w for w in sky.rows('register', OUT) if w['fig1_class']=='C'}
    for m in C:
        rows = [row for row in sky.rows('successor_sky', OUT) if int(row['month']) == m]
        keys = {int(row['k']) for row in rows}
        registers[m]['cases'] = sorted({row['eclipse_tt'] for row in rows if row['north'] == '1'})
        registers[m]['world'] = len(keys & r.ECLIPSES.keys())
        registers[m]['origins'] = len(keys)
        registers[m]['lag_pairs'] = len({row['k_a'] for row in sky.rows('solar_pairs', OUT)
                                        if int(row['month']) == m})
    sweeps = sky.rows('sweep_events', OUT)
    goals = {k:sorted(targets(r.MAIN)[k]) for k in ('north','area25','area50','world')}
    for label, threshold in (('region', 0), ('region25',.25), ('region50',.5)):
        goals[label] = sorted(int(w['k']) for w in sweeps if float(w['threshold']) == threshold
                              and w['status'] == 'yes')
    bands = {}
    for w in sky.rows('band_limits',OUT):
        if w['reading'] in ('raw','bridge','edited'):
            key = '/'.join(w[k] for k in ('reading','spacing','width'))
            bands[key] = {'all':int(w['sets55']),'regular':int(w['shaped55']),'counts':{}}
    for w in sky.rows('band_stations',OUT):
        key = '/'.join(w[k] for k in ('reading','spacing','width'))
        if key in bands:
            bands[key]['counts'][w['month']] = [int(w['sets55_with_month']),int(w['shaped55_with_month'])]
    for w in sky.rows('band_1048_summary',OUT):
        if w['gap']=='934':
            for width, field in zip(('23.55','24.55','25.55','30.0'),('2355','2455','2555','3000')):
                bands['/'.join((w['reading'],w['spacing'],width))]['admits']=int(w['pass_'+field])
    assert len(bands)==24 and all(len(q['counts'])==14 and 'admits' in q for q in bands.values())
    starts = [[int(w['k']), w['local_maximum'], w['linked'], w['other']]
              for w in sky.rows('copan_origins',OUT) if int(w['k']) < LO-405]
    lunar = sorted({int(w['k']) for w in sky.rows('copan_sky',OUT)
                    if LO <= int(w['k']) <= LAST and float(w['nasa']) > 0})
    solar = sorted({int(w['k']) for w in sky.rows('copan_solar',OUT)
                    if LO <= int(w['k']) <= LAST and w['rotation']=='NASA' and w['horizon']=='0'})
    assert (len(starts),len(lunar),len(solar)) == (250,179,71)
    endpoints=sorted(int(w['k']) for w in sky.rows('endpoints_audit',OUT) if w['after600']=='1')
    local={int(w['k']) for w in sky.rows('transfer_lunar_sky',OUT) if w['site']=='Copan'
           and max(float(w[t]) for t in ('start','early','greatest','late','end'))>0}
    assert len(endpoints)==56 and set(endpoints)<=set(lunar)
    cp_windows={tag:[LO,LAST] for tag in ('lunar','solar','endpoints')}
    later={}
    for tag,interval in PERIODS.items():
        if interval[0] > LAST:
            cp_windows[tag]=interval
            later[tag]=sorted(k for k in local if interval[0]<=k<=interval[1])
    copan = dict(starts=starts, first=FIRST, windows=cp_windows, lunar=lunar, solar=solar,
                 endpoints=endpoints, case503=sorted(k-FIRST-2500 for k in local if 0<k-FIRST-2500<=405),
                 **later)
    day_offsets={mode:{m:[COL[m],v-ordinal(11,'Manik')] for m,v in names(mode).items()}
                 for mode in ('raw','bridge','edited')}
    data = dict(copan=copan, connectors=C, card=registers, bands=bands,dayOffsets=day_offsets,
                sets={name:sorted(s) for name,s in SELECT.items() if not (name.startswith('plus') and name[4:].isdigit())}, rules={k:r.RULES[k] for k in MODELS}, bases=r.STARTS,
                window=window(r.MAIN), targets=goals,
                dates={k:r.ECLIPSES[k] for k in goals['world'] + list(MILESTONES)},
                cases=MILESTONES)
    page = (folder / 'stations.html').read_text()
    for token, path in [('/* STYLE */', 'stations.css'), ('/* SCRIPT */','stations.js')]:
        page = page.replace(token, (folder/path).read_text())
    payload = json.dumps(data, separators=(',',':'), ensure_ascii=False).replace('</','<\\/')
    (p.ROOT / 'stations.html').write_text(page.replace('/* DATA */', payload))
    print('Built stations.html with 14 readings, 4 solar starts, 7 targets, 8 schedules and 250 Copán starts.')


if __name__ == '__main__':
    build()
