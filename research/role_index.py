"""One row per connecting station. Preserve the unit and scope of each measure."""
from role_evidence import C, COL, FIRST, SECOND, INDEX, NODE, SCALE, OUT, r, save, sky, text
from role_models import PRIORITY, FIXED


def run():
    registers = {int(w['month']):w for w in sky.rows('register',OUT)}
    seq = sky.rows('successor_sky',OUT)
    changes = {(int(w['anchor']),w['model'],w['selection']):w for w in sky.rows('changes',OUT)
               if w['period']==r.MAIN and w['lifetime']=='retain'}
    pairs = sky.rows('solar_pairs',OUT)
    dates = {int(w['month']):w for w in sky.rows('day_sign_summary',OUT) if w['test']=='raw_790'}
    bands = {(int(w['month']),w['reading']):w for w in sky.rows('band_stations',OUT)
             if float(w['spacing'])==NODE/SCALE and w['width']=='23.55'}
    cases, keys = [], []
    for y in PRIORITY:
        for model in FIXED:
            keys.extend((f'gain_{model}_{y}',f'cost_{model}_{y}'))
    for m in C:
        w=registers[m]
        z=[s for s in seq if int(s['month'])==m]
        d=dates[m]
        sites=[v for v in pairs if int(v['month'])==m]
        metrics=[]
        for y in PRIORITY:
            for model in FIXED:
                u=changes[y,model,'plus'+str(m)]
                metrics.extend((u['new_hits'],u['added']))
        cases.append((m,INDEX[m],COL[m],w['page'],w['guthe_raw_upper'],w['fig1_days'],w['raw_first'],
                      w['before_picture'],w['after_picture'],w['linear88'],int(m in FIRST),int(m in SECOND),
                      bands[m,'raw']['shaped55_with_month'],bands[m,'bridge']['sets55_with_month'],
                      len({s['k'] for s in z}),len({s['k'] for s in z if s['eclipse_tt']}),
                      text(sorted({s['eclipse_tt'] for s in z if s['north']=='1'})),
                      *(len({o['k_a'] for o in sites if float(o['weaker'])>=area}) for area in (0,.25,.5)),
                      d['readable'],d['exact'],*metrics))
    save('station_index','month bit column page transcription_days figure1_days first_label before_image '
         'after_image linear88 successor1 successor2 raw_regular_of4 restored_unrestricted_of3 '
         'initial_distinct initial_world initial_north_tt pairs_same_site pairs_same25 pairs_same50 '
         'fixed_day_readable fixed_day_matches '+' '.join(keys),cases)
    print('Compiled',len(cases),'station profiles from the separate tests.')


if __name__=='__main__':
    run()
