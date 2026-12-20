"""Independent arithmetic, record-isolation and preservation audit.

Writes aggregate PASS evidence only; never exports identifiers or predictions.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from preservation import original_path

HERE=Path(__file__).resolve().parent

def run(private,baseline_manuscript=None):
    result=json.loads((HERE/'outputs/empirical.json').read_text());prep=result['preprocessing']
    audit=pd.read_csv(private/'ordering_audit.csv',dtype={'uuid':str,'ucid':str,'upid':str})
    sets={s:set(audit.loc[audit.split==s,'uuid']) for s in ['train','validation','test']}
    assert not (sets['train']&sets['test'] or sets['train']&sets['validation'] or sets['test']&sets['validation'])
    assert not audit.duplicated(['uuid','time']).any()
    assert (audit.groupby('uuid',sort=False).time.apply(lambda s:s.is_monotonic_increasing)).all()
    assert audit.groupby('uuid').size().between(10,200).all()
    for name,info in prep['splits'].items():
        assert len(sets[name])==info['students'];assert (audit.split==name).sum()==info['interactions']
    vocabulary={k:i+1 for i,k in enumerate(sorted(audit.loc[audit.split=='train','ucid'].unique()))}
    assert len(vocabulary)+1==prep['nskills']
    for split in ['train','validation','test']:
        expected=audit.loc[audit.split==split,'ucid'].map(vocabulary).fillna(0).to_numpy(dtype=np.int64)
        np.testing.assert_array_equal(expected,np.load(private/(split+'.npz'))['skills'])
    raw=np.load(private/'test.npz');pred=np.load(private/'test_predictions.npz');y=pred['outcomes'];npos=y.sum();nneg=len(y)-npos
    checks=[]
    for m in result['models']:
        p=pred[m['model']];assert np.isfinite(p).all();assert ((p>0)&(p<1)).all()
        auc=(rankdata(p)[y==1].sum()-npos*(npos+1)/2)/(npos*nneg)
        manual=dict(accuracy=float(((p>=.5)==y).mean()),roc_auc=float(auc),
          log_loss=float(-(y*np.log(p)+(1-y)*np.log1p(-p)).mean()),brier=float(((p-y)**2).mean()))
        for key,v in manual.items():assert abs(v-m['test'][key])<1e-7,(m['model'],key,v,m['test'][key])
        assert sum(b['count'] for b in m['calibration'])==len(y)
        checks.append(m['model'])
    # Reproduce Brier cluster CIs independently with weighted student sums.
    rng=np.random.default_rng(20261230);ids=pred['students'];n=int(ids.max()+1);cnt=np.bincount(ids)
    sums={m['model']:np.bincount(ids,weights=(pred[m['model']]-y)**2,minlength=n) for m in result['models']}
    values={name:[] for name in sums}
    for _ in range(200):
        sample=rng.integers(0,n,n);den=cnt[sample].sum()
        for name,v in sums.items():values[name].append(float(v[sample].sum()/den))
    for m in result['models']:
        np.testing.assert_allclose(np.quantile(values[m['model']],[.025,.975]),m['ci95']['brier'],atol=1e-8)
    # Default predictor independently recalculated using the exact deployed function.
    sys.path.insert(0,str(HERE.parents[1]/'backend'))
    from app.services.bkt import update_mastery
    previous=-1;state={};expected=[]
    for sid,k,outcome in zip(raw['students'],raw['skills'],raw['outcomes']):
        if sid!=previous:state={};previous=sid
        p=state.get(int(k),.25) if k else .25
        expected.append(.9*p+.2*(1-p));state[int(k)]=update_mastery(p,bool(outcome))
    np.testing.assert_allclose(expected,pred['bkt_default'],atol=1e-12)
    manifest=json.loads((HERE/'preservation_manifest.json').read_text());root=HERE.parents[3]
    for entry in manifest:
        assert hashlib.sha256(original_path(root,entry,baseline_manuscript).read_bytes()).hexdigest()==entry['sha256'],entry['path']
    # Describe first-encounter/repeat differences post hoc; no retuning.
    encountered=set();cold=[]
    for sid,k in zip(raw['students'],raw['skills']):
        key=(int(sid),int(k));cold.append(key not in encountered);encountered.add(key)
    cold=np.array(cold);strata={}
    for label,mask in [('first_student_skill_encounter',cold),('repeat_student_skill_encounter',~cold)]:
        strata[label]=dict(interactions=int(mask.sum()),positive_rate=float(y[mask].mean()),models={})
        for name in checks:
            p=pred[name][mask];ys=y[mask]
            strata[label]['models'][name]=dict(accuracy=float(((p>=.5)==ys).mean()),brier=float(((p-ys)**2).mean()))
    output=dict(status='PASS',checked_models=checks,checks=['Student partitions disjoint','Strict ordered timestamp representatives','10–200 event eligibility','Training-only skill vocabulary independently reconstructed','All four metrics independently recalculated','Brier student-cluster intervals independently reproduced','Default predictions match unchanged backend','All 44 preservation hashes unchanged'],preserved_files=len(manifest),post_hoc_strata=strata)
    (HERE/'outputs/verification.json').write_text(json.dumps(output,indent=2)+'\n');print(json.dumps({k:v for k,v in output.items() if k!='post_hoc_strata'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--private',type=Path,required=True);p.add_argument('--baseline-manuscript',type=Path);a=p.parse_args();run(a.private,a.baseline_manuscript)
