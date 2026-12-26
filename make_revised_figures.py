# -*- coding: utf-8 -*-
import numpy as np, json, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from revised_sim_final import *
os.makedirs('revision/results',exist_ok=True)
os.makedirs('revision/figures',exist_ok=True)

t=np.arange(0,120,0.01); Gfull=np.full((len(t),N),G_STC); 
for s,e in [(30,40),(60,70),(90,100)]: Gfull[(t>=s)&(t<e),0]=500
A=np.array([A_power(g,.95) for g in Gfull]); B=np.array([B_power(g,.95) for g in Gfull]); C=np.array([C_power(G_to_P(g),.95)[0] for g in Gfull]); D=np.array([D_power(G_to_P(g),.95) for g in Gfull])
plt.figure(figsize=(9,5.5))
plt.plot(t,A,'k--',lw=1.4,label='A: bypass diode')
plt.plot(t,B,'b-.',lw=1.5,label='B: module-level optimizer')
plt.plot(t,C,'g:',lw=2,label='C: local threshold')
plt.plot(t,D,'r-',lw=2.2,label='D: Consensus-Q (proposed)')
for s,e in [(30,40),(60,70),(90,100)]: plt.axvspan(s,e,color='gray',alpha=.15)
plt.xlabel('Time (s)'); plt.ylabel('Output power (W)'); plt.ylim(40,82); plt.xlim(0,120)
plt.legend(loc='lower left',fontsize=8,ncol=2); plt.grid(alpha=.3); plt.tight_layout(); plt.savefig('revision/figures/Fig3_dynamic_power.png',dpi=200); plt.close()

# severity
ks=[1,2,4,8,10,12,14]; rows={m:[] for m in ['A','B','C','D']}
for k in ks:
    Gk=np.array([500.0]*k+[1000.0]*(N-k)); Pk=G_to_P(Gk)
    rows['A'].append(A_power(Gk,.95)); rows['B'].append(B_power(Gk,.95)); rows['C'].append(C_power(Pk,.95)[0]); rows['D'].append(D_power(Pk,.95))
plt.figure(figsize=(9,5.5))
plt.plot(ks,rows['A'],'k--o',label='A: bypass diode')
plt.plot(ks,rows['B'],'b-.^',label='B: module optimizer')
plt.plot(ks,rows['C'],'g:s',label='C: threshold')
plt.plot(ks,rows['D'],'r-o',lw=2,label='D: Consensus-Q')
plt.xlabel('Number of shaded cells (out of 16)'); plt.ylabel('Output power (W)')
plt.title('Multi-cell shading (500 W/m² shaded cells)'); plt.grid(alpha=.3); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig('revision/figures/Fig_severity.png',dpi=200); plt.close()
json.dump({'k':ks,**rows},open('revision/results/severity.json','w'),indent=1)

# efficiency sensitivity: D wireless vs A/B wired at 0.95
etas=[.98,.95,.92,.90,.85,.80]; D_energy=[]; 
D1=np.array([D_power(G_to_P(g),1.0) for g in Gfull]); E1=np.sum(D1)*.01/1000
for eta in etas: D_energy.append(E1*eta)
EA=float(np.sum(A)*.01/1000); EB=float(np.sum(B)*.01/1000)
plt.figure(figsize=(8,5))
plt.plot(etas,D_energy,'r-o',label=r'D: wireless, $\eta_{\mathrm{wpt}}$ variable')
plt.axhline(EA,color='k',ls='--',label=r'A: wired, $\eta_{\mathrm{wired}}=0.95$')
plt.axhline(EB,color='b',ls='-.',label=r'B: wired, $\eta_{\mathrm{wired}}=0.95$')
plt.xlabel(r'Wireless link efficiency $\eta_{\mathrm{wpt}}$'); plt.ylabel('120-s cumulative energy (kJ)')
plt.title('Sensitivity to WPT efficiency'); plt.grid(alpha=.3); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig('revision/figures/Fig_efficiency_sensitivity.png',dpi=200); plt.close()
json.dump({'eta':etas,'D_kJ':D_energy,'A_kJ':EA,'B_kJ':EB,'breakeven_A':EA/E1,'breakeven_B':EB/E1},open('revision/results/efficiency_sensitivity.json','w'),indent=1)

# Q ablation bar/line using saved q_ablation.json
q=json.load(open('revision/results/q_ablation.json'))
means=[np.mean(q['silent']) if False else 0]
# dynamic values all same
qvals=[q['dynamic_Qonly_kJ'][0], float(np.sum(D)*.01/1000)]
labels=['Q-only (no consensus)','Consensus-Q (full)']
plt.figure(figsize=(6,4.5)); bars=plt.bar(labels,qvals,color=['gray','#cc3311'],alpha=.7)
for b,v in zip(bars,qvals): plt.text(b.get_x()+b.get_width()/2,v+.02,f'{v:.2f}',ha='center')
plt.ylabel('120-s cumulative energy (kJ)'); plt.title('Ablation: effect of consensus repair'); plt.ylim(0,10); plt.tight_layout(); plt.savefig('revision/figures/Fig_Q_ablation.png',dpi=200); plt.close()
print('done')
