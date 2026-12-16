"""Bounded stochastic persona plans; all values are synthetic stress assumptions."""
COUNTS=((1,3),(2,6),(7,10),(3,7),(3,7),(3,9),(5,8),(0,3),(1,5),(8,11))

def plans_for(r,persona,seed,home):
    plans=[];actions=[]
    def phase(lo,hi,specs,close=False):
        if not specs:return
        start=1 if specs[0][2] is not None else 0
        for i in range(len(specs)-1,start,-1):
            j=r.integer(start,i);specs[i],specs[j]=specs[j],specs[i]
        gaps=[r.integer(3,8) for _ in range(len(specs)-1)]
        chosen=r.below(len(gaps)) if close and gaps else None
        if chosen is not None:gaps[chosen]=1
        slack=hi-lo-sum(s[1] for s in specs)-sum(gaps)
        if slack<0:raise ValueError('phase capacity')
        slots=[i for i in range(len(specs)+1) if chosen is None or i-1!=chosen]
        cuts=sorted(r.integer(0,slack) for _ in range(len(slots)-1))
        weights=[b-a for a,b in zip([0]+cuts,cuts+[slack])]
        extra=dict(zip(slots,weights));day=lo+extra.get(0,0)
        for i,(p,d,f) in enumerate(specs):
            plans.append(dict(id=f's-e{len(plans)}',start=day,days=d,place=p,force=f))
            day+=d
            if i<len(gaps):day+=gaps[i]+extra.get(i+1,0)
        assert day<=hi
    def draw(n,places,dlo,dhi):
        return [(places[r.below(len(places))],r.integer(dlo,dhi),None) for _ in range(n)]
    n=r.integer(*COUNTS[persona]);eu=(2,3,4,5,11)
    if persona==0:
        phase(5,361,[(2,2,4 if (seed//10)%2==0 else 5)]+draw(n-1,(4,5,11),2,5))
    elif persona==1:
        phase(5,361,draw(n,(2,4,5,11),2,8),r.chance(25))
    elif persona==2:
        phase(5,361,[(4,r.integer(5,12),None) for _ in range(4)]+[(2,r.integer(1,3),None) for _ in range(3)]+draw(n-7,(3,5,11),2,9),r.chance(30))
    elif persona==3:
        phase(5,361,[(9,r.integer(5,12),None),(10,r.integer(5,12),None)]+draw(n-2,(6,7,8,4,5),8,24))
    elif persona==4:
        home[40:190]=[11]*150;actions.append(dict(day=45,place=11,action='home'))
        a=r.integer(1,min(2,n-2));b=r.integer(1,n-a-1)
        phase(4,36,draw(a,(2,4,5),2,5))
        phase(46,184,draw(b,(2,4,5),2,10),r.chance(30))
        phase(196,361,draw(n-a-b,eu,2,10))
    elif persona==5:
        phase(5,361,draw(n,eu,2,14),r.chance(60))
    elif persona==6:
        home[180:]=[3]*(len(home)-180)
        actions.extend((dict(day=155,place=3,action='travel'),dict(day=220,place=3,action='revoke')))
        phase(5,150,[(3,r.integer(4,8),None) for _ in range(4)])
        phase(225,361,draw(n-4,(2,4,5,11),3,10),r.chance(25))
    elif persona==7:
        phase(5,361,draw(n,(2,4,5),2,10))
    elif persona==8:
        phase(5,361,draw(n,(4,5,6,7,8),5,16))
    else:
        phase(5,361,[(2,r.integer(1,3),None) for _ in range(4)]+[(4,r.integer(4,9),None) for _ in range(4)]+draw(n-8,(3,5,11),2,8),r.chance(30))
    return plans,actions
