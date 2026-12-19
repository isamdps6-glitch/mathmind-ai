from fractions import Fraction as F
from aligned_core import calc, rule, table, graph

def data_geometry(out):
    for n in range(1,9):
        def data(name,skill,diff,prompt,answer,steps,proof,**kw): out.add('d-'+name,n,skill,diff,prompt,answer,steps,proof,**kw)
        def geo(name,skill,diff,prompt,answer,steps,proof,**kw): out.add('g-'+name,n,skill,diff,prompt,answer,steps,proof,**kw)
        data('unit-rate','ratios-units','easy',f'A machine fills {24*n} bottles in 6 minutes at a constant rate. How many bottles does it fill per minute?',4*n,
            ['Divide the total number of bottles by the number of minutes.',f'{24*n}/6 gives the unit rate.'],calc('unit-rate',quantity=24*n,time=6),nonnegative=True)
        data('compound-units','ratios-units','medium',f'A belt moves {50*n} centimetres per minute. Using 100 centimetres = 1 metre and 60 minutes = 1 hour, what is the speed in metres per hour?',30*n,
            [f'Convert to metres per minute: {50*n}/100.', 'Multiply by 60 minutes per hour; units cancel to metres per hour.'],calc('unit-conversion',value=50*n,numerator=60,denominator=100),nonnegative=True)
        old=200+40*n; new=old*(100+n+4)//100
        # Choose a base divisible by 100 so the stated increase is exact.
        old=100*(n+2); new=(n+2)*(104+n)
        data('percent-increase','percentages','medium',f'A price increases from ${old} to ${new}. What is the percentage increase?',n+4,
            [f'The increase is {new} − {old} = {new-old}.','Divide by the original price, then multiply by 100.'],calc('percent-change',old=old,new=new),nonnegative=True)
        price=100*n; discount=10; tax=5
        data('discount-tax','percentages','medium',f'An item costs ${price}. A 10% discount is applied, followed by 5% tax on the discounted price. What is the final cost in dollars?',F(price*90*105,10000),
            [f'After the discount, the price is {F(price*90,100)}.', 'Apply tax by multiplying that sale price by 1.05; do not add the two percentages.'],calc('successive-percent',initial=price,factors=['9/10','21/20']),nonnegative=True)
        data('reverse-percent','percentages','medium',f'After a 25% decrease, an account has ${75*(n+3)}. What was its balance before the decrease?',100*(n+3),
            [f'The new balance is 75% of the old balance: 0.75B = {75*(n+3)}.','Divide by 0.75.'],calc('reverse-percent',final=75*(n+3),factor='3/4'),nonnegative=True)
        values=[n,n+4,n+9]; freq=[2,3,1]
        data('frequency-mean','one-variable-data','medium','The table lists data values and their frequencies. What is the mean of the six observations?',F(6*n+21,6),
            [f'The weighted sum is 2({n}) + 3({n+4}) + ({n+9}) = {6*n+21}.','Divide by the total frequency, 6.'],calc('frequency-mean',values=values,frequencies=freq),stimulus=table(['Value','Frequency'],list(map(list,zip(values,freq))),'Frequency distribution of six observations.'))
        values=[n,n+2,n+7]
        data('frequency-median','one-variable-data','medium','What is the median of the observations represented in the table?',n+2,
            ['There are six values, so average the third and fourth in sorted order.',f'Both middle observations equal {n+2}.'],calc('frequency-median',values=values,frequencies=[2,3,1]),stimulus=table(['Value','Frequency'],[[n,2],[n+2,3],[n+7,1]],'Six ordered observations represented by frequencies.'))
        shift=n+3
        ans=f'The mean increases by {shift}; the standard deviation stays the same.'
        data('spread-shift','one-variable-data','medium',f'Data set A is {n}, {n+3}, {n+6}. Set B is formed by adding {shift} to every value in A. Which comparison is correct?',ans,
            ['Adding one constant shifts every observation equally.','Distances from the mean do not change, so the standard deviation is unchanged.'],rule('shift-statistics',values=[n,n+3,n+6],shift=shift),
            wrong=[f'Both the mean and standard deviation increase by {shift}.','The mean stays the same; the standard deviation increases.','Both the mean and standard deviation stay the same.'])
        points=[[1,2+n],[2,5+n],[3,5+n],[4,9+n],[5,10+n]]
        data('scatter-prediction','two-variable-data','medium',f'A scatterplot and the fitted line y = 2x + {n} are shown. What y-value does the model predict at x = 6?',12+n,
            ['A prediction uses the fitted line, not the nearest observed point.',f'Substitute x = 6 into 2x + {n}.'],calc('line-evaluate',slope=2,intercept=n,x=6),stimulus=graph([[2,n]],points,f'Observed points and fitted line y = 2x + {n}.'))
        data('scatter-residual','two-variable-data','medium',f'The model is y = 2x + {n}. At x = {n+2}, an observation is {3*n+7}. What is its residual, defined as observed minus predicted?',3,
            [f'The predicted value is 2({n+2}) + {n} = {3*n+4}.',f'Subtract: {3*n+7} − {3*n+4}.'],calc('residual',slope=2,intercept=n,x=n+2,observed=3*n+7),stimulus=graph([[2,n]],[[n+2,3*n+7]],'The marked point is the observation being compared with the fitted line.'))
        ans='Exponential growth, because each equal input step doubles the output.'
        data('model-comparison','two-variable-data','medium','Which type of model best represents the pattern in the table?',ans,
            ['For equal input steps, the output ratios are constant at 2.','The output differences are not constant, so the pattern is not linear.'],rule('growth-model',values=[n,2*n,4*n,8*n]),
            wrong=['Linear growth, because the output increases by a constant amount.','Linear decay, because each output is half the previous output.','A constant model, because all outputs are equal.'],
            stimulus=table(['x','y'],[[0,n],[1,2*n],[2,4*n],[3,8*n]],'Values for equal input steps.'))
        data('two-way-conditional','probability','medium','A member of Club A is selected at random. Using the table, what is the probability the member plays tennis?',F(n+3,2*n+8),
            [f'Conditioning on Club A restricts the sample space to {2*n+8} members.',f'Of those, {n+3} play tennis; divide favourable outcomes by that group total.'],calc('conditional-table',favourable=n+3,givenTotal=2*n+8),probability=True,
            wrong=[F(n+3,5*n+14),F(n+5,2*n+8),F(n+3,n+5)],stimulus=table(['Group','Plays tennis','Does not play tennis'],[['Club A',n+3,n+5],['Club B',2*n+2,n+4]],'Club membership and tennis participation.'))
        data('complement','probability','easy',f'A bag contains {n+2} green and 3 blue tokens. One is drawn at random. What is the probability it is not green?',F(3,n+5),
            [f'There are {n+5} equally likely tokens.','Not green means blue, so count the three blue tokens.'],calc('probability-complement',successes=n+2,total=n+5),probability=True,wrong=[F(n+2,n+5),F(1,n+5),F(3,n+2)])
        data('margin-interval','inference','easy',f'A poll estimates support at {52+n}% with a margin of error of {n+2} percentage points. What is the upper endpoint of the interval, in percent?',54+2*n,
            ['Add the margin of error to the estimate.',f'{52+n} + {n+2} gives the upper endpoint.'],calc('margin-upper',estimate=52+n,margin=n+2),nonnegative=True)
        population=2000+100*n
        data('sample-estimate','inference','medium',f'In a random sample of 100 trees, {n+12} have a condition. If the park has {population} trees, how many trees are estimated to have the condition?',(n+12)*(20+n),
            [f'The sample proportion is {n+12}/100.','Multiply that proportion by the population size; this is an estimate, not an exact census count.'],calc('population-estimate',successes=n+12,sample=100,population=population),nonnegative=True)
        ans='Survey B, because its random sample is larger.'
        data('sample-precision','inference','medium',f'Surveys A and B use random samples of {50*(n+1)} and {200*(n+1)} people from the same population. All else equal, at the same confidence level, which is expected to have a smaller margin of error?',ans,
            ['A larger random sample generally reduces sampling variability.','This comparison assumes the other conditions are the same.'],rule('sample-precision',a=50*(n+1),b=200*(n+1)),
            wrong=['Survey A, because its sample is smaller.','Their margins must be identical because confidence levels match.','Survey B must have zero margin of error.'])
        ans='The results can be generalised to the club membership that was randomly sampled.'
        data('sampling-scope','study-design','medium',f'A district has {n+10} schools. A researcher randomly samples students only from a science club with {30+5*n} members. Which population is supported by that sampling design?',ans,
            ['The sampling frame is the club, not the whole district.','Random selection supports inference to the population from which the random sample was drawn.'],rule('sampling-scope',frame='club'),
            wrong=['All students in the district, because the sample was random.','All students in every school in the country.','Only adults in the district, because students belong to families.'])
        ans='Random assignment supports a causal comparison for participants; volunteering alone does not ensure population representativeness.'
        data('random-assignment','study-design','hard',f'A study recruits {60+10*n} volunteers and randomly assigns them to two exercise routines for {n+2} weeks. Which statement about the design is justified?',ans,
            ['Random assignment helps isolate a treatment effect between the study groups.','A volunteer sample is not automatically representative of a broader population.'],rule('random-assignment',assigned=True,randomSample=False),
            wrong=['Random assignment guarantees every person will respond identically.','A volunteer sample guarantees the result applies to all people.','Random assignment prevents any causal comparison.'])

        L=n+5; W=n+4; s=n+1
        geo('composite-area','area-volume','medium',f'A rectangular panel is {L} cm by {W} cm. A square opening of side {s} cm is cut out entirely within it. What area, in square centimetres, remains?',L*W-s*s,
            [f'The rectangle has area {L*W}, and the opening has area {s*s}.','Subtract the opening from the outer area.'],calc('composite-area',length=L,width=W,side=s),nonnegative=True)
        geo('cone-volume','area-volume','medium',f'A cone has radius {3*n} and height 4. Its volume is kπ cubic units. What is k?',12*n*n,
            ['Use V = πr²h/3.',f'The coefficient of π is ({3*n})²(4)/3.'],calc('solid-volume',shape='cone',radius=3*n,height=4),nonnegative=True)
        geo('sphere-volume','area-volume','medium',f'A sphere has radius {3*n}. Its volume is kπ cubic units. What is k?',36*n**3,
            ['Use V = 4πr³/3.',f'The coefficient of π is 4({3*n})³/3.'],calc('solid-volume',shape='sphere',radius=3*n),nonnegative=True)
        geo('volume-scale','area-volume','hard',f'Two similar solids have corresponding lengths in ratio {n+1}:1, larger to smaller. The smaller has volume 8. What is the larger volume?',8*(n+1)**3,
            ['Volumes scale with the cube of a linear scale factor.',f'Multiply 8 by ({n+1})³.'],calc('scale-measure',measure=8,factor=n+1,dimension=3),nonnegative=True)
        acute=20+3*n
        geo('parallel-angles','lines-triangles','easy',f'Two parallel lines are cut by a transversal. An acute angle formed is {acute}°. What is the measure of an obtuse angle formed, in degrees?',180-acute,
            ['The acute and obtuse angles are supplementary.','Subtract the acute angle from 180°.'],calc('supplement',angle=acute),nonnegative=True)
        geo('similar-sides','lines-triangles','medium',f'Triangles ABC and DEF are similar, with AB corresponding to DE and BC to EF. If AB = {n+2}, DE = {2*(n+2)}, and BC = {n+5}, what is EF?',2*(n+5),
            [f'The scale factor from ABC to DEF is {2*(n+2)}/{n+2} = 2.',f'Multiply BC = {n+5} by that factor.'],calc('similar-side',small=n+2,large=2*(n+2),other=n+5),nonnegative=True)
        geo('right-hypotenuse','right-triangles','easy',f'A right triangle has perpendicular legs of lengths {3*n} and {4*n}. What is the hypotenuse length?',5*n,
            [f'Apply c² = ({3*n})² + ({4*n})² = {25*n*n}.','Take the positive square root.'],calc('hypotenuse',legs=[3*n,4*n]),nonnegative=True)
        geo('special-triangle','right-triangles','medium',f'A right triangle has a 30° angle and hypotenuse {2*(n+2)}. Its side opposite 60° has length k√3. What is k?',n+2,
            ['The side ratios in a 30°–60°–90° triangle are 1 : √3 : 2.',f'Half the hypotenuse is {n+2}, the coefficient of √3 for the long leg.'],calc('special-triangle',hypotenuse=2*(n+2)),nonnegative=True)
        geo('sine','right-triangles','easy',f'For acute θ in a right triangle, the opposite side is {3*n} and the hypotenuse is {5*n}. What is sin θ?',F(3,5),
            ['Sine is opposite divided by hypotenuse.',f'Reduce {3*n}/{5*n}.'],calc('trig-ratio',opposite=3*n,hypotenuse=5*n),wrong=[F(4,5),F(5,3),F(3,4)])
        geo('cofunction','right-triangles','medium',f'In a right triangle with hypotenuse {5*n} and opposite leg {3*n}, acute θ has sin θ = 3/5. What is cos(90° − θ)?',F(3,5),
            ['The two acute angles of a right triangle are complementary.','The cosine of the complement equals the sine of the original angle.'],calc('cofunction',sinValue='3/5'),wrong=[F(4,5),F(2,5),F(5,3)])
        geo('area-scale','lines-triangles','medium',f'Two similar triangles have areas 7 and {7*(n+1)**2}. What is the ratio of a side of the larger triangle to the corresponding side of the smaller?',n+1,
            [f'The area ratio is {(n+1)**2}.','The positive linear scale factor is the square root of the area ratio.'],calc('area-to-length',small=7,large=7*(n+1)**2),nonnegative=True)
        geo('radians','circles','medium',f'An angle measures {n+1}π/6 radians. What is its measure in degrees?',30*(n+1),
            ['Multiply radians by 180°/π.',f'({n+1}/6) × 180 gives the angle in degrees.'],calc('radians-degrees',piNumerator=n+1,denominator=6),nonnegative=True)
        geo('arc-radians','circles','hard',f'A circle has radius {2*(n+2)}. An arc subtends π/3 radians at the centre. Its length is kπ. What is k?',F(2*(n+2),3),
            ['For an angle in radians, arc length is radius × angle.',f'The coefficient of π is {2*(n+2)} × 1/3.'],calc('arc-coefficient',radius=2*(n+2),piNumerator=1,denominator=3),nonnegative=True)
        geo('sector-area','circles','medium',f'A sector in a circle of radius {6*n} has central angle 30°. Its area is kπ. What is k?',3*n*n,
            [f'The full circle has area {36*n*n}π.','Multiply by 30/360 = 1/12.'],calc('sector-coefficient',radius=6*n,degrees=30),nonnegative=True)
        geo('circle-centre','circles','easy',f'What is the y-coordinate of the centre of (x − {n+2})² + (y + {n+5})² = {(n+6)**2}?',-(n+5),
            ['Compare with (x − h)² + (y − k)² = r².',f'The second term is y − (−{n+5}), so the centre has negative y-coordinate.'],calc('circle-centre',yOffset=n+5),wrong=[n+5,n+2,-(n+2)])
        geo('circle-completion','circles','hard',f'The equation x² + y² − {2*n}x + {4*n}y − {4*n*n} = 0 represents a circle. What is its radius?',3*n,
            [f'Complete both squares: (x − {n})² + (y + {2*n})² = {9*n*n}.','The radius is the positive square root of the right side.'],calc('circle-radius',xCoefficient=-2*n,yCoefficient=4*n,constant=-4*n*n),nonnegative=True)
        geo('tangent-length','circles','hard',f'Point P is {13*n} units from the centre of a circle of radius {5*n}. A segment from P is tangent to the circle. What is its length?',12*n,
            ['The radius to a point of tangency is perpendicular to the tangent segment.',f'Use the right triangle: tangent² = ({13*n})² − ({5*n})².'],calc('tangent-length',distance=13*n,radius=5*n),nonnegative=True)
        geo('chord','circles','hard',f'A chord in a circle of radius {5*n} is {3*n} units from the centre, measured perpendicularly. What is the chord length?',8*n,
            ['A perpendicular from the centre bisects the chord.',f'Half-chord = √(({5*n})² − ({3*n})²) = {4*n}; double it.'],calc('chord',radius=5*n,distance=3*n),nonnegative=True)
