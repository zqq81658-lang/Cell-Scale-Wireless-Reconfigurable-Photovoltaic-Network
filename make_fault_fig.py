import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np, json
from revised_sim_final import N, G_STC, G_to_P, A_power, B_power, C_power, D_power

# Fault scenario: node 7 is removed (zero output) at t = 60 s; all other cells
# remain at full irradiance and common effective efficiency is 0.95.
def fault_power(G):
    P=G_to_P(G)
    return {'A':A_power(G,.95),'B':B_power(G,.95),'C':C_power(P,.95)[0],'D':D_power(P,.95)}

G_pre=np.full(N,G_STC)
G_post=G_pre.copy(); G_post[7]=0.0
pre=fault_power(G_pre); post=fault_power(G_post)
t=np.linspace(0,120,1000)
A=np.where(t<60,pre['A'],post['A']); B=np.where(t<60,pre['B'],post['B'])
C=np.where(t<60,pre['C'],post['C']); D=np.where(t<60,pre['D'],post['D'])
json.dump({'t_fault_s':60,'pre_W':pre,'post_W':post,
           'retention_pct':{k:round(100*post[k]/pre[k],2) for k in pre}},
          open('revision/results/fault_results.json','w'),indent=1)
print('fault pre',pre,'post',post)

fig,ax=plt.subplots(figsize=(7.5,4.2))
ax.plot(t,A,'k--',lw=1.4,label='A: bypass diode')
ax.plot(t,B,'b-.',lw=1.5,label='B: module-level optimizer')
ax.plot(t,C,'g:',lw=2,label='C: local threshold')
ax.plot(t,D,'r-',lw=2,label='D: Consensus-Q (proposed)')
ax.axvline(60,color='k',ls=':',lw=1.2,label='Fault injected (node 7)')
ax.set_xlabel('Time (s)'); ax.set_ylabel('Output power (W)'); ax.set_ylim(50,80); ax.set_xlim(0,120)
ax.grid(alpha=.3); ax.legend(fontsize=8,loc='lower left',ncol=2); fig.tight_layout(); fig.savefig('revision/figures/Fig_fault.png',dpi=200); plt.close(fig)
# rename/copy other files for manuscript numbering
import shutil,os
# Fig1 dynamic, Fig2 severity, Fig3 fault, Fig4 efficiency, Fig5 Q ablation
shutil.copyfile('revision/figures/Fig3_dynamic_power.png','revision/figures/Figure1_dynamic_power.png')
shutil.copyfile('revision/figures/Fig_severity.png','revision/figures/Figure2_severity.png')
shutil.copyfile('revision/figures/Fig_fault.png','revision/figures/Figure3_fault.png')
shutil.copyfile('revision/figures/Fig_efficiency_sensitivity.png','revision/figures/Figure4_efficiency.png')
shutil.copyfile('revision/figures/Fig_Q_ablation.png','revision/figures/Figure5_q_ablation.png')
print('done')
