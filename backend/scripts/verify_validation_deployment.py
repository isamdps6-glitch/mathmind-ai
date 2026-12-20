"""Read-only validation publication checks, separate from staging write smoke."""
import argparse,json
from pathlib import Path
from urllib.request import urlopen
from urllib.request import Request
from urllib.error import HTTPError

def verify(base,frontend=None):
    ui=(frontend or base).rstrip('/');base=base.rstrip('/');checks=[]
    def get(url):
        with urlopen(url,timeout=60) as response:return response.read(),response.headers.get('Content-Type','')
    body,_=get(base+'/api/model-validation');data=json.loads(body)
    assert data['schemaVersion']==1 and data['verification']['status']=='PASS'
    assert data['currentModel']['version']=='bkt-default-v1'
    assert data['currentModel']['parameters']==dict(p_init=.25,p_learn=.12,p_guess=.20,p_slip=.10)
    assert data['empirical']['kind']=='empirical_predictive_validation' and data['synthetic']['kind']=='synthetic'
    assert len(data['empirical']['models'])==8
    assert data['empirical']['preprocessing']['splits']['test']['interactions']==12542
    assert data['synthetic']['replicates']==100 and len(data['synthetic']['results'])==48
    checks.append('Verified aggregate API, eight empirical models, 48 ablation summaries and unchanged BKT version')
    public,_=get(ui+'/model-validation/results.json');expected={k:v for k,v in data.items() if k!='currentModel'}
    assert json.loads(public)==expected
    checks.append('Public downloadable results exactly match the backend aggregate snapshot')
    text,kind=get(ui+'/model-validation/report.md');assert b'## Held-out empirical findings' in text and b'ASSISTments' in text
    assert 'html' not in kind
    for name in ['empirical_roc_calibration','synthetic_ablations']:
        png,kind=get(ui+f'/model-validation/figures/{name}.png');assert png.startswith(b'\x89PNG\r\n\x1a\n')
        svg,kind=get(ui+f'/model-validation/figures/{name}.svg');assert b'<svg' in svg[:1000]
    checks.append('Methodology and all four standalone empirical/synthetic figure files load')
    html,_=get(ui+'/research');assert b'<div id="root">' in html
    checks.append('Research direct-route reload serves the production SPA')
    statuses=[]
    for token in [None,'invalid-staging-verification-token']:
        for endpoint in ['/api/research-admin/analytics','/api/research-admin/export']:
            req=Request(base+endpoint,headers={'X-Research-Token':token} if token else {})
            try:
                with urlopen(req,timeout=60) as response:status=response.status
            except HTTPError as error:status=error.code
            assert status in [403,503],(endpoint,status)
            statuses.append(status)
    checks.append('Administrator analytics and exports reject missing/invalid tokens (403 or disabled 503)')
    return dict(baseUrl=base,frontendUrl=ui,checks=checks,passed=len(checks))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base_url');p.add_argument('--frontend');p.add_argument('--output');a=p.parse_args()
    result=verify(a.base_url,a.frontend);text=json.dumps(result,indent=2)
    if a.output:Path(a.output).write_text(text+'\n',encoding='utf-8')
    print(text)
