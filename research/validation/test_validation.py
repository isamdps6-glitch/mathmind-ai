import importlib.util,json,sys,unittest
from pathlib import Path
import numpy as np
from models import DEFAULT,trace,histories
from ablation import increment,simulate
from preservation import original_path

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
sys.path.insert(0,str(REPO/'backend'))
from app.services.bkt import update_mastery,BKTParameters

class ValidationTests(unittest.TestCase):
    def test_dkt_is_causal_before_response(self):
        try:
            import torch
            from dkt import DKT,sequences,predict
        except ImportError:
            self.skipTest('Optional PyTorch CPU dependencies are not installed')
        import tempfile
        torch.set_num_threads(2);torch.manual_seed(13)
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a.npz';b=Path(d)/'b.npz'
            y=np.arange(20)%2;changed=y.copy();changed[9:]=1-y[9:]
            for path,outcome in [(a,y),(b,changed)]:
                np.savez(path,students=np.zeros(20,dtype=np.int64),skills=np.ones(20,dtype=np.int64),outcomes=outcome)
            m=DKT(2);first=predict(m,sequences(a),32,.5);second=predict(m,sequences(b),32,.5)
            np.testing.assert_array_equal(first[:10],second[:10])
            self.assertGreater(float(np.max(np.abs(first[10:]-second[10:]))),0)
    def test_default_trace_matches_versioned_backend(self):
        rng=np.random.default_rng(31);y=rng.integers(0,2,100);skills=rng.integers(1,5,100);sid=np.zeros(100,dtype=np.int64)
        q=trace(sid,skills,y,5,DEFAULT);state=np.full(5,.25)
        for i in range(100):
            self.assertAlmostEqual(q[i],state[skills[i]]*.9+(1-state[skills[i]])*.2,places=12)
            state[skills[i]]=update_mastery(state[skills[i]],bool(y[i]))
    def test_future_labels_cannot_change_past_predictions(self):
        s=np.zeros(20,dtype=np.int64);k=np.ones(20,dtype=np.int64);y=np.arange(20)%2
        changed=y.copy();changed[9:]=1-y[9:]
        np.testing.assert_array_equal(trace(s,k,y,2,DEFAULT)[:10],trace(s,k,changed,2,DEFAULT)[:10])
        rates=np.array([.5,.6]);a=histories(s,k,y,2,.5,rates);b=histories(s,k,changed,2,.5,rates)
        np.testing.assert_array_equal(a[0][:10],b[0][:10]);np.testing.assert_array_equal(a[1][:10],b[1][:10])
    def test_student_state_resets(self):
        q=trace(np.array([0,0,1]),np.ones(3,dtype=np.int64),np.ones(3,dtype=np.int64),2,DEFAULT)
        self.assertEqual(q[0],q[2]);self.assertGreater(q[1],q[0])
    def test_unknown_skills_do_not_pool_mastery(self):
        q=trace(np.zeros(3,dtype=np.int64),np.zeros(3,dtype=np.int64),np.ones(3,dtype=np.int64),1,DEFAULT)
        np.testing.assert_array_equal(q,np.full(3,.375))
    def test_calibrated_trace_against_independent_backend_updates(self):
        p=np.array([.4,.03,.15,.08]);params=BKTParameters(*p);state=p[0];y=np.array([1,0,0,1,1])
        q=trace(np.zeros(5,dtype=np.int64),np.ones(5,dtype=np.int64),y,2,p)
        for i,c in enumerate(y):
            self.assertAlmostEqual(q[i],state*(1-p[3])+(1-state)*p[2]);state=update_mastery(state,bool(c),params)
    def test_ablation_learning_matches_original(self):
        spec=importlib.util.spec_from_file_location('preserved_simulator',REPO/'research/analysis/simulate_study.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
        for theta in [.02,.25,.5,.98]:
            for name,shift in m.DIFF_SHIFT.items():
                for bonus in [0,.12,.25,.5,.75]:
                    self.assertAlmostEqual(increment(theta,shift,bonus),m.learning_increment(theta,name,m.SimConfig(adaptive_advantage=bonus),True),places=14)
    def test_synthetic_hard_null_is_identical(self):
        r=np.random.default_rng(21);theta=r.uniform(.1,.6,(3,4));args=(theta,r.random((3,60)),r.random((3,60)),r.integers(0,4,(3,60)),r.random((3,4,5)))
        a=simulate(*args,False,False,0.,DEFAULT);b=simulate(*args,False,False,0.,DEFAULT)
        np.testing.assert_array_equal(a,b);np.testing.assert_array_equal(theta,args[0])
    def test_preservation_manifest(self):
        import hashlib
        root=HERE.parents[3]
        for entry in json.loads((HERE/'preservation_manifest.json').read_text()):
            path=original_path(root,entry)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),entry['sha256'],entry['path'])

if __name__=='__main__':unittest.main()
