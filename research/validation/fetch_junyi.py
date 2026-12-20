"""Fetch two public publisher v9 files; no accounts, learner profiles or mirrors."""
import argparse,hashlib,json,time,urllib.request
from pathlib import Path

EXPECTED={'Info_Content.csv':('f4ecd9d60f17bbe1e2fe84af7aade405297844e9173abd899278708f3455743e',389397),
 'Log_Problem.csv':('1418b6ad219a437a1b884ace60586f39f01456993f169e90749770ab055084a3',1612248609)}

def run(folder):
    folder.mkdir(parents=True,exist_ok=True)
    for name,(sha,size) in EXPECTED.items():
        url='https://www.kaggle.com/api/v1/datasets/download/junyiacademy/learning-activity-public-dataset-by-junyi-academy/'+name+'?datasetVersionNumber=9'
        target=folder/(name+'.download')
        if not target.exists():
            with urllib.request.urlopen(url,timeout=60) as response,target.open('wb') as out:
                while chunk:=response.read(1024*1024):out.write(chunk)
        digest=hashlib.file_digest(target.open('rb'),'sha256').hexdigest()
        if digest!=sha or target.stat().st_size!=size:raise ValueError('Publisher artifact changed: '+name)
        (folder/(name+'.receipt.json')).write_text(json.dumps(dict(source=url,bytes=size,sha256=digest),indent=2)+'\n')
        print(name,'verified',size,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);run(p.parse_args().raw)
