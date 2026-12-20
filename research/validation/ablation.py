"""Paired SYNTHETIC component ablation. Does not change the original study."""
import csv,json,math,time
from pathlib import Path
import numpy as np
from numba import njit
from scipy.stats import t

HERE=Path(__file__).resolve().parent
CONDITIONS=[('balanced',False,False,0.),('topic_only',True,False,0.),
 ('difficulty_only',False,True,0.),('combined_no_bonus',True,True,0.),
 ('combined_bonus_012',True,True,.12),('combined_bonus_025',True,True,.25),
 ('combined_bonus_050',True,True,.5),('combined_bonus_075',True,True,.75)]

@njit(cache=True)
def increment(theta, shift, bonus):
    effective=min(max(theta+shift,.02),.98)
    q=.2+.7*effective
    z=math.exp(-(q-.7)**2/(2*.28**2))
    return .03*(.55+.45*z)*(1+bonus*z)*(1-theta)

@njit(cache=True)
def simulate(theta0,u,explore,random_topic,post_u,topic_adaptive,diff_adaptive,bonus,params):
    n=len(theta0); theta=theta0.copy(); bkt=np.full((n,4),params[0])
    square=0.;absolute=0.;rank=0.;easy=0.;hard=0.
    for a in range(60):
        for s in range(n):
            k=a%4
            if topic_adaptive:
                k=np.argmin(bkt[s])
                if explore[s,a]<.12: k=random_topic[s,a]
            shift=0.
            if diff_adaptive:
                if bkt[s,k]<.45: shift=.12;easy+=1
                elif bkt[s,k]>=.72: shift=-.15;hard+=1
            q=.2+.7*min(max(theta[s,k]+shift,.02),.98)
            correct=u[s,a]<q;p=min(max(bkt[s,k],1e-6),1-1e-6)
            num=p*((1-params[3]) if correct else params[3])
            den=num+(1-p)*(params[2] if correct else (1-params[2]))
            posterior=num/den;bkt[s,k]=posterior+(1-posterior)*params[1]
            theta[s,k]+=increment(theta[s,k],shift,bonus)
            for j in range(4):
                square+=(bkt[s,j]-theta[s,j])**2;absolute+=abs(bkt[s,j]-theta[s,j])
            if a>=20: rank+=np.argmin(bkt[s])==np.argmin(theta[s])
    scores=0.
    for s in range(n):
        for k in range(4):
            for j in range(5): scores+=post_u[s,k,j]<(.2+.7*theta[s,k])
    return np.array([math.sqrt(square/(n*60*4)),absolute/(n*60*4),scores/n,
      np.mean(theta),np.mean(bkt),rank/(n*40),easy/(n*60),hard/(n*60)])

def run():
    config=json.loads((HERE/'protocol.json').read_text())['synthetic']
    start=time.perf_counter(); rows=[]
    for offset in range(config['replicates']):
        seed=config['seed_start']+offset;rng=np.random.default_rng(seed);n=config['learners_per_replicate']
        ability=np.clip(rng.normal(.32,.11,n),.05,.8)
        theta=np.clip(ability[:,None]+rng.normal(0,.07,(n,4)),.02,.98)
        u=rng.random((n,60));ex=rng.random((n,60));rt=rng.integers(0,4,(n,60));post=rng.random((n,4,5))
        for sens,params in enumerate(config['tracer_sensitivity']):
            for name,ta,da,bonus in CONDITIONS:
                out=simulate(theta,u,ex,rt,post,ta,da,bonus,np.array(params))
                rows.append(dict(seed=seed,tracer=sens,condition=name,bonus=bonus,
                    **dict(zip(['rmse','mae','post_score','true_mastery','bkt_mastery','weakest_accuracy','easy_fraction','hard_fraction'],map(float,out)))))
    output=HERE/'outputs';output.mkdir(exist_ok=True)
    with (output/'ablation_runs.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    summaries=[]
    for sens,params in enumerate(config['tracer_sensitivity']):
        base=[r for r in rows if r['tracer']==sens and r['condition']=='balanced']
        for name,_,_,bonus in CONDITIONS:
            selected=[r for r in rows if r['tracer']==sens and r['condition']==name]
            item=dict(tracer=sens,parameters=params,condition=name,bonus=bonus)
            for metric in ['rmse','mae','post_score','true_mastery','bkt_mastery','weakest_accuracy','easy_fraction','hard_fraction']:
                values=np.array([r[metric] for r in selected]);delta=values-np.array([r[metric] for r in base]);se=np.std(delta,ddof=1)/np.sqrt(len(delta));half=t.ppf(.975,len(delta)-1)*se
                item[metric]=float(values.mean());item[metric+'_paired_delta']=dict(mean=float(delta.mean()),ci95=[float(delta.mean()-half),float(delta.mean()+half)])
            summaries.append(item)
    result=dict(kind='synthetic',replicates=config['replicates'],learners_per_replicate=n,
        paired_design=True,elapsed_seconds=time.perf_counter()-start,results=summaries,
        limitations=['Continuous simulated mastery is not an observed learner state.',
          'Difficulty changes response emissions while the tracer holds guess/slip fixed.',
          'Bonus conditions assume extra learning efficiency; they do not demonstrate it.',
          'Confidence intervals describe paired seed-level Monte Carlo means, not human effects.'])
    (output/'ablation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='results'},indent=2))

if __name__=='__main__':run()
