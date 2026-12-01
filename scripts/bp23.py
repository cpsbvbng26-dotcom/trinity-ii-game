# Numerical exploration: W1 = B(P23(delta)). Since E <= P23 for delta in [1/2,1) (Theorem A), E <= B^n(P23) for all n.
# If B(W1) contains W1 then E = W1.
import itertools, numpy as np, sys
from scipy.spatial import ConvexHull
from scipy.optimize import linprog
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from p23 import P23
Phi=np.array([[-1,1,1],[1,-1,1],[1,1,-1]],float)
def hrep(V):
    h=ConvexHull(V); return h.equations  # a.x + b <= 0
def B(V,d):
    eps=(1-d)/d; H=hrep(V); pts=[]
    for a in itertools.product([0,1],repeat=3):
        a=np.array(a,float)
        # polytope W ∩ IC_a: vertices via enumerating triples of constraints
        A=[*H[:,:3]]; b=[*(-H[:,3])]
        for i in range(3):
            if a[i]==1: A.append(-Phi[i]); b.append(-eps)
        A=np.array(A); b=np.array(b)
        for I in itertools.combinations(range(len(A)),3):
            M=A[list(I)]
            if abs(np.linalg.det(M))<1e-12: continue
            y=np.linalg.solve(M,b[list(I)])
            if np.all(A@y<=b+1e-10): pts.append((1-d)*a+d*y)
    P=np.array(pts); h=ConvexHull(P); return P[h.vertices]
if __name__=="__main__":
  for d in [0.71,0.72,0.75,0.8]:
     V=P23(d); W1=B(V,d); W2=B(W1,d); W3=B(W2,d)
     def vol(X): return ConvexHull(X).volume
     # is W1 inside B(W1)? check W1 vertices against hull of W2
     H2=hrep(W2); inside=np.all(W1@H2[:,:3].T+H2[:,3]<=1e-9)
     # The vertex counts of B^2 and B^3 are not printed: near-coplanar vertices make them differ from one CPU to
     # another (40 or 41 at delta 0.71 in CI), and the text cites only |B(P23)| and the volumes.
     print('delta',d,'|P23|',len(V),'vol',round(vol(V),8),'|B(P23)|',len(W1),'vol',round(vol(W1),8),'B^2 vol',round(vol(W2),8),'B^3 vol',round(vol(W3),8),' B(P23) self-generating:',inside)
