from fractions import Fraction as F
from aligned_core import polynomial, calc, rule, graph, table, poly, signed, from_roots

def advanced(out):
    for n in range(1,9):
        a=n+2; b=n+5
        def add(name,skill,diff,prompt,answer,steps,proof,**kw): out.add('b-'+name,n,skill,diff,prompt,answer,steps,proof,**kw)
        eq='equivalent-expressions'; ne='nonlinear-equations'; fn='nonlinear-functions'
        add('product-coefficient',eq,'medium',f'The expression (x + {a})(x − {b}) equals x² + cx − {a*b}. What is c?',a-b,
            [f'The two linear terms are −{b}x and {a}x.','Add their coefficients.'],calc('product-linear-coefficient',a=a,b=-b))
        add('squares-factor',eq,'easy',f'For positive k, x² − {a*a} = (x − k)(x + k). What is k?',a,
            ['A difference of squares factors into the difference and sum of the roots.',f'The positive square root of {a*a} is {a}.'],calc('positive-square-root',value=a*a),nonnegative=True)
        add('rational-cancel',eq,'medium',f'For x ≠ {n}, (x² − {n*n})/(x − {n}) = x + c. What is c?',n,
            [f'Factor the numerator as (x − {n})(x + {n}).','Cancel only because the stated domain excludes a zero denominator.'],calc('rational-coefficient',root=n))
        add('fractional-coefficient',eq,'medium',f'For all real x, x/{a} + x/{b} = kx. What is k?',F(1,a)+F(1,b),
            [f'Combine using denominator {a*b}: ({b}x + {a}x)/{a*b}.','The coefficient is the sum of the two reciprocal denominators.'],calc('reciprocal-sum',a=a,b=b),wrong=[F(1,a+b),F(a+b,a),F(a*b,a+b)])
        add('exponent-product',eq,'easy',f'For positive x, x^{n+1} · x^{2*n} = x^k. What is k?',3*n+1,
            ['Multiplying powers with a common base adds the exponents.',f'Add {n+1} and {2*n}.'],calc('exponent-product',p=n+1,q=2*n))
        add('power-coefficient',eq,'medium',f'The expression ({a}x²)^3 equals cx^6. What is c?',a**3,
            ['Cube both the coefficient and the power of x.',f'c = {a}³ and the exponent of x is 2 × 3.'],calc('power',base=a,exponent=3),nonnegative=True)
        add('negative-exponent',eq,'easy',f'What is the exact value of 2^(−{n+1})?',F(1,2**(n+1)),
            ['A negative exponent gives the reciprocal of the corresponding positive power.',f'Compute 1/2^{n+1}.'],calc('power',base=2,exponent=-(n+1)),wrong=[-2**(n+1),F(-1,2**(n+1)),2**(n+1)])
        add('rational-exponent',eq,'medium',f'What is ({a**3})^(2/3)?',a*a,
            [f'The cube root of {a**3} is {a}.','Square that cube root.'],calc('rational-power',base=a**3,numerator=2,denominator=3),nonnegative=True)
        add('radical-factor',eq,'medium',f'For positive k, √{5*a*a} = k√5. What is k?',a,
            [f'{5*a*a} = {a*a} × 5.','Extract the positive square root of the perfect-square factor.'],calc('radical-coefficient',radicand=5*a*a,remaining=5),nonnegative=True)
        add('complete-square',eq,'medium',f'For every x, x² + {2*n}x + k = (x + {n})². What is k?',n*n,
            [f'Expand the right side: x² + {2*n}x + {n*n}.','Match the constant terms.'],calc('complete-square',middle=2*n),nonnegative=True)
        add('vertex-rewrite',eq,'medium',f'The function f(x) = x² − {2*n}x + {n*n+3} is rewritten as (x − h)² + 3. What is h?',n,
            [f'Complete the square using ({n})².',f'The expression is (x − {n})² + 3.'],polynomial([1,-2*n,n*n+3],'vertex_x'))
        add('remainder',eq,'hard',f'When 2x² + {n}x − 3 is divided by x − {n}, what is the remainder?',3*n*n-3,
            ['The remainder theorem says to evaluate the polynomial at the root of the divisor.',f'f({n}) = 2({n})² + {n}({n}) − 3.'],polynomial([2,n,-3],'evaluate',x=n))
        add('cubic-factor',eq,'medium',f'The equation x³ − {a*a}x = 0 has three real solutions. What is the greatest?',a,
            [f'Factor: x(x − {a})(x + {a}) = 0.',f'The roots are 0, {a}, and −{a}.'],polynomial([1,0,-a*a,0],'max_root'))
        add('exponential-rewrite',eq,'medium',f'For every real x, ({2**(n+1)})^x = 2^(kx). What is k?',n+1,
            [f'Write {2**(n+1)} as 2^{n+1}.','A power raised to a power multiplies the exponents.'],calc('log-integer',base=2,value=2**(n+1)))

        r=n+1; s=2*n+3
        coeff=[1,-(r+s),r*s]
        add('quadratic-greater',ne,'medium',f'What is the greater solution of {poly(coeff)} = 0?',s,
            [f'Factor as (x − {r})(x − {s}) = 0.',f'Compare the roots {r} and {s}.'],polynomial(coeff,'max_root'))
        add('quadratic-sum',ne,'medium',f'What is the sum of the two real solutions of x² − {3*n+7}x + {(n+2)*(2*n+5)} = 0?',3*n+7,
            ['For ax² + bx + c = 0, the sum of roots is −b/a.',f'Here a = 1 and b = −{3*n+7}.'],polynomial([1,-(3*n+7),(n+2)*(2*n+5)],'sum_roots'))
        add('quadratic-product',ne,'medium',f'The solutions of x² + {n}x − {a*b} = 0 are r and s. What is rs?',-a*b,
            ['For a monic quadratic, the product of the roots is its constant term.','The discriminant is positive, so the two roots are real.'],polynomial([1,n,-a*b],'product_roots'))
        add('double-root',ne,'hard',f'For what positive value of k does 4x² + kx + {a*a} = 0 have exactly one real solution?',4*a,
            [f'Set the discriminant to zero: k² − {16*a*a} = 0.','Choose the positive value of k.'],calc('double-root-coefficient',a=4,c=a*a),nonnegative=True)
        add('no-real-roots',ne,'medium',f'How many real solutions does (x − {n})² + {n+1} = 0 have?',0,
            ['A square is nonnegative for every real x.',f'Adding the positive number {n+1} prevents the expression from equalling zero.'],polynomial([1,-2*n,n*n+n+1],'count_roots'),nonnegative=True)
        add('radical-extraneous',ne,'hard',f'Solve √(x {signed(6-n)}) = x − {n}. What is the real solution?',n+3,
            [f'The right side must be nonnegative, so x ≥ {n}.',f'Squaring and factoring gives (x − {n+3})(x − {n-2}) = 0.',f'The candidate {n-2} has a negative right side and is extraneous; check {n+3} in the original equation.'],calc('radical-linear',offset=6-n,rhsOffset=-n))
        c=n+2; target=F(c*b+a,c-1)
        add('rational-equation',ne,'hard',f'For x ≠ {b}, solve (x + {a})/(x − {b}) = {c}.',target,
            [f'Multiply by the nonzero denominator: x + {a} = {c}x − {c*b}.',f'Then {c-1}x = {c*b+a}; verify the solution is not {b}.'],calc('rational-linear',numerator=[1,a],denominator=[1,-b],value=c))
        add('excluded-root',ne,'hard',f'For x ≠ {a}, ((x − {a})(x − {b}))/(x − {a}) = 0. What is x?',b,
            [f'Cancel x − {a} on the stated domain.',f'The remaining equation x − {b} = 0 gives the valid root; {a} is excluded.'],calc('rational-zero',numerator=[1,-(a+b),a*b],denominator=[1,-a]))
        add('absolute-greater',ne,'medium',f'What is the greater solution of |2x − {n}| = {n+8}?',n+4,
            [f'Solve 2x − {n} = {n+8} and 2x − {n} = −{n+8}.',f'The two solutions are {n+4} and −4.'],calc('absolute-linear',a=2,b=-n,c=n+8,task='max'))
        add('absolute-impossible',ne,'easy',f'How many real solutions does |x + {a}| = −{n} have?',0,
            ['An absolute value cannot be negative.','The right side is negative, so no real x can satisfy the equation.'],calc('absolute-linear',a=1,b=a,c=-n,task='count'),nonnegative=True)
        add('exponential-equation',ne,'medium',f'If 5^x = {5**(n+1)}, what is x?',n+1,
            [f'Express the right side as 5^{n+1}.','Equate exponents of the same positive base.'],calc('log-integer',base=5,value=5**(n+1)))
        t=2**(n+1)
        add('exponential-substitution',ne,'hard',f'What is the greater solution of 4^x − {t+2}(2^x) + {2*t} = 0?',n+1,
            [f'Let u = 2^x > 0. Then u² − {t+2}u + {2*t} = (u − 2)(u − {t}).',f'Solve 2^x = 2 or 2^x = {t}; the greater exponent is {n+1}.'],calc('exponential-polynomial',base=2,coefficients=[1,-(t+2),2*t]))
        add('nonlinear-intersections',ne,'hard',f'The curves y = x² and y = {n+2}x + {2*n+8} intersect. What is the sum of their x-coordinates?',n+2,
            [f'Set the outputs equal: x² − {n+2}x − {2*n+8} = 0.','Use the sum-of-roots relation; the negative constant guarantees two real roots.'],polynomial([1,-(n+2),-(2*n+8)],'sum_roots'))
        add('circle-line-system',ne,'medium',f'A solution to x² + y² = {25*n*n} has x = {3*n} and y > 0. What is y?',4*n,
            [f'Substitute x: y² = {25*n*n} − {9*n*n} = {16*n*n}.','Choose the positive square root.'],calc('right-triangle-missing',hypotenuse=5*n,leg=3*n),nonnegative=True)
        add('tangent-parameter',ne,'hard',f'The graphs y = x² − {2*n}x + k and y = 0 intersect at exactly one point. What is k?',n*n,
            [f'Exactly one intersection requires discriminant (−{2*n})² − 4k = 0.','Solve for k.'],calc('tangent-constant',a=1,b=-2*n),nonnegative=True)
        k=36*a*a
        add('inverse-square',ne,'hard',f'A light model is I = {k}/d², with distance d > 0. At what distance is I = 9?',2*a,
            [f'Solve d² = {k}/9 = {4*a*a}.','Distance is positive, so use the positive square root.'],calc('inverse-square',constant=k,intensity=9),nonnegative=True)

        add('minimum-value',fn,'medium',f'For all real x, f(x) = x² − {2*n}x + {n*n+n+4}. What is its minimum value?',n+4,
            [f'Complete the square: f(x) = (x − {n})² + {n+4}.','The squared term has minimum zero.'],polynomial([1,-2*n,n*n+n+4],'minimum'))
        h=n+2; height=4*h*h+n
        add('projectile-maximum',fn,'hard',f'A model for height is H(t) = −4(t − {h})² + {height}, for 0 ≤ t ≤ {2*h}. What is the maximum modelled height?',height,
            ['A nonpositive squared term is largest when the square is zero.',f'This occurs at t = {h}, which lies in the given interval.'],polynomial([-4,8*h,height-4*h*h],'maximum'),nonnegative=True)
        add('vertex-graph',fn,'medium','The graph shows a parabola. What is the x-coordinate of its vertex?',n,
            [f'The parabola is y = (x − {n})² + 2.','Its axis of symmetry is x equal to the horizontal shift.'],polynomial([1,-2*n,n*n+2],'vertex_x'),stimulus=graph([[1,-2*n,n*n+2]],[[n,2]],f'Upward parabola with minimum at ({n}, 2).'))
        add('composition',fn,'medium',f'If f(x) = x² − {n}x and g(x) = x + 2, what is f(g({n}))?',2*n+4,
            [f'First g({n}) = {n+2}.',f'Then f({n+2}) = ({n+2})² − {n}({n+2}).'],polynomial([1,-n,0],'evaluate',x=n+2))
        add('shifted-input',fn,'medium',f'For f(x) = (x + 3)² + {n}, what is f({n-1})?',(n+2)**2+n,
            [f'Substitute {n-1} for x: ({n-1} + 3)² + {n}.','Evaluate the square before adding the constant.'],polynomial([1,6,9+n],'evaluate',x=n-1))
        add('population-growth',fn,'medium',f'A culture starts with {50*n} cells and doubles every 3 hours. How many cells does the model predict after 12 hours?',800*n,
            ['Twelve hours contains four doubling periods.',f'Multiply {50*n} by 2^4.'],calc('geometric-growth',initial=50*n,factor=2,periods=4),nonnegative=True)
        add('half-life',fn,'medium',f'A sample starts with {160*n} milligrams. Its mass halves every 2 days. How many milligrams remain after 6 days?',20*n,
            ['Six days contains three half-life periods.',f'Multiply {160*n} by (1/2)^3.'],calc('geometric-growth',initial=160*n,factor='1/2',periods=3),nonnegative=True)
        add('growth-rate',fn,'easy',f'The model P(t) = 100({F(102+n,100)})^t uses t in years. What is the annual percentage increase?',n+2,
            ['Subtract 1 from the annual growth factor.','Multiply that difference by 100 to express it as a percent.'],calc('growth-percent',factor=str(F(102+n,100))),nonnegative=True)
        factor=n+1
        add('exponential-table',fn,'medium','The table follows f(x) = A · b^x with b > 0. What is b?',factor,
            [f'For an input increase of 1, the outputs have constant ratio {factor}.','That ratio is the exponential base b.'],calc('geometric-ratio',values=[3*n,3*n*factor,3*n*factor**2]),stimulus=table(['x','f(x)'],[[0,3*n],[1,3*n*factor],[2,3*n*factor**2]],'Values of the exponential function.'),nonnegative=True)
        add('quadratic-intercept',fn,'medium',f'The function y = (x − {n})² + {2*n} has what y-intercept?',n*n+2*n,
            ['Set x = 0 to locate the y-intercept.',f'y = (−{n})² + {2*n}.'],polynomial([1,-2*n,n*n+2*n],'evaluate',x=0))
        add('rational-table',fn,'hard','The function has form f(x) = k/(x + 2). Use the table to find f(6).',F(a,8),
            [f'The row x = 0 gives k/2 = {F(a,2)}, so k = {a}.','Evaluate k/(6 + 2).'],calc('rational-table',x0=0,y0=str(F(a,2)),offset=2,target=6),stimulus=table(['x','f(x)'],[[0,str(F(a,2))],[2,str(F(a,4))],[4,str(F(a,6))]],'Three values of one rational function.'))
        add('positive-zeros',fn,'medium',f'How many distinct positive zeros does f(x) = (x − {n})(x − {n+2})(x + {n+1}) have?',2,
            [f'The zeros are {n}, {n+2}, and −{n+1}.','Only the first two are positive.'],polynomial(from_roots([n,n+2,-(n+1)]),'count_positive'),nonnegative=True)
