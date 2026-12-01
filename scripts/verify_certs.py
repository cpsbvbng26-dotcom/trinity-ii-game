# Independent exact verifier for scripts/certs.json: rebuilds constraints, checks dual feasibility identically in d,
# recomputes gap and row sum, and decides the sign conditions on [LO,HI] exactly.
import json, sys, itertools, sympy as sp
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sym import d, FAC
# constraints rebuilt here by name, without cert.py: ('F',j) facet j, ('lo',i) y_i>=0, ('ic',i) phi_i(y)>=eps
PHI=[[-1,1,1],[1,-1,1],[1,1,-1]]
def row(name):
    kind,i=eval(name)
    if kind=='F': return list(FAC[i][1]),FAC[i][2]
    if kind=='lo': return [-1 if t==i else 0 for t in range(3)],sp.Integer(0)
    if kind=='ic': return [-t for t in PHI[i]],-(1-d)/d
# the twelve facets not of the elementary kinds (IR, x_i<=1, x_j-x_i<=delta)
def elementary(n,h):
    n=[sp.simplify(t) for t in n]
    ir=h==0 and any(all(sp.simplify(n[t]+PHI[i][t])==0 for t in range(3)) for i in range(3))
    cube=sp.simplify(h-1)==0 and sorted(n,key=str)==sorted([0,0,1],key=str)
    diff=sp.simplify(h-d)==0 and sorted(n,key=str)==sorted([-1,0,1],key=str)
    return ir or cube or diff
U=[j for j,f in enumerate(FAC) if not elementary(f[1],f[2])]
assert len(U)==12
LO=sp.sympify(sys.argv[1]) if len(sys.argv)>1 else sp.Rational(1,2)
HI=sp.sympify(sys.argv[2]) if len(sys.argv)>2 else 1/sp.sqrt(2)
OPEN=(HI==1)  # right end excluded when HI=1: the interval is [LO,1)
def nonneg_on(expr):
    e=sp.cancel(sp.together(sp.sympify(expr,locals={'d':d})))
    if e.is_number: return e>=0
    num,den=sp.fraction(e)
    if den.free_symbols and any(LO<=r and (r<HI if OPEN else r<=HI) for r in sp.real_roots(sp.Poly(den,d))): return False
    pts=sorted({LO,HI}|{r for P in (num,den) if P.free_symbols for r in sp.real_roots(sp.Poly(P,d)) if LO<r<HI},key=float)
    return all(e.subs(d,(x+y)/2)>=0 for x,y in zip(pts,pts[1:]))
C=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'certs.json'))); bad=[]
for key,certs in C.items():
    fl,prof=key.split('|'); k=[i for i,f in enumerate(FAC) if '-'.join(f[0])==fl][0]
    a=tuple(1 if ch=='C' else 0 for ch in prof)
    cert=certs[0]; R=[row(n) for n in cert['names']]
    assert all(eval(n)[0]!='ic' or a[eval(n)[1]]==1 for n in cert['names'])  # IC only for cooperators
    mu=[sp.sympify(m,locals={'d':d}) for m in cert['mu']]
    lam=FAC[k][1]; hk=FAC[k][2]
    feas=all(sp.simplify(sum(mu[s]*R[s][0][t] for s in range(len(R)))-lam[t])==0 for t in range(3))
    gap=hk-(1-d)*sum(lam[t]*a[t] for t in range(3))-d*sum(mu[s]*R[s][1] for s in range(len(R)))
    rs=sum(mu[s] for s,n in enumerate(cert['names']) if eval(n)[0]=='F' and eval(n)[1] in U)
    ok=feas and all(nonneg_on(m) for m in mu) and nonneg_on(gap) and nonneg_on(1-rs)
    if not ok: bad.append(key)
print((('interval [%s, %s)' if OPEN else 'interval [%s, %s]')+': %d certificates, failing: %d')%(LO,HI,len(C),len(bad)), bad[:12])
