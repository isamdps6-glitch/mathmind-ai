"""Portable stdlib verification of an unpacked MathMind release archive."""
import argparse,csv,hashlib,json,zipfile
from pathlib import Path

def verify(root):
    manifest=json.loads((root/'SHA256SUMS.json').read_text(encoding='utf-8'))
    for name,digest in manifest.items():
        rel=Path(name)
        assert not rel.is_absolute() and '..' not in rel.parts
        p=(root/rel).resolve();assert p.is_relative_to(root.resolve())
        assert hashlib.sha256(p.read_bytes()).hexdigest()==digest,name
    source=root/'source'
    e=json.loads((source/'research/validation/outputs/empirical.json').read_text())
    a=json.loads((source/'research/validation/outputs/ablation.json').read_text())
    assert len(e['models'])==8 and len(a['results'])==48
    assert e['preprocessing']['splits']['test']['interactions']==12542
    assert e['deployed_model']=='bkt-default-v1'
    with (source/'research/validation/outputs/model_comparison.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    for row,m in zip(rows,e['models']):
        assert row['model']==m['model']
        for key in ['accuracy','roc_auc','log_loss','brier']:assert abs(float(row[key])-m['test'][key])<1e-12
    original=json.loads((source/'research/validation/preservation_manifest.json').read_text())
    for entry in original:
        name=entry['path'].replace('\\','/')
        if name.startswith('work/mathmind-ai/'):
            p=source/name.removeprefix('work/mathmind-ai/')
        else:p=root/'manuscript/original_targeted.docx'
        assert hashlib.sha256(p.read_bytes()).hexdigest()==entry['sha256'],name
    for file in (root/'legacy').glob('*.zip'):
        with zipfile.ZipFile(file) as z:assert z.testzip() is None
    print(json.dumps(dict(status='PASS',hashed_files=len(manifest),preserved_original_files=len(original),empirical_models=8,ablation_summaries=48,raw_external_data_included=False),indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',nargs='?',type=Path,default=Path(__file__).resolve().parent);verify(p.parse_args().folder)
