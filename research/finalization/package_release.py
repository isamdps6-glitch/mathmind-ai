"""Bundle tracked source, reviewed manuscripts and public audits; no raw data."""
import argparse,hashlib,json,shutil,subprocess,tempfile,zipfile,sys
from pathlib import Path

REPO=Path(__file__).resolve().parents[2]
DENY={'.git','node_modules','.venv','__pycache__','.pytest_cache','private','empirical-private','empirical-data','dist'}

def run(manuscript,baseline,legacy,audit,output):
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=REPO).strip(),'Commit the reviewed source first'
    sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    deployed=json.loads((REPO/'research/finalization/deployment_verification.json').read_text(encoding='utf-8'))['application_commit']
    paths=subprocess.check_output(['git','ls-files','-z'],cwd=REPO).decode().split('\0')
    with tempfile.TemporaryDirectory(prefix='mathmind-release-',dir=output.parent) as temp:
        root=Path(temp);source=root/'source';source.mkdir()
        for name in filter(None,paths):
            rel=Path(name)
            if any(part in DENY for part in rel.parts):continue
            if rel.name.startswith('.env') and rel.name not in ['.env.example']:continue
            if rel.suffix.lower() in {'.db','.sqlite','.sqlite3','.pt','.npz','.parquet','.download','.zip','.pem','.key'}:continue
            dest=source/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(REPO/rel,dest)
        paper=root/'manuscript';paper.mkdir()
        for name in ['MathMind_AI_original_targeted_edits.docx','MathMind_AI_original_targeted_edits.pdf']:
            shutil.copy2(manuscript/name,paper/('MathMind_AI_final'+Path(name).suffix))
        shutil.copy2(baseline/'MathMind_AI_original_targeted_edits.docx',paper/'original_targeted.docx')
        shutil.copy2(baseline/'MathMind_AI_original_targeted_edits.pdf',paper/'original_targeted.pdf')
        (root/'legacy').mkdir();shutil.copy2(legacy,root/'legacy/Original_reproducibility.zip')
        audit_out=root/'audit';audit_out.mkdir()
        for name in ['manuscript_edit_audit.json','manuscript_verification.json','reference_metadata.json','publication_receipt.json']:
            shutil.copy2(audit/name,audit_out/name)
        shutil.copy2(REPO/'research/finalization/verify_archive.py',root/'verify_archive.py')
        licence=(REPO/'research/finalization/PUBLICATION_TERMS.md').read_text(encoding='utf-8')
        (root/'DATA_LICENCE.md').write_text(licence,encoding='utf-8')
        readme=f'''# MathMind AI final reproducibility archive

Source commit: {sha}
Verified deployed application commit: {deployed}.
Frozen empirical/ablation study reference: f315d89efee03dd45da818a3ccf50f16e509faed.

Run `python verify_archive.py` from this directory to verify all SHA-256
checksums, original research preservation, legacy ZIP integrity and aggregate
consistency. The Word manuscript is editable; its PDF is exported by Microsoft
Word and every page reviewed through Poppler renders. The original targeted
source is retained separately.

`source/` contains the committed app, original synthetic study and new validation
pipeline. Read `source/research/validation/README.md` and the publication terms
before reproduction. Use Python 3.12 in a fresh environment; install
`source/research/validation/requirements.txt` and, for the small CPU DKT model,
`requirements-dkt.txt`. With source/ as working directory:

    python research/validation/fetch_junyi.py --raw ../local-raw
    python research/validation/preprocess.py --raw ../local-raw --private ../local-private
    python research/validation/dkt.py --private ../local-private
    python research/validation/evaluate.py --private ../local-private
    python research/validation/ablation.py

The manuscript/source preservation manifest records original workspace paths.
Use this archive's `verify_archive.py` for portable original-file checking;
the local original-workspace research verifier additionally checks chronology,
training-only vocabulary, raw-history model equivalence and bootstrap arithmetic.
Set the documented original-manuscript override after an authorised revision.

Raw Junyi rows, demographic profiles, per-learner predictions, trained models,
student databases, credentials, local environment files and dependencies are
not distributed. Empirical refitting requires the permitted official data
download (approximately 1.62 GB compressed log); synthetic ablation needs no
external learner data. Nothing is imported into the application database.

Junyi-derived public artifacts retain CC BY-NC-SA 4.0 attribution/share-alike
terms as documented in DATA_LICENCE.md. Original synthetic results remain
distinct from empirical response prediction and educational effectiveness.
No external fitted parameters replace the deployed BKT defaults.
'''
        (root/'README.md').write_text(readme,encoding='utf-8')
        (root/'RELEASE.json').write_text(json.dumps(dict(source_commit=sha,deployed_application_commit=deployed,baseline_production='a5a72d38a4a1988c272beae426ea897664d554e3',study_commit='f315d89efee03dd45da818a3ccf50f16e509faed',deployed_model='bkt-default-v1'),indent=2)+'\n')
        manifest={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file()}
        (root/'SHA256SUMS.json').write_text(json.dumps(manifest,indent=2)+'\n')
        subprocess.run([sys.executable,str(root/'verify_archive.py'),str(root)],check=True)
        pending=output.with_name(output.name+'.tmp')
        with zipfile.ZipFile(pending,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            for p in sorted(root.rglob('*')):
                if p.is_file():z.write(p,p.relative_to(root).as_posix())
        with zipfile.ZipFile(pending) as z:assert z.testzip() is None
        pending.replace(output)
        print('Archive',output,'bytes',output.stat().st_size,'sha256',hashlib.sha256(output.read_bytes()).hexdigest())

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['manuscript','baseline','legacy','audit','output']:p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();run(a.manuscript,a.baseline,a.legacy,a.audit,a.output)
