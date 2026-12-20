# Empirical validation progress

Baseline: `a5a72d38a4a1988c272beae426ea897664d554e3`.
Branch: `codex/empirical-model-validation`.

## Preservation boundaries

Do not edit the manuscript, original synthetic data/scripts/results, production
database, existing mastery records or the 1,000-item question bank. New research
lives in `research/validation/`; raw educational data and row-level predictions
stay outside Git and outside the application database. Only aggregate verified
results may be published on the website. Preserve the existing BKT equations.

## Stages and status

1. Repository/manuscript inspection — COMPLETE; preferred dataset access PARTIAL.
   Existing simulator explicitly includes a group-specific efficiency bonus;
   current hard-null disables the adaptive policy too. A new ablation must keep
   the policy active when setting its bonus to zero. Original code stays intact.
   Latest located manuscript: outputs/research-paper-targeted/
   MathMind_AI_original_targeted_edits.docx read completely without editing.
   A 44-file SHA-256 preservation manifest covers original research, BKT,
   question bank and manuscript. See research/validation/preservation_manifest.json.
   ASSISTments official page links a corrected collapsed dataset and warns that
   older files contain duplicates. Its terms must be read before processing.
   KDD official DataShop download is currently inaccessible through web extraction;
   licensing/access remains unresolved. Corrected ASSISTments downloaded but
   NOT analysed: full linked terms require Google sign-in; user cannot access.
   Do not substitute a mirror to evade the terms requirement.
   Official Junyi Academy Kaggle v9 metadata explicitly grants CC BY-NC-SA 4.0.
   Downloaded publisher content metadata and problem log; no demographics file.
2. Frozen protocol at research/validation/protocol.json; preprocessing RUNNING.
   Raw data is outside Git in ../empirical-data. Student sampling scans the
   entire archive before chronological history truncation; no early-row sample.
3. Fixed/default BKT, calibrated BKT, accuracy baselines, LR/PFA — IMPLEMENTED,
   not yet evaluated. Optional CPU DKT environment installation RUNNING.
4. Paired synthetic ablations — RUN COMPLETE; verification pending.
   100 seeds x 60 paired learners x eight policies x six tracer settings.
   New outputs are under research/validation/outputs, not original study paths.
5. Independent checks, uncertainty, figures/reports and transfer decision — NOT STARTED.
6. Genuine-output Model Validation dashboard, regression tests and staging — NOT STARTED.

## Planned evaluation safeguards

- Fixed student-level train/validation/test partitions; chronological histories
  within each learner. Freeze global parameters before testing. Predictions use
  only earlier responses, with the same online-history allowance for every model.
- Training-only skill vocabulary/feature transformations. No hints, correctness
  counts, outcome-derived times or current-response aggregates as predictors.
- Explicit duplicate/missing/multi-skill exclusions and chronological tie policy.
- Accuracy, ROC-AUC, log loss, Brier, calibration bins and efficiency under common
  conditions. Student-cluster bootstrap uncertainty and paired model comparisons.
- Synthetic ablations use separate paired populations/seeds and report modelling
  assumptions, not empirical treatment effects. External prediction performance
  alone cannot justify SAT parameter transfer or an educational-outcome claim.
- Default deployment decision is KEEP the original model until SAT transfer is
  supported. Version labels/rollback must not reinterpret old mastery silently.

Update this file at every checkpoint with commands, result paths and any blocks.
Do not present planned or pending experiments as completed results.
