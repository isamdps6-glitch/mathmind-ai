"""Scoped update of the retained targeted-edit manuscript; no analytical refitting.

Original paragraph/run properties, sections and embedded diagrams are retained.
New full-width research exhibits reuse the source's one/two-column pattern.
"""
import argparse,hashlib,json,zipfile,re
from copy import deepcopy
from difflib import SequenceMatcher
from pathlib import Path
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches,Pt
from docx.text.paragraph import Paragraph

HERE=Path(__file__).resolve().parent;REPO=HERE.parents[1]
NAMES={'global_accuracy':'Global accuracy','skill_accuracy':'Skill accuracy','student_history':'Student history','student_skill_history':'Student + skill history','bkt_default':'Original BKT','bkt_calibrated':'Calibrated BKT','pfa':'PFA / logistic','dkt':'Small DKT'}

def replace(p,new):
    old=p.text;spans=[];pos=0
    for r in p.runs:spans.append((r,pos,pos+len(r.text)));pos+=len(r.text)
    for op,a,b,c,e in reversed(SequenceMatcher(None,old,new,autojunk=False).get_opcodes()):
        if op=='equal':continue
        owners=[(r,s,t) for r,s,t in spans if s<b and t>a]
        if owners:
            for r,s,t in reversed(owners):
                left=max(a-s,0);right=min(b-s,t-s)
                r.text=r.text[:left]+(new[c:e] if r is owners[0][0] else '')+r.text[right:]
        else:
            r,s,t=next(((r,s,t) for r,s,t in spans if s<=a<=t),spans[-1]);k=a-s;r.text=r.text[:k]+new[c:e]+r.text[k:]
    assert p.text==new

def run(source,output,figures,auditdir):
    d=Document(source);p=list(d.paragraphs);changes=[]
    assert len(p)==245 and len(d.inline_shapes)==4 and len(d.sections)==8,'Use the retained 12-page targeted edit as source'
    empirical=json.loads((REPO/'research/validation/outputs/empirical.json').read_text())
    ablation=json.loads((REPO/'research/validation/outputs/ablation.json').read_text())
    models=empirical['models'];byname={m['model']:m for m in models}
    def edit(i,text):
        changes.append(dict(paragraph=i,before=p[i].text,after=text));replace(p[i],text)
    def newpara(cursor,text='',template=11,keep=False):
        el=OxmlElement('w:p');cursor.addnext(el);q=Paragraph(el,p[0]._parent)
        if p[template]._p.pPr is not None:q._p.append(deepcopy(p[template]._p.pPr))
        # Never clone a source section boundary onto an ordinary addition.
        for sect in q._p.xpath('./w:pPr/w:sectPr'):sect.getparent().remove(sect)
        r=q.add_run(text)
        if p[template].runs and p[template].runs[0]._r.rPr is not None:r._r.insert(0,deepcopy(p[template].runs[0]._r.rPr))
        q.paragraph_format.keep_with_next=keep
        return el
    def block(after,items):
        cur=p[after]._p
        boundaries=cur.xpath('./w:pPr/w:sectPr')
        boundary=deepcopy(boundaries[0]) if boundaries else None
        if boundaries:boundaries[0].getparent().remove(boundaries[0])
        for text,template in items:cur=newpara(cur,text,template,template==10)
        if boundary is not None:
            q=Paragraph(cur,p[0]._parent);q._p.get_or_add_pPr().append(boundary)
        return cur
    def mr(text):
        r=OxmlElement('m:r');t=OxmlElement('m:t');t.text=text;r.append(t);return r
    def sub(base,index):
        x=OxmlElement('m:sSub');b=OxmlElement('m:e');b.append(mr(base));s=OxmlElement('m:sub');s.append(mr(index));x.extend([b,s]);return x
    def frac(top,bottom):
        f=OxmlElement('m:f');n=OxmlElement('m:num');n.append(mr(top));den=OxmlElement('m:den');den.append(mr(bottom));f.extend([n,den]);return f
    def bar_sub(letter,index):
        x=OxmlElement('m:sSub');base=OxmlElement('m:e');bar=OxmlElement('m:bar');prop=OxmlElement('m:barPr');pos=OxmlElement('m:pos');pos.set(qn('m:val'),'top');prop.append(pos);e=OxmlElement('m:e');e.append(mr(letter));bar.extend([prop,e]);base.append(bar);s=OxmlElement('m:sub');s.append(mr(index));x.extend([base,s]);return x
    def equation(cursor,parts):
        el=newpara(cursor,'',59);q=Paragraph(el,p[0]._parent)
        for r in list(el.findall(qn('w:r'))):el.remove(r)
        q.paragraph_format.keep_with_next=False;q.paragraph_format.space_after=Pt(5)
        math=OxmlElement('m:oMath');el.append(math)
        for part in parts:math.append(mr(part) if isinstance(part,str) else part)
        return el
    def sectionbreak(cursor,columns):
        el=newpara(cursor,'',3);props=el.find(qn('w:pPr'))
        if props is None:props=OxmlElement('w:pPr');el.insert(0,props)
        sect=deepcopy(d.sections[1 if columns==2 else 2]._sectPr)
        typ=sect.find(qn('w:type'))
        if typ is None:typ=OxmlElement('w:type');sect.insert(0,typ)
        typ.set(qn('w:val'),'continuous');props.append(sect)
        q=Paragraph(el,p[0]._parent);q.paragraph_format.space_before=Pt(0);q.paragraph_format.space_after=Pt(0);q.paragraph_format.line_spacing=Pt(1)
        for r in q.runs:r.font.size=Pt(1)
        return el
    def table(cursor,headers,rows,widths):
        t=d.add_table(rows=1,cols=len(headers));t.autofit=False
        original=d.tables[0]._tbl.tblPr
        t._tbl.remove(t._tbl.tblPr);t._tbl.insert(0,deepcopy(original))
        total=t._tbl.tblPr.find(qn('w:tblW'))
        if total is not None:total.set(qn('w:w'),'10224');total.set(qn('w:type'),'dxa')
        for col,width in zip(t.columns,widths):col.width=Inches(width)
        for j,h in enumerate(headers):t.rows[0].cells[j].text=h
        for values in rows:
            cells=t.add_row().cells
            for j,v in enumerate(values):cells[j].text=str(v)
        for ri,row in enumerate(t.rows):
            pr=row._tr.get_or_add_trPr();cant=OxmlElement('w:cantSplit');pr.append(cant)
            if ri==0:pr.append(OxmlElement('w:tblHeader'))
            for j,c in enumerate(row.cells):
                c.width=Inches(widths[j])
                if ri==0:
                    shd=OxmlElement('w:shd');shd.set(qn('w:fill'),'203864');c._tc.get_or_add_tcPr().append(shd)
                for q in c.paragraphs:
                    q.paragraph_format.space_before=Pt(2);q.paragraph_format.space_after=Pt(2);q.paragraph_format.line_spacing=1
                    q.paragraph_format.keep_with_next=ri==0
                    for r in q.runs:
                        r.font.name='Times New Roman';r.font.size=Pt(8.5);r.bold=ri==0
                        if ri==0:
                            from docx.shared import RGBColor
                            r.font.color.rgb=RGBColor.from_string('FFFFFF')
        cursor.addnext(t._tbl);return t._tbl
    def image(cursor,name,caption):
        el=newpara(cursor,'',85,True);q=Paragraph(el,p[0]._parent);q.alignment=1
        r=q.add_run();r.add_picture(str(figures/name),width=Inches(7.05))
        # New drawings get useful alternate text, without altering old diagrams.
        for dp in r._r.xpath('.//wp:docPr'):dp.set('descr',caption)
        return newpara(el,caption,194)

    # Local consistency edits: retain satisfactory prose and all original headings.
    edit(5,'The platform incorporates diagnostic assessment, adaptive practice, progress tracking and rule-based error classification. Its evaluation combines the original reproducible 60-learner simulation with paired computational ablations and an external response-prediction benchmark using genuine Junyi Academy mathematics learning records. These complementary analyses examine the system under defined learning assumptions and observed response histories.')
    edit(6,p[6].text+' The Junyi benchmark compared eight predictors on 12,542 held-out interactions from 253 learners. PFA/logistic regression achieved ROC-AUC 0.706 and Brier score 0.194, compared with 0.586 and 0.277 for the deployed BKT defaults. Pooled BKT calibration reduced Brier score to 0.211. The paired ablation separated scheduling from the assumed efficiency bonus. These results strengthen model validation while maintaining a distinction between predictive performance and educational effectiveness.')
    edit(32,'The simulation addresses learning-outcome comparisons under specified assumptions. The added ablation evaluates simulated weakness identification against latent ground truth, while the Junyi benchmark evaluates prediction of observed responses; an educational intervention effect is a separate question.')
    edit(46,p[46].text.replace('subsequent calibration of the system','the empirical calibration reported in this study'))
    edit(105,p[105].text+' The published SAT Math framework supplies the content-domain reference [16].')
    edit(119,'The original implementation reached 20 passing backend tests. The verified validation release subsequently passed 1,222 backend tests on each of SQLite and PostgreSQL, a frontend production build and a complete staging Docker build. Nine research checks examined numerical equivalence, causal prediction histories and source preservation. Deployed checks covered adaptive routing, persistence, fixed assessments, research exports and aggregate publication [17].')
    edit(124,'The evaluation combines three complementary components: the preserved simulation-based comparison, a paired component-ablation study, and an external observational response-prediction benchmark. The original simulation design is retained below; the subsequent components are described in Sections V.H–V.J.')
    edit(192,'The sensitivity results describe how the specified learning dynamics affect the estimated difference. The paired ablation in Section VI.F now retains adaptive scheduling at α = 0, separating the scheduling policy from the explicit efficiency bonus.')
    edit(201,'For this reason, independently generated assessment performance remains the primary outcome of the original simulation. Response-prediction metrics and simulated mastery-estimation error are reported separately.')
    edit(204,'The findings provide complementary computational and empirical investigations of adaptive mathematics practice using Bayesian Knowledge Tracing.')
    edit(210,'The study therefore provides three connected contributions: a working implementation of BKT-guided mathematics practice, a reproducible simulation framework that isolates policy components and assumptions, and an empirical comparison of eight response-prediction models on genuine external mathematics learning records.')
    edit(214,'First, the learning-outcome comparison remains simulation-based. The Junyi records add genuine observational evidence for response prediction, while educational effectiveness and SAT-score improvement require an appropriately designed participant evaluation.')
    edit(215,'Second, the efficiency bonus remains a specified modelling assumption. The new ablations isolate topic allocation, difficulty selection and bonus magnitude; their results describe the consequences of those assumptions rather than an observed learning mechanism.')
    edit(217,'Fourth, the deployed BKT parameters remain illustrative SAT-platform defaults. Pooled parameters have now been fitted to Junyi responses, but exercise identifiers are skill proxies and their correspondence to SAT subtopics has not been established. External calibration therefore does not warrant reinterpretation of existing mastery records.')
    edit(221,'Calibrating and evaluating SAT-domain parameters using appropriately consented learner responses.')
    edit(231,'MathMind AI establishes a technical and methodological foundation for further investigation into personalised mathematics education. The completed external benchmark and component ablations strengthen that foundation by making predictive performance, model assumptions and deployment decisions explicit, while preserving a clear route towards SAT-domain and educational-outcome validation.')

    block(47,[('PFA models response probability through skill difficulty and prior successful and unsuccessful practice [10]. Deep Knowledge Tracing instead learns a recurrent representation of response sequences [11]; a small gated recurrent unit (GRU) implementation is evaluated here, drawing on the recurrent architecture introduced by Cho et al. [12]. These models provide complementary comparisons rather than interchangeable interpretations of mastery.',11)])
    cur=block(72,[('E. Response Prediction and Comparative Models',10),('For BKT, the probability of a correct response is obtained from the pre-response mastery state p, with guessing G and slipping S. Each observation is predicted before the posterior and learning-transition updates in Sections III.B–III.C.',11)])
    cur=equation(cur,['q = p(1 − S) + (1 − p)G'])
    cur=newpara(cur,'Let μ denote training prevalence, cₖ and nₖ training correct/total counts for skill k, and s, f and n a learner’s strictly earlier successes, failures and attempts. The four accuracy baselines are global μ; smoothed training-skill accuracy; smoothed learner history; and smoothed learner-skill history. All use five prior observations for smoothing.',11)
    cur=equation(cur,[sub('μ','k'),' = ',frac('cₖ + 5μ','nₖ + 5'),' ;  r = ',frac('s + 5μ','n + 5')])
    cur=equation(cur,[sub('q','learner,skill'),' = ',frac('sₖ + 5μₖ','sₖ + fₖ + 5')])
    cur=newpara(cur,'In the PFA formulation [10], a skill-specific logit combines an intercept and prior success/failure counts. The evaluated regularised logistic variant uses logarithmic counts and two learner-history terms:',11)
    cur=equation(cur,['q = σ(η) = ',frac('1','1 + exp(−η)')])
    cur=equation(cur,['η = c + βₖ + γₖ ln(1 + sₖ)'])
    cur=equation(cur,['       + ρₖ ln(1 + fₖ) + ar + b ln(1 + n)'])
    cur=newpara(cur,'Here c is a common intercept, βₖ a skill intercept, γₖ and ρₖ skill-specific slopes, and r the smoothed learner accuracy above. Coefficients are unconstrained and fitted with an L2 penalty; this is a stated PFA/logistic variant, not a claim to reproduce the original PFA fitting protocol.',11)
    cur=newpara(cur,'For the small DKT comparison, the previous skill/outcome pair is embedded and processed by a causal GRU; a skill-specific output predicts the current response [11], [12]:',11)
    cur=equation(cur,['hₜ = GRU(eₜ₋₁, hₜ₋₁)'])
    cur=equation(cur,['qₜ = σ(vₖᵀhₜ + bₖ)'])
    cur=newpara(cur,'The first input is a learned start token. No current response or future sequence output enters its own prediction. Unlike BKT’s explicit latent-state interpretation, these logits are direct response-probability estimates.',11)
    cur=newpara(cur,'For N observed responses y and predictions q, log loss and the binary Brier score [14] quantify probability error:',11)
    cur=equation(cur,['LL = −N⁻¹Σ[y ln(q) + (1 − y) ln(1 − q)]'])
    cur=equation(cur,['BS = N⁻¹Σ(q − y)²'])
    cur=newpara(cur,'Accuracy uses the fixed threshold q ≥ 0.5; ROC-AUC measures ranking across thresholds. Calibration compares mean predicted and observed correctness in ten equal-width probability bins. Expected calibration error weights each bin’s absolute probability gap by its sample share:',11)
    cur=equation(cur,['ECE = ',sub('Σ','b'),'(',sub('n','b'),'/N)|',bar_sub('q','b'),' − ',bar_sub('y','b'),'|'])
    cur=newpara(cur,'These metrics assess response prediction, not the validity of latent mastery or an intervention effect.',11)

    block(114,[('A dedicated Model Validation section now presents the external benchmark, calibration and ROC curves, and synthetic component ablations from verified aggregate outputs. It identifies the deployed model as bkt-default-v1 and keeps external predictive evidence, synthetic results and consent-scoped participant outcomes separate. No external learner rows or fitted external parameters are loaded into the platform database.',11)])
    block(166,[
      ('H. Junyi Dataset and Chronological Preprocessing',10),
      ('The external evaluation uses Junyi Academy’s official version-9 public release [15], covering mathematics activity from August 2018 to July 2019. The downloaded log contains 16,217,311 records and 72,758 distinct learner identifiers; the release description states 72,630 learners. Both figures are retained as a documented release-metadata discrepancy. Only the problem log and exercise-content metadata were acquired; no demographic profile table was downloaded.',11),
      ('A deterministic SHA-256 learner hash with seed 20261220 selects a whole-student 1/20 sample, yielding 3,614 learners and 788,721 records. The full archive is scanned before selection; early file rows are not treated as a chronological or representative sample. The target is the logged is_correct value. It is not asserted to be first-attempt unaided correctness, and current-response hints, attempt counts, duration and level changes are excluded from predictors.',11),
      ('Timestamp ties require special treatment. The audit removes 12,663 records with conflicting outcomes for the same learner/exercise/problem/time key, then 13,243 duplicate consistent keys. One outcome-independent hashed exercise/problem representative is retained per learner/timestamp, excluding a further 669,922 records. Discarded simultaneous events never enter later histories. Invalid or missing required values and unknown/non-mathematics content accounted for zero exclusions. This procedure establishes defensible relative order without inferring an absolute time zone.',11),
      ('An initial all-ties exclusion audit left only 221 eligible learners. Before model fitting or scoring, the protocol was amended to the outcome-blind representative rule, and both audits were retained. The first 200 eligible chronological records per learner are then kept (6,100 additional exclusions); learners with fewer than ten records are excluded (7,088 records). The final sample contains 79,705 interactions from 1,607 learners.',11),
      ('An independently salted learner hash assigns nominal 70/15/15 training/validation/test partitions: training 1,137 learners and 55,929 interactions; validation 217 and 11,234; test 253 and 12,542. Correct-response prevalence is 0.6799, 0.6763 and 0.6789 respectively. Learners never cross partitions. Training defines 1,303 exercise IDs as single-skill proxies, plus an unknown index; 12 validation and four test events use that index. No outcome is duplicated across multiple skill rows.',11),
      ('I. Model Fitting and Held-Out Evaluation',10),
      ('All eight models predict exactly the same held-out records before updating learner history. Earlier responses of a held-out learner may inform later predictions; global parameters remain frozen. Thus the evaluation measures online prediction for previously unseen learners, rather than an absence-of-history condition. Unknown BKT skills receive independent initial priors instead of sharing a pooled mastery state.',11),
      ('The original BKT uses the unchanged defaults in Section III. Calibrated BKT maximises pooled training-sequence Bernoulli likelihood using six fixed starts and bounded L-BFGS-B optimisation. Bounds are L₀ ∈ [0.01, 0.99], T ∈ [0.001, 0.40], and G,S ∈ [0.01, 0.45]. No per-skill parameters or SAT transfer are inferred from this fit.',11),
      ('The PFA/logistic model fits regularised skill intercepts and success/failure slopes plus learner-history features. The inverse regularisation parameter C is selected from {0.1, 1, 10} using validation log loss only; C = 0.1 is selected. The small DKT model uses 32-dimensional response embeddings, one 32-unit GRU layer and 132,856 parameters. Adam uses learning rate 0.001, batch size 32, two CPU threads and seed 20261220. Of five prespecified epochs, epoch five has the lowest validation log loss; test results do not select additional epochs.',11),
      ('Accuracy, ROC-AUC, log loss, Brier score, reliability bins, ECE and computational cost are reported. Two hundred shared learner-cluster bootstrap resamples yield percentile 95% intervals and paired model differences [13]. Learner histories remain intact; the estimand is interaction-weighted. Intervals reflect test-learner sampling, not training refits or split uncertainty. Comparisons are exploratory, without multiplicity correction.',11),
      ('J. Paired Computational Ablation',10),
      ('The extension uses 100 independent seeds (20261220–20261319), each with 60 paired learners and 60 practice opportunities. Eight conditions compare balanced medium-difficulty practice, adaptive topic selection only, adaptive difficulty only, their combination with no bonus, and combined selection with α = 0.12, 0.25, 0.50 or 0.75. Within each seed, conditions share initial learner states and response, exploration and assessment random draws. The original 30/30 randomised experiment is retained separately.',11),
      ('The shared emission and learning functions in Section V.C are preserved. Initial ability for this paired extension is clipped to [0.05, 0.80], followed by topic offsets and clipping to [0.02, 0.98]; this extension-specific generator is documented in its source. Topic exploration remains 12%. Setting α = 0 removes the additional bonus but retains the shared difficulty-match learning rule.',11),
      ('Six tracer settings use [L₀,T,G,S] = [.25,.12,.20,.10] by default, varying T to .04 or .20, L₀ to .10 or .50, or G/S to .30/.15, while holding the generator fixed. RMSE and MAE compare all four post-attempt mastery estimates with the continuous simulated state; weakest-skill identification is scored over attempts 21–60. The post-assessment uses 20 generated items. Paired t intervals across seed means quantify Monte Carlo uncertainty; they are distinct from the empirical bootstrap intervals and human treatment-effect intervals.',11),
      ('K. Licensing and Reproducibility',10),
      ('The Junyi publisher specifies CC BY-NC-SA 4.0 [15], [18]. This noncommercial research publication retains author/publisher attribution, links to the source and licence, identifies preprocessing and aggregation changes, and applies the same licence to applicable derived artifacts. Publisher logos and trademarks are excluded, and no endorsement is implied. Raw learner records and row-level predictions are not redistributed or deployed.',11),
      ('The fixed protocol, official-source download digests, preprocessing exclusions, model-selection record, seeds, numerical outputs, independent verification and figures accompany the reproducibility archive [17]. Python 3.12.16, NumPy 2.3.5, pandas 3.0.1, SciPy 1.16.3, scikit-learn 1.8.0, matplotlib 3.10.8, numba 0.63.1 and CPU PyTorch 2.9.1 are recorded. Scripts verify student isolation, strict time order, training-only vocabulary, rank-based AUC, metric arithmetic, cluster intervals and default-BKT equivalence. Timing and floating-point variation across environments are documented.',11),
    ])

    # New result exhibits follow the existing full-width, then two-column layout.
    cur=block(201,[('F. Component Ablation and Mastery Estimation',10),('Table 4 reports the paired ablation at the original tracer settings. Topic selection alone changes the simulated post-score by −0.083 marks, while difficulty selection alone changes it by +0.001. Combined selection with no additional bonus gives −0.055 marks (95% Monte Carlo interval [−0.082, −0.028]); α = 0.25 gives +0.410 [0.388, 0.432]. This separates the realised scheduling result in this generator from the assumed efficiency increment.',11)])
    cur=sectionbreak(cur,2)
    cur=newpara(cur,'Table 4. Paired synthetic ablation at default BKT settings; post-assessment is out of 20.',175,True)
    main=[r for r in ablation['results'] if r['tracer']==0]
    labels=['Balanced','Topic only','Difficulty only','Combined, no bonus','Combined, α = .12','Combined, α = .25','Combined, α = .50','Combined, α = .75']
    rows=[]
    for label,r in zip(labels,main):
        delta=r['post_score_paired_delta'];lo,hi=delta['ci95']
        rows.append([label,f"{r['post_score']:.3f}",f"{delta['mean']:+.3f} [{lo:+.3f}, {hi:+.3f}]",f"{r['rmse']:.3f}",f"{r['weakest_accuracy']:.3f}"])
    cur=table(cur,['Policy','Post /20','Paired Δ [95% interval]','Mastery RMSE','Weakest skill accuracy'],rows,[1.7,.65,2.4,1.05,1.3])
    cur=image(cur,'ablation_paper.png','Figure 5. Synthetic component/bonus contrasts and tracer sensitivity. Error bars are paired 95% intervals across 100 seed means; the ground truth is the specified continuous simulator, not observed human mastery.')
    cur=sectionbreak(cur,1)
    cur=newpara(cur,'Balanced practice has mastery RMSE 0.328, compared with 0.390 for combined selection without a bonus; difficulty-only selection gives 0.316. The sensitivity analysis shows that these quantities change with tracer assumptions. For example, with T = .04, combined selection without a bonus gives +0.001 marks with an interval spanning zero. All 48 policy/tracer summaries, including MAE and practice-allocation diagnostics, are archived. An identical-policy hard-null check yields identical paired outputs.',11)
    cur=newpara(cur,'G. Empirical Response-Prediction Results',10,True)
    cur=newpara(cur,'All six calibrated BKT starts converge. The best pooled training estimates are L₀ = 0.664669, T = 0.053197, G = 0.382506 and S = 0.152191. These parameters describe the cleaned Junyi benchmark and are not substituted for SAT-platform defaults. Table 5 reports all eight models, and Figure 6 displays discrimination and calibration.',11)
    cur=sectionbreak(cur,2)
    cur=newpara(cur,'Table 5. Junyi held-out performance. Brackets give learner-cluster 95% intervals; lower log loss, Brier and ECE are better. Timing is milliseconds per 1,000 test interactions.',175,True)
    rows=[]
    for m in models:
        vals=[NAMES[m['model']]]
        for k in ['accuracy','roc_auc','log_loss','brier']:
            lo,hi=m['ci95'][k];vals.append(f"{m['test'][k]:.3f}\n[{lo:.3f}, {hi:.3f}]")
        vals.extend([f"{m['ece']:.3f}",f"{m['predict_seconds']/12542*1e6:.3f}"]);rows.append(vals)
    cur=table(cur,['Model','Accuracy','ROC-AUC','Log loss','Brier','ECE','ms/1k'],rows,[1.4,1.1,1.1,1.1,1.1,.5,.8])
    cur=image(cur,'empirical_paper.png','Figure 6. Empirical Junyi response prediction. Left: ROC curves for all eight candidates (names correspond to Table 5). Right: calibration for original BKT, calibrated BKT and PFA/logistic, with the reference diagonal. These are response probabilities, not educational treatment effects.')
    cur=sectionbreak(cur,1)
    cur=newpara(cur,'PFA/logistic achieves the strongest observed performance among the frozen candidates: accuracy 0.702, ROC-AUC 0.706, log loss 0.570 and Brier 0.194. Its paired AUC difference from original BKT is +0.1197 [0.1060, 0.1339], and its Brier difference is −0.0831 [−0.0931, −0.0718]. Pooled BKT calibration improves AUC by +0.0122 [0.0045, 0.0190] and reduces Brier by 0.0661. The comparison supports calibration and model selection for this external prediction setting.',11)
    cur=newpara(cur,'Post hoc, 7,263 test interactions (57.9%) are first learner-skill encounters, with observed correctness 0.686. The original BKT cold-start prediction is 0.375, which helps explain its low fixed-threshold accuracy in this sample. PFA combines learned skill intercepts with response history, while calibrated BKT adopts a higher initial prior. Calibration curves and ECE complement AUC because response ranking and probability calibration are different properties.',11)
    cur=newpara(cur,'The small DKT model gives AUC 0.543 and Brier 0.261. Its validation loss continued to improve through the fixed fifth epoch, so this bounded comparison does not establish the performance of a more extensively tuned recurrent model. Warm local inference cost is about 0.016 ms per 1,000 interactions for default BKT, 0.766 for PFA and 19.365 for DKT. BKT compilation is recorded separately; PFA includes history/design construction, whereas DKT excludes initial sequence-layout conversion. These descriptive CPU costs are not a production load test.',11)
    cur=newpara(cur,'Local fitting cost was 2.982 seconds for the six-start BKT calibration, 0.410 seconds for the selected PFA fit (1.933 seconds across the three regularisation candidates), and 32.105 seconds for the five-epoch DKT comparison. These costs use the recorded Windows/Python environment and complement the inference measurements in Table 5.',11)

    block(210,[
      ('The empirical benchmark adds a model-selection result to the implementation narrative: PFA/logistic is the leading predictor among the evaluated candidates on the processed Junyi data. Calibrated BKT offers a substantial improvement in probability error while retaining an interpretable four-parameter structure. The results therefore support evidence-led calibration and comparison rather than assuming that a more complex architecture will necessarily be preferable.',11),
      ('The deployed system nevertheless retains bkt-default-v1. Junyi exercise IDs have not been validated against the platform’s 19 SAT skills, and logged problem outcomes are not established as unaided first-attempt SAT responses. Transferring a fitted prior or learning probability would change the interpretation of accumulated mastery states. Preserving the original equations and records provides continuity while SAT-domain evidence is developed. A versioned configuration rejects unsupported models, and the previous application commit remains a rollback target without a database-schema change [17].',11),
      ('These evidence streams answer distinct questions. The paired simulator evaluates policy behaviour under explicit learning assumptions; Junyi measures observational next-response prediction; actual educational effectiveness concerns whether using MathMind improves independent student outcomes. Reporting each stream separately allows the empirical and computational contributions to be used without treating one as a substitute for another.',11),
    ])
    block(217,[
      ('The external benchmark uses one deterministic sample and one learner-disjoint split. Timestamp-batch sampling, history-length eligibility and the 200-event cap define the population evaluated. The 200-resample intervals quantify held-out learner sampling only, and do not include parameter-refitting or split variability. Exercise-to-skill proxy assumptions, the release learner-count discrepancy and the bounded DKT training budget are documented for reproducibility.',11),
      ('ASSISTments and KDD Cup 2010 were considered during access review but were not analysed because applicable full terms or access could not be verified. The present results depend only on the permitted Junyi release. Future SAT-domain calibration and a properly consented participant study can build on this completed benchmark without conflating external predictive evidence with educational effectiveness.',11),
    ])
    refs=[
      '[10] P. I. Pavlik Jr., H. Cen and K. R. Koedinger, “Performance Factors Analysis—A New Alternative to Knowledge Tracing,” in Artificial Intelligence in Education, vol. 200, pp. 531–538, 2009. doi: 10.3233/978-1-60750-028-5-531.',
      '[11] C. Piech, J. Bassen, J. Huang, S. Ganguli, M. Sahami, L. Guibas and J. Sohl-Dickstein, “Deep Knowledge Tracing,” in Advances in Neural Information Processing Systems 28, 2015. https://papers.nips.cc/paper/5654-deep-knowledge-tracing.',
      '[12] K. Cho et al., “Learning Phrase Representations using RNN Encoder–Decoder for Statistical Machine Translation,” in Proceedings of EMNLP, pp. 1724–1734, 2014. doi: 10.3115/v1/D14-1179.',
      '[13] C. A. Field and A. H. Welsh, “Bootstrapping Clustered Data,” Journal of the Royal Statistical Society: Series B, vol. 69, no. 3, pp. 369–390, 2007. doi: 10.1111/j.1467-9868.2007.00593.x.',
      '[14] G. W. Brier, “Verification of forecasts expressed in terms of probability,” Monthly Weather Review, vol. 78, no. 1, pp. 1–3, 1950. doi: 10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2.',
      '[15] P. J. Chen, M. E. Hsieh and T. Y. Tsai, “Junyi Academy Online Learning Activity Dataset,” Junyi Academy Foundation, 2020, version 9. https://www.kaggle.com/datasets/junyiacademy/learning-activity-public-dataset-by-junyi-academy. Licence: CC BY-NC-SA 4.0; accessed 20 December 2026.',
      '[16] College Board, “What’s on the SAT Math Test,” SAT Suite of Assessments. https://satsuite.collegeboard.org/sat/whats-on-the-test/math. Accessed 20 December 2026.',
      '[17] MathMind AI project, empirical validation release f315d89efee03dd45da818a3ccf50f16e509faed, 20 December 2026. https://github.com/isamdps6-glitch/mathmind-ai/tree/f315d89/research/validation. The finalisation archive retains protocol 2026-12-20-v2, original sources, aggregate results and verification records.',
      '[18] Creative Commons, “Attribution-NonCommercial-ShareAlike 4.0 International: Legal Code,” Sections 2–4. https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en. Accessed 20 December 2026.',
    ]
    block(242,[(r,234) for r in refs])
    # Flow repairs preserve all text, fonts and table geometry. Keep short
    # source tables and figure captions intact across columns/pages.
    for original in p:
        if re.match(r'^(?:[IVX]+\.|[A-K]\.) ',original.text) or original.text=='REFERENCES':original.paragraph_format.keep_with_next=True
        if original._p.xpath('.//w:drawing'):original.paragraph_format.keep_with_next=True
    p[55].paragraph_format.keep_with_next=True
    for t in d.tables[:7]:
        for ri,row in enumerate(t.rows):
            row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            for cell in row.cells:
                for q in cell.paragraphs:q.paragraph_format.keep_with_next=ri<len(t.rows)-1
    for q in d.paragraphs:
        if re.match(r'^\[\d+\]',q.text):q.paragraph_format.keep_together=True
    output.parent.mkdir(parents=True,exist_ok=True);d.save(output)
    with zipfile.ZipFile(source) as a,zipfile.ZipFile(output) as b:
        media=[n for n in a.namelist() if n.startswith('word/media/')]
        assert all(a.read(n)==b.read(n) for n in media)
        assert a.read('word/styles.xml')==b.read('word/styles.xml')
        source_parts={n:hashlib.sha256(a.read(n)).hexdigest() for n in a.namelist()}
        changed=[n for n in a.namelist() if n in b.namelist() and a.read(n)!=b.read(n)]
        allowed={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml'}
        assert not set(changed)-allowed,changed
    assert d.paragraphs[0].text==p[0].text and len(d.inline_shapes)==6
    auditdir.mkdir(parents=True,exist_ok=True)
    audit=dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),revision_sha256=hashlib.sha256(output.read_bytes()).hexdigest(),original_figures_preserved=len(media),original_styles_byte_preserved=True,changed_original_paragraphs=changes,original_package_parts_changed=changed,original_sections=8,final_sections=len(d.sections),original_images=4,final_images=6,editable_native_equations=len(d.element.xpath('.//m:oMath')),
      unchanged_original_paragraphs=sum(1 for i,q in enumerate(p) if i not in {c['paragraph'] for c in changes}),source_package_hashes=source_parts)
    (auditdir/'manuscript_edit_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in audit.items() if k not in ['changed_original_paragraphs','source_package_hashes']},indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--figures',type=Path,required=True);parser.add_argument('--audit',type=Path,required=True);args=parser.parse_args();run(args.source,args.output,args.figures,args.audit)
