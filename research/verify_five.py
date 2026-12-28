"""Check the full results and cross-references after running the five-warning scripts."""
import csv
from collections import Counter
from functools import lru_cache
from itertools import product
from five_core import DATA, OUT, TAGS, FIXED, YEARS, RULES, GRACE, FIG, FULL, forms, rows, r
from five_schedules import variants
from five_bricker import HOPS


def which(f, **cols):
    return [z for z in rows(f) if all(z[k]==str(v) for k,v in cols.items())]


def one(f, **cols):
    a=which(f,**cols)
    assert len(a)==1,(f,cols,len(a))
    return a[0]


def nums(w,fields):
    return tuple(int(w[k]) for k in fields.split())


def schema():
    for folder in (DATA,OUT):
        for path in folder.glob('*.csv'):
            with path.open(encoding='utf-8',newline='') as f:
                table=csv.reader(f)
                fields=next(table)
                assert len(set(fields))==len(fields) and all(fields),path
                n=0
                for w in table:
                    assert len(w)==len(fields),(path,w[:3])
                    n+=1
                assert n,path


def profiles():
    for tag in TAGS:
        parts=which('groups',list=tag)
        assert len(parts)==9 and set(int(i) for g in parts for i in g['months'].split())==forms()[tag]
        short=[w for w in parts if int(w['size'])==5]
        assert [int(g['first']) for g in short]==([] if tag=='base55' else [76,211])
        assert all(nums(x,'span_months span_days')==(24,709) for x in short)
        assert all(int(w['includes23'])==0 for w in short)
        for rule,policy in product(RULES,GRACE):
            rr=which('streams',list=tag,rule=rule,retention=policy)
            assert sum(int(x['length']) for x in rr)==int(rr[0]['warnings'])
            assert sum(int(x['length'])==5 for x in rr)==int(rr[0]['fives'])
            assert sum(int(x['length'])*6-6+int(x['gap_before']) for x in rr)==int(rr[0]['period'])
        for w in which('bricker_streams',list=tag,signal='mixed23'):
            assert w['all_five']=='0'
    assert nums(one('phase_change',list='base55',retention='retain'),'common variable')==(223,8)
    for tag in TAGS[1:]:
        assert nums(one('phase_change',list=tag,retention='retain'),'variable old_eight_kept')==(16,4)
        assert not any(int(z['selected']) for z in which('paths_931',list=tag))
    assert sum(int(z['selected']) for z in which('paths_931',list='base55'))==1
    assert len(which('sliding_lists',includes23=1))==449
    assert len(which('sliding_lists',includes23=1,standard_intervals=1))==315
    assert all({'76','211'}<=set(z['five_starts'].split()) for z in which('sliding_lists',includes23=1))
    for name in ('labels','fig1','guthe'):
        assert one('symmetric',clock=name,list='base55',positions=54)['exact_on405']=='1'
        assert one('symmetric',clock=name,list='band6',positions=54)['exact_on69']=='0'
        assert one('symmetric',clock=name,list='band6',positions=57)['exact_on405']=='1'
    assert one('symmetric',clock='guthe',list='upper3',positions=57)['exact_on405']=='1'
    assert len(which('fold',present=3))==22
    assert nums(one('fold',present=1),'written')==(340,)
    assert sum(int(w['exact5']) for w in rows('madrid_sequences'))==0
    assert all(w['maximum']=='3' for w in rows('madrid_sequences'))
    assert len(which('symmetric',positions=57,list='band6',fives=0))==3


def combinatorics():
    zz=rows('layout_joint')
    assert sum(int(w['lists']) for w in zz)==1008270
    assert sum(int(w['lists']) for w in zz if w['wins1083']==w['wins1116']=='1')==881737
    assert sum(int(w['lists']) for w in zz if w['wins1083']==w['wins1116']==w['includes23']=='1')==417132
    for policy,n in [('retain',1008270),('through18',1003046),('replace',1000222)]:
        z=which('retention',retention=policy)
        assert sum(int(w['lists']) for w in z)==1008270
        assert sum(int(w['lists']) for w in z if w['rate1083']==w['rate1116']=='1')==n
        assert sum(int(w['lists']) for w in z if w['raw']=='1')==158
        assert all(nums(w,'hits1083 rate1083 hits1116 rate1116')==(1,1,1,1)
                   for w in z if w['raw']=='1')
    for mode,amount in [('raw',158),('bridge',3),('edited',3)]:
        z=which('layout_counts',names=mode,step='173.30906',width='23.55')
        assert sum(int(w['lists']) for w in z)==amount
    for w in rows('layout_examples'):
        s=set(map(int,w['selected'].split()))
        assert len(s)==55 and s<=FULL
        assert int(w['gain_358'])==int(w['hits358'])-int(w['hits'+w['rival']])
    for t,n in [(49,49),(81,162),(149,596)]:
        v=one('clock_totals',months=t,family='all',node='173.30906',width='23.55')
        assert nums(v,'phases both_fives')==(n,0)
    for s,x in [('ut_minute',(19571,1169,0,0)),('ut_date',(19571,1084,0,0)),('monte_alban_s2',(7834,415,2,0))]:
        assert nums(one('paired_fives',sample=s,spacing='173.30906',width='23.55'),
                    'windows both_separate common common_with23')==x
    assert len(which('pair_exceptions',both_without23=1))==2


def chronology():
    from five_core import measures
    # Follow real launch dates forward, constructing each warning only once.
    layouts=variants()
    @lru_cache(None)
    def forward(period,year,rule,policy,tag):
        lo,hi=r.window(period)
        a=r.STARTS[int(year)]
        hits=set()
        while a<hi:
            for gap in r.RULES[rule]:
                hits.update(a+m for m in layouts[tag] if m<=gap+GRACE[policy] and lo<=a+m<=hi)
                a+=gap
        return hits
    @lru_cache(None)
    def target(period,kind):
        lo,hi=r.window(period)
        return {k for k in measures()[kind] if lo<=k<=hi}
    records=rows('forecasts')
    for w in records:
        items=tuple(w[key] for key in ('period','anchor','rule','retention','list'))
        ref=items[-1].split('_')[0] if items[-1]!='all69' else 'base55'
        a=forward(*items)
        b=forward(*items[:-1],ref)
        z=target(w['period'],w['target'])
        assert nums(w,'opportunities hits warnings misses unmatched new_warnings lost_warnings new_hits lost_hits')==(
            len(z),len(z&a),len(a),len(z-a),len(a-z),len(a-b),len(b-a),len((a-b)&z),len((b-a)&z)),items
    assert len(records)==2902
    assert len(rows('geometry_scores'))==432 and all(
        nums(z,'more_hits higher_rate')==(1,1) for z in rows('geometry_scores'))
    assert nums(one('origin_rank',correlation=584283,list='base55',sample='solar_north',restrict_base=0),
                'starts best223 best358 best405 other')==(52,18,26,6,2)
    assert all(z['starts']==z['best358'] for z in which('origin_rank',sample='solar_north',restrict_base=1))
    for row in rows('date_tests'):
        assert int(row['date_hits'])<=int(row['month_hits'])<=int(row['events'])
        assert int(row['warned_days'])>=3*int(row['warnings'])
    for tag in TAGS[1:3]:
        assert all(v['toggle_count']=='0' for v in which('marginal23',list=tag,retention='retain')
                   if v['rule'] in ('223','358'))


def witnesses():
    assert sum(int(w['complete_paths']) for w in which('xultun_tail',maximum_step=178))==14950
    assert sum(int(w['completions']) for w in which('xultun_counts',five_886_blocks=1))==625
    assert all(w['match4']==w['match5']==w['possible_five']=='1' for w in rows('xultun_counts'))
    assert len(which('xultun_phases',clock='drawing',match5=1,possible_five=1))==0
    assert len(which('madrid_audit',exact_join=0))==4 and len(which('madrid_audit',same_tag=0))==1
    assert nums(one('bricker_scans',clock='Uxmal',correlation=584283,hops='6 6 5 6'),
                'windows span679 ordered rows_and_ordered names')==(121,63,12,4,1)
    assert tuple(int(w['months']) for w in rows('bricker_dates')[1:])==HOPS
    assert all(int(w['north'])==0 for w in rows('bricker_dates'))
    assert len(which('bricker_dresden',clock='labels',minimum_width='25.30906'))==9
    assert len(which('family_origins',correlation=584283,name_hits=8))==3
    assert len(which('triplet_dates',in_selected8=1,row_at_month=2))==8
    assert len(which('triplet_dates',in_triplet=0))==1
    assert nums(one('same_totals',period=r.MAIN,sample='same_site'),'pairs same_label one_cimi')==(33,33,2)
    for year in YEARS:
        assert nums(one('family_models',anchor=year,retention='retain',rule='405',list='band6'),
                    'hits issued23 name_584283 name_584286')==(8,2,8,0)
        for rule in ('358','405'):
            assert one('date_tests',anchor=year,rule=rule,clock='fig1',list='band6',sample='selected8',
                       anchor_row=2)['date_hits']=='8'
    assert nums(one('sky_runs',period='0301-1900',sample='solar_north'),'maximum exact5')==(3,0)
    assert nums(one('sky_runs',period='0301-1900',sample='lunar_world'),'complete_runs exact5')==(481,105)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    schema()
    profiles()
    combinatorics()
    chronology()
    witnesses()
    print('Verified five-warning results, including 2,902 forward comparisons.')
