import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.database import connect
from app.services.model_validation import current_model

def test_published_validation_is_aggregate_and_read_only():
    with TestClient(app) as c:
        with connect() as db:
            before={t:db.execute(f'SELECT COUNT(*) AS n FROM {t}').fetchone()['n'] for t in ['students','attempts','mastery']}
        response=c.get('/api/model-validation');assert response.status_code==200
        data=response.json()
        assert data['schemaVersion']==1
        assert data['currentModel']['version']=='bkt-default-v1'
        assert data['currentModel']['parameters']==dict(p_init=.25,p_learn=.12,p_guess=.2,p_slip=.1)
        assert data['empirical']['preprocessing']['splits']['test']['students']==253
        assert {m['model'] for m in data['empirical']['models']}=={'global_accuracy','skill_accuracy','student_history','student_skill_history','bkt_default','bkt_calibrated','pfa','dkt'}
        assert data['empirical']['kind']=='empirical_predictive_validation'
        assert data['synthetic']['kind']=='synthetic'
        assert data['verification']['status']=='PASS'
        def inspect(value):
            if isinstance(value,dict):
                assert not set(value)&{'uuid','studentId','student_id','predictions','user_answer','userId'}
                for v in value.values():inspect(v)
            if isinstance(value,list):
                for v in value:inspect(v)
        inspect(data)
        with connect() as db:
            after={t:db.execute(f'SELECT COUNT(*) AS n FROM {t}').fetchone()['n'] for t in before}
        assert before==after

def test_unsupported_model_version_fails_closed(monkeypatch):
    monkeypatch.setenv('MATHMIND_KT_MODEL','junyi-calibrated-do-not-deploy')
    with pytest.raises(ValueError,match='Unsupported'):current_model()

def test_public_and_api_research_payloads_match():
    root=Path(__file__).resolve().parents[2]
    backend=json.loads((root/'backend/data/model_validation.json').read_text(encoding='utf-8'))
    public=json.loads((root/'public/model-validation/results.json').read_text(encoding='utf-8'))
    assert public==backend
    assert public['sourceHashes']['protocol.json']==public['empirical']['selection']['protocol_sha256']
    for m in public['empirical']['models']:
        assert sum(b['count'] for b in m['calibration'])==12542
