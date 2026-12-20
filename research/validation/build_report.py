"""Generate shareable figures, narrative and website artifacts from real outputs."""
import csv,hashlib,importlib.metadata,json,shutil
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE=Path(__file__).resolve().parent;OUT=HERE/'outputs';REPO=HERE.parents[1]
NAMES={'global_accuracy':'Global accuracy','skill_accuracy':'Skill accuracy','student_history':'Student history','student_skill_history':'Student + skill history','bkt_default':'Original BKT','bkt_calibrated':'Calibrated BKT','pfa':'PFA / logistic','dkt':'Small DKT'}

def run():
    e=json.loads((OUT/'empirical.json').read_text());a=json.loads((OUT/'ablation.json').read_text());v=json.loads((OUT/'verification.json').read_text())
    assert v['status']=='PASS';p=e['preprocessing'];models=e['models']
    figdir=OUT/'figures';figdir.mkdir(exist_ok=True)
    plt.rcParams.update({'font.size':10,'figure.dpi':150,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(1,2,figsize=(12,5))
    for m in models:
        axes[0].plot([r['fpr'] for r in m['roc']],[r['tpr'] for r in m['roc']],label=f"{NAMES[m['model']]} ({m['test']['roc_auc']:.3f})")
        axes[1].plot([r['predicted'] for r in m['calibration']],[r['observed'] for r in m['calibration']],marker='o',markersize=3,label=NAMES[m['model']])
    for ax in axes:ax.plot([0,1],[0,1],':',color='gray');ax.set_xlim(0,1);ax.set_ylim(0,1);ax.grid(alpha=.15)
    axes[0].set(xlabel='False positive rate',ylabel='True positive rate',title='Empirical: held-out ROC curves');axes[0].legend(fontsize=7)
    axes[1].set(xlabel='Mean predicted probability',ylabel='Observed correctness',title='Empirical: 10-bin calibration');axes[1].legend(fontsize=7)
    fig.tight_layout();fig.savefig(figdir/'empirical_roc_calibration.png');fig.savefig(figdir/'empirical_roc_calibration.svg');plt.close(fig)
    main=[r for r in a['results'] if r['tracer']==0];labels=[f"bonus {r['bonus']:.2f}" if r['condition'].startswith('combined_bonus_') else r['condition'].replace('_',' ') for r in main]
    fig,axes=plt.subplots(1,2,figsize=(12,5));deltas=np.array([r['post_score_paired_delta']['mean'] for r in main]);cis=np.array([r['post_score_paired_delta']['ci95'] for r in main])
    axes[0].barh(labels,deltas,xerr=np.vstack([deltas-cis[:,0],cis[:,1]-deltas]),color='#7c3aed',capsize=3);axes[0].axvline(0,color='gray',linewidth=.8);axes[0].invert_yaxis();axes[0].set(xlabel='Paired post-assessment difference / 20',title='Synthetic: components and assumed bonus')
    for cond in ['balanced','topic_only','difficulty_only','combined_no_bonus']:
        r=[x for x in a['results'] if x['condition']==cond];axes[1].plot([x['tracer'] for x in r],[x['rmse'] for x in r],marker='o',label=cond.replace('_',' '))
    axes[1].set(xticks=range(6),xticklabels=['Default','T=.04','T=.20','L0=.10','L0=.50','G/S ↑'],ylabel='Mastery RMSE against simulated continuous state',title='Synthetic: tracer parameter sensitivity');axes[1].legend(fontsize=8);axes[1].grid(alpha=.15)
    fig.tight_layout();fig.savefig(figdir/'synthetic_ablations.png');fig.savefig(figdir/'synthetic_ablations.svg');plt.close(fig)
    columns=['model','accuracy','roc_auc','log_loss','brier','ece','train_seconds','predict_seconds']
    with (OUT/'model_comparison.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=columns);w.writeheader()
        for m in models:w.writerow(dict(model=m['model'],**m['test'],**{k:m[k] for k in columns[5:]}))
    table=['| Model | Accuracy [95% CI] | ROC-AUC [95% CI] | Log loss | Brier | Warm prediction (ms/1k) |','|---|---:|---:|---:|---:|---:|']
    for m in models:
        ci=lambda k:f"{m['test'][k]:.4f} [{m['ci95'][k][0]:.4f}, {m['ci95'][k][1]:.4f}]"
        table.append(f"| {NAMES[m['model']]} | {ci('accuracy')} | {ci('roc_auc')} | {m['test']['log_loss']:.4f} | {m['test']['brier']:.4f} | {m['predict_seconds']/p['splits']['test']['interactions']*1e6:.3f} |")
    paired=[]
    for m in models:
        if m['model']=='bkt_default':continue
        d=m['paired_difference_from_default'];paired.append(f"- {NAMES[m['model']]} minus original BKT: ROC-AUC {d['roc_auc']['mean']:+.4f} [{d['roc_auc']['ci95'][0]:+.4f}, {d['roc_auc']['ci95'][1]:+.4f}]; Brier {d['brier']['mean']:+.4f} [{d['brier']['ci95'][0]:+.4f}, {d['brier']['ci95'][1]:+.4f}].")
    synth=['| Policy | Post /20 | Paired difference [95% Monte Carlo CI] | RMSE |','|---|---:|---:|---:|']
    for r in main:
        d=r['post_score_paired_delta'];synth.append(f"| {r['condition']} | {r['post_score']:.4f} | {d['mean']:+.4f} [{d['ci95'][0]:+.4f}, {d['ci95'][1]:+.4f}] | {r['rmse']:.4f} |")
    cold=v['post_hoc_strata']['first_student_skill_encounter'];repeat=v['post_hoc_strata']['repeat_student_skill_encounter']
    params=e['selection']['bkt_parameters'];combined=next(r for r in main if r['condition']=='combined_no_bonus');bonus=next(r for r in main if r['condition']=='combined_bonus_025')
    report='\n'.join([
      '# MathMind AI: model validation and computational ablation',
      '', 'Research release: protocol 2026-12-20-v2. Noncommercial research; aggregate artifacts derived from Junyi data retain CC BY-NC-SA 4.0 attribution and share-alike terms. No manuscript edits.',
      '', '## Decision', '',
      'Retain **bkt-default-v1** in the platform. PFA/logistic regression performs best among these frozen candidates on this external benchmark, while calibration materially improves the default BKT’s probability error. Neither result establishes transfer to SAT Mathematics, accurate latent mastery, or improved learning. No external parameters are deployed and no existing mastery record is migrated.',
      '', '## Dataset and access', '',
      f"Analysed: [{p['dataset']}]({p['source']}), {p['attribution']}; [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Publisher version 9 log: {p['audit']['source_rows']:,} rows and {p['audit']['source_students']:,} unique learner IDs. The description states 72,630 learners; this v9 count discrepancy remains unresolved. No demographic file was downloaded. Source hashes/byte counts are in preprocessing.json.",
      '', 'ASSISTments was prioritised, and its official corrected artifact was downloaded, but not processed: the full linked terms require Google sign-in. KDD 2010 DataShop access timed out and applicable full reuse terms were not verified. These are access limitations, not negative benchmark results. No mirror was used to bypass access restrictions.',
      '', '## Preprocessing and leakage control', '',
      'A SHA-256 student hash selects a deterministic 1/20 sample from the entire archive. Sampling an early file prefix is unsafe: initial rows share correctness values. No current-response hints, attempt counts, duration, upgrades or levels enter predictors. The target is the logged is_correct value, not verified first-attempt unaided correctness.',
      '',
      'Schema audit revealed predominantly tied, coarse timestamps. An initial strict removal audit left only 221 eligible learners and was retained separately. Before fitting or scoring any model, the protocol was amended: remove conflicting labels for an identical event key, deduplicate consistent keys, then retain one outcome-blind SHA-256(exercise:problem) representative per learner/timestamp. Discarded events do not enter subsequent histories. This prevents arbitrary file order from leaking outcomes but excludes much of the data and changes the estimand. Absolute timezone is not interpreted.',
      '', 'Keep each learner’s first 200 eligible chronological events; require at least 10. Independent hash salt assigns student-disjoint 70/15/15 splits. The resulting sample has 1,607 learners and 79,705 events: training 1,137/55,929, validation 217/11,234, test 253/12,542 (learners/events). Exercise IDs proxy single skills; the vocabulary is training-only, with 1,303 known exercise IDs plus an unknown index. Unknown BKT skills use the initial prior independently and are never pooled into a shared mastery state.',
      '', 'Every model predicts before updating a history. Test learners are unseen globally, but their earlier test responses may inform their later predictions. This prequential evaluation measures online adaptation, not performance without learner history. All models score exactly the same test interactions. Eligibility based on history length and timestamp sampling limits generalisation.',
      '', '## Frozen models', '',
      '- Global accuracy: training prevalence. Skill accuracy: training-only exercise correctness with five-observation global-prior smoothing.',
      '- Student history: cumulative prior learner successes with five-observation training-global smoothing. Student-skill history: cumulative prior exercise successes with five-observation training-skill smoothing.',
      '- Original BKT: unchanged backend equations and parameters L0=.25, T=.12, G=.20, S=.10. Shared parameters, separate learner-skill state; no forgetting.',
      f"- Calibrated BKT: pooled training-sequence maximum likelihood with six fixed starts and bounded L-BFGS-B; all starts converged. Fitted [L0,T,G,S] = [{', '.join(f'{x:.6f}' for x in params)}]. Bounds are in protocol.json; no per-skill fitting or SAT calibration is claimed.",
      f"- PFA/logistic: regularized skill intercepts, skill-specific log(1+prior successes)/log(1+prior failures), plus smoothed student accuracy and log(1+past attempts). C chosen from [.1,1,10] by validation log loss: {e['selection']['pfa_C']}. Training-only vocabulary; no student-ID intercepts.",
      '- Small DKT: causal 32-dimensional response embedding, one-layer 32-unit GRU, skill-specific output. Full eligible histories, padded masks, Adam .001, five epochs, batch 32, two CPU threads, fixed seed. Epoch selected using validation log loss only. This deliberately bounded implementation is not a tuned literature benchmark.',
      '', '## Held-out empirical findings', '',*table,'',*paired,'',
      f"Post hoc diagnostic strata (not used for tuning): {cold['interactions']:,} first learner-skill encounters ({cold['interactions']/12542:.1%} of test events), observed correctness {cold['positive_rate']:.3f}; {repeat['interactions']:,} repeated encounters. A new skill’s default BKT prediction is .375, far below this sample’s prevalence, so a fixed .5 threshold produces many first-encounter errors. Accuracy therefore exposes cold-start miscalibration as well as discrimination. The calibrated initial prior is substantially higher. PFA benefits from transferable training-skill intercepts and observed response history; it is still limited by skill proxy quality and selection bias.",
      '', 'The small DKT result is worse than simple history/PFA baselines. Its validation loss was still declining at the five-epoch budget, so this does not show that DKT as a model class is inferior. No extra epochs or hyperparameters were chosen after looking at its test result. No statistical significance claim is made about educational outcomes.',
      '', 'Uncertainty: 200 shared student-cluster bootstrap resamples, percentile 95% intervals; paired differences use identical resamples. The estimand is interaction-weighted, not equal-weighted per learner. Intervals reflect held-out student sampling only, not training refits, split uncertainty or dataset transfer. Comparisons are exploratory without multiplicity adjustment; no p-values or causal claims.',
      '', 'Efficiency: warm CPU timings on the recorded Windows/Python environment. BKT JIT compilation reported separately. PFA timings include history/design construction; DKT timings exclude initial sequence-layout conversion and use two CPU threads. These costs are descriptive local measurements, not perfectly hardware-independent rankings or deployment load tests. Training costs and validation search costs are separately recorded.',
      '', '![Empirical ROC and calibration](figures/empirical_roc_calibration.png)',
      '', '## Synthetic component ablation', '',
      '100 independent seed-level populations, 60 paired learners each, four original simulated topics, 60 attempts and a 20-item assessment. Initial ability, response draws, exploration draws and assessment uniforms are shared across conditions (common random numbers). Each policy is evaluated on the same population; this extends, rather than reproduces, the original randomised 30/30 study.',
      '', 'Original continuous mastery dynamics and difficulty shifts are retained: base learning .03, diminishing returns, Gaussian match factor centred at .70 with width .28 and floor .55. Bonus conditions multiply efficiency by (1+alpha×match). All policies can benefit from the shared match rule, even at alpha=0; zero bonus does not mean zero assumed difficulty benefit. Learning occurs after each opportunity regardless of correctness, as in the original simulator.',
      '', *synth,'',
      f"At default tracer settings, combined adaptivity without the extra bonus changes post-assessment by {combined['post_score_paired_delta']['mean']:+.4f}/20; alpha=.25 changes it by {bonus['post_score_paired_delta']['mean']:+.4f}/20. The incremental difference is conditional on the assumed bonus, not an observed intervention effect. See all signs and intervals in the table, including negative findings.",
      '', 'Six tracer settings vary learning transition (.04/.12/.20), initial prior (.10/.25/.50), and guess/slip (.30/.15 vs .20/.10), holding the generator fixed. RMSE/MAE compare all four BKT estimates after each attempt with the simulated continuous state; weakest-skill accuracy uses steps 21–60. This state is not a canonical observed binary BKT latent variable. Difficulty-dependent response emissions violate the tracer’s fixed-emission assumption; substantial estimation bias is therefore possible. Assessment and mastery effects must not be conflated.',
      '', 'Paired confidence intervals are t intervals across 100 independent seed means; they quantify Monte Carlo uncertainty under these assumptions, not real-student variation or treatment effects. The hard-null identical-policy check produces exactly identical outputs. Original study code/data/results and manuscript are preserved.',
      '', '![Synthetic component and sensitivity ablations](figures/synthetic_ablations.png)',
      '', '## Verification and platform integration', '',
      'Independent verifier recalculated all four metrics (AUC from ranks), reproduced Brier cluster intervals from per-student sums, checked disjoint learner partitions and strict timestamp order, and recalculated every default-BKT test prediction through the unchanged backend function. All 44 preservation SHA-256 hashes passed. Unit tests cover future-label perturbation, student resets, unknown-skill isolation, original learning dynamics and the identical-policy null.',
      '', 'Only aggregate verified JSON, figures and this report enter the website. External rows and predictions remain outside Git and the application database. Live participant outcomes stay behind the existing consent/admin tools and are not combined with external or synthetic results. The current model is explicitly versioned as bkt-default-v1; unsupported model configuration fails closed. Rollback keeps that version and unchanged equations. No fitted external parameter set is enabled.',
      '', '## Remaining limitations and next research', '',
      *['- '+x for x in e['limitations']],
      '', 'Obtain accessible ASSISTments/KDD terms and replicate on those corpora. Repeat student splits/refits and stronger DKT tuning in a preregistered follow-up. Establish SAT skill correspondence and collect appropriately consented SAT data before parameter transfer. Validate item difficulty, fixed assessment equivalence and learning outcomes separately with qualified review and an appropriately designed participant study. This report does not establish platform effectiveness.',
      '', '## Reproduction', '', 'See the [reproduction instructions](https://github.com/isamdps6-glitch/mathmind-ai/blob/codex/empirical-model-validation/research/validation/README.md) for the pinned environment, source verification, preprocessing, training, evaluation, independent checks and publication commands. Raw files and row-level predictions are deliberately excluded from the repository.', ''
    ])
    (OUT/'report.md').write_text(report,encoding='utf-8')
    versions={pkg:importlib.metadata.version(pkg) for pkg in ['numpy','pandas','scipy','scikit-learn','matplotlib','numba']}
    versions['torch']=e['dkt']['torch'];(OUT/'environment.json').write_text(json.dumps(dict(packages=versions,**e['environment']),indent=2)+'\n')
    sources={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in HERE.glob('*.py')}
    sources['protocol.json']=hashlib.sha256((HERE/'protocol.json').read_bytes()).hexdigest()
    assert sources['protocol.json']==e['selection']['protocol_sha256']
    payload=dict(schemaVersion=1,generatedFrom='Verified research/validation/outputs; protocol 2026-12-20-v2',empirical=e,synthetic=a,
      verification=v,sourceHashes=sources,accessStatus=[dict(dataset='ASSISTments',status='Not analysed: full terms inaccessible'),dict(dataset='KDD Cup 2010',status='Not analysed: access/licence unresolved')])
    text=json.dumps(payload,ensure_ascii=False,indent=2)+'\n'
    (REPO/'backend/data/model_validation.json').write_text(text,encoding='utf-8')
    public=REPO/'public/model-validation';public.mkdir(parents=True,exist_ok=True)
    (public/'results.json').write_text(text,encoding='utf-8');shutil.copy2(OUT/'report.md',public/'report.md')
    shutil.copytree(figdir,public/'figures',dirs_exist_ok=True)
    shutil.copy2(HERE/'DATA_LICENSE.md',public/'DATA_LICENSE.md')
    print('Published aggregate artifacts and four standalone figures; no learner rows included.')

if __name__=='__main__':run()
