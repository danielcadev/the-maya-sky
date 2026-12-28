"""A modern 405-month planning benchmark with and without nodal rephasing."""
from hashlib import sha256
import pilot as p
import restarts as r
from diagnostics import read

RATES=(17330906,17331000)
MONTH=2953059


def choose(period,block,force):
    def distance(m):
        t=(405*block+m)*MONTH
        return min(t%period,(-t)%period)
    offsets=sorted(range(1,406),key=distance)
    selected=set(offsets[:54]+[405] if force and 405 not in offsets[:55] else offsets[:55])
    assert len(selected)==55 and (not force or 405 in selected)
    return selected


def run():
    r.digest_check()
    digest,name=(p.ROOT/'block_protocol.sha256').read_text().split()
    assert sha256((p.ROOT/name).read_bytes()).hexdigest()==digest
    data=read('local_sky')
    target={(era,kind):{int(w['k']) for w in data if w['curve']==curve and w['horizon']=='3' and
                       era[:4]<=w['date'][:4]<=era[-4:] and (kind!='area50' or w['half_area']=='1')}
            for era,kind,curve in [(r.MAIN,'primary','S5'),(r.MAIN,'NASA','NASA'),
                                  (r.MAIN,'area50','S5'),(r.LATE,'NASA','NASA')]}
    template={m for m,(_,_,c) in r.STATIONS.items() if c=='I'}
    last=(r.window(r.LATE)[1]-min(r.STARTS.values())-1)//405
    tab=[]
    scores=[]
    pairs=[]
    detail=[]
    for rate in RATES:
        speed=f'{rate/100000:.5f}'
        for end in ('free','forced'):
            table=[choose(rate,b,end=='forced') for b in range(last+1)]
            for b,stations in enumerate(table):
                tab.append((speed,end,b+1,int(405 in stations),len(stations&template),
                            len(stations&table[0]),' '.join(map(str,sorted(stations)))))
            for year,anchor in r.STARTS.items():
                for (era,scenario),events in target.items():
                    lo,hi=r.window(era)
                    refs=r.counts(anchor,'intended','retain',lo,hi)
                    for mode in ('frozen','regenerated'):
                        alerts={k for k in range(lo,hi+1) if (k-anchor-1)%405+1 in
                                table[(k-anchor-1)//405 if mode=='regenerated' else 0]}
                        hits=events&alerts
                        head=era,scenario,year,speed,end,mode
                        scores.append((*head,len(events),len(alerts),len(hits),len(events-hits),
                                       len(alerts-events),round(100*len(hits)/len(alerts),5)))
                        for rule,original in refs.items():
                            old=original.keys()&events
                            budget=min(len(alerts),len(original))
                            paired=budget*(len(hits)/len(alerts)-len(old)/len(original))
                            pairs.append((*head,rule,len(old),len(original),len(alerts-original.keys()),
                                          len(original.keys()-alerts),len(hits-old),len(old-hits),
                                          len(hits&old),len(hits)-len(old),budget,round(paired,6)))
                            if mode=='regenerated' and rule=='358':
                                for k in sorted(old^hits):
                                    detail.append((*head,k,r.ECLIPSES[k],int(k in hits),int(k in old)))
    prefix='period target start nodal_days terminal mode '
    r.save('block_lists','nodal_days terminal block ends_at_405 shared_with_dresden shared_with_first offsets',tab)
    r.save('block_scores',prefix+'events warnings hits missed unmatched hits_per_100',scores)
    r.save('block_pairs',prefix+'reference ref_hits ref_warnings only_block_alerts only_ref_alerts only_block only_ref both delta budget delta_at_budget',pairs)
    r.save('block_exclusive',prefix+'k date regenerated fixed_358',detail)
    print('Block controls:',len(scores),'scores and',len(pairs),'paired contrasts.')


if __name__=='__main__':
    run()
