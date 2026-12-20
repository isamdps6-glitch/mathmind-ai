"""Check source fidelity and numeric transcription independently of authoring."""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
from docx import Document
import pdfplumber

REPO=Path(__file__).resolve().parents[2]

def verify(source,docx,pdf,output):
    original=Document(source);final=Document(docx)
    assert final.paragraphs[0].text==original.paragraphs[0].text
    assert final.paragraphs[1].text==original.paragraphs[1].text
    main=lambda d:[p.text for p in d.paragraphs if re.match(r'^[IVX]+\. [A-Z ]+$',p.text)]
    assert main(final)==main(original)
    assert len(final.inline_shapes)==6 and len(final.tables)==9
    with zipfile.ZipFile(source) as a,zipfile.ZipFile(docx) as b:
        assert a.read('word/styles.xml')==b.read('word/styles.xml')
        media=[n for n in a.namelist() if n.startswith('word/media/')]
        assert len(media)==4 and all(a.read(n)==b.read(n) for n in media)
    e=json.loads((REPO/'research/validation/outputs/empirical.json').read_text());a=json.loads((REPO/'research/validation/outputs/ablation.json').read_text())
    for row,m in zip(final.tables[-1].rows[1:],e['models']):
        for j,key in enumerate(['accuracy','roc_auc','log_loss','brier'],1):
            lo,hi=m['ci95'][key];expected=f"{m['test'][key]:.3f}\n[{lo:.3f}, {hi:.3f}]"
            assert row.cells[j].text==expected,(m['model'],key)
        assert row.cells[5].text==f"{m['ece']:.3f}"
        assert row.cells[6].text==f"{m['predict_seconds']/12542*1e6:.3f}"
    for row,m in zip(final.tables[-2].rows[1:],[v for v in a['results'] if v['tracer']==0]):
        lo,hi=m['post_score_paired_delta']['ci95']
        assert row.cells[1].text==f"{m['post_score']:.3f}"
        assert row.cells[2].text==f"{m['post_score_paired_delta']['mean']:+.3f} [{lo:+.3f}, {hi:+.3f}]"
        assert row.cells[3].text==f"{m['rmse']:.3f}"
    references=[p.text for p in final.paragraphs if re.match(r'^\[\d+\]',p.text)]
    assert [int(re.match(r'^\[(\d+)\]',r).group(1)) for r in references]==list(range(1,19))
    alltext='\n'.join(p.text for p in final.paragraphs)
    for token in ['0.664669','0.053197','0.382506','0.152191','79,705','253','bkt-default-v1','CC BY-NC-SA 4.0']:
        assert token in alltext,token
    page_info=[]
    with pdfplumber.open(pdf) as f:
        assert len(f.pages)>=12
        text='\n'.join(p.extract_text() or '' for p in f.pages)
        for token in ['Junyi','PFA','ROC-AUC','0.664669','REFERENCES','0.194','0.239']:
            assert token in text,token
        for i,p in enumerate(f.pages,1):
            assert len(p.extract_text() or '')>100,'Unexpected blank page'
            for ch in p.chars:
                assert 35<=ch['x0'] and ch['x1']<=p.width-35,(i,ch['text'],ch['x0'],ch['x1'])
                assert 30<=ch['top'] and ch['bottom']<=p.height-30,(i,ch['text'])
            page_info.append(dict(page=i,characters=len(p.chars),images=len(p.images)))
        for number in range(1,7):
            matching=[p for p in f.pages if f'Figure {number}.' in (p.extract_text() or '')]
            assert len(matching)==1 and matching[0].images,f'Caption/image separation: {number}'
    result=dict(status='PASS',pages=len(page_info),page_summary=page_info,renderer='Microsoft Word PDF export; Poppler page rendering',original_figures_byte_preserved=4,final_figures=6,styles_byte_preserved=True,original_main_sections_preserved=main(final),native_editable_equations=len(final.element.xpath('.//m:oMath')),references=18,empirical_point_estimates_checked=32,empirical_intervals_checked=32,ablation_rows_checked=8,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),docx_sha256=hashlib.sha256(docx.read_bytes()).hexdigest(),pdf_sha256=hashlib.sha256(pdf.read_bytes()).hexdigest())
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='page_summary'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['source','docx','pdf','output']:p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();verify(a.source,a.docx,a.pdf,a.output)
