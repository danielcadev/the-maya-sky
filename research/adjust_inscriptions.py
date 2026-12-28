"""Published lunar ages. Keep conflicting readings visible and cities separate."""
from collections import Counter,defaultdict
from itertools import combinations,product
from math import comb,prod
from adjust_data import load,save,text,lc,lunations

VM=load('correction/inscriptions')
TP=load('correction/teeple')
assert [int(r['vm_id']) for r in VM]==list(range(1,131))
assert [int(r['no']) for r in TP]==list(range(1,113))
INTEREST=(5,6,12,18,23,35,41,47,53,59,61,65,76,82,88,100,135,223,358,405)


def age(r):
    raw=r.get('age_code','')
    if raw:return int(raw.rstrip('ED'))+20*('E' in raw)
    return int(r['age'])


def selected(kind):
    if kind=='T':
        return [r for r in TP if r['age'].isdigit()]
    if kind=='V_all':
        return [r for r in VM if r['age_code']]
    if kind=='V_numeric':
        return [r for r in VM if r['status'] in ('numeric','reused','gloss','flagged','alt11')]
    if kind=='V_new':
        return [r for r in VM if r['status']=='numeric']
    raise ValueError(kind)


def group(kind):
    cases=defaultdict(list)
    for r in selected(kind):
        d=lc(r['long_count'])
        cases[r['site'],d,age(r)].append(int(r.get('vm_id') or r['no']))
    return [(s,d,a,text(keys)) for (s,d,a),keys in sorted(cases.items(),key=lambda u:(u[0][1],u[0][0],u[0][2]))]


def ratio(d,n,x,y):
    return int(d in {x*n//y,-(-x*n//y)})


def screen():
    pairs,summary,counts,samedate=[],[],[],[]
    for kind in ['V_new','V_numeric','V_all','T']:
        a=group(kind)
        cnt=Counter()
        for (s,t,ag,i),(u,w,bg,j) in combinations(a,2):
            same=s==u
            if w==t:
                samedate.append((kind,i,j,s,u,t,ag,bg,bg-ag,int(same)))
                continue
            d=w-t+ag-bg
            n=lunations(d)
            if n<1:continue
            near=d-n*29.53059
            cnt[same,'all']+=1
            cnt[same,n]+=1
            cnt[same,n,d]+=1
            vals=[]
            for name,x,y in [('alternate',59,2),('49',1447,49),('81',2392,81),('53',1565,53)]:
                v=ratio(d,n,x,y)
                vals.append(v)
                cnt[same,name]+=v
                cnt[same,name,'within1']+=int(any(ratio(d+c,n,x,y) for c in (-1,0,1)))
            if same or n in INTEREST:
                pairs.append((kind,i,j,s,u,int(same),w-t,ag,bg,n,d,round(near,5),
                              d-1,d+1,*vals))
        for same in (True,False):
            for n in INTEREST:
                hist=[f'{d}x{count}' for key,count in sorted(
                    ((key,c) for key,c in cnt.items() if len(key)==3 and key[:2]==(same,n)),
                    key=lambda x:x[0][-1]) for d in [key[-1]]]
                counts.append((kind,int(same),n,cnt[same,n],text(hist)))
            summary.append((kind,len(selected(kind)),len(a),len({r[0] for r in a}),int(same),cnt[same,'all'],
                            *(cnt[same,name] for name in ('alternate','49','81','53')),
                            *(cnt[same,name,'within1'] for name in ('alternate','49','81','53'))))
    save('age_pairs','sample left right site1 site2 same_site elapsed_days age1 age2 estimated_moons '
         'implied_days d_minus_mean net_minus_1 net_plus_1 alternating ratio49 ratio81 ratio53',pairs)
    save('age_summary','sample records unique_site_date_age sites same_site pairs alternating ratio49 '
         'ratio81 ratio53 alt_pm1 r49_pm1 r81_pm1 r53_pm1',summary)
    save('age_targets','sample same_site estimated_moons pairs day_counts',counts)
    save('same_date','sample left right site1 site2 lc_days age1 age2 difference same_site',samedate)


def record(n):
    r=VM[n-1]
    return lc(r['long_count']),age(r)


def copan():
    # The starting months of the four readings are 0, 5, 7 and 9 with these trial ages.
    # Testing C5 at Stela 10 in addition to C6 makes the distinction between a
    # rolling interval and a complete group especially important.
    acc=[]
    for a,b,c,e in product((9,10,11),(22,23,24),(3,4,5),(4,5,6)):
        u,v,w,z=[record(i)[0]-k for i,k in zip([34,31,32,36],(a,b,c,e))]
        assert list(map(lunations,(v-u,w-u,z-u)))==[5,7,9]
        for length in (29,30):
            # From the start of 3E's moon to 10's, then 10 to 19, then 19 to 13.
            parts=(v-u,w-v,z-w)
            # Fix A9 at 10 and 19, A9 at 13 is a future endpoint.
            after=[q-l-29*(n-1) for n,l,q in zip((5,2,2),(length,29,29),parts)]
            count=prod(comb(i,j) if 0<=j<=i else 0 for i,j in zip((4,1,1),after))
            acc.append((a,b,c,e,length,sum(x!=y for x,y in zip(
                (a,b,c,e,length),(10,23,4,5,30))),*parts,w-u,w-u-length,count))
    save('copan_652','age_3e age_10 age_19 age_13 length_3e changes span5 next2 last2 span7 '
         'six_after_3e monthly_words',acc)
    # Enumerate the relative boundaries for every permissible group length.
    # C0 is not an ordinal in this test. Leave Stela 19's position open.
    controls=[]
    for c0,c5,c9 in product(range(1,7),repeat=3):
        accepted=[]
        for sizes in product((5,6),repeat=3):
            starts=[1-c0,1-c0+sizes[0],1-c0+sum(sizes[:2])]
            state={m:(j,m-x+1) for j,(x,n) in enumerate(zip(starts,sizes)) for m in range(x,x+n)}
            if 9 not in state or state[0]!=(0,c0) or (state[5][1],state[9][1])!=(c5,c9):continue
            j=state[9][0]+1
            val=(text(starts[:j]),text(sizes[:j]),state[7][1],int(1 in starts and 7 in starts))
            if val not in accepted:accepted.append(val)
        if not accepted:controls.append((c0,c5,c9,0,'','','',''))
        for seq,lens,c7,six in accepted:controls.append((c0,c5,c9,1,seq,lens,c7,six))
    save('copan_ordinals','C_3e C_10 C_13 feasible group_starts group_lengths inferred_C_19 '
         'one_to_seven_is_a_group',controls)


def options(n,length=None):
    for d in ([148] if n==5 else [177,178]):
        for k in (29,30) if length is None else (length,):
            tail=[0] if n==5 else [29,30]
            for h in tail:
                pref=d-k-h
                j=pref-4*29
                if not 0<=j<=4:continue
                yield d,pref,comb(4,j),(30,)*j+(29,)*(4-j)+(k,)+((h,) if h else ())


def yaxchilan():
    # The 12, 6 and 18 month spans are derived from THREE dates.
    # A first and last partial group are necessary because these are C5 months.
    a,b,c=[record(n) for n in (66,67,70)]
    elapsed=(b[0]-a[0],c[0]-b[0])
    rows,summary=[],[]
    for age0,age12,age18 in product(*(range(h-1,h+2) for _,h in (a,b,c))):
        t=elapsed[0]+age0-age12
        u=elapsed[1]+age12-age18
        if sum(x!=y[1] for x,y in zip((age0,age12,age18),(a,b,c)))>1:continue
        for st,alt,last in product((29,30),(30,29),(6,5)):
            ways=Counter()
            example={}
            for x,y,z,v in product(options(6,30),options(6),options(6,st),options(last,alt)):
                if x[0]-x[1]+y[0]+z[1]!=t or z[0]-z[1]+v[1]!=u:continue
                blocks=(x,y,z,v)
                word=tuple(d for d,_,_,_ in blocks)
                ways[word]+=prod(h[2] for h in blocks)
                example[word]=sum((h[3] for h in blocks),())
            cond=(age0,age12,age18,st,alt,last,t,u)
            for word,n in sorted(ways.items()):
                rows.append((*cond,text(word),n,text(example[word])))
            summary.append((*cond,len(ways),sum(ways.values()),sum(n for k,n in ways.items() if 178 not in k),
                            text(i+1 for i in range(4) if ways and all(k[i]==178 for k in ways))))
    hdr='age_9 age_11 age_3 length_11 length_3 final_size span12 span6 '
    save('yaxchilan',hdr+'group_vectors monthly_words no_full_178 forced_long_groups',summary)
    save('yaxchilan_words',hdr+'group_days monthly_words witness',rows)


if __name__=='__main__':
    screen()
    copan()
    yaxchilan()
    print('Compared independent sites, repeated readings and the local lunar constraints.')
