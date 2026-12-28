"""Read totals, interval numbers and first-day components as different observations.

Unedited means the reported transcription. A damaged component is unknown.
One unit of loss is a discordant column per fitted register. This is a
descriptive edit distance, not an epigraphic prior or a sampling model.
"""
from collections import Counter, defaultdict
from itertools import accumulate
from math import comb
from adjust_data import (BASE, CLOCKS, FIG, G, LABELS, LOW, MOONS, NOM, RAW, SIZES, UP,
                         day_name, delta, raw_ok, residue, save, text)

ZERO=list(accumulate(NOM))
PARTIAL={i for i,w in enumerate(G) if not w['coefficient_raw'].isdigit() or w['sign_raw'][0] in '(?'}
NAMES=[None if i in PARTIAL else residue(w['coefficient_raw'],w['sign_raw']) for i,w in enumerate(G)]
DIFF=[None if a is None or b is None else (b-BASE-a)%260 for a,b in zip(RAW,NAMES)]


def costs(i,d,v,mode):
    u=int(RAW[i] is not None and d!=RAW[i])
    n=int(not raw_ok(G[i],d+BASE))
    l=int(v!=LOW[i])
    return {'upper':u, 'first':n, 'lower':l, 'upper_first':u+n,
            'lower_first':l+n, 'all':u+n+l}[mode]


def fit(mode,rule='normal',mask=(),fix=None):
    '''Keep the full optimal subgraph, also when multiple paths meet again.'''
    fix=fix or {}
    loss={0:0}
    ways={0:1}
    edges=[]
    for i,(z,m) in enumerate(zip(SIZES,MOONS)):
        best={}
        nxt=Counter()
        prev=defaultdict(list)
        vals=((147,148) if rule!='normal' else (148,)) if z==5 else (
              (176,177,178,179) if rule=='wide' else (177,178))
        for d in loss:
            for v in vals:
                x=d+v
                if m in fix and x!=fix[m]:continue
                q=loss[d]+(0 if m in mask else costs(i,x,v,mode))
                if x not in best or q<best[x]:
                    best[x]=q
                    prev[x]=[]
                    nxt[x]=0
                if q==best[x]:
                    prev[x].append(d)
                    nxt[x]+=ways[d]
        loss,ways=best,nxt
        edges.append(prev)
    if not loss:return None
    score=min(loss.values())
    curr={t for t,dist in loss.items() if dist==score}
    count=sum(ways[t] for t in curr)
    days,steps=[],[]
    for prev in reversed(edges):
        days.append(tuple(sorted(curr)))
        steps.append(tuple(sorted({t-d for t in curr for d in prev[t]})))
        curr={d for t in curr for d in prev[t]}
    assert curr=={0}
    return score,count,days[::-1],steps[::-1]


def audit():
    out=[]
    for i,w in enumerate(G):
        flags=[]
        if RAW[i] is None:flags.append('upper_unknown')
        if i in PARTIAL:flags.append('partial_first')
        if RAW[i] is not None and RAW[i]!=UP[i]:flags.append('upper_edited')
        if not raw_ok(w,BASE+LABELS[i]):flags.append('first_edited')
        if LOW[i]!=NOM[i]:flags.append('lower_off_baseline')
        if LABELS[i]!=FIG[i]:flags.append('different_long_step')
        out.append((i+1,w['page'],MOONS[i],SIZES[i],NOM[i],ZERO[i],w['upper_raw'],LOW[i],
                    w['coefficient_raw']+' '+w['sign_raw'],DIFF[i] if DIFF[i] is not None else '',
                    RAW[i]-ZERO[i] if RAW[i] is not None else '',UP[i],LABELS[i],FIG[i],
                    FIG[i]-ZERO[i],day_name(BASE+FIG[i]),text(flags)))
    save('registers','column page month size nominal_step nominal upper_read lower_read first_read '
         'first_minus_upper_mod260 upper_minus_nominal upper_amended first_lifted figure '
         'figure_minus_nominal figure_name review',out)


def reconstruction():
    masks={'all':(), 'omit_65':(65,), 'omit_59_to_71':(59,65,71),'omit_D54a':MOONS[6:13],
           'omit_35_41':(35,41),'omit_35':(35,),'omit_D57a':MOONS[22:26],
           'complete_only':tuple(MOONS[i] for i in PARTIAL)}
    totals,steps=[],[]
    fix={'day_1918':{65:1918},'day_1920':{65:1920},'first_extra_at_65':dict(zip(
            MOONS[:11],ZERO[:10]+[1919])),'end_11960':{405:11960}}
    for rule in ('normal','allow147','wide'):
        for mode in ('upper','first','lower','lower_first','upper_first','all'):
            for trial in list(masks)+list(fix):
                if trial!='all' and mode not in ('upper','first'):continue
                result=fit(mode,rule,masks.get(trial,()),fix.get(trial))
                if not result:continue
                cost,n,days,inc=result
                decisive=text(m for m,s in zip(MOONS,inc) if s==(178,))
                possible=text(m for m,s in zip(MOONS,inc) if len(s)>1 and 178 in s)
                keys=(23,35,41,65,82,88,135,200,335,405)
                totals.append((mode,rule,trial,cost,n,decisive,possible,
                               *(text(days[MOONS.index(m)]) for m in keys)))
                if trial=='all' and mode in ('upper','first','lower'):
                    for m,d,v in zip(MOONS,days,inc):steps.append((mode,rule,m,text(d),text(v)))
    save('reconstructions','register rule test disagreements optimal_paths forced_178 optional_178 '
         'd23 d35 d41 d65 d82 d88 d135 d200 d335 d405',totals)
    save('attainable','register rule month optimal_days optimal_lengths',steps)


def changes():
    out=[]
    labels={'all_complete':(), 'omit_D57a':MOONS[22:26],
            'omit_65':(65,), 'omit_first_third':MOONS[:23]}
    for name,mask in labels.items():
        for k in range(70):
            v=[(i,d) for i,d in enumerate(DIFF) if d is not None and MOONS[i] not in mask]
            before=Counter(d for i,d in v if i<k)
            after=Counter(d for i,d in v if i>=k)
            n=len(v)
            a=before[0]+after[1]
            peak=max(before[d]+after[(d+1)%260] for d in range(260))
            phases=[d for d in range(260) if before[d]+after[(d+1)%260]==peak]
            free=max(before.values(),default=0)+max(after.values(),default=0)
            out.append((name,k+1 if k<69 else '',MOONS[k] if k<69 else '',n,
                        sum(before.values()),before[0],before[1],after[0],after[1],
                        n-a,n-peak,text(phases),n-free,
                        text(MOONS[i] for i,d in v if d!=int(i>=k))))
    save('breaks','test first_shifted_column first_shifted_month complete before before_zero before_one '
         'after_zero after_one errors_zero_to_one errors_free_origin origins errors_two_free mismatch_months',out)


def repeated():
    # m+135 is not a position in three columns (late short group).
    # Same-index differences there can still be tested after subtracting the known baseline.
    out,hold=[],[]
    for ref,vec in {'reported':RAW,**CLOCKS}.items():
        for b in range(3):
            j=b*23
            base=vec[j-1] if j else 0
            for k in range(23):
                i=j+k
                taken=vec[i]
                if taken is None:continue
                f=taken-base
                out.append((ref,b+1,k+1,MOONS[i],MOONS[i]-135*b,f,ZERO[i]-3984*b,
                            f-ZERO[i]+3984*b,delta(vec)[i] if ref!='reported' else ''))
                donor=[]
                for t in range(3):
                    if t==b:continue
                    other=t*23+k
                    if vec[other] is None:continue
                    donor.append(vec[other]-(vec[t*23-1] if t else 0)-ZERO[other]+3984*t)
                if len(donor)!=2:continue
                day=donor[0]+ZERO[i]-3984*b if min(donor)==max(donor) else ''
                hold.append((ref,b+1,k+1,MOONS[i],text(donor),int(day!=''),day,f,
                             day-f if day!='' else ''))
    save('thirds','register third position month months_local local_days nominal_local excess step',out)
    save('transfer','register held_third position month donor_excess agree predicted_local observed_local '
         'predicted_minus_observed',hold)
    null=[]
    for b in range(3):
        eligible=[i for i,n in enumerate(SIZES[23*b:23*(b+1)],1) if n==6]
        assert len(eligible)==20
        for draw in (2,3):
            for i in range(1,24):
                before=sum(k<=i for k in eligible)
                # Conditional on count, locations exchangeable only in the reference experiment.
                x=[comb(before,j)*comb(20-before,draw-j) for j in range(draw+1)]
                assert sum(x)==comb(20,draw)
                null.append((b+1,i,MOONS[23*b+i-1],draw,before,comb(20,draw),*x,
                             *(['']*(4-len(x)))))
    save('location_null','third position month long_steps eligible_through_position total '
         'zero_before_or_at one_before_or_at two_before_or_at three_before_or_at',null)


if __name__=='__main__':
    audit()
    reconstruction()
    changes()
    repeated()
    print('Read 69 reported columns, kept tied minima and tested three thirds.')
