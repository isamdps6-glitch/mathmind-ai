"""Reproducible original practice items; never reads or writes student records.

Forty authored problem structures, each with five distinct parameter sets.
The recovery snapshots preserve both pre-existing banks and their original IDs.
"""
import json
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOPICS = ['algebra', 'advanced-math', 'data-analysis', 'geometry-trig']

def fmt(n):
    if isinstance(n, Fraction):
        return str(n.numerator) if n.denominator == 1 else str(n)
    return str(n)

def build():
    old = json.loads((ROOT/'docs/recovery/original-16.json').read_text(encoding='utf-8'))
    claude = json.loads((ROOT/'docs/recovery/claude-65.json').read_text(encoding='utf-8'))
    bank = []
    for q in old:
        q.update(subtopic='legacy-review', active=False, source='original-v1')
        bank.append(q)
    for q in claude:
        q['id'] = 'c65_' + q['id']
        q.update(active=True, source='recovered-claude-reviewed')
        if q['id'] == 'c65_data_016':
            q['explanationSteps'] = ['Since x ≥ 7, at least three values are at least 7 and exactly two are below 7.',
                                     'The third value in sorted order is therefore 7, regardless of whether x is below or above 9.']
            q['difficulty'] = 'easy'
        if q['id'] == 'c65_adv_012': q['prompt'] = 'For what positive value of b does x² + bx + 9 = 0 have exactly one real solution?'
        if q['id'] in {'c65_data_012','c65_geo_013','c65_geo_015','c65_geo_016','c65_geo_017'}: q['difficulty']='medium'
        if q['id'] == 'c65_geo_010': q['prompt']='Two similar triangles have corresponding side lengths in the ratio 3 : 1 (larger to smaller). What is their area ratio, larger to smaller?'
        bank.append(q)

    # Explicit reviewed taxonomy avoids substring guesses (e.g. map scales are
    # unit/rate problems, not geometric similarity).
    reviewed={
        'alg':['linear-equations','linear-functions','linear-equations','linear-equations','linear-models','linear-systems','linear-inequalities','linear-functions','percentages','linear-functions','linear-functions','linear-equations','linear-equations','linear-systems','linear-models','absolute-value'],
        'adv':['functions','exponents','radicals','quadratics','quadratics','quadratics','expressions','exponential-functions','functions','exponential-functions','exponential-functions','quadratics','expressions','exponents','expressions','expressions'],
        'data':['statistics','percentages','statistics','probability','percentages','ratios-rates','units','percentages','ratios-rates','statistics','probability','probability','ratios-rates','percentages','percentages','statistics'],
        'geo':['angles','right-triangles','area','angles','right-triangles','circles','right-triangles','circles','volume','similarity','angles','volume','area','circles','right-triangles','right-triangles','coordinate-geometry']}
    for q in bank:
        if q['id'].startswith('c65_'):
            _,prefix,index=q['id'].split('_')
            q['subtopic']=reviewed[prefix][int(index)-1]

    def add(kind, topic, skill, difficulty, prompt, answer, steps, parameters, suffix=''):
        index = sum(q.get('source') == 'original-2026' for q in bank)
        # Numerical distractors are distinct exact values; placement cycles A-D.
        a = Fraction(answer)
        wrong = [a+1, a-1, a+3]
        if kind=='conditional': wrong=[Fraction(3,4),Fraction(1,5),Fraction(1,3)]
        if kind=='without': wrong=[Fraction(2,parameters[0]+5),Fraction(4,(parameters[0]+5)**2),1-a]
        if kind=='tangent': wrong=[Fraction(4,5),Fraction(4,3),Fraction(3,5)]
        position = index % 4
        values = wrong[:]
        values.insert(position,a)
        options = [{'id':chr(97+i),'text':fmt(v)+suffix} for i,v in enumerate(values)]
        bank.append(dict(id=f'sat_{kind}_{parameters[0]}',topic=topic,subtopic=skill,difficulty=difficulty,
            prompt=prompt,options=options,correctOptionId=chr(97+position),
            explanationSteps=steps+[f'The required value is {fmt(a)}{suffix}.'],expectedTimeSeconds={'easy':65,'medium':95,'hard':125}[difficulty],
            distractorLabels={o['id']:'calculation' for o in options if o['id']!=chr(97+position)},
            active=True,source='original-2026',validation={'kind':kind,'parameters':parameters,'answer':fmt(a),'suffix':suffix}))

    for n in range(1,6):
        A='algebra'; B='advanced-math'; D='data-analysis'; G='geometry-trig'
        a=n+2; x=n+4; b=2*n+2
        add('linear',A,'linear-equations','easy',f'Solve for x: {a}x + {b} = {a*x+b}.',x,
            [f'Subtract {b} from both sides to obtain {a}x = {a*x}.',f'Divide both sides by {a}.'],[n,a,b,a*x+b])
        add('distribution',A,'linear-equations','medium',f'If {a}(x − {n}) = {b}x + {a*(x-n)-b*x}, what is x?',x,
            [f'Distribute {a}, then collect x terms: ({a} − {b})x = {(a-b)*x}.',f'Divide by {a-b}.'],[n,a,b,a*(x-n)-b*x])
        add('system',A,'linear-systems','medium',f'The system x + y = {3*n+8} and 2x − y = {3*(n+3)-(3*n+8)} has solution (x, y). What is x?',n+3,
            [f'Add the equations to eliminate y: 3x = {3*(n+3)}.','Divide by 3.'],[n,3*n+8,3*(n+3)-(3*n+8)])
        add('inequality',A,'linear-inequalities','medium',f'What is the greatest integer x satisfying −{a}x + {b} ≥ {b-a*x}?',x,
            [f'Subtract {b}: −{a}x ≥ {-a*x}.',f'Divide by −{a} and reverse the inequality: x ≤ {x}.'],[n,a,b,b-a*x])
        add('slope',A,'linear-functions','easy',f'A line passes through ({n}, {b}) and ({n+4}, {b+4*a}). What is its slope?',a,
            ['Slope is the change in y divided by the change in x.',f'm = ({b+4*a} − {b}) / ({n+4} − {n}) = {4*a}/4.'],[n,a,b])
        add('intercept',A,'linear-functions','medium',f'A line of slope {a} passes through ({n}, {a*n-b}). What is its y-intercept?',-b,
            ['Use y = mx + c and substitute the given point.',f'c = {a*n-b} − {a}({n}).'],[n,a,b])
        add('rental',A,'linear-models','medium',f'A tool rental costs ${20+n} plus ${a} per hour. The total bill is ${20+n+a*x}. How many hours was the tool rented?',x,
            [f'Remove the fixed fee: {20+n+a*x} − {20+n} = {a*x}.',f'Divide the remaining charge by {a} dollars per hour.'],[n,a,x])
        add('parallel',A,'linear-systems','hard',f'For what value of k does the system {a}x + {b}y = 7 and {2*a}x + ky = 17 have no solution?',2*b,
            ['For parallel distinct lines, the coefficients of x and y must have the same ratio.',f'The x coefficient doubles, so k = 2({b}). The constants 7 and 17 are not in ratio 1:2.'],[n,a,b])
        add('budget',A,'linear-inequalities','medium',f'A club has ${12+7*n} to spend. After paying a ${12+n} fee, it buys notebooks at $3 each. What is the greatest number of notebooks it can buy?',2*n,
            [f'The amount remaining is {12+7*n} − {12+n} = {6*n}.','Divide by 3 dollars per notebook.'],[n])
        add('absolute',A,'absolute-value','medium',f'If |2x − {n}| = {n+6}, what is the greater possible value of x?',n+3,
            [f'Solve 2x − {n} = {n+6} and 2x − {n} = −{n+6}.',f'The two values are {n+3} and −3; choose the greater.'],[n])

        add('roots',B,'quadratics','medium',f'What is the greater solution of x² − {3*n+3}x + {(n+1)*(2*n+2)} = 0?',2*n+2,
            [f'Factor as (x − {n+1})(x − {2*n+2}) = 0.',f'The roots are {n+1} and {2*n+2}.'],[n])
        add('vertex',B,'quadratics','medium',f'The function f(x) = (x − {n+2})² + {3*n+1} has a minimum. What is its minimum value?',3*n+1,
            ['A squared real number is nonnegative.',f'The squared term is zero at x = {n+2}.'],[n])
        add('discriminant',B,'quadratics','hard',f'For what positive value of k does x² + kx + {a*a} = 0 have exactly one real solution?',2*a,
            [f'One real solution requires k² − 4({a*a}) = 0.',f'Then k² = {4*a*a}; select the positive square root.'],[n,a])
        add('exponent',B,'exponents','easy',f'If 3^x = {3**(n+2)}, what is x?',n+2,
            [f'Express {3**(n+2)} as a power of 3: 3^{n+2}.','Equal powers of the same positive base (other than 1) have equal exponents.'],[n])
        add('growth',B,'exponential-functions','medium',f'A culture initially contains {100*n} cells and doubles every 2 hours. How many cells are there after 6 hours?',800*n,
            ['There are 6/2 = 3 doubling periods.',f'Multiply the initial count by 2³: {100*n} × 8.'],[n])
        add('rational',B,'rational-expressions','medium',f'For x ≠ {n+2}, (x² − {(n+2)**2}) / (x − {n+2}) is equivalent to x + c. What is c?',n+2,
            [f'Factor the numerator: (x − {n+2})(x + {n+2}).','Cancel the nonzero common factor.'],[n])
        add('radical',B,'radicals','medium',f'If √(x + {n}) = {a}, what is x?',a*a-n,
            [f'Square both sides: x + {n} = {a*a}.',f'Subtract {n}; substitution verifies the nonnegative square root.'],[n,a])
        add('composition',B,'functions','medium',f'Let f(x) = {a}x − {n} and g(x) = x². What is f(g(3))?',9*a-n,
            ['First evaluate g(3) = 9.',f'Then f(9) = {a}(9) − {n}.'],[n,a])
        add('reciprocal',B,'expressions','hard',f'For nonzero real x, x + 1/x = {a}. What is x² + 1/x²?',a*a-2,
            [f'Square both sides: x² + 2 + 1/x² = {a*a}.','Subtract 2.'],[n,a])
        add('nonlinear',B,'nonlinear-systems','hard',f'The graphs y = x² and y = {n+1}x intersect. What is the sum of the x-coordinates of the intersection points?',n+1,
            [f'Set x² = {n+1}x and factor x(x − {n+1}) = 0.',f'The x-coordinates are 0 and {n+1}.'],[n])

        add('weighted',D,'statistics','medium',f'A data set contains {n+2} values, each equal to 4, and {n+1} values, each equal to 10. What is the mean?',Fraction(4*(n+2)+10*(n+1),2*n+3),
            [f'The sum is 4({n+2}) + 10({n+1}) = {4*(n+2)+10*(n+1)}.',f'Divide by the total count, {2*n+3}.'],[n])
        add('missing',D,'statistics','medium',f'The mean of 5, {n+6}, {2*n+7}, and x is {n+8}. What is x?',n+14,
            [f'The sum of all four values is 4({n+8}) = {4*(n+8)}.',f'Subtract the three known values: 5 + {n+6} + {2*n+7} = {3*n+18}.'],[n])
        add('percent',D,'percentages','easy',f'An item priced at ${100+20*n} is discounted by 25%. What is its sale price in dollars?',Fraction(3*(100+20*n),4),
            ['A 25% discount leaves 75% of the original price.',f'Multiply {100+20*n} by 0.75.'],[n])
        add('reverse',D,'percentages','medium',f'After a 20% increase, a membership costs ${120+24*n}. What was its original price in dollars?',100+20*n,
            [f'Let p be the original price: 1.20p = {120+24*n}.','Divide by 1.20, rather than subtracting 20% of the new price.'],[n])
        add('conditional',D,'probability','medium',f'A club has {20+4*n} members who play chess, including {5+n} who also play tennis. A chess-playing member is chosen at random. What is the probability this member also plays tennis?',Fraction(1,4),
            [f'The sample space is the {20+4*n} chess players.',f'There are {5+n} favourable members; divide favourable by total.'],[n])
        add('without',D,'probability','hard',f'A bag contains {n+3} red and 2 blue tokens. Two tokens are drawn without replacement. What is the probability both are blue?',Fraction(2,(n+5)*(n+4)),
            [f'The first blue probability is 2/{n+5}.',f'After a blue is removed, the second blue probability is 1/{n+4}. Multiply.'],[n])
        add('rate',D,'ratios-rates','medium',f'A printer produces {18*n} pages in 3 minutes at a constant rate. How many pages will it produce in 8 minutes?',48*n,
            [f'The rate is {18*n}/3 = {6*n} pages per minute.',f'Multiply by 8 minutes.'],[n])
        add('conversion',D,'units','medium',f'A runner travels {n+2} kilometres. Using 1 kilometre = 1,000 metres, how many metres does the runner travel?',1000*(n+2),
            ['Multiply kilometres by 1,000 metres per kilometre.',f'{n+2} × 1,000 gives the distance in metres.'],[n])
        add('prediction',D,'data-models','medium',f'A model predicts y = {n+2}x + {2*n}. When x = 4, the observed y is {6*n+11}. What is the residual (observed minus predicted)?',3,
            [f'The predicted value is {n+2}(4) + {2*n} = {6*n+8}.',f'Subtract predicted from observed: {6*n+11} − {6*n+8}.'],[n])
        add('margin',D,'inference','easy',f'A survey estimates that {50+n}% of voters support a proposal, with a margin of error of {n+2} percentage points. What is the upper end of the resulting interval, as a percent?',52+2*n,
            ['Add the margin of error to the estimate.',f'{50+n} + {n+2} gives the upper endpoint.'],[n],'%')

        add('pythagoras',G,'right-triangles','easy',f'A right triangle has legs of lengths {3*n} and {4*n}. What is its hypotenuse length?',5*n,
            [f'Use c² = ({3*n})² + ({4*n})² = {25*n*n}.','Take the positive square root.'],[n])
        add('trianglearea',G,'area','easy',f'A triangle has base {n+4} and perpendicular height {2*n+6}. What is its area?',(n+4)*(n+3),
            ['Area = base × perpendicular height / 2.',f'A = ({n+4})({2*n+6})/2.'],[n])
        add('sector',G,'circles','medium',f'A circle has radius {6*n}. A sector has central angle 60°. Its area is kπ. What is k?',6*n*n,
            [f'The whole circle has area {36*n*n}π.','A 60° sector is 1/6 of a circle; divide the area coefficient by 6.'],[n])
        add('similararea',G,'similarity','medium',f'Two similar rectangles have corresponding side lengths in ratio {n+1}:1. The smaller has area 7. What is the larger area?',7*(n+1)**2,
            ['Areas scale by the square of the side scale factor.',f'Multiply 7 by ({n+1})².'],[n])
        add('cylinder',G,'volume','medium',f'A cylinder has radius {n+1} and height {n+4}. Its volume is kπ. What is k?',(n+1)**2*(n+4),
            ['Use V = πr²h.',f'The coefficient is ({n+1})²({n+4}).'],[n])
        add('complement',G,'angles','easy',f'One acute angle of a right triangle is {20+7*n}°. What is the other acute angle in degrees?',70-7*n,
            ['The two acute angles in a right triangle sum to 90°.',f'Subtract {20+7*n} from 90.'],[n])
        add('distance',G,'coordinate-geometry','medium',f'What is the distance between ({n}, {n+1}) and ({n+5*n}, {n+1+12*n})?',13*n,
            [f'The coordinate differences are {5*n} and {12*n}.',f'd² = ({5*n})² + ({12*n})² = {169*n*n}; take the positive root.'],[n])
        add('circleeq',G,'circle-equations','medium',f'The circle (x − {n})² + (y + {n+2})² = {(n+4)**2} has what radius?',n+4,
            ['In standard circle form, the right side is the square of the radius.',f'Take the positive square root of {(n+4)**2}.'],[n])
        add('tangent',G,'right-triangles','medium',f'In a right triangle, angle θ has opposite leg {3*n} and adjacent leg {4*n}. What is tan θ?',Fraction(3,4),
            ['Tangent is opposite divided by adjacent.',f'tan θ = {3*n}/{4*n} = 3/4.'],[n])
        add('arc',G,'circles','hard',f'A circle of radius {3*n} has an arc subtending a central angle of 120°. The arc length is kπ. What is k?',2*n,
            [f'The circumference is 2π({3*n}) = {6*n}π.','The arc is 120/360 = 1/3 of the circumference.'],[n])
    return bank

if __name__ == '__main__':
    bank=build()
    (ROOT/'backend/data/questions.json').write_text(json.dumps(bank,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    forms_path=ROOT/'backend/data/research_forms.json'
    if not forms_path.exists():
        forms={}
        for stage,n in [('pre',5),('post',4)]:
            ids=[]
            for topic in TOPICS:
                ids += [q['id'] for q in bank if q['topic']==topic and q.get('source')=='original-2026'
                        and q['validation']['parameters'][0]==n][:5]
            forms[stage]={'version':'sat-research-v1','questionIds':ids,'durationSeconds':1800,
                          'description':'Fixed 20-item form; five items per domain. Uncalibrated parallel forms.'}
        forms_path.write_text(json.dumps(forms,indent=2)+'\n',encoding='utf-8')
    forms=json.loads(forms_path.read_text(encoding='utf-8'))
    reserved={qid for f in forms.values() for qid in f['questionIds']}
    fields={'id','topic','subtopic','difficulty','prompt','options','correctOptionId','explanationSteps','expectedTimeSeconds'}
    demo=[{k:v for k,v in q.items() if k in fields} for q in bank if q['active'] and q['id'] not in reserved]
    (ROOT/'src/services/demoQuestions.json').write_text(json.dumps(demo,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'{len(bank)} preserved and original items; {sum(q["active"] for q in bank)} active SAT-style items.')
