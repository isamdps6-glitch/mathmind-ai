"""Frozen candidates, validation-only choices, held-out clustered uncertainty."""
import argparse,hashlib,json,platform,time
from pathlib import Path
import numpy as np
from sklearn.metrics import accuracy_score,roc_auc_score,log_loss,brier_score_loss,roc_curve
from models import DEFAULT,trace,fit_bkt,histories,design,fit_pfa

HERE=Path(__file__).resolve().parent

def scores(y,p):
    p=np.clip(p,1e-12,1-1e-12)
    return dict(accuracy=float(accuracy_score(y,p>=.5)),roc_auc=float(roc_auc_score(y,p)),
      log_loss=float(log_loss(y,p,labels=[0,1])),brier=float(brier_score_loss(y,p)))

def calibration(y,p):
    bins=np.minimum((p*10).astype(int),9);out=[]
    for k in range(10):
        mask=bins==k
        if mask.any():out.append(dict(bin=k,count=int(mask.sum()),predicted=float(p[mask].mean()),observed=float(y[mask].mean())))
    return out

def run(private):
    cfg=json.loads((HERE/'protocol.json').read_text());prep=json.loads((HERE/'outputs/preprocessing.json').read_text());n=prep['nskills']
    data={s:tuple(np.load(private/(s+'.npz'))[key] for key in ['students','skills','outcomes']) for s in ['train','validation','test']}
    train=data['train'];rate=float(train[2].mean());count=np.bincount(train[1],minlength=n);correct=np.bincount(train[1],weights=train[2],minlength=n)
    skillrate=(correct+5*rate)/(count+5)
    start=time.perf_counter();trace(*train,n,DEFAULT);histories(*train,n,rate,skillrate);jit=time.perf_counter()-start
    start=time.perf_counter();params,starts=fit_bkt(train,n,cfg);bkt_seconds=time.perf_counter()-start
    features={};history_seconds={}
    for name,d in data.items():
        start=time.perf_counter();x,sr=histories(*d,n,rate,skillrate);features[name]=(x,sr,design(d[1],x,n));history_seconds[name]=time.perf_counter()-start
    fits=[]
    for c in cfg['pfa_regularization_C']:
        start=time.perf_counter();m=fit_pfa(features['train'][2],train[2],c);elapsed=time.perf_counter()-start
        q=m.predict_proba(features['validation'][2])[:,1];fits.append((log_loss(data['validation'][2],q),c,m,elapsed))
    best=min(fits,key=lambda v:v[0]);pfa=best[2]
    # Freeze selected hyperparameters before accessing any test prediction.
    selection=dict(bkt_parameters=params.tolist(),bkt_multistart=starts,bkt_training_seconds=bkt_seconds,
      pfa_C=best[1],pfa_validation_candidates=[dict(C=c,log_loss=float(v),fit_seconds=s) for v,c,m,s in fits],
      criterion='minimum validation log loss for PFA C; BKT parameters maximum training likelihood',
      protocol_sha256=hashlib.sha256((HERE/'protocol.json').read_bytes()).hexdigest())
    (HERE/'outputs/selection.json').write_text(json.dumps(selection,indent=2)+'\n')
    def predict(d,name):
        return {
          'global_accuracy':np.full(len(d[2]),rate),
          'skill_accuracy':skillrate[d[1]],
          'student_history':features[name][0][:,2],
          'student_skill_history':features[name][1],
          'bkt_default':trace(*d,n,DEFAULT),
          'bkt_calibrated':trace(*d,n,params),
          'pfa':pfa.predict_proba(features[name][2])[:,1],
        }
    start=time.perf_counter();val=predict(data['validation'],'validation');validation_seconds=time.perf_counter()-start
    start=time.perf_counter();pred=predict(data['test'],'test');all_predict_seconds=time.perf_counter()-start+history_seconds['test']
    dkt_meta=None
    if (private/'dkt_predictions.npz').exists():
        dkt=np.load(private/'dkt_predictions.npz');pred['dkt']=dkt['test'];val['dkt']=dkt['validation']
        dkt_meta=json.loads((HERE/'outputs/dkt.json').read_text())
    d=data['test'];y=d[2];students=d[0];num=int(students.max()+1)
    labels=list(pred)
    # Separate warm prediction costs; shared feature cost is included for history/PFA.
    functions={
      'global_accuracy':lambda:np.full(len(y),rate),'skill_accuracy':lambda:skillrate[d[1]],
      'student_history':lambda:histories(*d,n,rate,skillrate)[0][:,2],
      'student_skill_history':lambda:histories(*d,n,rate,skillrate)[1],
      'bkt_default':lambda:trace(*d,n,DEFAULT),'bkt_calibrated':lambda:trace(*d,n,params),
      'pfa':lambda:pfa.predict_proba(design(d[1],histories(*d,n,rate,skillrate)[0],n))[:,1]}
    timings={}
    for name,fn in functions.items():
        values=[]
        for _ in range(5):
            start=time.perf_counter();fn();values.append(time.perf_counter()-start)
        timings[name]=float(np.median(values))
    if dkt_meta:timings['dkt']=dkt_meta['predict_seconds']
    # Multiplicity weights are equivalent to concatenating sampled student
    # histories and preserve within-student dependence for every metric.
    rng=np.random.default_rng(cfg['seed']+10);boot={k:{m:[] for m in cfg['metrics']} for k in labels}
    for b in range(cfg['bootstrap_replicates']):
        weights=np.bincount(rng.integers(0,num,num),minlength=num)[students]
        for name,p in pred.items():
            vals=dict(accuracy=np.average((p>=.5)==y,weights=weights),roc_auc=roc_auc_score(y,p,sample_weight=weights),
              log_loss=log_loss(y,p,sample_weight=weights,labels=[0,1]),brier=np.average((p-y)**2,weights=weights))
            for metric,value in vals.items():boot[name][metric].append(float(value))
    results=[]
    for name,p in pred.items():
        item=dict(model=name,test=scores(y,p),validation=scores(data['validation'][2],val[name]),
          ci95={metric:np.quantile(values,[.025,.975]).tolist() for metric,values in boot[name].items()},
          paired_difference_from_default={metric:dict(mean=float(scores(y,p)[metric]-scores(y,pred['bkt_default'])[metric]),
            ci95=np.quantile(np.array(values)-np.array(boot['bkt_default'][metric]),[.025,.975]).tolist()) for metric,values in boot[name].items()},
          calibration=calibration(y,p),predict_seconds=timings[name],test_interactions_per_second=float(len(y)/max(timings[name],1e-9)),
          train_seconds=bkt_seconds if name=='bkt_calibrated' else best[3] if name=='pfa' else dkt_meta['train_seconds'] if name=='dkt' else 0.)
        fpr,tpr,_=roc_curve(y,p);indices=np.unique(np.linspace(0,len(fpr)-1,min(150,len(fpr))).astype(int));item['roc']=[dict(fpr=float(fpr[i]),tpr=float(tpr[i])) for i in indices]
        item['ece']=float(sum(v['count']*abs(v['observed']-v['predicted']) for v in item['calibration'])/len(y))
        results.append(item)
    np.savez_compressed(private/'test_predictions.npz',students=students,outcomes=y,**pred)
    result=dict(kind='empirical_predictive_validation',dataset=prep['dataset'],preprocessing=prep,models=results,selection=selection,
      bootstrap=dict(unit='student',replicates=cfg['bootstrap_replicates'],interval='paired percentile 95%; exploratory, no multiplicity correction',estimand='interaction-weighted predictive performance'),
      environment=dict(python=platform.python_version(),platform=platform.platform(),processor=platform.processor(),jit_warmup_seconds=jit,all_predictions_seconds=all_predict_seconds,validation_seconds=validation_seconds),
      deployed_model='bkt-default-v1',transfer_decision='Retain original BKT; Junyi exercise IDs are not validated SAT skills and external predictive accuracy establishes neither SAT calibration nor learning gains.',
      dkt=dkt_meta,
      limitations=['One student-disjoint split and one deterministically sampled external dataset; no independent replication.',
       'Exercise identifiers proxy skills; no validated alignment to the SAT skill framework.',
       'Logged problem outcome is not verified as first-attempt unaided accuracy.',
       'Conservative tied-time exclusion and history caps change the evaluated population.',
       'All models use earlier held-out learner responses online; this is not a zero-history test.',
       'BKT parameters are pooled, bounded training estimates; not validated mastery probabilities.',
       'Confidence intervals account for test-student sampling, not refitting or training/split uncertainty.',
       'Runtime is a local warm-CPU benchmark, not a deployed load test.',
       'ASSISTments full terms unverified and KDD access unresolved; neither was analysed.'])
    (HERE/'outputs/empirical.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps([dict(model=r['model'],**r['test']) for r in results],indent=2),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--private',type=Path,required=True);run(p.parse_args().private)
