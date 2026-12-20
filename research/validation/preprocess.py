"""Stream official Junyi v9, sample whole students, then order histories.

No demographic file is downloaded. IDs and interaction rows remain private.
"""
import argparse,hashlib,json,time,zipfile
from pathlib import Path
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent

def student_bucket(value, salt, modulus):
    return int.from_bytes(hashlib.sha256((str(salt)+':'+value).encode()).digest()[:8],'big')%modulus

def run(raw,private):
    cfg=json.loads((HERE/'protocol.json').read_text());start=time.perf_counter()
    content=pd.read_csv(raw/'Info_Content.csv.download',dtype=str)
    skills=set(content.loc[content.subject=='math','ucid'])
    chunks=[];seen=0;selected=0;cache={}
    with zipfile.ZipFile(raw/'Log_Problem.csv.download') as z,z.open('Log_Problem.csv') as stream:
        for chunk in pd.read_csv(stream,chunksize=250000,usecols=['timestamp_TW','uuid','ucid','upid','is_correct'],dtype=str):
            chunk['ordinal']=np.arange(seen,seen+len(chunk));seen+=len(chunk)
            for sid in chunk.uuid.dropna().unique():
                if sid not in cache:cache[sid]=student_bucket(sid,cfg['seed'],cfg['student_sample_modulus'])==cfg['student_sample_remainder']
            chunk=chunk.loc[chunk.uuid.map(cache).fillna(False)].copy();selected+=len(chunk);chunks.append(chunk)
            if seen%2000000==0:print('scanned',seen,flush=True)
    data=pd.concat(chunks,ignore_index=True);audit=dict(source_rows=seen,source_students=len(cache),sampled_rows=selected,sampled_students=int(data.uuid.nunique()))
    def exclude(mask,label):
        nonlocal data
        audit[label]=int(mask.sum());data=data.loc[~mask].copy()
    exclude(data[['uuid','ucid','upid','timestamp_TW','is_correct']].isna().any(axis=1),'missing_required')
    exclude(~data.ucid.isin(skills),'non_math_or_unknown_content')
    exclude(~data.is_correct.isin(['True','False']),'invalid_outcome')
    data['time']=pd.to_datetime(data.timestamp_TW.str.replace(' UTC','',regex=False),format='%Y-%m-%d %H:%M:%S',errors='coerce')
    exclude(data.time.isna(),'invalid_timestamp')
    key=['uuid','ucid','upid','timestamp_TW']
    conflict=data.groupby(key).is_correct.transform('nunique')>1
    exclude(conflict,'conflicting_event_key_outcomes')
    exclude(data.duplicated(key),'duplicate_event_keys')
    audit['events_in_tied_timestamp_batches']=int(data.duplicated(['uuid','time'],keep=False).sum())
    # Publisher timestamps are coarse: never manufacture an order from rows
    # that are sorted by response outcome. Select ONE representative per time
    # batch using an outcome-independent digest of exercise/problem IDs.
    # Other events are not allowed into later model histories either.
    data['tie_priority']=[hashlib.sha256((a+':'+b).encode()).hexdigest() for a,b in zip(data.ucid,data.upid)]
    data=data.sort_values(['uuid','time','tie_priority'],kind='stable')
    exclude(data.duplicated(['uuid','time']),'timestamp_batch_representatives_excluded')
    data=data.sort_values(['uuid','time','ordinal'],kind='stable')
    before=len(data);data=data.groupby('uuid',sort=False).head(cfg['maximum_history']).copy();audit['history_cap_excluded']=before-len(data)
    counts=data.groupby('uuid').size();allowed=set(counts[counts>=cfg['minimum_history']].index)
    exclude(~data.uuid.isin(allowed),'short_history_events')
    # Split uses an independently salted stable student hash; not outcomes.
    split={sid:('train' if (b:=student_bucket(sid,cfg['seed']+1,100))<70 else 'validation' if b<85 else 'test') for sid in allowed}
    train=data.loc[data.uuid.map(split)=='train'];vocab={s:i+1 for i,s in enumerate(sorted(train.ucid.unique()))}
    private.mkdir(parents=True,exist_ok=True);summary={}
    for name in ['train','validation','test']:
        part=data.loc[data.uuid.map(split)==name].copy()
        ids=pd.factorize(part.uuid,sort=True)[0].astype(np.int64);ks=part.ucid.map(vocab).fillna(0).to_numpy(dtype=np.int64);y=(part.is_correct=='True').to_numpy(dtype=np.int64)
        np.savez_compressed(private/(name+'.npz'),students=ids,skills=ks,outcomes=y)
        summary[name]=dict(students=int(part.uuid.nunique()),interactions=len(part),positive_rate=float(y.mean()),unknown_skill_events=int((ks==0).sum()))
    # Private audit allows independent split/chronology checking without ever
    # publishing raw student identifiers or timestamps.
    data['split']=data.uuid.map(split)
    data[['uuid','ucid','upid','time','ordinal','split']].to_csv(private/'ordering_audit.csv',index=False)
    receipts={}
    for name in ['Info_Content.csv','Log_Problem.csv']:
        r=json.loads((raw/(name+'.receipt.json')).read_text());receipts[name]={k:r[k] for k in ['source','bytes','sha256']}
    result=dict(dataset='Junyi Academy Online Learning Activity Dataset v9',license='CC BY-NC-SA 4.0',source='https://www.kaggle.com/datasets/junyiacademy/learning-activity-public-dataset-by-junyi-academy',
        attribution='P. J. Chen, M. E. Hsieh, T. Y. Tsai (2020), Junyi Academy Foundation',
        transformations='Deterministic whole-student 1/20 sample; math exercise IDs used as single-skill proxies; one outcome-blind hashed representative per student/timestamp batch; first 200 eligible events; minimum 10 events; student-disjoint split.',
        outcome='Logged is_correct for a problem record; not established as first-attempt unaided correctness.',
        timestamp_note='Publisher field timestamp_TW is used for relative order only; no claim about absolute timezone.',
        audit=audit,splits=summary,nskills=len(vocab)+1,receipts=receipts,elapsed_seconds=time.perf_counter()-start)
    output=HERE/'outputs';output.mkdir(exist_ok=True);(output/'preprocessing.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--private',type=Path,required=True);a=p.parse_args();run(a.raw,a.private)
