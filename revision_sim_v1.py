# -*- coding: utf-8 -*-
"""Revised simulation experiments for Reviewer response.
Abstract series-string model with 16 cells, binary connect/bypass actions.
Q-learning uses a difference reward so local credit matches global power.
"""
import numpy as np, json
from collections import defaultdict

N=16; P_STC=5.0; G_STC=1000.0; PTH=3.0; MIN_ACTIVE=8

def G_to_P(G): return P_STC*np.asarray(G)/G_STC

def power_series(active, P, eta):
    active=list(active)
    if len(active)==0: return 0.0
    return len(active)*min(P[i] for i in active)*eta

# ---------------- Q agents ----------------
def sbin(x):
    # 6 bins for 0..5 W
    x=float(np.clip(x,0,5))
    if x<0.5: return 0
    return int(min(5, np.floor(x)+1e-9))

def get_states(P, neighbors):
    nbbin={}
    for i in range(N):
        js=neighbors[i]
        nbbin[i]=sbin(np.mean([P[j] for j in js]))
    return {i:(sbin(P[i]),nbbin[i]) for i in range(N)}

def fit_q(seed, episodes=160, steps=14, eta=0.95, consensus=True, eps_start=0.4, eps_end=0.03, eps_decay=0.9992, lr=0.1, gamma=0.1, alpha_sw=0.1, reward_mode='team', warm_start=True):
    rng=np.random.default_rng(seed)
    Q={i:np.zeros((6,6,2)) for i in range(N)}
    if warm_start:
        # weak local prior: connect when own power >= threshold, bypass when clearly weak
        for i in range(N):
            Q[i][:,:,0]=1.0; Q[i][:,:,1]=0.0
            Q[i][:4,:,0]=0.0; Q[i][:4,:,1]=1.0
    eps=eps_start
    # grid neighbors
    neighbors={i:[] for i in range(N)}
    for i in range(N):
        r,c=divmod(i,4)
        for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
            rr,cc=r+dr,c+dc
            if 0<=rr<4 and 0<=cc<4:
                neighbors[i].append(rr*4+cc)
    for ep in range(episodes):
        typ=rng.integers(0,4)
        if typ==0: # single cell
            G=np.full(N,G_STC); G[rng.integers(N)]=rng.uniform(250,700)
        elif typ==1: # clustered random fraction
            G=np.full(N,G_STC); k=rng.integers(1,13); idx=rng.choice(N,k,replace=False); G[idx]=rng.uniform(250,700,k)
        elif typ==2: # uniform low
            G=np.full(N,rng.uniform(450,900))
        else: # gradient
            base=np.linspace(rng.uniform(300,600),1000,N); rng.shuffle(base); G=base*rng.uniform(0.9,1.05,N)
        P=G_to_P(G); states=get_states(P,neighbors)
        health=np.ones(N,dtype=bool)
        # random link outages 0%
        for stp in range(steps):
            proposals=np.zeros(N,dtype=int) # 0 connect,1 bypass
            for i in range(N):
                q=Q[i][states[i][0],states[i][1]]
                if rng.random()<eps: a=rng.integers(2)
                else: a=int(np.argmax(q))
                proposals[i]=a
            active={i for i in range(N) if proposals[i]==0 and health[i]}
            effective={i:0 for i in range(N)}
            for i in active: effective[i]=0
            for i in range(N):
                if i not in active: effective[i]=1
            if consensus:
                if len(active)<MIN_ACTIVE:
                    cand=[i for i in range(N) if health[i] and i not in active]
                    cand=sorted(cand,key=lambda i:-P[i])
                    for i in cand:
                        active.add(i); effective[i]=0
                        if len(active)>=MIN_ACTIVE: break
            J=power_series(active,P,eta) if len(active)>=MIN_ACTIVE else 0.0
            for i in range(N):
                if reward_mode=='team':
                    r=J/5.0   # shared team reward; same scalar broadcast to every agent
                else:
                    # difference reward: value of the action actually executed
                    if effective[i]==0 and i in active:
                        r=J-power_series(active-{i},P,eta)
                    else:
                        # reward of staying disconnected vs adding self
                        r=J-power_series(active|{i},P,eta)
                if consensus and proposals[i]!=effective[i]:
                    r-=0.2 # disagreement / rejection penalty
                # next state same (static episode)
                q=Q[i][states[i][0],states[i][1]]
                q[effective[i]] += lr*(r + gamma*np.max(q)-q[effective[i]])
            eps=max(eps_end,eps*eps_decay)
    return Q,neighbors,eps

# ---------- evaluate ----------
def make_policy(Q, neighbors, epsilon=0.0, eta=0.95, consensus=True, rule_threshold=PTH):
    pass

def eval_q(Q,neighbors,P,eta=0.95,consensus=True,eps=0.0,rng=None):
    states=get_states(P,neighbors)
    active={i for i in range(N) if np.argmax(Q[i][states[i][0],states[i][1]])==0}
    if consensus and len(active)<MIN_ACTIVE:
        cand=sorted([i for i in range(N) if i not in active],key=lambda i:-P[i])
        active.update(cand[:MIN_ACTIVE-len(active)])
    return active, (power_series(active,P,eta) if len(active)>=MIN_ACTIVE else 0.0)

def baseline_A(G,eta): # rows of 4, bypass any row containing any shade (<G_STC)
    P=G_to_P(G); total=0
    for r in range(4):
        sl=slice(4*r,4*r+4)
        if np.any(G[sl]<G_STC-1e-9): continue
        total+=power_series(range(4*r,4*r+4),P,eta) # 4*min=20
    return total

def baseline_B(G,eta): # four module-level MPPTs, no cell-level bypass
    P=G_to_P(G); total=0
    for r in range(4):
        total+=power_series(range(4*r,4*r+4),P,eta)
    return total

def baseline_C(P,eta,th=PTH): # simple local threshold, same wireless link; invalid if n<MIN_ACTIVE
    active={i for i in range(N) if P[i]>=th}
    return active,(power_series(active,P,eta) if len(active)>=MIN_ACTIVE else 0.0)

def baseline_D_rules(P,eta):
    # deterministic weak-cell bypass, same as threshold but include adaptive optimum? (not Q)
    return baseline_C(P,eta)

def central_opt(P,eta):
    # maximize k*min among top k with k>=MIN_ACTIVE; evaluate all k
    order=sorted(range(N),key=lambda i:-P[i]); best=0; best_set=set()
    for k in range(MIN_ACTIVE,N+1):
        S=set(order[:k]); val=len(S)*min(P[i] for i in S)*eta
        if val>best: best=val; best_set=S
    return best_set,best

if __name__=='__main__':
    # quick learning test one seed
    Q,nei,eps=fit_q(0,episodes=80,steps=8,consensus=True)
    P=G_to_P(np.array([500]+[1000]*15))
    S,val=eval_q(Q,nei,P,consensus=True)
    print('single shade Q policy active',len(S),'power',val,'epsilon',eps)
    S,val=eval_q(Q,nei,P,consensus=False)
    print('no consensus active',len(S),'power',val)
    print('A',baseline_A(np.array([500]+[1000]*15),.95),'B',baseline_B(np.array([500]+[1000]*15),.95),'C',baseline_C(P,.95)[1],'central',central_opt(P,.95)[1])
