# At delta=1/2 (where P23 degenerates to 14 vertices) and at delta=1/sqrt2: the 24 inequalities cut out exactly P23(delta).
import itertools, sys, sympy as sp
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sym import d, LS, FAC
for dv in (sp.Rational(1,2),1/sp.sqrt(2)):
    H=[([sp.nsimplify(t.subs(d,dv)) for t in nn],sp.nsimplify(hh.subs(d,dv))) for labs,nn,hh,sc in FAC]
    V={tuple(sp.nsimplify(c.subs(d,dv)) if isinstance(c,sp.Basic) else sp.nsimplify(c) for c in P) for P in LS.values()}
    # all P23 vertices satisfy all inequalities
    ok1=all(sp.simplify(sum(n[i]*P[i] for i in range(3))-h)<=0 for n,h in H for P in V)
    # every vertex of Q = {x: H} is one of the listed points
    extra=[]
    for (n1,h1),(n2,h2),(n3,h3) in itertools.combinations(H,3):
        M=sp.Matrix([n1,n2,n3])
        if sp.simplify(M.det())==0: continue
        x=M.solve(sp.Matrix([h1,h2,h3])); x=tuple(sp.nsimplify(sp.simplify(t)) for t in x)
        if all(sp.simplify(sum(n[i]*x[i] for i in range(3))-h)<=0 for n,h in H):
            if not any(all(sp.simplify(x[i]-P[i])==0 for i in range(3)) for P in V): extra.append(x)
    print('delta',dv,': P23 inside Q:',ok1,'; vertices of Q not among the listed points:',extra[:3], '-> Q = P23:', ok1 and not extra)
