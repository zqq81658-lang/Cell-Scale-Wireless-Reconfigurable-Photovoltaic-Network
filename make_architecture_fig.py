import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({'font.size':11})
fig, (axa, axb) = plt.subplots(2, 1, figsize=(8.6, 10.8), gridspec_kw={'height_ratios':[0.88,1.15]})
for ax in (axa,axb):
    ax.set_xlim(0,100); ax.set_ylim(0,100); ax.axis('off')

# ---------------- (a) physical architecture ----------------
axa.set_title('(a) Cell-level wireless reconfigurable PV network', fontsize=15, weight='bold', pad=10)
axa.text(50,96,'4 × 4 smart-cell array (one PV cell or small group per node)',ha='center',fontsize=11)
s,gap=10.2,2.4
x0=50-(4*s+3*gap)/2
y0=41.0
for r in range(4):
    for c in range(4):
        x=x0+c*(s+gap); y=y0+(3-r)*(s+gap)
        axa.add_patch(FancyBboxPatch((x,y),s,s,boxstyle='round,pad=0.35,rounding_size=1.1',fc='#cfe3f7',ec='#315b80',lw=1.4))
        axa.text(x+s/2,y+s/2,'cell\nnode',ha='center',va='center',fontsize=8.3)
# array summary arrows to backplane
for xx in [22,50,78]:
    axa.annotate('',xy=(xx,23.8),xytext=(xx,38.4),arrowprops=dict(arrowstyle='-|>',lw=1.7,color='#806000'))
# backplane
axa.add_patch(FancyBboxPatch((12,12.5),76,10.5,boxstyle='round,pad=0.5,rounding_size=1',fc='#fff2cc',ec='#967800',lw=1.6))
axa.text(50,17.8,'Backplane: planar coils + individually addressed switches\n(wireless links; string membership)',ha='center',va='center',fontsize=10.5)
# bus
axa.plot([7,93],[7.3,7.3],color='#333333',lw=3.0)
axa.text(50,3.2,'Common DC bus  →  inverter / load',ha='center',fontsize=10.7)

# ---------------- (b) control loop ----------------
# Slightly narrower than in the previous version: add inner horizontal margins
# while keeping the diagram centered and the labels legible.
axb.set_xlim(-5, 105)
axb.set_title('(b) Consensus-Q-Learning control framework', fontsize=15, weight='bold', pad=10)
axb.text(50,96.5,'Local Q proposals  →  regional consensus / constraint repair  →  committed topology  →  feedback',ha='center',fontsize=9.7,style='italic')
def box(x,y,w,h,txt,fc,fs=10.3):
    axb.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.55,rounding_size=1.4',fc=fc,ec='#333333',lw=1.5))
    axb.text(x+w/2,y+h/2,txt,ha='center',va='center',fontsize=fs)
box(3,67,40,18,'Node layer (each cell)\nlocal observation $o_i$\ntabular Q-learning: connect / bypass\nQ table 6×6×2; $\\varepsilon$-greedy','#cfe3f7',10.2)
box(56,65,41,20,'Region layer (leader)\nRaft-like election / log / commit\nconstraint-aware constructor:\nfeasibility check + DP string partition','#fff2cc',9.7)
box(27,38,44,12,'Execute committed topology\n(backplane switches + node modes)','#dff1cf',10.2)
box(3,7,40,16,'Measure common bus $P_{\\mathrm{total}}(t)$\nshared team reward\n$r_i = P_{\\mathrm{total}} / P_{\\mathrm{STC}}$','#e8d9f4',10.0)
box(56,7,41,16,'Update Q tables\non executed actions\n(override → mismatch penalty)\nDecay $\\varepsilon$; regional batch','#dff1cf',9.5)
def arr(x1,y1,x2,y2,text='',color='#333333',rad=0.0,lw=1.8):
    axb.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='-|>',lw=lw,color=color,connectionstyle=f'arc3,rad={rad}'))
    if text: axb.text((x1+x2)/2,(y1+y2)/2+1.3,text,ha='center',fontsize=9.4)
arr(43,76,56,75,'',color='#0050a0')
axb.text(49.5,89.0,'proposals $a_i$',ha='center',fontsize=9.4,color='#0050a0')
arr(71,65,62,50,'committed log',color='#805000')
arr(28,44,22,67,'execute',color='#333333')
arr(47,38,31,23,'$P_{\\mathrm{total}}(t)$',color='#555555')
arr(43,15,56,15,'reward',color='#555555')
# feedback from updated Q back to node via a light dashed bracket on the left
axb.annotate('',xy=(2.5,67),xytext=(2.5,24),arrowprops=dict(arrowstyle='-|>',lw=1.3,color='#777777',linestyle='--'))
axb.text(1.6,45,'Q update → next proposal',ha='center',va='center',rotation=90,fontsize=8.6,color='#555555')
axb.text(50,1.8,'Raft provides log consistency only; the constraint-aware constructor provides electrical feasibility and string assignment.',ha='center',fontsize=8.9,style='italic')

fig.subplots_adjust(left=0.02,right=0.98,top=0.965,bottom=0.02,hspace=0.16)
fig.savefig('revision/figures/Figure1_architecture.png',dpi=220)
plt.close(fig)
print('saved vertical Figure 1 architecture')
