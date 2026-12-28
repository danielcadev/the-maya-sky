"""Post-result controls on sensitivity to the Copán origin and month convention."""
from copan_transfer import (BASE,FIRST,LAST,LO,STARTS,FIG,FIXED,C,SLOTS,MOON,
                            OUT,LIMIT,at,calculate,code,expand,julian,r,save,sky,
                            template,text)
from role_evidence import DAY, INDEX, SIX, COL
from calendar_evidence import maya_date


def run():
    hits,days,tracks=calculate()
    lunar=hits[BASE]
    local=days['NASA']
    solar={int(w['k']) for w in sky.rows('copan_solar',OUT) if w['rotation']=='NASA' and w['horizon']=='0'}
    values={model:{m:template(model,{m}) for m in SLOTS} for model in FIXED}
    days_check=[]
    for m in (23,65):
        for k in sorted(lunar):
            if k+m not in lunar:
                continue
            days_check.append((m,k,k+m,julian(local[k]),julian(local[k+m]),local[k+m]-local[k],
                               DAY[m],local[k+m]-local[k]-DAY[m],int(k+405<=LAST),
                               *(maya_date(local[k+m],g)[1] for g in (584286,584285,584283))))
    save('copan_day_pairs','month k_start k_end first_local last_local elapsed figure1 error full_405 '
         'end_584286 end_584285 end_584283',days_check)
    costs,by_base,summary,first,offsets=[],[],[],[],[]
    for name,events in [('lunar',lunar),('solar',solar)]:
        mask=code(events)
        epochs=[k for k in STARTS if k in events]
        if FIRST not in epochs:
            epochs.append(FIRST)
        pairs=(('223','358'),('223','405'),('358','405'))
        victories={pair:[0]*LIMIT for pair in pairs}
        wins={pair:[0]*LIMIT for pair in pairs}
        # The same change of indexing for both origins and targets cancels.
        # Here the base index shifts relative to the fixed target series.
        for model in FIXED:
            y=template(model,FIG)
            for shift in (-1,0,1):
                bits=at(y,FIRST+shift)
                offsets.append((name,shift,model,mask.bit_count(),(mask&bits).bit_count(),bits.bit_count()))
        for a in epochs:
            forecasts={}
            for model in FIXED:
                cols={m:at(row,a) for m,row in values[model].items()}
                bits=expand(cols)
                scores=[((v&mask).bit_count(),v.bit_count()) for v in bits]
                forecasts[model]=scores
                if a==FIRST:
                    for m in C:
                        added=cols[m]&~bits[0]
                        matched=[i+LO for i in range(LAST-LO+1) if (added&mask)>>i&1]
                        first.append((name,model,m,added.bit_count(),len(matched),text(matched),
                                      text(julian(local[k]) if name=='lunar' else r.ECLIPSES[k] for k in matched)))
                if a in events:
                    for m in C:
                        h,n=scores[INDEX[m]]
                        costs.append((name,a,model,m,h-scores[0][0],n-scores[0][1]))
            if a not in events:
                continue
            for p in pairs:
                u,v=forecasts[p[0]],forecasts[p[1]]
                better,win= victories[p],wins[p]
                hi=lo=eq=rate=0
                for i,((x,b),(y,d)) in enumerate(zip(u,v)):
                    hi+=x>y
                    eq+=x==y
                    win[i]+=int(x>y)
                    high=x*d>y*b
                    rate+=high
                    if x>y and high:
                        better[i]+=1
                        lo+=1
                by_base.append((name,a,*p,LIMIT,hi,eq,rate,lo))
        n=len(set(epochs)&events)
        for pair in pairs:
            hi=wins[pair]
            both=victories[pair]
            summary.append((name,n,*pair,hi[0],min(hi),max(hi),both[0],min(both),max(both),
                            both.index(min(both)),both.index(max(both)),
                            sum(1 for w in by_base if w[0]==name and w[2:4]==pair and w[-1]==LIMIT)))
    save('copan_added','target rule month added_warning_months extra_hits matched_k dates',first)
    save('copan_origin_masks','target origin a b masks more_hits tied_hits higher_rate both',by_base)
    save('copan_sensitivity','target origins a b base_wins min_wins max_wins base_both min_both max_both '
         'mask_min_both mask_max_both always_both_origins',summary)
    save('copan_alignment','target shift_origin_months model events hits alerts',offsets)
    totals=[]
    for name in ('lunar','solar'):
        for model in FIXED:
            for m in C:
                records=[(h,n) for t,_,j,p,h,n in costs if (t,j,p)==(name,model,m)]
                totals.append((name,model,m,len(records),sum(h>0 for h,n in records),
                               sum(h for h,n in records),sum(n for h,n in records),max(h for h,n in records)))
    save('copan_single','target rule month origins origins_with_gain summed_gains summed_costs max_gain',totals)
    cases=[]
    for a in range(FIRST, LAST-405+1,669):
        if a not in MOON:
            continue
        for m in sorted(SIX):
            b=a+m
            y=b in MOON
            cases.append((a,julian(local[a]),int(a in lunar),m,COL[m],b,julian(local[b]) if y else '',
                          int(b in lunar),round(tracks['NASA',b][0],3) if y else '',
                          local[b]-local[a] if y else '',DAY[m],local[b]-local[a]-DAY[m] if y else ''))
    save('copan_recurrence','origin local_day start_passes month column k local_at_month passes altitude '
         'elapsed_days figure1 error',cases)
    print('Compared all connector readings at each of the',len(by_base)//3,'same-target origins.')


if __name__=='__main__':
    run()
