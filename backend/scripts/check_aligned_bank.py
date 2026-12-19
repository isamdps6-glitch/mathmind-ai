"""Independent exact/symbolic checks of the authored item models.

This is mathematical verification, not independent educator review or a
psychometric calibration. SymPy is test-only; application startup needs no CAS.
"""
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
import sympy as sp

X=sp.Symbol('x',real=True)
def r(v): return sp.Rational(str(v))
def p(coeff): return sp.Poly.from_list([r(c) for c in coeff],X)

def solve(proof):
    method=proof['method']
    if method=='linear':
        a,b=map(r,proof['coefficients']); c,d=map(r,proof['target'])
        root=sp.solve(a*X+b,X)
        assert len(root)==1
        return sp.simplify(c*root[0]+d)
    if method=='system':
        matrix=sp.Matrix(proof['matrix']); constants=sp.Matrix(proof['constants'])
        assert matrix.det()!=0
        result=matrix.inv()*constants
        a,b,c=map(r,proof['target'])
        return sp.simplify(a*result[0]+b*result[1]+c)
    if method=='polynomial':
        q=p(proof['coefficients']); task=proof['task']
        if task=='evaluate': return q.eval(r(proof['x']))
        if task=='vertex_x': return -q.nth(1)/(2*q.nth(2))
        if task in {'minimum','maximum'}:
            assert q.degree()==2 and ((q.nth(2)>0)==(task=='minimum'))
            return q.eval(-q.nth(1)/(2*q.nth(2)))
        roots=q.real_roots()
        if task=='max_root': return max(roots)
        if task=='sum_roots': return sp.simplify(sum(roots))
        if task=='product_roots': return sp.simplify(sp.prod(roots))
        if task=='count_roots': return len(set(roots))
        if task=='count_positive': return sum(int(bool(root>0)) for root in set(roots))
        raise ValueError(task)
    if method=='rule': return solve_rule(proof)
    assert method=='context'
    d={k:r(v) if isinstance(v,(int,float)) or isinstance(v,str) and k not in {'kind','shape','relation','task'} else v for k,v in proof.items() if k!='method'}
    k=d['kind']
    if k=='integer-bound':
        bound=(d['c']-d['b'])/d['a']; upper=(d['relation']=='le')==(d['a']>0)
        assert upper==(d['task']=='greatest')
        return sp.floor(bound) if upper else sp.ceiling(bound)
    if k=='integer-count': return sp.floor(d['upper'])-sp.ceiling(d['lower'])+1
    if k=='slope-standard': return -d['a']/d['b']
    if k=='slope-points':
        a,b=d['points']; return r(b[1]-a[1])/r(b[0]-a[0])
    if k=='perpendicular': return -1/d['slope']
    if k=='intercept': return d['y']-d['slope']*d['x']
    if k=='linear-change': return d['slope']*d['increment']
    if k=='line-evaluate': return d['slope']*d['x']+d['intercept']
    if k=='product-linear-coefficient':
        return sp.Poly((X+d['a'])*(X+d['b']),X).nth(1)
    if k=='positive-square-root': return sp.sqrt(d['value'])
    if k=='rational-coefficient':
        reduced=sp.cancel((X**2-d['root']**2)/(X-d['root']))
        return sp.Poly(reduced,X).nth(0)
    if k=='reciprocal-sum': return 1/d['a']+1/d['b']
    if k=='exponent-product': return d['p']+d['q']
    if k=='power': return d['base']**d['exponent']
    if k=='rational-power': return d['base']**(d['numerator']/d['denominator'])
    if k=='radical-coefficient': return sp.sqrt(d['radicand']/d['remaining'])
    if k=='complete-square': return (d['middle']/2)**2
    if k=='log-integer':
        result=sp.log(d['value'],d['base']).expand(log=True)
        assert result.is_Integer
        return result
    if k=='double-root-coefficient': return sp.sqrt(4*d['a']*d['c'])
    if k=='radical-linear':
        candidates=sp.solve((X+d['rhsOffset'])**2-(X+d['offset']),X)
        valid=[x for x in candidates if x+d['rhsOffset']>=0 and sp.sqrt(x+d['offset'])==x+d['rhsOffset']]
        assert len(valid)==1
        return valid[0]
    if k=='rational-linear':
        numerator=p(d['numerator']).as_expr(); denominator=p(d['denominator']).as_expr()
        roots=sp.solve(numerator-d['value']*denominator,X)
        valid=[x for x in roots if denominator.subs(X,x)!=0]
        assert len(valid)==1
        return valid[0]
    if k=='rational-zero':
        numerator=p(d['numerator']); denominator=p(d['denominator'])
        valid=[x for x in numerator.real_roots() if denominator.eval(x)!=0]
        assert len(valid)==1
        return valid[0]
    if k=='absolute-linear':
        roots=set() if d['c']<0 else {(d['c']-d['b'])/d['a'],(-d['c']-d['b'])/d['a']}
        return len(roots) if d['task']=='count' else max(roots)
    if k=='exponential-polynomial':
        roots=[x for x in p(d['coefficients']).real_roots() if x>0]
        return max(sp.log(x,d['base']).expand(log=True) for x in roots)
    if k=='right-triangle-missing': return sp.sqrt(d['hypotenuse']**2-d['leg']**2)
    if k=='tangent-constant': return d['b']**2/(4*d['a'])
    if k=='inverse-square': return sp.sqrt(d['constant']/d['intensity'])
    if k=='geometric-growth': return d['initial']*d['factor']**d['periods']
    if k=='growth-percent': return (d['factor']-1)*100
    if k=='geometric-ratio':
        values=list(map(r,d['values'])); ratios=[b/a for a,b in zip(values,values[1:])]
        assert len(set(ratios))==1
        return ratios[0]
    if k=='rational-table':
        constant=d['y0']*(d['x0']+d['offset'])
        return constant/(d['target']+d['offset'])
    if k=='unit-rate': return d['quantity']/d['time']
    if k=='unit-conversion': return d['value']*d['numerator']/d['denominator']
    if k=='percent-change': return (d['new']-d['old'])/d['old']*100
    if k=='successive-percent': return d['initial']*sp.prod(map(r,d['factors']))
    if k=='reverse-percent': return d['final']/d['factor']
    if k in {'frequency-mean','frequency-median'}:
        observations=[r(v) for v,f in zip(d['values'],d['frequencies']) for _ in range(f)]
        if k=='frequency-mean': return sum(observations)/len(observations)
        observations.sort(); count=len(observations)
        return (observations[count//2-1]+observations[count//2])/2 if count%2==0 else observations[count//2]
    if k=='residual': return d['observed']-(d['slope']*d['x']+d['intercept'])
    if k=='conditional-table': return d['favourable']/d['givenTotal']
    if k=='probability-complement': return 1-d['successes']/d['total']
    if k=='margin-upper': return d['estimate']+d['margin']
    if k=='population-estimate': return d['successes']/d['sample']*d['population']
    if k=='composite-area': return d['length']*d['width']-d['side']**2
    if k=='solid-volume':
        if d['shape']=='cone': return d['radius']**2*d['height']/3
        if d['shape']=='sphere': return sp.Rational(4,3)*d['radius']**3
        raise ValueError(d['shape'])
    if k=='scale-measure': return d['measure']*d['factor']**d['dimension']
    if k=='supplement': return 180-d['angle']
    if k=='similar-side': return d['large']/d['small']*d['other']
    if k=='hypotenuse': return sp.sqrt(sum(r(x)**2 for x in d['legs']))
    if k=='special-triangle': return d['hypotenuse']/2
    if k=='trig-ratio': return d['opposite']/d['hypotenuse']
    if k=='cofunction': return d['sinValue']
    if k=='area-to-length': return sp.sqrt(d['large']/d['small'])
    if k=='radians-degrees': return d['piNumerator']/d['denominator']*180
    if k=='arc-coefficient': return d['radius']*d['piNumerator']/d['denominator']
    if k=='sector-coefficient': return d['radius']**2*d['degrees']/360
    if k=='circle-centre': return -d['yOffset']
    if k=='circle-radius': return sp.sqrt((d['xCoefficient']/2)**2+(d['yCoefficient']/2)**2-d['constant'])
    if k=='tangent-length': return sp.sqrt(d['distance']**2-d['radius']**2)
    if k=='chord': return 2*sp.sqrt(d['radius']**2-d['distance']**2)
    raise ValueError(f'Unknown verification model: {k}')

def solve_rule(d):
    k=d['kind']
    if k=='identity-constant': return r(d['a'])*r(d['h'])
    if k=='no-solution-coefficient':
        assert d['left']!=d['right']; return r(d['a'])
    if k=='system-no-solution':
        a,b,c=map(r,d['row1']); scale=r(d['row2x'])/a
        assert scale*c!=r(d['row2constant']); return scale*b
    if k=='system-identity': return r(d['constant'])*r(d['scale'])
    if k=='initial-meaning': return f'The initial amount of water, {d["value"]} litres.'
    if k=='slope-meaning': return f'The cost increases by {d["rate"]} dollars for each additional kilometre.'
    if k=='feasible-point':
        valid=[q for q in d['points'] if q[0]>=0 and q[1]>=0 and sum(q)<=d['limit']]
        assert len(valid)==1
        return f'({valid[0][0]}, {valid[0][1]})'
    if k=='shift-statistics':
        a=list(map(r,d['values'])); b=[x+d['shift'] for x in a]
        meanA=sum(a)/len(a); meanB=sum(b)/len(b)
        assert sum((x-meanA)**2 for x in a)==sum((x-meanB)**2 for x in b)
        return f'The mean increases by {meanB-meanA}; the standard deviation stays the same.'
    if k=='growth-model':
        values=d['values']; assert len({b/a for a,b in zip(values,values[1:])})==1
        assert all(b==2*a for a,b in zip(values,values[1:]))
        assert len({b-a for a,b in zip(values,values[1:])})>1
        return 'Exponential growth, because each equal input step doubles the output.'
    if k=='sample-precision':
        assert d['b']>d['a']>0
        return 'Survey B, because its random sample is larger.'
    if k=='sampling-scope':
        assert d['frame']=='club'
        return 'The results can be generalised to the club membership that was randomly sampled.'
    if k=='random-assignment':
        assert d['assigned'] and not d['randomSample']
        return 'Random assignment supports a causal comparison for participants; volunteering alone does not ensure population representativeness.'
    raise ValueError(k)

def verify(q):
    result=solve(q['validation'])
    expected=q['answerValue']
    if q['numericAnswer']:
        assert sp.simplify(result-r(expected))==0,(q['id'],result,expected)
        if q['responseType']=='multiple-choice':
            options=[r(o['text']) for o in q['options']]
            assert len(set(options))==4
            chosen=next(o['text'] for o in q['options'] if o['id']==q['correctOptionId'])
            assert r(chosen)==r(expected)
            if q['subtopic']=='probability': assert all(0<=v<=1 for v in options)
        else: assert r(q['correctOptionId'])==r(expected)
    else:
        assert result==expected,(q['id'],result,expected)
        assert next(o['text'] for o in q['options'] if o['id']==q['correctOptionId'])==expected
    assert len(q['explanationSteps'])>=3
    assert q['alignment']['skillId']==q['subtopic']

def main():
    root=Path(__file__).resolve().parents[2]
    qs=[q for q in json.loads((root/'backend/data/questions.json').read_text(encoding='utf-8')) if q.get('source')=='original-cb-aligned-v1']
    for q in qs: verify(q)
    print(json.dumps({'checked':len(qs),'families':len({q['familyId'] for q in qs}),
        'skills':len({q['subtopic'] for q in qs}),'byDomain':dict(Counter(q['topic'] for q in qs)),
        'numeric':sum(q['numericAnswer'] for q in qs),'ruleBased':sum(not q['numericAnswer'] for q in qs)},indent=2))

if __name__=='__main__': main()
