# Independent numerical check (not a proof): outer approximation of E(delta) in the sense of
# Judd-Yeltekin-Conklin, in cooperation coordinates, started from the feasible IR set, compared with
# the support function of P23(delta) in the same directions (facet normals of P23 and random ones).
import itertools, sys, os, numpy as np
from scipy.optimize import linprog
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from p23 import P23
Phi=np.array([[-1,1,1],[1,-1,1],[1,1,-1]],float)
A=[np.array(a,float) for a in itertools.product([0,1],repeat=3)]
def run(d,G,iters=300):
    eps=(1-d)/d
    K=np.array([[0,0,0],[1,1,0],[1,0,1],[0,1,1],[1,1,1]],float)
    c=np.array([max(g@k for k in K) for g in G])
    for it in range(iters):
        cn=np.full(len(G),-np.inf)
        for a in A:
            Aub=list(G)+[-Phi[i] for i in range(3) if a[i]==1]+[-np.eye(3)[i] for i in range(3)]
            bub=list(c)+[-eps for i in range(3) if a[i]==1]+[0,0,0]
            for l,g in enumerate(G):
                r=linprog(-g,A_ub=np.array(Aub),b_ub=np.array(bub),bounds=[(None,None)]*3,method='highs')
                if r.status==0: cn[l]=max(cn[l],(1-d)*g@a+d*(-r.fun))
        new=np.minimum(c,cn)
        if np.max(c-new)<1e-11: c=new; break
        c=new
    return c,it
for d in [float(x) for x in (sys.argv[1:] or ['0.52','0.55','0.62','0.69','0.7071','0.72','0.75','0.8'])]:
    V=P23(d)
    from scipy.spatial import ConvexHull
    H=ConvexHull(V).equations[:,:3]; H=np.unique(np.round(H/np.linalg.norm(H,axis=1)[:,None],9),axis=0)
    rng=np.random.default_rng(7)  # the same 40 random directions for every delta, whatever the order
    R=rng.normal(size=(40,3)); R/=np.linalg.norm(R,axis=1)[:,None]
    G=np.vstack([H,R])
    c,it=run(d,G)
    hP=np.array([max(g@v for v in V) for g in G])
    diff=c-hP
    # Differences below 1e-12 in absolute value are rounding noise and vary between CPUs; print them as 0.
    def show(x): return '0' if abs(x)<1e-12 else '%.2e'%x
    print('delta %.4f iterations %d directions %d: outer-approx support minus P23 support: min %s max %s'%(d,it,len(G),show(diff.min()),show(diff.max())),flush=True)
