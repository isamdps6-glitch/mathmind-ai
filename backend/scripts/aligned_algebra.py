from fractions import Fraction as F
from aligned_core import linear, system, calc, rule, table, graph, poly, signed

def algebra(out):
    for n in range(1,9):
        a=n+2; b=2*n+3; x=n+4; y=n+1
        def add(name,skill,diff,prompt,answer,steps,proof,**kw): out.add('a-'+name,n,skill,diff,prompt,answer,steps,proof,**kw)
        one='linear-one'; two='linear-two'; fn='linear-functions'; sy='linear-systems'; iq='linear-inequalities'
        add('two-sides',one,'easy',f'What value of x satisfies {a}x + {b} = {n}x + {2*x+b}?',x,
            [f'Subtract {n}x and {b} from both sides to obtain 2x = {2*x}.','Divide by 2.'],linear(2,-2*x),wrong=[2*x,x+b,F(2*x,a)])
        add('fractional',one,'medium',f'If (x + {n}) / {a} = {n+3}, what is x?',a*(n+3)-n,
            [f'Multiply by {a}: x + {n} = {a*(n+3)}.',f'Subtract {n}.'],linear(1,n-a*(n+3)),wrong=[a*(n+3)+n,n+3-n,(n+3)*n])
        c=a*(x-n)-b*x
        add('distribution',one,'medium',f'Solve {a}(x − {n}) = {b}x {signed(c)}.',x,
            [f'Expand and collect terms: ({a} − {b})x = {c+a*n}.',f'Divide by {a-b}; substitution checks both sides.'],linear(a-b,-a*n-c))
        add('identity',one,'hard',f'For what value of k does {a}(x + {n}) = {a}x + k have infinitely many solutions?',a*n,
            [f'Expand the left side: {a}x + {a*n}.','The constant terms must agree for every real x.'],rule('identity-constant',a=a,h=n))
        add('no-solution',one,'hard',f'For what value of k does {a}x + {b} = kx + {b+5} have no solution?',a,
            ['Equal x-coefficients and unequal constants give parallel constraints with no solution.',f'Therefore k must equal {a}.'],rule('no-solution-coefficient',a=a,left=b,right=b+5))
        add('temperature',one,'medium',f'The formula C = 5(F − 32)/9 relates temperatures. What is F when C = {5*n}?',9*n+32,
            [f'{5*n} = 5(F − 32)/9 implies F − 32 = {9*n}.','Add 32.'],linear(5,-160-45*n),wrong=[5*n+32,9*n-32,45*n+32])
        add('taxi',one,'easy',f'A taxi fare is ${n+4} plus $3 per kilometre. A trip costs ${n+4+3*x}. How many kilometres was the trip?',x,
            [f'Remove the fixed charge: {n+4+3*x} − {n+4} = {3*x}.','Divide by $3 per kilometre.'],linear(3,-3*x),nonnegative=True)
        add('consecutive',one,'medium',f'The sum of three consecutive integers is {3*n+15}. What is the greatest integer?',n+6,
            [f'If the first integer is t, then 3t + 3 = {3*n+15}, so t = {n+4}.','The greatest integer is two greater than t.'],linear(3,3-(3*n+15),target=(1,2)))
        add('target-expression',one,'medium',f'If {a}x + {n} = {a*x+n}, what is the value of 2x + 3?',2*x+3,
            [f'Subtract {n} and divide by {a} to get x = {x}.','Substitute into 2x + 3.'],linear(a,-a*x,target=(2,3)))
        total=100*n+(n+2)*(n+3)
        add('commission',one,'medium',f'A salesperson earns ${100*n} plus {n+2}% of sales. Total earnings were ${total}. What was the sales amount in dollars?',100*(n+3),
            [f'Commission earned is {total} − {100*n} = {(n+2)*(n+3)}.',f'Divide by the commission rate, {F(n+2,100)}.'],linear(F(n+2,100),100*n-total),nonnegative=True)
        p=6*x+2*n
        add('perimeter-model',one,'medium',f'A rectangle has width w and length 2w + {n}. Its perimeter is {p}. What is w?',x,
            [f'Use 2(w + 2w + {n}) = {p}.',f'Then 6w = {p-2*n}; divide by 6.'],linear(6,2*n-p),nonnegative=True)
        add('proportion-equation',one,'easy',f'If (x − {n})/{a} = {n+1}/2, what is x?',F(a*(n+1),2)+n,
            [f'Cross-multiply: 2(x − {n}) = {a*(n+1)}.',f'Divide by 2, then add {n}.'],linear(2,-2*n-a*(n+1)))

        add('point-coordinate',two,'easy',f'The point (x, {y}) lies on 2x + 3y = {2*x+3*y}. What is x?',x,
            [f'Substitute y = {y}: 2x + {3*y} = {2*x+3*y}.','Subtract and divide by 2.'],linear(2,3*y-(2*x+3*y)))
        add('x-intercept',two,'easy',f'What is the x-coordinate of the x-intercept of 3x + 2y = {6*(n+1)}?',2*(n+1),
            ['At an x-intercept, y = 0.',f'Solve 3x = {6*(n+1)}.'],linear(3,-6*(n+1)))
        add('y-intercept',two,'easy',f'What is the y-coordinate of the y-intercept of 4x + 3y = {3*(n+5)}?',n+5,
            ['At a y-intercept, x = 0.',f'Solve 3y = {3*(n+5)}.'],linear(3,-3*(n+5)))
        add('standard-slope',two,'medium',f'The equation {a}x + 4y = {b} represents a line. What is its slope?',F(-a,4),
            [f'Isolate y: y = (−{a}/4)x + {b}/4.','The coefficient of x is the slope.'],calc('slope-standard',a=a,b=4),wrong=[F(a,4),F(-4,a),-a])
        add('perpendicular',two,'medium',f'A line has slope −{a}/3. What is the slope of a line perpendicular to it?',F(3,a),
            ['The slopes of nonvertical perpendicular lines multiply to −1.',f'Take the negative reciprocal of −{a}/3.'],calc('perpendicular',slope=str(F(-a,3))),wrong=[F(-3,a),F(a,3),F(-a,3)])
        add('parallel-point',two,'medium',f'A line parallel to y = {a}x + 7 passes through (2, {2*a+n}). What is its y-intercept?',n,
            [f'A parallel line also has slope {a}.',f'Use {2*a+n} = {a}(2) + c to find c.'],calc('intercept',slope=a,x=2,y=2*a+n))
        add('graph-intercept',two,'medium','The graph shows a line. What is the x-coordinate where the line crosses the x-axis?',n+1,
            ['At the x-axis, y = 0.',f'The line has equation y = 2x − {2*(n+1)}, so solve 2x = {2*(n+1)}.'],linear(2,-2*(n+1)),
            stimulus=graph([[2,-2*(n+1)]],[[0,-2*(n+1)],[n+2,2]],f'Line through (0, {-2*(n+1)}) and ({n+2}, 2).'))

        rows=[[0,n],[2,2*a+n],[5,5*a+n]]
        add('table-rate',fn,'easy','The table gives values of a linear function f. What is its rate of change?',a,
            [f'From x = 0 to x = 2, the output increases by {2*a}.','Divide the output change by the input change, 2.'],calc('slope-points',points=[[0,n],[2,2*a+n]]),stimulus=table(['x','f(x)'],rows,'Values of the linear function f.'))
        add('table-initial',fn,'easy','The table gives a linear relationship. What is the y-intercept of its graph?',b,
            [f'The rate is ({3*a+b} − {a+b})/(3 − 1) = {a}.',f'Substitute (1, {a+b}) into y = {a}x + c.'],calc('intercept',slope=a,x=1,y=a+b),stimulus=table(['x','y'],[[1,a+b],[3,3*a+b],[4,4*a+b]],'Values on one line.'))
        add('function-input',fn,'medium',f'For f(x) = {a}x − {n}, what input gives f(x) = {a*x-n}?',x,
            [f'Set {a}x − {n} = {a*x-n}.',f'Add {n}, then divide by {a}.'],linear(a,-a*x))
        ans=f'The initial amount of water, {20+n} litres.'
        add('intercept-meaning',fn,'easy',f'The model V(t) = {20+n} − {n+1}t gives water volume in litres after t minutes. What does {20+n} represent?',ans,
            ['Evaluate the model at t = 0.','The constant gives the amount present before draining starts.'],rule('initial-meaning',value=20+n),
            wrong=[f'The litres drained each minute, {20+n}.',f'The total draining time, {20+n} minutes.',f'The volume remaining after {20+n} minutes.'])
        ans=f'The cost increases by {n+2} dollars for each additional kilometre.'
        add('slope-meaning',fn,'easy',f'A delivery fee is modelled by C(d) = {n+8} + {n+2}d, where d is kilometres and C is dollars. What does the coefficient of d mean?',ans,
            ['Increasing d by 1 changes C by its coefficient.','The slope has units of dollars per kilometre.'],rule('slope-meaning',rate=n+2),
            wrong=[f'The initial delivery fee is {n+2} dollars.',f'The delivery can be at most {n+2} kilometres.',f'The distance increases by {n+2} kilometres per dollar.'])
        add('plans-equal',fn,'medium',f'Plan A costs ${10+n} plus $4 per visit. Plan B costs ${10+n+2*x} plus $2 per visit. For how many visits are the costs equal?',x,
            [f'Set {10+n} + 4v = {10+n+2*x} + 2v.',f'Then 2v = {2*x}.'],linear(2,-2*x),nonnegative=True)
        add('function-change',fn,'medium',f'If f(x) = {a}x + {b}, what is f(x + 3) − f(x)?',3*a,
            [f'Substitute x + 3: f(x + 3) = {a}x + {3*a} + {b}.','Subtract f(x); the terms involving x and the intercept cancel.'],calc('linear-change',slope=a,increment=3))
        add('graph-output',fn,'easy',f'The graph shows a linear function f. What is f({n+2})?',3*n+4,
            [f'The line has slope 2 and y-intercept {n}.',f'At x = {n+2}, y = 2({n+2}) + {n}.'],calc('line-evaluate',slope=2,intercept=n,x=n+2),stimulus=graph([[2,n]],[[0,n],[n+2,3*n+4]],f'Line through (0, {n}) and ({n+2}, {3*n+4}).'))
        add('tank-empty',fn,'medium',f'A tank starts with {a*x} litres and drains at {a} litres per minute. After how many minutes will it be empty?',x,
            [f'Set the remaining volume {a*x} − {a}t equal to zero.','Divide the initial volume by the draining rate.'],linear(-a,a*x),nonnegative=True)

        add('tickets',sy,'medium',f'A theatre sold {x+y} tickets. Adult tickets cost $9 and child tickets cost $5. The receipts were ${9*x+5*y}. How many adult tickets were sold?',x,
            [f'Let A + C = {x+y} and 9A + 5C = {9*x+5*y}.',f'Subtract five times the first equation from the second: 4A = {4*x}.'],system([[1,1],[9,5]],[x+y,9*x+5*y]),nonnegative=True)
        add('mixture',sy,'hard',f'A {x+y}-kilogram mixture uses nuts costing $8/kg and seeds costing $3/kg. Its total cost is ${8*x+3*y}. How many kilograms of nuts are in the mixture?',x,
            [f'N + S = {x+y} and 8N + 3S = {8*x+3*y}.',f'Eliminate S to get 5N = {5*x}.'],system([[1,1],[8,3]],[x+y,8*x+3*y]),nonnegative=True)
        add('wheels',sy,'medium',f'A shop has {x+y} bicycles and tricycles altogether, with {2*x+3*y} wheels in total. How many tricycles are there?',y,
            [f'Let B + T = {x+y} and 2B + 3T = {2*x+3*y}.','Subtract twice the first equation from the second.'],system([[1,1],[2,3]],[x+y,2*x+3*y],target=(0,1,0)),nonnegative=True)
        add('sum-target',sy,'medium',f'If 2x + y = {2*x+y} and x + 2y = {x+2*y}, what is x + y?',x+y,
            [f'Add the equations: 3x + 3y = {3*(x+y)}.','Divide by 3.'],system([[2,1],[1,2]],[2*x+y,x+2*y],target=(1,1,0)))
        add('parallel-parameter',sy,'hard',f'The system {a}x + 2y = 7 and {2*a}x + ky = 15 has no solution. What is k?',4,
            ['The x-coefficient doubles, so the y-coefficient must double for parallel lines.','The constants are not in the same ratio, so the lines are distinct.'],rule('system-no-solution',row1=[a,2,7],row2x=2*a,row2constant=15))
        add('infinite-system',sy,'hard',f'For what value of k do x + {a}y = {b} and 3x + {3*a}y = k have infinitely many solutions?',3*b,
            ['The second equation must be exactly three times the first.','Multiply the first constant by 3.'],rule('system-identity',constant=b,scale=3))
        add('difference-target',sy,'medium',f'The system x + y = {x+y} and 3x − y = {3*x-y} has a solution. What is x − y?',x-y,
            [f'Add the equations to obtain 4x = {4*x}, giving x = {x}.',f'Then y = {y}; subtract.'],system([[1,1],[3,-1]],[x+y,3*x-y],target=(1,-1,0)))
        add('graph-intersection',sy,'medium','Two lines are shown. What is the x-coordinate of their intersection?',n+2,
            [f'The lines are y = x + {n} and y = −x + {3*n+4}.',f'Equating outputs gives 2x = {2*n+4}.'],system([[-1,1],[1,1]],[n,3*n+4]),stimulus=graph([[1,n],[-1,3*n+4]],[[n+2,2*n+2]],'The two labelled lines intersect at the marked point.'))

        add('negative-bound',iq,'medium',f'What is the greatest integer x satisfying −3x + {n} ≥ {n-3*x}?',x,
            [f'Subtract {n}: −3x ≥ {-3*x}.','Dividing by −3 reverses the inequality.'],calc('integer-bound',a=-3,b=n,c=n-3*x,relation='ge',task='greatest'))
        add('budget',iq,'easy',f'A club has ${7*x+n} available. After a ${n} fee, it buys shirts at $7 each. What is the greatest number of shirts it can buy?',x,
            [f'The budget inequality is 7s + {n} ≤ {7*x+n}.','Subtract the fee and divide by 7.'],calc('integer-bound',a=7,b=n,c=7*x+n,relation='le',task='greatest'),nonnegative=True)
        points=[[n,n],[2*n,2*n],[n,3*n],[3*n,n]]
        add('feasible-point',iq,'medium',f'Which point satisfies x ≥ 0, y ≥ 0, and x + y ≤ {3*n}?',f'({n}, {n})',
            ['Check both nonnegativity constraints, then add the coordinates.',f'For ({n}, {n}), the sum {2*n} is at most {3*n}; every other listed point has sum {4*n}.'],rule('feasible-point',points=points,limit=3*n),wrong=[f'({p[0]}, {p[1]})' for p in points[1:]])
        add('integer-interval',iq,'easy',f'How many integers x satisfy {n} ≤ x ≤ {n+4}?',5,
            ['Both endpoints are included.',f'Count the integers from {n} through {n+4}, or subtract endpoints and add 1.'],calc('integer-count',lower=n,upper=n+4),nonnegative=True)
        add('minimum-production',iq,'medium',f'A fundraiser has ${n}. Each sale adds $4. What is the least number of sales needed to reach at least ${n+4*x-1}?',x,
            [f'Solve {n} + 4s ≥ {n+4*x-1}.','Round the bound upward because sales must be whole numbers.'],calc('integer-bound',a=4,b=n,c=n+4*x-1,relation='ge',task='least'),nonnegative=True)
        add('two-variable-bound',iq,'hard',f'A pair (x, y) must satisfy 2x + 3y ≥ {2*x+3*n-1}. If y = {n} and x is an integer, what is the least possible x?',x,
            [f'Substitute y = {n} to get 2x ≥ {2*x-1}.','Divide by 2 and take the least integer at or above the bound.'],calc('integer-bound',a=2,b=3*n,c=2*x+3*n-1,relation='ge',task='least'))
