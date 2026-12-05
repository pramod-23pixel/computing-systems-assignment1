import pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os; B=os.path.dirname(os.path.abspath(__file__))+'/'
BLUE,ORANGE,AQUA,GRAY='#257de0','#f47230','#00b894','#8c8c8c'
TXT,TXT2,GRID='#191919','#666666','#e6e6e6'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.edgecolor':'#bbbbbb','axes.labelcolor':TXT2,
 'xtick.color':TXT2,'ytick.color':TXT2,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,
 'grid.color':GRID,'grid.linewidth':0.6,'axes.axisbelow':True,'axes.titlesize':9.5,'axes.titleweight':'bold','axes.titlecolor':TXT,'axes.titlelocation':'left'})
# ---- Fig 1 mission 2 timeline
d=pd.read_csv(B+'mission2/mission2_samples.csv',encoding='utf-8-sig')
ph=d.groupby('phase',sort=False).t_s.agg(['min','max'])
bounds={}; prev=None
order=list(ph.index)
for i,p in enumerate(order):
    lo=ph.loc[p,'min'] if i==0 else (ph.loc[order[i-1],'max']+ph.loc[p,'min'])/2
    hi=ph.loc[p,'max'] if i==len(order)-1 else (ph.loc[p,'max']+ph.loc[order[i+1],'min'])/2
    bounds[p]=(lo,hi)
panels=[('cpu_pct','CPU utilisation (%), all cores'),('avail_mem_MB','Available physical memory (MB)'),('edge_ws_MB','Edge working set, all Edge processes (MB)'),
        ('commit','Committed memory and commit limit (GB)'),('disk_MBps','Disk throughput (MB/s)'),('net_KBps','Network throughput (KB/s)'),('sys_threads','Threads in the whole system')]
fig,axs=plt.subplots(len(panels),1,figsize=(7.2,10.2),sharex=True)
labels={'before':'Before','during':'During (Edge opens 5 tabs)','after':'After (settled)','closing':'On closing'}
for ax,(c,t) in zip(axs,panels):
    for k,p in enumerate(order):
        if k%2==1: ax.axvspan(*bounds[p],color='#f3f3f3',zorder=0,lw=0)
    if c=='commit':
        ax.plot(d.t_s,d.committed_GB,color=BLUE,lw=1.6); ax.plot(d.t_s,d.commit_limit_GB,color=ORANGE,lw=1.6)
        ax.text(d.t_s.iloc[-1],d.commit_limit_GB.iloc[-1]+0.12,'Commit limit',ha='right',va='bottom',fontsize=7.5,color=TXT)
        ax.text(d.t_s.iloc[-1],d.committed_GB.iloc[-1]-0.12,'Committed',ha='right',va='top',fontsize=7.5,color=TXT)
        ax.set_ylim(18.6,21.8)
    else:
        ax.plot(d.t_s,d[c],color=BLUE,lw=1.6)
    ax.set_title(t,fontsize=8.5); ax.margins(x=0.01)
for p in order:
    lo,hi=bounds[p]; axs[0].text((lo+hi)/2,1.32,labels[p],transform=axs[0].get_xaxis_transform(),ha='center',fontsize=7.6,color=TXT2)
axs[-1].set_xlabel('Seconds since the start of the recording (one sample about every 1.4 s)')
fig.tight_layout(h_pad=0.6); fig.savefig('fig1_mission2.png',dpi=200); plt.close(fig)
# ---- Fig 2 run 1 medians
s=pd.read_csv(B+'mission3/summary.csv')
fig,axs=plt.subplots(1,2,figsize=(7.2,2.9))
for ax,w,title in zip(axs,['cpu_bound','io_bound'],['CPU-bound task (counting primes)','I/O-bound task (16 waits of 0.25 s)']):
    x=s[s.workload==w].reset_index(drop=True)
    lab=['Seq' if m=='sequential' else ('T' if m=='threads' else 'P')+str(n) for m,n in zip(x['mode'],x.workers)]
    col=[GRAY if m=='sequential' else BLUE if m=='threads' else ORANGE for m in x['mode']]
    bars=ax.bar(range(len(x)),x.median_s,color=col,width=0.7,edgecolor='white',linewidth=1)
    for i,v in enumerate(x.median_s): ax.text(i,v+max(x.median_s)*0.02,f'{v:.2f}',ha='center',fontsize=7,color=TXT)
    ax.set_xticks(range(len(x))); ax.set_xticklabels(lab); ax.set_title(title,fontsize=8.5); ax.set_ylabel('Median time (s)')
    ax.set_ylim(0,max(x.median_s)*1.15)
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=GRAY,label='Sequential'),Patch(color=BLUE,label='Threads (T2/T4/T8)'),Patch(color=ORANGE,label='Processes (P2/P4/P8)')],loc='lower center',ncol=3,frameon=False,fontsize=8)
fig.tight_layout(rect=(0,0.08,1,1)); fig.savefig('fig2_run1.png',dpi=200); plt.close(fig)
# ---- Fig 3 follow-up + affinity
f=pd.read_csv(B+'mission3/followup_results.csv')
a=pd.read_csv(B+'mission3/affinity_output.txt',skiprows=1,header=None,names=['cpu','s','r'])
fig,axs=plt.subplots(1,2,figsize=(7.2,2.9),gridspec_kw={'width_ratios':[2.2,1]})
modes=[('sequential',1,'Sequential',GRAY),('threads',2,'2 threads',BLUE),('threads',4,'4 threads',BLUE),('processes',4,'4 processes',ORANGE)]
ax=axs[0]
for i,(m,n,l,c) in enumerate(modes):
    y=f[(f['mode']==m)&(f.workers==n)].wall_s
    ax.scatter([i]*len(y),y,s=22,color=c,edgecolor='white',linewidth=0.8,zorder=3)
    med=y.median(); ax.plot([i-0.25,i+0.25],[med,med],color=TXT,lw=1.4,zorder=4); ax.text(i+0.3,med,f'{med:.2f}',va='center',fontsize=7)
ax.set_xticks(range(4)); ax.set_xticklabels([m[2] for m in modes]); ax.set_ylabel('Wall-clock time (s)'); ax.set_ylim(0,3.2)
ax.set_title('Run 2: 48 runs in shuffled order (dots); median (bar)',fontsize=8.5); ax.set_xlim(-0.5,3.8)
ax=axs[1]
for i,cpu in enumerate(['cpu0','cpu7']):
    y=a[a.cpu==cpu].s; ax.scatter([i]*len(y),y,s=22,color=AQUA if i==0 else BLUE,edgecolor='white',linewidth=0.8,zorder=3)
    med=y.median(); ax.plot([i-0.25,i+0.25],[med,med],color=TXT,lw=1.4,zorder=4); ax.text(i+0.3,med,f'{med:.2f}',va='center',fontsize=7)
ax.set_xticks([0,1]); ax.set_xticklabels(['CPU 0','CPU 7']); ax.set_ylim(0,3.2); ax.set_xlim(-0.5,1.8)
ax.set_title('Sequential, pinned to one CPU',fontsize=8.5)
fig.tight_layout(); fig.savefig('fig3_followup.png',dpi=200); plt.close(fig)
