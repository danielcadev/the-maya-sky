"""Independent reconstruction and matched interval-order controls for picture dates."""
from collections import Counter,defaultdict
from itertools import accumulate
from functools import lru_cache
from prepare_evidence import PICTURE_STEPS
from independent_sky import rows, DATA, save
from calendar_evidence import G, SLOTS
from phase_evidence import text,K1048
import restarts as r

REPORT={50,267,350,994,1048,1102,1142,1348}
FOCUS=REPORT|{1156}
PICS=(3,13,19,26,36,42,49,58,65,69)
STEPS={'2017':PICTURE_STEPS, '2019_totals':(1734,)+PICTURE_STEPS[1:],
       'Guthe':tuple(int(G[b-1]['upper_edited'])-int(G[a-1]['upper_edited']) for a,b in zip(PICS,PICS[1:]))}
TESTS={'exact':(0,), 'one_day':(-1,0,1), 'appendix':(-1,0,1,2)}
END=r.jdn('1500-12-31')


def catalogs():
    """Separate JSEX civil dates from DE441 local mean solar dates."""
    lists=defaultdict(dict)
    for w in rows('jsex_picture',DATA):
        d=w['catalog_tt']
        k=round((float(w['jd_tt'])-2451550.09765)/29.53058885)
        if d[:4]>='0301':
            assert r.ECLIPSES[k]==d
        for key in ('local_date','ut_date','catalog_tt'):
            j=r.jdn(w[key])
            lists['JSEX',w['site'],key][j]=(k,d)
    for w in rows('sky'):
        if w['site']=='USAC' and w['date'] and '0301'<=w['date'][:4]<='1500':
            j=int(w['local_jdn'])
            lists['DE441','USAC',w['curve']+'_'+w['horizon']][j]=(int(w['k']),w['date'])
    return lists


def matches(f,j,offsets,delays):
    return {i:(d,*f[j+x+d]) for i,x in enumerate(offsets) for d in delays if j+x+d in f}


def from_start(site,j,k,date,mode,intervals,m):
    offsets=list(accumulate(intervals,initial=0 if mode=='picture1' else 502))
    for index,(column,day) in enumerate(zip(PICS,offsets)):
        underlying=SLOTS[column-1]-(17 if mode=='picture1' else 0)
        delay,found,dt=m.get(index,('','',''))
        expected=k+underlying
        assert found=='' or expected==found
        yield (site,date,k,j,mode,index+1,column,day,j+day,expected,r.ECLIPSES.get(expected,''),
               int(found!=''),delay,dt)


def picture_tests():
    lists=catalogs()
    hist,details,leaders,summary,probe=[],[],[],[],[]
    for (model,site,clock),f in sorted(lists.items()):
        for label,intervals in STEPS.items():
            for mode in ('base','picture1'):
                offsets=list(accumulate(intervals,initial=502 if mode=='base' else 0))
                for tol,delays in TESTS.items():
                    if model=='DE441' and (tol=='appendix' or label!='2017'):
                        continue
                    if model=='JSEX' and (clock!='local_date' or site!='USAC') and label!='2017':
                        continue
                    key=(model,site,clock,label,mode,tol)
                    bins=Counter()
                    best=-1
                    six=set()
                    for j,(k,date) in sorted(f.items()):
                        m=matches(f,j,offsets,delays)
                        complete=j+offsets[-1]+1<=END
                        actual=len(m)-(mode=='picture1')
                        including=actual+1
                        assert actual>=0
                        bins[complete,including]+=1
                        best=max(best,including)
                        if including>=6:
                            six.add(int(date[:4]))
                        if including>=6 or int(date[:4]) in FOCUS:
                            leaders.append((*key,date,k,j,int(complete),actual,including,
                                            text(i+1 for i in m),int(int(date[:4]) in REPORT)))
                        if model=='JSEX' and clock=='local_date' and tol=='one_day' and label=='2017':
                            if (site=='USAC' and date[:4] in ('0994','1048','1102','1142','1156','1348','0350')) or (site!='USAC' and date[:4]=='1102'):
                                details.extend(from_start(site,j,k,date,mode,intervals,m))
                        if model=='JSEX' and site=='USAC' and clock=='local_date' and tol=='one_day' and label=='2017':
                            probe.append((mode,date,k,j,int(complete),actual,including,text(i+1 for i in m)))
                    for n in range(1,best+1):
                        hist.append((*key,n,n-1,bins[True,n]+bins[False,n],bins[True,n]))
                    summary.append((*key,len(f),sum(v for (b,n),v in bins.items() if b),best,
                                    sum(v for (b,n),v in bins.items() if n>=6),text(sorted(six)),
                                    len(six&REPORT),text(sorted(REPORT-six)),text(sorted(six-REPORT))))
    header='source site clock intervals origin tolerance '
    save('picture_bins',header+'with_seed additional_matches starts complete_starts',hist)
    save('picture_counts',header+'starts complete_starts best_with_seed at_least_six years matching_report_years report_only this_run_only',summary)
    save('picture_candidates',header+'date_tt k jdn complete additional_matches with_seed picture_numbers reported_year',leaders)
    save('picture_events','site date_tt k jdn origin picture column elapsed_days target_jdn target_k nasa_tt matched day_difference matched_tt',details)
    save('picture_starts','origin date_tt k jdn complete additional_matches with_seed picture_numbers',probe)
    assert len(probe)==1080
    return lists['JSEX','USAC','local_date']


def permutations(freq,prefix=()):
    if len(prefix)==len(PICTURE_STEPS):
        yield prefix
        return
    for key in freq:
        if freq[key]:
            freq[key]-=1
            yield from permutations(freq,prefix+(key,))
            freq[key]+=1


def order_control(f):
    out=[]
    histogram=[]
    for mode,start in [('base',502),('picture1',0)]:
        length=start+sum(PICTURE_STEPS)
        starts=[j for j in sorted(f) if j+length+1<=END]
        seed=next(j for j in starts if f[j][0]==K1048)
        index=starts.index(seed)
        ALL=(1<<len(starts))-1
        @lru_cache(maxsize=None)
        def matched(offset):
            return sum(1<<i for i,j in enumerate(starts) if any(j+offset+d in f for d in (-1,0,1)))
        def statistics(steps,cut):
            offsets=list(accumulate(steps,initial=start))
            if start==0:
                offsets=offsets[1:]
            bins=[ALL]+[0]*len(offsets)
            for m,x in enumerate(offsets,1):
                mask=matched(x)
                for j in range(m,0,-1):
                    bins[j]|=bins[j-1]&mask
            hi=max(i for i,v in enumerate(bins) if v)
            score=sum((v>>index)&1 for v in bins[1:])
            return score,hi,bins[cut].bit_count(),bins[hi].bit_count()
        score,hi,_,_=statistics(PICTURE_STEPS,1)
        orig=statistics(PICTURE_STEPS,score)
        assert orig[0]==score
        angles={s[i:]+s[:i] for s in (PICTURE_STEPS,PICTURE_STEPS[::-1]) for i in range(9)}
        for policy,seqs in [('permute',permutations(Counter(PICTURE_STEPS))),('dihedral',sorted(angles))]:
            counts=Counter(statistics(seq,score) for seq in seqs)
            n=sum(counts.values())
            assert n==(45360 if policy=='permute' else 18)
            ge=lambda i,b:sum(v for w,v in counts.items() if w[i]>=b)
            out.append((mode,policy,len(starts),n,*orig,ge(0,score),ge(1,score),ge(1,hi),ge(2,orig[2])))
            histogram.extend((mode,policy,*values,count) for values,count in sorted(counts.items()))
            print('Picture control',out[-1])
    save('picture_controls','origin control starts orders score_1048 max_score starts_ge_1048 starts_at_max ge_1048_fixed ge_1048_any ge_original_max ge_original_count',out)
    save('picture_orders','origin control score_1048 max_score starts_ge_original_1048 starts_at_max frequency',histogram)


def returns():
    # Compare all DE441 cases in the preselected family with the same observer,
    # and count identical *later* picture offsets for the three central returns.
    f=catalogs()['DE441','USAC','S5_0']
    index={k:j for j,(k,dt) in f.items()}
    samples=[]
    by=defaultdict(list)
    for w in rows('sky'):
        if w['site']=='USAC' and w['curve']=='S5' and w['horizon']=='0':
            by[int(w['k'])].append(w)
    for n in range(-3,9):
        k=K1048+669*n
        if k in index:
            m=matches(f,index[k],list(accumulate(PICTURE_STEPS,initial=502)),(-1,0,1))
            w=by[k][0]
        else:
            m={}
            w={}
        samples.append((n,k,r.ECLIPSES.get(k,''),index.get(k,''),w.get('area',''),w.get('altitude',''),
                        len(m) if k in index else '',text(i+1 for i in m)))
    save('returns','triples_from_1048 k date_tt usac_jdn area altitude later_matches picture_numbers',samples)


if __name__=='__main__':
    catalog=picture_tests()
    order_control(catalog)
    returns()
