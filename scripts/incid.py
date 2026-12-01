# Exact check: for every delta in the open interval (1/2, 1/sqrt2), the 24 planes are facets of P23(delta)
# and they are all its facets (closed-surface argument). Signs of rational functions are decided exactly.
import itertools, sys, sympy as sp
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sym import d, LS, FAC
lo=sp.sympify(sys.argv[1]) if len(sys.argv)>1 else sp.Rational(1,2)
hi=sp.sympify(sys.argv[2]) if len(sys.argv)>2 else 1/sp.sqrt(2)
def sign_on(expr,lo,hi):
    """Return +1/-1 if expr has constant strict sign on the open interval (lo,hi), 0 if identically 0, None otherwise."""
    expr=sp.cancel(sp.together(expr))
    if expr==0: return 0
    num,den=sp.fraction(expr)
    signs=set()
    for poly in (num,den):
        P=sp.Poly(poly,d)
        roots=[r for r in sp.real_roots(P) if lo<r<hi]
        if roots: return None
        mid=(lo+hi)/2
        signs.add(sp.sign(poly.subs(d,mid)))
    s=1
    for poly in (num,den): s*=sp.sign(poly.subs(d,(lo+hi)/2))
    return int(s)
ok=True
for labs,nn,hh,sc in FAC:
    for k,P in LS.items():
        val=sum(nn[i]*P[i] for i in range(3))-hh
        sg=sign_on(val,lo,hi)
        if k in labs:
            if sg!=0: ok=False; print('on-facet not identically 0',labs,k,sg)
        else:
            if sg!=-1: ok=False; print('off-facet not strictly negative',labs,k,sg)
print('every plane valid, incidences constant on the open interval (%s, %s):'%(lo,hi),ok)
# every labelled point lies on >=3 facets with independent normals -> it is a vertex (23 distinct vertices)
for k in LS:
    Ns=[sp.Matrix(nn) for labs,nn,hh,sc in FAC if k in labs]
    r=sp.Matrix.hstack(*Ns).subs(d,sp.Rational(3,5)).rank()
    # rank generically; check a 3x3 minor nonzero on the whole interval
    good=False
    for a,b,c in itertools.combinations(Ns,3):
        det=sp.Matrix.hstack(a,b,c).det()
        if sign_on(det,lo,hi) in (1,-1): good=True; break
    if not good: ok=False; print('not certified vertex',k)
print('all 23 points are vertices on the whole open interval:',ok)
# closed surface: for each facet F, the pairs it shares with other facets are its edges; need exactly |S_F| of them
bad=[]
for i,(labs,nn,hh,sc) in enumerate(FAC):
    pairs=set()
    for j,(labs2,_,_,_) in enumerate(FAC):
        if i==j: continue
        s=sorted(set(labs)&set(labs2))
        if len(s)>=3: bad.append(('two facets share 3 vertices',labs,labs2))
        if len(s)==2: pairs.add(tuple(s))
    if len(pairs)!=len(labs): bad.append((labs,len(pairs)))
    # each edge in exactly two facets
for i,(labs,_,_,_) in enumerate(FAC):
    for p in itertools.combinations(labs,2):
        c=sum(1 for (l2,_,_,_) in FAC if set(p)<=set(l2))
        if c not in (1,2): bad.append(('pair in',c,'facets',p))
print('closed-surface check (each facet polygon has all its edges shared with exactly one other listed facet):', not bad, bad[:5])
print('RESULT', ok and not bad)
