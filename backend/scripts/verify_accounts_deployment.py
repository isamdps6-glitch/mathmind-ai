"""Account smoke using new synthetic QA accounts only; never claim legacy records.

Credentials stay in memory and are not emitted. Does not enrol research subjects.
Existing student records and server configuration are never read or changed.
"""
import argparse
import json
import secrets
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4


def verify(base):
    base = base.rstrip('/')
    checks = []
    def call(path, method='GET', body=None, token=None, expected=200):
        req = Request(base+path,method=method,data=json.dumps(body).encode() if body is not None else None,
                      headers={'Content-Type':'application/json',**({'X-Student-Token':token} if token else {})})
        try:
            with urlopen(req,timeout=60) as response:
                status=response.status; data=json.load(response)
                assert response.headers.get('Cache-Control') == 'no-store'
        except HTTPError as exc:
            status=exc.code; data=json.load(exc)
        assert status == expected, (method,path,status,expected)
        return data
    assert call('/api/health')['studentAuth'] == 'accounts_required'
    checks.append('Mandatory account enforcement enabled')
    live_sessions=[]
    try:
        password=secrets.token_urlsafe(24)
        username='qa_account_'+uuid4().hex[:12]
        account=call('/api/auth/register','POST',{'username':username,'password':password,'name':'QA account verification'},expected=201)
        live_sessions.append(account['token']); aid=account['student']['id']; token=account['token']
        second=call('/api/auth/register','POST',{'username':'qa_other_'+uuid4().hex[:12],'password':secrets.token_urlsafe(24),'name':'QA isolated learner'},expected=201)
        live_sessions.append(second['token']); bid=second['student']['id']
        assert aid != bid and aid != 'stu_001'
        checks.append('Registration allocates distinct fresh learner identities')
        assert call('/api/auth/me',token=token)['student']['id'] == aid
        assert not call('/api/study/'+aid,token=token)['preferences']['completed']
        checks.append('Identity restoration and fresh onboarding work')
        for endpoint in ['dashboard','skills','sessions','insights','study','review','research/export','research/consent']:
            call(f'/api/{endpoint}/{aid}',expected=403)
            call(f'/api/{endpoint}/{aid}',token=second['token'],expected=403)
        checks.append('Anonymous and cross-account reads denied on all principal learner surfaces')
        call('/api/study/'+aid+'/settings','PUT',{'goalScore':770},token=second['token'],expected=403)
        call('/api/attempts','POST',{'studentId':aid,'questionId':'alg_001','selectedOptionId':'a','timeSpentSeconds':10},token=second['token'],expected=403)
        call('/api/bookmarks/'+aid+'/alg_001','PUT',{'active':True},token=second['token'],expected=403)
        checks.append('Cross-account plan, answer and bookmark writes denied')
        call('/api/study/'+aid+'/settings','PUT',{'goalScore':770},token=token)
        call('/api/bookmarks/'+aid+'/alg_001','PUT',{'active':True},token=token)
        assert call('/api/study/'+bid,token=second['token'])['settings']['goalScore'] != 770
        assert not call('/api/bookmarks/'+bid+'/alg_001',token=second['token'])['bookmarked']
        checks.append('Saved goals and bookmarks remain isolated')
        test=call('/api/tests/'+aid,'POST',{'mode':'mixed','count':5},token=token,expected=201)
        call('/api/tests/'+aid+'/'+test['id'],token=second['token'],expected=403)
        call('/api/tests/'+bid+'/'+test['id'],token=second['token'],expected=404)
        checks.append('Test session ID cannot cross account ownership')
        login=call('/api/auth/login','POST',{'username':username,'password':password})
        live_sessions.append(login['token'])
        assert call('/api/study/'+aid,token=login['token'])['settings']['goalScore'] == 770
        assert call('/api/bookmarks/'+aid+'/alg_001',token=login['token'])['bookmarked']
        checks.append('Independent login reads the same persisted personal work')
        new_password=secrets.token_urlsafe(24)
        recovery={'username':username,'password':new_password,'recoveryCode':account['recoveryCode']}
        replacement=call('/api/auth/recover','POST',recovery)
        assert replacement['recoveryCode'] != account['recoveryCode']
        call('/api/auth/me',token=token,expected=401)
        call('/api/auth/me',token=login['token'],expected=401)
        call('/api/auth/recover','POST',recovery,expected=401)
        call('/api/auth/login','POST',{'username':username,'password':password},expected=401)
        checks.append('Single-use recovery rotates its code and revokes every old session')
        login=call('/api/auth/login','POST',{'username':username,'password':new_password})
        live_sessions.append(login['token'])
        assert call('/api/tests/'+aid+'/'+test['id'],token=login['token'])['id'] == test['id']
        call('/api/auth/logout-all','POST',token=login['token'])
        call('/api/auth/me',token=login['token'],expected=401)
        call('/api/auth/logout','POST',token=second['token'])
        call('/api/auth/me',token=second['token'],expected=401)
        checks.append('Recovered account retains work; single/all-session logout revoke access')
    finally:
        for token in live_sessions:
            try: call('/api/auth/logout','POST',token=token)
            except AssertionError: pass  # Already revoked by recovery/logout.
    return {'baseUrl':base,'checks':checks,'passed':len(checks),'scope':'new synthetic QA accounts only; no research enrolment or existing student writes'}


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('base_url');parser.add_argument('--output');args=parser.parse_args()
    text=json.dumps(verify(args.base_url),indent=2)
    if args.output: Path(args.output).write_text(text+'\n',encoding='utf-8')
    print(text)
