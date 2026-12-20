"""Prequential predictors: no current outcome is used before prediction."""
import numpy as np
from numba import njit
from scipy.optimize import minimize
from scipy import sparse
from sklearn.linear_model import LogisticRegression

DEFAULT = np.array([.25, .12, .20, .10])

@njit(cache=True)
def trace(students, skills, outcomes, nskills, params):
    pred = np.empty(len(outcomes)); state = np.full(nskills, params[0]); previous = -1
    for i in range(len(outcomes)):
        if students[i] != previous:
            state[:] = params[0]; previous = students[i]
        k = skills[i]
        if k == 0: state[k] = params[0]  # unseen skills never share a pooled state
        guess, slip = params[2], params[3]
        pred[i] = state[k] * (1 - slip) + (1 - state[k]) * guess
        p = min(max(state[k], 1e-6), 1 - 1e-6)
        num = p * ((1 - slip) if outcomes[i] else slip)
        den = num + (1-p) * (guess if outcomes[i] else (1-guess))
        post = num / den
        state[k] = post + (1-post) * params[1]
    return pred

def fit_bkt(data, nskills, config):
    def loss(p):
        q = np.clip(trace(*data, nskills, p), 1e-12, 1-1e-12)
        y = data[2]
        return -np.mean(y*np.log(q)+(1-y)*np.log1p(-q))
    rng = np.random.default_rng(config['seed'])
    bounds = config['bkt_bounds']
    starts = [DEFAULT] + [np.array([rng.uniform(a,b) for a,b in bounds]) for _ in range(config['bkt_starts']-1)]
    fits = [minimize(loss, p, bounds=bounds, method='L-BFGS-B', options={'maxiter':200, 'ftol':1e-10}) for p in starts]
    best = min(fits, key=lambda f:f.fun)
    return best.x, [{'converged':bool(f.success),'loss':float(f.fun),'parameters':f.x.tolist()} for f in fits]

@njit(cache=True)
def histories(students, skills, outcomes, nskills, global_rate, skill_rates):
    """Smoothed learner history and learner-skill PFA counts, before update."""
    x=np.zeros((len(outcomes),4)); sr=np.empty(len(outcomes)); previous=-1
    success=np.zeros(nskills); failure=np.zeros(nskills); total=0.; correct=0.
    for i in range(len(outcomes)):
        if students[i] != previous:
            success[:]=0; failure[:]=0; total=0.; correct=0.; previous=students[i]
        k=skills[i]
        if k == 0: success[k]=0;failure[k]=0
        x[i,0]=np.log1p(success[k]);x[i,1]=np.log1p(failure[k])
        x[i,2]=(correct+5*global_rate)/(total+5)
        x[i,3]=np.log1p(total)
        sr[i]=(success[k]+5*skill_rates[k])/(success[k]+failure[k]+5)
        success[k]+=outcomes[i];failure[k]+=1-outcomes[i];total+=1;correct+=outcomes[i]
    return x,sr

def design(skills, features, nskills):
    # PFA: skill-specific intercept, success slope and failure slope, plus
    # two common learner-history terms; regularized to handle sparse skills.
    rows=np.arange(len(skills)); ones=np.ones(len(skills))
    return sparse.hstack([
        sparse.csr_matrix((ones,(rows,skills)),shape=(len(rows),nskills)),
        sparse.csr_matrix((features[:,0],(rows,skills)),shape=(len(rows),nskills)),
        sparse.csr_matrix((features[:,1],(rows,skills)),shape=(len(rows),nskills)),
        sparse.csr_matrix(features[:,2:]),
    ],format='csr')

def fit_pfa(x,y,c):
    return LogisticRegression(C=c,solver='liblinear',max_iter=500,random_state=20261220).fit(x,y)
