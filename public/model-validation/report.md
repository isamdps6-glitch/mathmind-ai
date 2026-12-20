# MathMind AI: model validation and computational ablation

Research release: protocol 2026-12-20-v2. Noncommercial research; aggregate artifacts derived from Junyi data retain CC BY-NC-SA 4.0 attribution and share-alike terms. No manuscript edits.

## Decision

Retain **bkt-default-v1** in the platform. PFA/logistic regression performs best among these frozen candidates on this external benchmark, while calibration materially improves the default BKT’s probability error. Neither result establishes transfer to SAT Mathematics, accurate latent mastery, or improved learning. No external parameters are deployed and no existing mastery record is migrated.

## Dataset and access

Analysed: [Junyi Academy Online Learning Activity Dataset v9](https://www.kaggle.com/datasets/junyiacademy/learning-activity-public-dataset-by-junyi-academy), P. J. Chen, M. E. Hsieh, T. Y. Tsai (2020), Junyi Academy Foundation; [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Publisher version 9 log: 16,217,311 rows and 72,758 unique learner IDs. The description states 72,630 learners; this v9 count discrepancy remains unresolved. No demographic file was downloaded. Source hashes/byte counts are in preprocessing.json.

ASSISTments was prioritised, and its official corrected artifact was downloaded, but not processed: the full linked terms require Google sign-in. KDD 2010 DataShop access timed out and applicable full reuse terms were not verified. These are access limitations, not negative benchmark results. No mirror was used to bypass access restrictions.

## Preprocessing and leakage control

A SHA-256 student hash selects a deterministic 1/20 sample from the entire archive. Sampling an early file prefix is unsafe: initial rows share correctness values. No current-response hints, attempt counts, duration, upgrades or levels enter predictors. The target is the logged is_correct value, not verified first-attempt unaided correctness.

Schema audit revealed predominantly tied, coarse timestamps. An initial strict removal audit left only 221 eligible learners and was retained separately. Before fitting or scoring any model, the protocol was amended: remove conflicting labels for an identical event key, deduplicate consistent keys, then retain one outcome-blind SHA-256(exercise:problem) representative per learner/timestamp. Discarded events do not enter subsequent histories. This prevents arbitrary file order from leaking outcomes but excludes much of the data and changes the estimand. Absolute timezone is not interpreted.

Keep each learner’s first 200 eligible chronological events; require at least 10. Independent hash salt assigns student-disjoint 70/15/15 splits. The resulting sample has 1,607 learners and 79,705 events: training 1,137/55,929, validation 217/11,234, test 253/12,542 (learners/events). Exercise IDs proxy single skills; the vocabulary is training-only, with 1,303 known exercise IDs plus an unknown index. Unknown BKT skills use the initial prior independently and are never pooled into a shared mastery state.

Every model predicts before updating a history. Test learners are unseen globally, but their earlier test responses may inform their later predictions. This prequential evaluation measures online adaptation, not performance without learner history. All models score exactly the same test interactions. Eligibility based on history length and timestamp sampling limits generalisation.

## Frozen models

- Global accuracy: training prevalence. Skill accuracy: training-only exercise correctness with five-observation global-prior smoothing.
- Student history: cumulative prior learner successes with five-observation training-global smoothing. Student-skill history: cumulative prior exercise successes with five-observation training-skill smoothing.
- Original BKT: unchanged backend equations and parameters L0=.25, T=.12, G=.20, S=.10. Shared parameters, separate learner-skill state; no forgetting.
- Calibrated BKT: pooled training-sequence maximum likelihood with six fixed starts and bounded L-BFGS-B; all starts converged. Fitted [L0,T,G,S] = [0.664669, 0.053197, 0.382506, 0.152191]. Bounds are in protocol.json; no per-skill fitting or SAT calibration is claimed.
- PFA/logistic: regularized skill intercepts, skill-specific log(1+prior successes)/log(1+prior failures), plus smoothed student accuracy and log(1+past attempts). C chosen from [.1,1,10] by validation log loss: 0.1. Training-only vocabulary; no student-ID intercepts.
- Small DKT: causal 32-dimensional response embedding, one-layer 32-unit GRU, skill-specific output. Full eligible histories, padded masks, Adam .001, five epochs, batch 32, two CPU threads, fixed seed. Epoch selected using validation log loss only. This deliberately bounded implementation is not a tuned literature benchmark.

## Held-out empirical findings

| Model | Accuracy [95% CI] | ROC-AUC [95% CI] | Log loss | Brier | Warm prediction (ms/1k) |
|---|---:|---:|---:|---:|---:|
| Global accuracy | 0.6789 [0.6540, 0.7019] | 0.5000 [0.5000, 0.5000] | 0.6277 | 0.2180 | 0.001 |
| Skill accuracy | 0.6844 [0.6649, 0.7039] | 0.6601 [0.6421, 0.6795] | 0.5940 | 0.2035 | 0.003 |
| Student history | 0.6844 [0.6615, 0.7061] | 0.6444 [0.6229, 0.6644] | 0.6012 | 0.2065 | 0.100 |
| Student + skill history | 0.6915 [0.6727, 0.7123] | 0.6808 [0.6659, 0.6952] | 0.5845 | 0.1998 | 0.119 |
| Original BKT | 0.4533 [0.4365, 0.4705] | 0.5861 [0.5752, 0.5976] | 0.7492 | 0.2772 | 0.016 |
| Calibrated BKT | 0.6778 [0.6550, 0.7011] | 0.5983 [0.5867, 0.6096] | 0.6117 | 0.2111 | 0.019 |
| PFA / logistic | 0.7016 [0.6813, 0.7213] | 0.7058 [0.6888, 0.7233] | 0.5703 | 0.1941 | 0.766 |
| Small DKT | 0.5654 [0.5560, 0.5761] | 0.5430 [0.5311, 0.5558] | 0.7330 | 0.2615 | 19.365 |

- Global accuracy minus original BKT: ROC-AUC -0.0861 [-0.0976, -0.0752]; Brier -0.0592 [-0.0690, -0.0475].
- Skill accuracy minus original BKT: ROC-AUC +0.0740 [+0.0534, +0.0927]; Brier -0.0738 [-0.0835, -0.0619].
- Student history minus original BKT: ROC-AUC +0.0583 [+0.0402, +0.0736]; Brier -0.0707 [-0.0816, -0.0589].
- Student + skill history minus original BKT: ROC-AUC +0.0947 [+0.0807, +0.1077]; Brier -0.0774 [-0.0866, -0.0672].
- Calibrated BKT minus original BKT: ROC-AUC +0.0122 [+0.0045, +0.0190]; Brier -0.0661 [-0.0763, -0.0552].
- PFA / logistic minus original BKT: ROC-AUC +0.1197 [+0.1060, +0.1339]; Brier -0.0831 [-0.0931, -0.0718].
- Small DKT minus original BKT: ROC-AUC -0.0431 [-0.0598, -0.0262]; Brier -0.0158 [-0.0220, -0.0083].

Post hoc diagnostic strata (not used for tuning): 7,263 first learner-skill encounters (57.9% of test events), observed correctness 0.686; 5,279 repeated encounters. A new skill’s default BKT prediction is .375, far below this sample’s prevalence, so a fixed .5 threshold produces many first-encounter errors. Accuracy therefore exposes cold-start miscalibration as well as discrimination. The calibrated initial prior is substantially higher. PFA benefits from transferable training-skill intercepts and observed response history; it is still limited by skill proxy quality and selection bias.

The small DKT result is worse than simple history/PFA baselines. Its validation loss was still declining at the five-epoch budget, so this does not show that DKT as a model class is inferior. No extra epochs or hyperparameters were chosen after looking at its test result. No statistical significance claim is made about educational outcomes.

Uncertainty: 200 shared student-cluster bootstrap resamples, percentile 95% intervals; paired differences use identical resamples. The estimand is interaction-weighted, not equal-weighted per learner. Intervals reflect held-out student sampling only, not training refits, split uncertainty or dataset transfer. Comparisons are exploratory without multiplicity adjustment; no p-values or causal claims.

Efficiency: warm CPU timings on the recorded Windows/Python environment. BKT JIT compilation reported separately. PFA timings include history/design construction; DKT timings exclude initial sequence-layout conversion and use two CPU threads. These costs are descriptive local measurements, not perfectly hardware-independent rankings or deployment load tests. Training costs and validation search costs are separately recorded.

![Empirical ROC and calibration](figures/empirical_roc_calibration.png)

## Synthetic component ablation

100 independent seed-level populations, 60 paired learners each, four original simulated topics, 60 attempts and a 20-item assessment. Initial ability, response draws, exploration draws and assessment uniforms are shared across conditions (common random numbers). Each policy is evaluated on the same population; this extends, rather than reproduces, the original randomised 30/30 study.

Original continuous mastery dynamics and difficulty shifts are retained: base learning .03, diminishing returns, Gaussian match factor centred at .70 with width .28 and floor .55. Bonus conditions multiply efficiency by (1+alpha×match). All policies can benefit from the shared match rule, even at alpha=0; zero bonus does not mean zero assumed difficulty benefit. Learning occurs after each opportunity regardless of correctness, as in the original simulator.

| Policy | Post /20 | Paired difference [95% Monte Carlo CI] | RMSE |
|---|---:|---:|---:|
| balanced | 11.6030 | +0.0000 [+0.0000, +0.0000] | 0.3282 |
| topic_only | 11.5198 | -0.0832 [-0.1073, -0.0590] | 0.3863 |
| difficulty_only | 11.6035 | +0.0005 [-0.0070, +0.0080] | 0.3158 |
| combined_no_bonus | 11.5480 | -0.0550 [-0.0816, -0.0284] | 0.3905 |
| combined_bonus_012 | 11.7700 | +0.1670 [+0.1427, +0.1913] | 0.3850 |
| combined_bonus_025 | 12.0128 | +0.4098 [+0.3877, +0.4320] | 0.3791 |
| combined_bonus_050 | 12.4928 | +0.8898 [+0.8617, +0.9180] | 0.3676 |
| combined_bonus_075 | 12.9332 | +1.3302 [+1.2985, +1.3618] | 0.3563 |

At default tracer settings, combined adaptivity without the extra bonus changes post-assessment by -0.0550/20; alpha=.25 changes it by +0.4098/20. The incremental difference is conditional on the assumed bonus, not an observed intervention effect. See all signs and intervals in the table, including negative findings.

Six tracer settings vary learning transition (.04/.12/.20), initial prior (.10/.25/.50), and guess/slip (.30/.15 vs .20/.10), holding the generator fixed. RMSE/MAE compare all four BKT estimates after each attempt with the simulated continuous state; weakest-skill accuracy uses steps 21–60. This state is not a canonical observed binary BKT latent variable. Difficulty-dependent response emissions violate the tracer’s fixed-emission assumption; substantial estimation bias is therefore possible. Assessment and mastery effects must not be conflated.

Paired confidence intervals are t intervals across 100 independent seed means; they quantify Monte Carlo uncertainty under these assumptions, not real-student variation or treatment effects. The hard-null identical-policy check produces exactly identical outputs. Original study code/data/results and manuscript are preserved.

![Synthetic component and sensitivity ablations](figures/synthetic_ablations.png)

## Verification and platform integration

Independent verifier recalculated all four metrics (AUC from ranks), reproduced Brier cluster intervals from per-student sums, checked disjoint learner partitions and strict timestamp order, and recalculated every default-BKT test prediction through the unchanged backend function. All 44 preservation SHA-256 hashes passed. Unit tests cover future-label perturbation, student resets, unknown-skill isolation, original learning dynamics and the identical-policy null.

Only aggregate verified JSON, figures and this report enter the website. External rows and predictions remain outside Git and the application database. Live participant outcomes stay behind the existing consent/admin tools and are not combined with external or synthetic results. The current model is explicitly versioned as bkt-default-v1; unsupported model configuration fails closed. Rollback keeps that version and unchanged equations. No fitted external parameter set is enabled.

## Remaining limitations and next research

- One student-disjoint split and one deterministically sampled external dataset; no independent replication.
- Exercise identifiers proxy skills; no validated alignment to the SAT skill framework.
- Logged problem outcome is not verified as first-attempt unaided accuracy.
- Conservative tied-time exclusion and history caps change the evaluated population.
- All models use earlier held-out learner responses online; this is not a zero-history test.
- BKT parameters are pooled, bounded training estimates; not validated mastery probabilities.
- Confidence intervals account for test-student sampling, not refitting or training/split uncertainty.
- Runtime is a local warm-CPU benchmark, not a deployed load test.
- ASSISTments full terms unverified and KDD access unresolved; neither was analysed.

Obtain accessible ASSISTments/KDD terms and replicate on those corpora. Repeat student splits/refits and stronger DKT tuning in a preregistered follow-up. Establish SAT skill correspondence and collect appropriately consented SAT data before parameter transfer. Validate item difficulty, fixed assessment equivalence and learning outcomes separately with qualified review and an appropriately designed participant study. This report does not establish platform effectiveness.

## Reproduction

See the [reproduction instructions](https://github.com/isamdps6-glitch/mathmind-ai/blob/codex/empirical-model-validation/research/validation/README.md) for the pinned environment, source verification, preprocessing, training, evaluation, independent checks and publication commands. Raw files and row-level predictions are deliberately excluded from the repository.
