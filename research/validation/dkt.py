"""Small CPU DKT benchmark; not a production model or a reproduction of a paper."""
import argparse,copy,json,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from sklearn.metrics import log_loss

HERE=Path(__file__).resolve().parent

class DKT(nn.Module):
    def __init__(self,n,embedding=32,hidden=32):
        super().__init__();self.embedding=nn.Embedding(2*n+1,embedding)
        self.gru=nn.GRU(embedding,hidden,batch_first=True)
        self.weight=nn.Embedding(n,hidden);self.bias=nn.Embedding(n,1)
        nn.init.zeros_(self.bias.weight)
    def forward(self,inputs,skills):
        h,_=self.gru(self.embedding(inputs))
        return (h*self.weight(skills)).sum(-1)+self.bias(skills).squeeze(-1)

def sequences(path):
    d=np.load(path);sid=d['students'];starts=np.r_[0,np.flatnonzero(np.diff(sid))+1];ends=np.r_[starts[1:],len(sid)]
    length=max(ends-starts);n=len(starts)
    x=np.zeros((n,length),dtype=np.int64);k=x.copy();y=np.zeros((n,length),dtype=np.float32);mask=np.zeros((n,length),dtype=bool)
    for j,(a,b) in enumerate(zip(starts,ends)):
        size=b-a;ks=d['skills'][a:b];ys=d['outcomes'][a:b]
        k[j,:size]=ks;y[j,:size]=ys;mask[j,:size]=True
        tokens=1+2*ks+ys;tokens[ks==0]=0
        x[j,1:size]=tokens[:-1]
    return tuple(torch.from_numpy(a) for a in [x,k,y,mask])

def predict(model,data,batch_size,rate):
    model.eval();pieces=[]
    with torch.no_grad():
        for a in range(0,len(data[0]),batch_size):
            x,k,y,mask=(v[a:a+batch_size] for v in data)
            q=torch.sigmoid(model(x,k));q[k==0]=rate;pieces.append(q[mask].numpy())
    return np.concatenate(pieces)

def run(private):
    config=json.loads((HERE/'protocol.json').read_text());cfg=config['dkt'];torch.set_num_threads(cfg['cpu_threads'])
    torch.manual_seed(cfg['seed']);np.random.seed(cfg['seed']);torch.use_deterministic_algorithms(True)
    n=json.loads((HERE/'outputs/preprocessing.json').read_text())['nskills']
    data={s:sequences(private/(s+'.npz')) for s in ['train','validation','test']}
    rate=float(np.load(private/'train.npz')['outcomes'].mean());yv=np.load(private/'validation.npz')['outcomes']
    model=DKT(n,cfg['embedding'],cfg['hidden']);opt=torch.optim.Adam(model.parameters(),lr=cfg['learning_rate'])
    best_loss=float('inf');best=None;epochs=[];start=time.perf_counter();rng=np.random.default_rng(cfg['seed'])
    for epoch in range(cfg['epochs']):
        model.train();order=rng.permutation(len(data['train'][0]));losses=[]
        for a in range(0,len(order),cfg['batch_size']):
            ix=order[a:a+cfg['batch_size']];x,k,y,mask=(v[ix] for v in data['train'])
            opt.zero_grad();logits=model(x,k);loss=nn.functional.binary_cross_entropy_with_logits(logits[mask],y[mask]);loss.backward();nn.utils.clip_grad_norm_(model.parameters(),5);opt.step();losses.append(float(loss.detach()))
        q=predict(model,data['validation'],cfg['batch_size'],rate);v=float(log_loss(yv,q));epochs.append(dict(epoch=epoch+1,train_batch_mean_loss=float(np.mean(losses)),validation_log_loss=v))
        if v<best_loss:best_loss=v;best=copy.deepcopy(model.state_dict());selected=epoch+1
        print('DKT epoch',epoch+1,'validation log loss',v,flush=True)
    train_seconds=time.perf_counter()-start;model.load_state_dict(best)
    torch.save(best,private/'dkt_state.pt')
    # Parameters and epoch are frozen. Test outcomes are not read for scoring here.
    qv=predict(model,data['validation'],cfg['batch_size'],rate)
    times=[]
    for _ in range(3):
        start=time.perf_counter();qt=predict(model,data['test'],cfg['batch_size'],rate);times.append(time.perf_counter()-start)
    np.savez_compressed(private/'dkt_predictions.npz',validation=qv,test=qt)
    result=dict(architecture='32-dimensional response embedding; one-layer 32-unit causal GRU; per-skill output',
      parameters=sum(p.numel() for p in model.parameters()),selected_epoch=selected,epochs=epochs,train_seconds=train_seconds,
      predict_seconds=float(np.median(times)),cpu_threads=cfg['cpu_threads'],torch=torch.__version__,seed=cfg['seed'],
      limitations='Small prespecified CPU implementation with five epochs, not a tuned state-of-the-art DKT result. No SAT transfer.')
    (HERE/'outputs/dkt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--private',type=Path,required=True);run(p.parse_args().private)
