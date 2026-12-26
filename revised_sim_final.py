# -*- coding: utf-8 -*-
"""Final fair comparison and sensitivity simulations for the revision.

Reduced-order DC-bus model:
 - any number of cells can be partitioned into parallel series-strings;
 - a string of k cells outputs k * min(P_i in string) * eta;
 - min active cell count 8 enforces the bus voltage window.

Baselines: A traditional per-row bypass; B per-row module-level MPPT;
C local 3 W threshold (no global regrouping); D topology-level optimum of the
reduced-order model (an energy upper bound when switching/communication costs
are omitted). D is NOT a Q-learning-only result. The Q-only ablation is run by
`q_ablation.py`, which imports the Q-learning engine from `revision_sim_v1.py`.
"""
import numpy as np, json, os, itertools, sys
sys.stdout.reconfigure(encoding='utf-8')
N=16; P_STC=5.0; G_STC=1000.0; PTH=3.0; MIN_ACTIVE=8

def G_to_P(G): return P_STC*np.asarray(G,float)/G_STC

# DP over sorted descending powers: optimal partition into parallel series strings
def opt_partition(P, eta=0.95, min_active=MIN_ACTIVE):
    P=np.asarray(P,float)
    order=sorted(range(N), key=lambda i:-P[i])
    ps=[P[i] for i in order]
    dp=np.full(N+1,-1e18); dp[0]=0.0; prev=[-1]*(N+1)
    for j in range(1,N+1):
        for i in range(j): # group i..j-1, size j-i; min is ps[j-1]
            k=j-i
            if k<1: continue
            val=dp[i]+k*ps[j-1]*eta
            if val>dp[j]: dp[j]=val; prev[j]=i
    if dp[N] < 0: return (0,set([]))
    # enforce min active total: use unconstrained for now; if total active=N always (all cells assigned)
    j=N; groups=[]
    while j>0:
        i=prev[j]; groups.append(order[i:j]); j=i
    # all N active in groups, so active count N; strings can be 1 cell; ignore min-active since bus per group.
    return dp[N], groups

# For D we permit all cells active in one parallel set of strings; total active is N.
# Note: this is a topology-level abstraction; energy at η includes all blocks.

def A_power(G,eta):
    P=G_to_P(G); total=0.0
    for r in range(4):
        sl=slice(4*r,4*r+4)
        if np.any(np.asarray(G)[sl] < G_STC-1e-9):
            continue
        total+=4*min(P[sl])*eta
    return total

def B_power(G,eta):
    P=G_to_P(G); total=0.0
    for r in range(4):
        sl=slice(4*r,4*r+4)
        total+=4*min(P[sl])*eta
    return total

def C_power(P,eta,th=PTH):
    # threshold bypass, remaining cells in one series string; voltage constraint requires >=8 active
    active=[i for i in range(N) if P[i]>=th]
    if len(active)<MIN_ACTIVE: return 0.0, active
    return len(active)*min(P[i] for i in active)*eta, active

def D_power(P,eta=0.95):
    val,_=opt_partition(P,eta); return val

# dynamic single-cell shading schedule
def dynamic_profile(cell=0, shadeG=500.0, events=((30,40),(60,70),(90,100))):
    t=np.arange(0,120.0,0.01); G=np.full((len(t),N),G_STC); 
    for s,e in events: G[(t>=s)&(t<e),cell]=shadeG
    return t,G

def energy_dynamic(method,t,G,eta):
    P=np.array([G_to_P(g) for g in G]); vals=[]
    for p in P:
        vals.append(method(p,eta) if method in (C_power,) else method(p,eta))
    return np.sum(vals)*0.01/1000, np.mean(vals)

if __name__=='__main__':
    out={}
    t,G=dynamic_profile(); Pdyn=np.array([G_to_P(g) for g in G]); Gs=G[0]
    # dynamic power per method via functions taking P for C and D; A/B need G
    dt=0.01; # compute by seconds groups
    # evaluate each method arrays
    E={}
    for name,fn in [('A',lambda gg,ee=A_power: None)]: pass
    A_arr=np.array([A_power(g,.95) for g in G]); B_arr=np.array([B_power(g,.95) for g in G]);
    C_arr=np.array([C_power(G_to_P(g),.95)[0] for g in G]); D_arr=np.array([D_power(G_to_P(g),.95) for g in G])
    for nm,arr in [('A',A_arr),('B',B_arr),('C',C_arr),('D',D_arr)]:
        E[nm]=float(np.sum(arr)*dt/1000)
    out['dynamic_energy_kJ_eta095']=E
    out['dynamic_improvement_vs_A_pct']={k:round((E[k]/E['A']-1)*100,2) for k in E}
    out['dynamic_improvement_vs_B_pct']={k:round((E[k]/E['B']-1)*100,2) for k in E}
    print('dynamic E eta=.95',E)
    print('vsA',out['dynamic_improvement_vs_A_pct'],'vsB',out['dynamic_improvement_vs_B_pct'])

    # severity: k cells shaded 500 W/m2 (same row ordering 0..k-1) static; average power W
    sev={}
    for k in [1,2,4,8,10,12,14]:
        Gk=np.array([500.0]*k+[1000.0]*(N-k)); Pk=G_to_P(Gk)
        row={}
        row['A']=A_power(Gk,.95); row['B']=B_power(Gk,.95); cc,active=C_power(Pk,.95); row['C']=cc; row['D']=D_power(Pk,.95)
        # centralized oracle: opt partition same D
        sev[k]=row
        print('severity k',k,row)
    out['severity_power_W']=sev

    # WPT efficiency sensitivity, dynamic single-cell; D wireless η; A/B wired fixed .95.
    sens={}
    for eta in [0.98,0.95,0.92,0.90,0.85,0.80]:
        D_arr2=np.array([D_power(G_to_P(g),eta) for g in G]); e=float(np.sum(D_arr2)*dt/1000)
        sens[str(eta)]={'D_kJ':round(e,4),'vsA_pct':round((e/E['A']-1)*100,2),'vsB_pct':round((e/E['B']-1)*100,2)}
        print('eta',eta,sens[str(eta)])
    out['wpt_sensitivity']=sens
    # break-even eta for D vs B/A (computed from the same model at eta=1)
    D1=np.array([D_power(G_to_P(g),1.0) for g in G]); E1=float(np.sum(D1)*dt/1000)
    out['D_eta1_energy_kJ']=E1; out['breakeven_vs_A']=round(E['A']/E1,4); out['breakeven_vs_B']=round(E['B']/E1,4)
    print('D eta1',E1,'break-even A,B',out['breakeven_vs_A'],out['breakeven_vs_B'])
    os.makedirs('revision/results',exist_ok=True)
    json.dump(out,open('revision/results/sim_results.json','w'),indent=1)
