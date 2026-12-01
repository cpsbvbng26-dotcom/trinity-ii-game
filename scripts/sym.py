# Symbolic P23(delta): vertices, facets (from exact enumeration at a rational delta0), incidence check.
import itertools, sys, sympy as sp
from fractions import Fraction as Fr
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from p23_facets import facets
d=sp.symbols('d',positive=True)
def labeled(dv):
    e=1-dv; L={'O':(0,0,0),'I':(1,1,1)}
    fam={'A':(e,1,1),'B':(dv,1,e),'C':(1-e*e,dv*e,dv),'D':(dv*dv+e,dv*dv+e/2,e/2)}
    for f,b in fam.items():
        for p in itertools.permutations(range(3)):
            L[f+''.join(map(str,p))]=tuple(b[p[k]] for k in range(3))
    return L
def canon(dv):
    L=labeled(dv); seen={}
    for k in sorted(L):
        seen.setdefault(tuple(L[k]),k)
    return {v:k for k,v in seen.items()}
d0=Fr(3,5)
L0=canon(d0)            # label -> point at d0 (23 distinct)
LS={k:tuple(sp.nsimplify(c) if not isinstance(c,sp.Basic) else c for c in v) for k,v in labeled(d).items() if k in L0}
F0=facets(list(L0.values()))
inv0={v:k for k,v in L0.items()}
FAC=[]
for (n,h),on in F0.items():
    labs=sorted(inv0[P] for P in on)
    # symbolic plane through three affinely independent on-facet vertices
    for A,B,C in itertools.combinations(labs,3):
        a,b,c=[sp.Matrix(LS[x]) for x in (A,B,C)]
        nn=(b-a).cross(c-a)
        nn=sp.simplify(nn)
        if any(sp.simplify(t.subs(d,sp.Rational(3,5)))!=0 for t in nn): break
    hh=sp.expand((nn.T*a)[0])
    # orient outward using d0
    if any((nn.T*sp.Matrix(LS[x]))[0].subs(d,sp.Rational(3,5))-hh.subs(d,sp.Rational(3,5))>0 for x in L0): nn=-nn; hh=-hh
    # normalise: first nonzero component (at d0) to +-1
    i=next(i for i in range(3) if nn[i].subs(d,sp.Rational(3,5))!=0)
    s=sp.factor(sp.Abs(nn[i]).subs(d,sp.Rational(3,5)))  # value only to detect sign
    sc=nn[i] if nn[i].subs(d,sp.Rational(3,5))>0 else -nn[i]
    nn=sp.simplify(nn/sc); hh=sp.simplify(hh/sc)
    FAC.append((labs,[sp.factor(t) for t in nn],sp.factor(hh),sc))
if __name__=='__main__':
    print(len(LS),'labelled vertices;',len(FAC),'facets')
    for labs,nn,hh,sc in FAC: print(labs, nn,'<=',hh,'   scale',sp.factor(sc))
