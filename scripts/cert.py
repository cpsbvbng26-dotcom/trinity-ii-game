# Parametric maximality certificates for E(delta)=P23(delta) on [1/2, 1/sqrt2].
import itertools, sys, json, numpy as np, sympy as sp
from scipy.optimize import linprog
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sym import d, LS, FAC
lo,hi=sp.Rational(1,2),1/sp.sqrt(2)
eps=(1-d)/d
Phi=[[-1,1,1],[1,-1,1],[1,1,-1]]
def known(nn,hh):
    v=[sp.simplify(t) for t in nn]; h=sp.simplify(hh)
    isIR=any(all(sp.simplify(v[t]+Phi[i][t])==0 for t in range(3)) for i in range(3)) and h==0
    iscube=sorted(v,key=str)==sorted([0,0,1],key=str) and all(t in (0,1) for t in v) and h==1
    isdiff=all(t in (0,1,-1) for t in v) and sorted(v)==[-1,0,1] and sp.simplify(h-d)==0
    return isIR or iscube or isdiff
KN=[known(nn,hh) for labs,nn,hh,sc in FAC]
U=[j for j in range(len(FAC)) if not KN[j]]
assert len(U)==12, len(U)
def constraints(a):
    C=[(list(nn),hh,('F',j)) for j,(labs,nn,hh,sc) in enumerate(FAC)]
    C+=[([-1 if t==i else 0 for t in range(3)],sp.Integer(0),('lo',i)) for i in range(3)]
    C+=[([-t for t in Phi[i]],-eps,('ic',i)) for i in range(3) if a[i]==1]
    return C
def numcert(k,a,dv):
    C=constraints(a); lam=FAC[k][1]; hk=FAC[k][2]
    f=lambda e: float(sp.sympify(e).subs(d,dv)) if isinstance(e,sp.Basic) else float(e)
    A=np.array([[f(t) for t in c[0]] for c in C]); b=np.array([f(c[1]) for c in C]); l=np.array([f(t) for t in lam])
    cost=np.array([1.0 if (c[2][0]=='F' and c[2][1] in U) else 0.0 for c in C])
    rhs=f(hk)-(1-dv)*float(l@np.array(a))
    r=linprog(cost,A_eq=A.T,b_eq=l,A_ub=[dv*b],b_ub=[rhs],bounds=[(0,None)]*len(C),method='highs')
    if r.status!=0: return None
    return [i for i in range(len(C)) if r.x[i]>1e-9], r.fun
def symcert(k,a,S):
    C=constraints(a); lam=FAC[k][1]; hk=FAC[k][2]
    mus=sp.symbols('m0:%d'%len(S))
    eqs=[sum(mus[s]*C[S[s]][0][t] for s in range(len(S)))-lam[t] for t in range(3)]
    gap=hk-(1-d)*sum(lam[t]*a[t] for t in range(3))-d*sum(mus[s]*C[S[s]][1] for s in range(len(S)))
    sol=sp.solve(eqs,mus,dict=True)
    if not sol: return None
    sol=sol[0]
    free=[m for m in mus if m not in sol]
    if free:
        if len(free)==1:
            # make the bound tight
            fs=sp.solve(gap.subs(sol),free[0])
            if not fs: return None
            sol={m:sp.simplify(v.subs(free[0],fs[0])) for m,v in sol.items()}; sol[free[0]]=fs[0]
        else: return None
    mu={S[s]:sp.cancel(sol[mus[s]]) for s in range(len(S))}
    g=sp.cancel(gap.subs({mus[s]:mu[S[s]] for s in range(len(S))}))
    rs=sp.cancel(sum(v for c,v in mu.items() if C[c][2][0]=='F' and C[c][2][1] in U))
    return mu,g,rs,[C[c][2] for c in S]
def crit(expr):
    num,den=sp.fraction(sp.cancel(sp.together(expr)))
    pts=[]
    for P in (num,den):
        if P.free_symbols:
            pts+= [r for r in sp.real_roots(sp.Poly(P,d)) if lo<r<hi]
    dz=[r for r in sp.real_roots(sp.Poly(den,d))] if den.free_symbols else []
    return pts,[r for r in dz if lo<=r<=hi]
def valid_cells(conds):
    """conds: list of expressions required >=0. Returns list of closed cells [x,y] (sympy numbers) on which all hold."""
    pts={lo,hi}; poles=[]
    for e in conds:
        p,z=crit(e); pts|=set(p); poles+=z
    pts=sorted(pts,key=lambda x: float(x))
    cells=[]
    for x,y in zip(pts,pts[1:]):
        if any(x<=z<=y for z in poles): continue
        mid=(x+y)/2
        if all(sp.nsimplify(e).subs(d,mid)>=0 if False else (sp.cancel(e).subs(d,mid)>=0) for e in conds):
            cells.append((x,y))
    return cells
if __name__=='__main__':
    out={}; allok=True
    samples=[sp.Rational(1,2)+sp.Rational(i,40)*(sp.Rational(7071,10000)-sp.Rational(1,2)) for i in range(1,41)]
    for k in U:
        for a in itertools.product([0,1],repeat=3):
            cover=[]; certs=[]
            todo=list(samples)
            for dv in todo:
                if any(x<=dv<=y for x,y in cover): continue
                nc=numcert(k,a,dv)
                if nc is None or nc[1]>1+1e-9: print('no numeric certificate',FAC[k][0],a,float(dv),nc); allok=False; continue
                sc=symcert(k,a,nc[0])
                if sc is None: print('symbolic solve failed',FAC[k][0],a,float(dv)); allok=False; continue
                mu,g,rs,names=sc
                conds=list(mu.values())+[g,1-rs]
                cells=valid_cells(conds)
                cov=[c for c in cells if c[0]<=dv<=c[1]]
                if not cov: print('certificate not valid at its own sample',FAC[k][0],a,float(dv)); allok=False; continue
                cover+=cells; certs.append({'names':[str(n) for n in names],'mu':[str(v) for v in mu.values()],'gap':str(g),'rowsum':str(rs),'cells':[[str(x),str(y)] for x,y in cells]})
            # coverage of [lo,hi]
            cs=sorted(cover,key=lambda c: float(c[0])); reach=lo; ok=True
            for x,y in cs:
                if float(x)>float(reach)+0 and not (x<=reach): ok=False; break
                if float(y)>float(reach): reach=y
            ok=ok and sp.simplify(reach-hi)>=0
            if not ok: allok=False; print('NOT COVERED',FAC[k][0],a,[(float(x),float(y)) for x,y in cs])
            out['%s|%s'%('-'.join(FAC[k][0]),''.join('DC'[t] for t in a))]=certs
        print('facet done',FAC[k][0],flush=True)
    json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'certs_search.json'),'w'),indent=1)
    print('ALL COVERED:',allok)
