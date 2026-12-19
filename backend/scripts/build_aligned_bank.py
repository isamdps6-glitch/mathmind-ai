"""Build 960 original skill-mapped items and retain 40 frozen research items.

120 authored families × 8 variants. Published College Board curriculum sources
guide scope and format; no official question wording or answer bank is copied.
"""
import json
from collections import Counter
from aligned_core import ROOT, SKILLS, DOMAIN_SOURCE, text
from aligned_core import Author
from aligned_algebra import algebra
from aligned_advanced import advanced
from aligned_data_geometry import data_geometry

def build():
    author=Author(); algebra(author); advanced(author); data_geometry(author)
    qs=author.questions
    assert len(qs)==960, len(qs)
    assert len({q['familyId'] for q in qs})==120
    assert Counter(q['topic'] for q in qs)=={'algebra':336,'advanced-math':336,'data-analysis':144,'geometry-trig':144}
    assert {q['subtopic'] for q in qs}==set(SKILLS)
    forms=json.loads((ROOT/'backend/data/research_forms.json').read_text(encoding='utf-8'))
    reserved={qid for f in forms.values() for qid in f['questionIds']}
    old=json.loads((ROOT/'docs/recovery/pre-alignment-281.json').read_text(encoding='utf-8'))
    old_map={'linear-equations':'linear-one','linear-systems':'linear-systems','linear-inequalities':'linear-inequalities',
             'linear-functions':'linear-functions','statistics':'one-variable-data','percentages':'percentages','probability':'probability',
             'right-triangles':'right-triangles','area':'area-volume','circles':'circles','similarity':'lines-triangles','volume':'area-volume'}
    for q in old:
        q['active']=q['id'] in reserved
        if q['active']:
            skill=old_map.get(q['subtopic'])
            if not skill: skill='nonlinear-functions' if q['id'].startswith(('sat_vertex_','sat_growth_')) else 'nonlinear-equations'
            q['alignment']={'skillId':skill,'officialSkill':SKILLS[skill][1],'sourceId':DOMAIN_SOURCE[q['topic']],
                            'frameworkSourceId':'cb-framework','frameworkSection':'Appendix B; frozen research form retained'}
            q['responseType']='multiple-choice'; q['frozenResearchForm']=True
            q['validationStatus']='legacy-automated-answer-check'
        else: q['retirementReason']='Retained for history; superseded by the source-mapped practice bank.'
    bank=old+qs
    assert sum(q['active'] for q in bank)==1000
    return bank

def main():
    from aligned_lessons import write_lessons
    write_lessons()
    bank=build()
    (ROOT/'backend/data/questions.json').write_text(json.dumps(bank,ensure_ascii=False,indent=2,default=text)+'\n',encoding='utf-8')
    fields={'id','topic','subtopic','difficulty','prompt','options','correctOptionId','explanationSteps','expectedTimeSeconds',
            'responseType','alignment','familyId','stimulus','validationStatus'}
    demo=[{k:v for k,v in q.items() if k in fields} for q in bank if q.get('source')=='original-cb-aligned-v1']
    (ROOT/'src/services/demoQuestions.json').write_text(json.dumps(demo,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    demo_dir=ROOT/'src/services/demo'; demo_dir.mkdir(exist_ok=True)
    for topic in DOMAIN_SOURCE:
        (demo_dir/(topic+'.json')).write_text(json.dumps([q for q in demo if q['topic']==topic],ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'active':1000,'practice':len(demo),'fixedResearch':40,'archived':len(bank)-1000,
                      'families':120,'skills':len(SKILLS),'responseTypes':dict(Counter(q['responseType'] for q in demo))},indent=2))

if __name__=='__main__': main()
