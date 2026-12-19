"""Authoring helpers for original questions mapped to public SAT specifications."""
from fractions import Fraction as F
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parents[2]
DOMAIN_SOURCE={'algebra':'cb-algebra','advanced-math':'cb-advanced','data-analysis':'cb-data','geometry-trig':'cb-geometry'}
SKILLS={
 'linear-one':('algebra','Linear equations in one variable'),
 'linear-two':('algebra','Linear equations in two variables'),
 'linear-functions':('algebra','Linear functions'),
 'linear-systems':('algebra','Systems of two linear equations in two variables'),
 'linear-inequalities':('algebra','Linear inequalities in one or two variables'),
 'equivalent-expressions':('advanced-math','Equivalent expressions'),
 'nonlinear-equations':('advanced-math','Nonlinear equations in one variable and systems in two variables'),
 'nonlinear-functions':('advanced-math','Nonlinear functions'),
 'ratios-units':('data-analysis','Ratios, rates, proportional relationships, and units'),
 'percentages':('data-analysis','Percentages'),
 'one-variable-data':('data-analysis','One-variable data: distributions, center, and spread'),
 'two-variable-data':('data-analysis','Two-variable data: models and scatterplots'),
 'probability':('data-analysis','Probability and conditional probability'),
 'inference':('data-analysis','Inference from sample statistics and margin of error'),
 'study-design':('data-analysis','Evaluating statistical claims: observational studies and experiments'),
 'area-volume':('geometry-trig','Area and volume'),
 'lines-triangles':('geometry-trig','Lines, angles, and triangles'),
 'right-triangles':('geometry-trig','Right triangles and trigonometry'),
 'circles':('geometry-trig','Circles'),
}

def text(v):
    if isinstance(v,(int,F)): return str(F(v))
    return str(v)

def signed(a): return ('+ '+str(a)) if a>=0 else ('− '+str(-a))

def poly(coeff,variable='x'):
    terms=[]; degree=len(coeff)-1
    for i,c in enumerate(coeff):
        if not c: continue
        power=degree-i
        core=(str(abs(c)) if abs(c)!=1 or power==0 else '')+(variable if power else '')+(f'^{power}' if power>1 else '')
        terms.append(('− ' if c<0 else '+ ')+core)
    return ' '.join(terms).removeprefix('+ ').strip() or '0'

def linear(a,b,target=(1,0)):
    return {'method':'linear','coefficients':[a,b],'target':list(target)}

def system(matrix,constants,target=(1,0,0)):
    return {'method':'system','matrix':matrix,'constants':constants,'target':list(target)}

def polynomial(coeff,task,**kwargs): return {'method':'polynomial','coefficients':coeff,'task':task,**kwargs}
def from_roots(roots):
    coeff=[1]
    for root in roots:
        nxt=[0]*(len(coeff)+1)
        for i,c in enumerate(coeff): nxt[i]+=c; nxt[i+1]-=c*root
        coeff=nxt
    return coeff
def calc(kind,**data): return {'method':'context','kind':kind,**data}
def rule(kind,**data): return {'method':'rule','kind':kind,**data}
def table(headers,rows,caption): return {'kind':'table','headers':headers,'rows':rows,'caption':caption}
def graph(lines,points=None,caption='Coordinate graph; values are given on the axes.'):
    return {'kind':'graph','lines':lines,'points':points or [],'caption':caption}

class Author:
    def __init__(self): self.questions=[]

    def add(self,family,n,skill,difficulty,prompt,answer,steps,proof,wrong=None,stimulus=None,nonnegative=False,probability=False):
        topic,official=SKILLS[skill]
        numeric=isinstance(answer,(int,F))
        value=F(answer) if numeric else answer
        # Two variants per numeric family use independent entry, rather than
        # exposing a four-choice scaffold. Conceptual items remain multiple choice.
        spr=n in (3,7) and numeric and len(text(value))<=6
        qid=f'cbv1_{family}_{n:02}'
        if spr: options=[]; correct=text(value)
        else:
            candidates=list(wrong or [])
            if numeric:
                candidates += ([F(1,2),F(1,3),F(2,3),F(3,4),F(1,4),1-value,F(1,5)] if probability else [value+1,value-1,value*2,value/2,-value,value+2,value+3])
            unique=[]
            for candidate in candidates:
                c=F(candidate) if numeric else candidate
                if c==value or c in unique: continue
                if numeric and ((nonnegative and c<0) or (probability and not 0<=c<=1)): continue
                unique.append(c)
                if len(unique)==3: break
            if len(unique)!=3: raise ValueError(f'Need three distinct distractors: {qid}')
            values=unique+[value]
            random.Random(qid).shuffle(values)
            options=[{'id':chr(97+i),'text':text(v)} for i,v in enumerate(values)]
            correct=chr(97+values.index(value))
        alignment={'skillId':skill,'officialSkill':official,'sourceId':DOMAIN_SOURCE[topic],
                   'frameworkSourceId':'cb-framework','frameworkSection':{'algebra':'Appendix B, Table A35',
                   'advanced-math':'Appendix B, Table A36','data-analysis':'Appendix B, Table A37','geometry-trig':'Appendix B, Table A38'}[topic]}
        self.questions.append({'id':qid,'topic':topic,'subtopic':skill,'difficulty':difficulty,'prompt':prompt,
            'responseType':'student-produced' if spr else 'multiple-choice','options':options,'correctOptionId':correct,
            'explanationSteps':steps+[('The answer is ' if numeric else 'Therefore: ')+text(value)+'.'],
            'expectedTimeSeconds':{'easy':65,'medium':95,'hard':125}[difficulty],
            'distractorLabels':{}, # Do not invent a misconception from a generic numeric distractor.
            'active':True,'source':'original-cb-aligned-v1','familyId':family,'variant':n,'alignment':alignment,
            'validation':proof,'answerValue':text(value),'numericAnswer':numeric,
            'validationStatus':'automated-mathematical-check' if numeric else 'automated-rule-check',
            **({'stimulus':stimulus} if stimulus else {})})
