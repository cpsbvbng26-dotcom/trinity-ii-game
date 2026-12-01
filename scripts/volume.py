# Exact volume of P23(delta) (cooperation coordinates) as a function of delta on (1/2,1), from the facet list.
import sys, numpy as np, sympy as sp
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sym import d, LS, FAC
from p23 import P23
from scipy.spatial import ConvexHull
d0=0.6
num=lambda P: np.array([float(sp.sympify(c).subs(d,d0)) for c in P])
c=[sum(sp.sympify(P[i]) for P in LS.values())/len(LS) for i in range(3)]
vol=0
for labs,nn,hh,sc in FAC:
    pts=[num(LS[k]) for k in labs]; cen=sum(pts)/len(pts); n=np.array([float(sp.sympify(t).subs(d,d0)) for t in nn])
    u=pts[0]-cen; u/=np.linalg.norm(u); w=np.cross(n,u)
    order=sorted(range(len(labs)),key=lambda i: np.arctan2((pts[i]-cen)@w,(pts[i]-cen)@u))
    L=[labs[i] for i in order]
    for i in range(1,len(L)-1):
        M=sp.Matrix([[sp.sympify(LS[L[0]][t])-c[t] for t in range(3)],[sp.sympify(LS[L[i]][t])-c[t] for t in range(3)],[sp.sympify(LS[L[i+1]][t])-c[t] for t in range(3)]])
        vol+=M.det()/6
vol=sp.factor(sp.simplify(vol))
print('vol P23(delta) =',vol)
for dv in [0.51,0.6,0.7071,0.75,0.9]:
    print(dv, float(vol.subs(d,dv)), ConvexHull(P23(dv)).volume)
