"""Read-only, aggregate research publication; never loads external learner rows.

The original BKT implementation remains the only enabled production model.
Externally fitted parameters are descriptive research artifacts, not defaults.
"""
import json
import os
from pathlib import Path
from app.services.bkt import PARAMS

BASELINE_VERSION = 'bkt-default-v1'

def current_model():
    version = os.getenv('MATHMIND_KT_MODEL', BASELINE_VERSION)
    if version != BASELINE_VERSION:
        raise ValueError('Unsupported knowledge-tracing model; use bkt-default-v1')
    return {
        'version': version,
        'baselineVersion': BASELINE_VERSION,
        'parameters': {'p_init': PARAMS.p_init, 'p_learn': PARAMS.p_learn,
                       'p_guess': PARAMS.p_guess, 'p_slip': PARAMS.p_slip},
        'status': 'Original uncalibrated defaults retained; SAT transfer unestablished',
        'recordPolicy': 'No mastery records were migrated or reinterpreted. Historical rows without a stored version are not claimed to carry a new per-row version label.',
        'rollback': 'MATHMIND_KT_MODEL=bkt-default-v1. No externally fitted model is enabled.',
    }

def published_validation():
    path = Path(__file__).resolve().parents[2] / 'data' / 'model_validation.json'
    with path.open(encoding='utf-8') as handle:
        result = json.load(handle)
    result['currentModel'] = current_model()
    return result
