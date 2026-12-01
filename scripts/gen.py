# For each vertex x of P23(delta) and each pure profile a, the set of delta in [1/2,1) at which
# y=(x-(1-delta)a)/delta lies in P23(delta) (24 facet inequalities, cube) and satisfies every cooperator's IC.
import sys, itertools, sympy as sp
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sym import d, LS, FAC
LO,HI=sp.Rational(1,2),sp.Integer(1)
eps=(1-d)/d; Phi=[[-1,1,1],[1,-1,1],[1,1,-1]]
def region(conds):
    """Exact set of delta in (LO,HI) where all conds >= 0, as list of open cells (x,y) whose midpoints satisfy."""
    pts={LO,HI}
    for e in conds:
        e=sp.cancel(sp.together(e))
        if e.is_number: 
            if e<0: return []
            continue
        num,den=sp.fraction(e)
        for P in (num,den):
            if P.free_symbols: pts|={r for r in sp.real_roots(sp.Poly(P,d)) if LO<r<HI}
    pts=sorted(pts,key=float)
    return [(x,y) for x,y in zip(pts,pts[1:]) if all(sp.cancel(sp.together(e)).subs(d,(x+y)/2)>=0 for e in conds)]
res={}
for lab,x in LS.items():
    cells=[]
    for a in itertools.product([0,1],repeat=3):
        y=[sp.cancel((x[i]-(1-d)*a[i])/d) for i in range(3)]
        conds=[hh-sum(nn[i]*y[i] for i in range(3)) for labs,nn,hh,sc in FAC]+[y[i] for i in range(3)]+[1-y[i] for i in range(3)]
        conds+=[sum(Phi[i][t]*y[t] for t in range(3))-eps for i in range(3) if a[i]==1]
        for c in region(conds): cells.append((''.join('DC'[t] for t in a),float(c[0]),float(c[1])))
        # isolated points: every critical point in (1/sqrt2,1) is tested exactly as well
        for e in conds:
            e=sp.cancel(sp.together(e))
            if e.is_number: continue
            for P in sp.fraction(e):
                if not P.free_symbols: continue
                for r in sp.real_roots(sp.Poly(P,d)):
                    if 1/sp.sqrt(2)<r<1 and all(sp.cancel(sp.together(g)).subs(d,r)>=0 for g in conds if sp.fraction(sp.cancel(sp.together(g)))[1].subs(d,r)!=0):
                        cells.append((''.join('DC'[t] for t in a),'point',float(r)))
    res[lab]=cells
    print(lab,[ (p,round(u,6),round(v,6)) for p,u,v in cells])
