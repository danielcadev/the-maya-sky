"""Hold the three fitted Copán records fixed and test the neighboring texts."""
from collections import defaultdict
from functools import lru_cache
from itertools import accumulate, pairwise, product
from five_stelae import INPUT, SLOTS, WITNESS, lc, lunar, model, rows, save, signature, text
from five_calendar import calendars

OTHER={w['id']:w for w in rows('neighbors',INPUT)}
DATE={k:lc(w['lc']) for k,w in {**WITNESS,**OTHER}.items()}
AGE={k:int(w['age_trial']) for k,w in OTHER.items()}
C={'M':5,'N':1,'T':6,**{k:int(w['c_trial']) for k,w in OTHER.items()}}
LENGTH={'M':30,'N':30,'T':30,**{k:int(w['A_days']) for k,w in OTHER.items()}}
HEAD={'M':'c','N':'s','T':'c',**{k:w['variant'] for k,w in OTHER.items()}}
GROUPS={'Dresden':[b-a for a,b in pairwise([0,*SLOTS])],'V53':[6]*8+[5],'six':[6]}
ORDER=('M','N','T')
CONTROLS={'core':(), 'A':('A',), 'S12':('S12',), 'T1':('T1',),
          'T3':('T3',),'A_S12':('A','S12'),'A_T1':('A','T1'),
          'T1_T3':('T1','T3'),'earlier':('A','S12','T1'),
          'all':('A','S12','T1','T3')}


def readings(a=2,n=1,t1=10,t3=0):
    ages={**AGE,'M':a,'N':n,'T':11,'T1':t1,'T3':t3}
    y={k:DATE[k]-u-DATE['M']+a for k,u in ages.items()}
    slots={k:4+lunar(d) for k,d in y.items()}
    return y,slots,ages


@lru_cache(None)
def group(word,slot):
    cycles,x=divmod(slot,sum(word))
    for i,n in enumerate(word):
        if x<n:return cycles*len(word)+i,x+1
        x-=n
    raise ValueError(slot)


def rotate(word,i):
    return tuple(word[i:]+word[:i])


def variants():
    yield 'primary',*readings()
    yield 'A_minus1',*readings()
    yield 'A_plus1',*readings()
    yield 'M5',*readings(5)
    yield 'N0',*readings(n=0)
    yield 'N2',*readings(n=2)
    yield 'T1_5',*readings(t1=5)
    for a in range(30):
        yield 'T3_'+str(a),*readings(t3=a)


def boundary_tests():
    detail,summary,orders=[],[],[]
    for label,days,slot,age in variants():
        if label.startswith('A_'):
            shift=-1 if 'minus' in label else 1
            days['A']+=shift
            slot['A']=4+lunar(days['A'])
        for model_id,sizes in GROUPS.items():
            accepted=defaultdict(list)
            for idx in range(len(sizes)):
                word=rotate(sizes,idx)
                obs={k:group(word,x) for k,x in slot.items()}
                points={j for j in (0,6,12,17,18,23,65,70,71,76,88,94,106,194,211,241)
                        if group(word,j)[1]==1}
                valid={k for k in slot if obs[k][1]==C[k]}
                if not set(ORDER)<=valid:continue
                if label=='primary':
                    for key,(gi,pred) in obs.items():
                        detail.append((model_id,idx+1,key,age[key],days[key],slot[key]-4,slot[key]-C[key]+1,
                                       gi,pred,C[key],int(key in valid),signature(points)))
                    for order in ('lcs','lsc'):
                        pred={k:order[(order.index(HEAD['M'])+obs[k][0])%3] for k in slot}
                        orders.append((model_id,idx+1,order,*(obs[k][0] for k in ('N','T','A')),
                                      *(pred[k] for k in ('N','T','A','S12','T1')),
                                      int(pred['N']=='s'),int(pred['N']=='s' and pred['T']=='c'),
                                      int(pred['N']=='s' and pred['T']=='s'),
                                      int('A' in valid and pred['N']==pred['A']=='s' and pred['T']=='c')))
                for test,extra in CONTROLS.items():
                    if set(extra)<=valid:accepted[test].append((idx+1,points))
            for test,phases in [(t,accepted[t]) for t in CONTROLS]:
                if label.startswith('T3_') and 'T3' not in test and test!='all': continue
                summary.append((label,model_id,test,len(sizes),len(phases),int(any(i==1 for i,_ in phases)),
                                *(sum(j in pts for i,pts in phases) for j in (23,70,71,106,194,241)),
                                signature(i for i,pts in phases)))
    save('neighbor_ordinals','model phase record age days moons required_start actual_group '
         'predictedC C agrees selected_boundaries',detail)
    save('neighbor_counts','scenario model extra tested matches first_phase at23 at70 at71 '
         'at106 at194 at241 phases',summary)
    save('neighbor_variants','model phase order groupN groupT groupA N T A S12 T1 '
         'fitsN fitsN_Tc fitsN_Ts fitsN_Tc_AincludingC',orders)


def explicit():
    detail=[]
    blocks=model()['V53']
    for phase,completed in product((4,5,6,7),(0,1)):
        ordered=rotate(blocks,phase-1)
        word=tuple(map(len,ordered))
        lengths=sum(ordered,[])
        times=list(accumulate(lengths,initial=0))
        def start(ix):
            q,r=divmod(ix,53)
            return 1565*q+times[r]
        for label,d,slots,age in variants():
            if label.startswith('A_'):
                d['A']+=-1 if 'minus' in label else 1
                slots['A']=4+lunar(d['A'])
            for k,u in slots.items():
                if label not in ('primary','M5'):
                    changed=label.split('_')[0] if '_' in label else label[0]
                    if k!=changed:continue
                offset=start(u+completed)-start(4+completed)
                predicted=group(word,u)[1]
                length=lengths[(u+completed)%53]
                # Also look up the current model month on the actual civil date without fixing a trial age.
                total=d[k]+age[k]+start(4+completed)
                q,left=divmod(total,1565)
                s=max(i for i,t in enumerate(times) if t<=left)
                actual=q*53+s
                detail.append((phase,'completed' if completed else 'ordinal',label,k,age[k],u-4,d[k],offset,
                               offset-d[k],predicted,C[k],int(predicted==C[k]),length,LENGTH[k],
                               int(length==LENGTH[k]),left-times[s],group(word,actual-completed)[1],lengths[s]))
    save('neighbor_53','phase convention scenario record age moons target_days modeled_days error '
         'predictedC C c_fit predictedA A a_fit civil_age civil_C civil_A',detail)


def continuations():
    # Independent per-group 29/30 choices can realize an observed day iff compatible
    # partial sums exist. Within a group the same month order must serve all records.
    @lru_cache(None)
    def possible(n,days,constraints):
        return any(sum(word)==days and all(sum(word[:i])==d and (not need or word[i]==need)
                                          for i,d,need in constraints)
                   for word in product((29,30),repeat=n))
    all_rows=[]
    for calendar,days in calendars().items():
        heights=[days[b]-days[a] for a,b in pairwise([0,*SLOTS])]
        for shift in (0,1):
            rel,slot,_=readings()
            for test,extra in CONTROLS.items():
                for want in (0,1):
                    ordinals,states=[],defaultdict(list)
                    for ph in range(69):
                        word=rotate(GROUPS['Dresden'],ph)
                        durations=rotate(heights,ph)
                        keys=ORDER+extra
                        if any(group(word,slot[k])[1]!=C[k] for k in keys): continue
                        ordinals.append(ph+1)
                        start=list(accumulate(durations,initial=0))
                        valid=[]
                        for t in range(29*(4+shift),30*(4+shift)+1):
                            todo=defaultdict(list)
                            for k in keys:
                                g,i=group(word,slot[k]+shift)
                                q,f=divmod(g,len(word))
                                target=rel[k]+t-q*start[-1]-start[f]
                                todo[f].append((i-1,target,want*LENGTH[k]))
                            if all(possible(word[g],durations[g],tuple(obs)) for g,obs in todo.items()):
                                valid.append(t)
                        if valid:states[ph+1]=valid
                    all_rows.append((calendar,'completed' if shift else 'ordinal',test,want,len(ordinals),
                                     len(states),int(1 in states),signature(states),
                                     text(f'{ph}/{u}' for ph in states for u in states[ph])))
    save('neighbor_days','clock convention extra enforce_A C_phases day_phases first phases '
         'phase_and_days_before_M',all_rows)


if __name__=='__main__':
    boundary_tests()
    explicit()
    continuations()
    print('Tested preceding inscriptions and retrospective panels against fixed lunar groups.')
