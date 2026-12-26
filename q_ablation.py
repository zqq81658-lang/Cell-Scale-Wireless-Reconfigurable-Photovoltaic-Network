import numpy as np, sys, json, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
from revision_sim_v1 import fit_q, eval_q, get_states, G_to_P, power_series, N, G_STC, PTH, MIN_ACTIVE, central_opt, baseline_C

def active_q(Q,nei,P):
    states=get_states(P,nei)
    A=set(i for i in range(N) if np.argmax(Q[i][states[i][0],states[i][1]])==0)
    return A

def dynamic_q(Q,nei,eta=.95):
    t=np.arange(0,120,0.01); total=0
    for tt in t:
        G=np.full(N,G_STC)
        if 30<=tt<40 or 60<=tt<70 or 90<=tt<100: G[0]=500
        P=G_to_P(G); A=active_q(Q,nei,P)
        val=power_series(A,P,eta) if len(A)>=MIN_ACTIVE else 0.0
        total+=val*0.01
    return total/1000

if __name__=='__main__':
    out={'dynamic_Qonly_kJ':[], 'single_shade_power_W':[], 'k8_power_W':[]}
    for seed in range(10):
        Q,nei,eps=fit_q(seed,episodes=120,steps=8,consensus=True,eps_start=.1,eps_decay=.999,eps_end=.01,gamma=0,reward_mode='team',warm_start=True,lr=.02)
        E=dynamic_q(Q,nei,.95); out['dynamic_Qonly_kJ'].append(round(float(E),4))
        P1=G_to_P(np.array([500]+[1000]*15)); A=active_q(Q,nei,P1); out['single_shade_power_W'].append(round(power_series(A,P1,.95) if len(A)>=MIN_ACTIVE else 0,3))
        P8=G_to_P(np.array([500]*8+[1000]*8)); A=active_q(Q,nei,P8); out['k8_power_W'].append(round(power_series(A,P8,.95) if len(A)>=MIN_ACTIVE else 0,3))
        print(seed,out['dynamic_Qonly_kJ'][-1],out['single_shade_power_W'][-1],out['k8_power_W'][-1])
    for k,v in out.items():
        if k.startswith('dynamic'): print(k,'mean',np.mean(v),'std',np.std(v),'minmax',min(v),max(v))
        else: print(k,'mean',np.mean(v),'std',np.std(v))
    json.dump(out,open('revision/results/q_ablation.json','w'),indent=1)
