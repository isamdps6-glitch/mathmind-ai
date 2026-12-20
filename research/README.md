# MathMind AI research

The implemented evaluation is complete. The release preserves three distinct
evidence streams: external response prediction on genuine Junyi interactions,
synthetic policy simulations and consented activity collected by the platform.
Predictive and simulated findings are not presented as participant treatment effects.

## Completed outputs

- [Model validation](validation/README.md): fixed preprocessing, student-disjoint
  chronology, eight predictors, calibration, uncertainty, runtime and ablations.
- [Methods and findings](validation/outputs/report.md),
  [model table](validation/outputs/model_comparison.csv),
  [figures](validation/outputs/figures) and
  [independent verification](validation/outputs/verification.json).
- [Dataset provenance/licensing](validation/DATA_LICENSE.md) and
  [publication terms](finalization/PUBLICATION_TERMS.md).
- [Manuscript/reproducibility guide](finalization/README.md) and
  [final manuscript downloads](../docs/MANUSCRIPT.md).
- [Deployed model and record safeguards](../docs/STUDENT_ACCOUNTS.md): original
  `bkt-default-v1` remains enabled; external fitted models stay research-only.

## Preserved original study

`analysis/`, `synthetic_data/` and `synthetic_data_v2/` retain the original
simulation, datasets, results and their historical READMEs. Those README bytes
are part of the frozen 44-file preservation manifest and are intentionally
unchanged. Their older topic names, "Part C" references and example-generation
instructions describe that original study, not the current application.

Use a separate output directory for exploratory sample generation; do not
overwrite the released synthetic CSVs or import them into the student database.
The empirical pipeline and new ablations are under `validation/`, separately
versioned from those original files. Never commit raw external records,
demographic profiles, per-learner predictions, credentials or student databases.

## Reproduction and publication

Use the pinned research environments and commands in the validation guide.
The published frozen archive includes a portable checksum verifier and original
files; official-source access is needed to refit empirical predictors. The final
20-page Word/PDF are separate release assets, while the frozen archive retains
its 17-page integration checkpoint. This version distinction is documented,
not resolved by silently replacing research inputs or changing their hashes.

Remaining scientific questions concern SAT-domain transfer, independent human
content review and participant intervention studies. They define the evidence
boundary and possible future work, rather than incomplete features in this release.
