"""Print-size figures generated from the verified aggregate outputs."""
import argparse,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parents[2]

def run(out):
    out.mkdir(parents=True,exist_ok=True)
    e=json.loads((ROOT/'research/validation/outputs/empirical.json').read_text())
    a=json.loads((ROOT/'research/validation/outputs/ablation.json').read_text())
    plt.rcParams.update({'font.family':'DejaVu Serif','font.size':8,'axes.titlesize':9,'axes.labelsize':8,'figure.dpi':240,'axes.spines.top':False,'axes.spines.right':False})
    names={'global_accuracy':'Global','skill_accuracy':'Skill','student_history':'Student','student_skill_history':'Student + skill','bkt_default':'Original BKT','bkt_calibrated':'Calibrated BKT','pfa':'PFA/logistic','dkt':'Small DKT'}
    colors={'global_accuracy':'#a1a1aa','skill_accuracy':'#16a34a','student_history':'#0d9488','student_skill_history':'#2563eb','bkt_default':'#9333ea','bkt_calibrated':'#c2410c','pfa':'#be185d','dkt':'#475569'}
    fig,ax=plt.subplots(1,2,figsize=(7.05,3.35))
    for m in e['models']:
        k=m['model'];ax[0].plot([p['fpr'] for p in m['roc']],[p['tpr'] for p in m['roc']],color=colors[k],label=names[k],linewidth=1.2)
        if k in ['bkt_default','bkt_calibrated','pfa']:
            ax[1].plot([p['predicted'] for p in m['calibration']],[p['observed'] for p in m['calibration']],color=colors[k],marker='o',markersize=2.4,label=names[k],linewidth=1.2)
    for a1 in ax:a1.plot([0,1],[0,1],':',color='#94a3b8',linewidth=.8);a1.set_xlim(0,1);a1.set_ylim(0,1);a1.grid(alpha=.15)
    ax[0].set(title='(a) Empirical discrimination',xlabel='False positive rate',ylabel='True positive rate');ax[0].legend(fontsize=6.7,ncol=2,loc='lower right',columnspacing=.7,handlelength=1.5)
    ax[1].set(title='(b) Empirical calibration',xlabel='Mean predicted probability',ylabel='Observed correctness');ax[1].legend(fontsize=7,loc='upper left',handlelength=1.5)
    fig.tight_layout(pad=.8,w_pad=1.0)
    for ext in ['png','svg']:fig.savefig(out/('empirical_paper.'+ext))
    plt.close(fig)
    main=[r for r in a['results'] if r['tracer']==0];labels=['Balanced','Topic only','Difficulty only','Combined, α=0','Combined, α=.12','Combined, α=.25','Combined, α=.50','Combined, α=.75']
    fig,ax=plt.subplots(1,2,figsize=(7.05,3.4),gridspec_kw={'width_ratios':[1.1,1]})
    delta=np.array([r['post_score_paired_delta']['mean'] for r in main]);ci=np.array([r['post_score_paired_delta']['ci95'] for r in main])
    ax[0].barh(labels,delta,xerr=np.vstack([delta-ci[:,0],ci[:,1]-delta]),capsize=2,color='#7c3aed',error_kw={'linewidth':.8});ax[0].invert_yaxis();ax[0].axvline(0,color='gray',linewidth=.6)
    ax[0].set(title='(a) Synthetic assessment contrasts',xlabel='Paired post-score difference / 20');ax[0].tick_params(axis='y',labelsize=7)
    for cond,label in [('balanced','Balanced'),('topic_only','Topic only'),('difficulty_only','Difficulty only'),('combined_no_bonus','Combined, α=0')]:
        rows=[r for r in a['results'] if r['condition']==cond];ax[1].plot(range(6),[r['rmse'] for r in rows],marker='o',markersize=2.5,label=label,linewidth=1.0)
    ax[1].set(title='(b) Tracer sensitivity',ylabel='Mastery RMSE',xticks=range(6),xticklabels=['Base','T .04','T .20','L .10','L .50','G/S↑']);ax[1].tick_params(axis='x',labelsize=6.5,rotation=25);ax[1].legend(fontsize=6.5,loc='upper left');ax[1].grid(alpha=.15)
    fig.tight_layout(pad=.8,w_pad=1.0)
    for ext in ['png','svg']:fig.savefig(out/('ablation_paper.'+ext))
    plt.close(fig)
    print('Two print-size figures generated from verified outputs.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True,type=Path);run(p.parse_args().output)
