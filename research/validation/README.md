# Reproducible model validation

The empirical comparison, ablation extension and aggregate publication are
complete and verified. These analysis scripts preserve the original
simulator, original datasets and result files. External predictive evaluation,
synthetic ablation and live participant outcomes are separate evidence sources.
Subsequent manuscript integration and academic editing are documented in the
[finalisation guide](../finalization/README.md); they do not change these estimates.
See the [current research index](../README.md) and
[project status](../../docs/PROJECT_STATUS.md) for the completed release.

Read [DATA_LICENSE.md](DATA_LICENSE.md) and [protocol.json](protocol.json) first.
The latter was checkpointed before model evaluation. The timestamp amendment
was based on a schema audit, before model scoring; its earlier strict audit is
retained. No claims depend on ASSISTments or KDD data being analysed.

Use Python 3.12 and a **new** virtual environment. Do not install research
packages into the application environment. The application needs none of these
scientific libraries at runtime. Pin direct versions and record the generated
environment metadata; dependency wheel compatibility can vary by OS.

```powershell
python -m venv .venv-validation
.venv-validation/Scripts/Activate.ps1
python -m pip install -r research/validation/requirements.txt
python -m pip install -r research/validation/requirements-dkt.txt
$env:OMP_NUM_THREADS='2'
$env:MKL_NUM_THREADS='2'
$env:OPENBLAS_NUM_THREADS='2'
```

Run from the repository root. Choose raw/private folders **outside** the
repository, or under the ignored `research/validation/private/`. Never import
external records into the application database or commit per-learner files.
Disk use: about 1.62 GB raw compressed log plus private derived files; streaming
preprocessing does not extract the 3 GB log to disk. Network access is needed
only for the permitted official publisher download and package installation.

```powershell
python research/validation/fetch_junyi.py --raw ../empirical-data
python research/validation/preprocess.py --raw ../empirical-data --private ../empirical-private
python research/validation/test_validation.py
python research/validation/dkt.py --private ../empirical-private
python research/validation/evaluate.py --private ../empirical-private
python research/validation/ablation.py
python research/validation/verify_outputs.py --private ../empirical-private
python research/validation/build_report.py
```

`test_validation.py` preservation check and the final verifier reference the
original workspace manifest. On another machine, verify repository entries
against the original release/checkpoint and provide the separately preserved
manuscript at its recorded relative path; do not fabricate a replacement hash.
An absent external manuscript should be reported as unverifiable, not a pass.
The finalisation phase explicitly authorised a manuscript revision. Preserve
the original 12-page source separately, then set
`MATHMIND_BASELINE_MANUSCRIPT` to that original file (or use the independent
verifier's `--baseline-manuscript` argument). The frozen original SHA-256 must
still match; this option never substitutes the revised manuscript's digest.
All other preservation entries retain their original locations.
To run portable numerical tests without this local-only preservation check:

```powershell
python -m unittest discover -s research/validation -p test_validation.py -k test_default
python -m unittest discover -s research/validation -p test_validation.py -k test_future
```

Outputs:

- `outputs/preprocessing.json`: measured counts, every exclusion, splits,
  source hashes, attribution, transformations and outcome caveats.
- `outputs/selection.json`: training BKT fits, validation-only PFA choice and
  frozen protocol hash. Written before test scoring.
- `outputs/dkt.json`: fixed architecture, epochs/validation losses, timing.
- `outputs/empirical.json`, `model_comparison.csv`: all frozen test candidates,
  clustered uncertainty, paired comparisons, ROC/reliability bins and timing.
- `outputs/ablation_runs.csv`, `ablation.json`: 4,800 seed-policy-tracer summaries,
  paired Monte Carlo intervals, mastery/assessment/allocation diagnostics.
- `outputs/verification.json`: independent checks and explicitly post hoc
  first-encounter/repeat strata. No tuning uses these strata.
- `outputs/report.md`, `figures/`: methodology, positive/negative findings,
  limitations and standalone SVG/PNG figures.
- Generated `backend/data/model_validation.json` and `public/model-validation/`:
  only verified aggregate publication artifacts, never individual records.

Published data/aggregate artifacts retain CC BY-NC-SA 4.0 attribution where
applicable. The release is noncommercial research. Publisher logos, question
text, learner profiles and trademarks are not included.

Timing values will vary. NumPy seeds/configuration and splits are fixed;
floating-point optimisation, PyTorch and BLAS may vary slightly across OS/CPU
versions. Repeated same-environment experiments should compare numerical
results, excluding runtime metadata. Bootstrap intervals are percentile
student-cluster intervals from 200 resamples and do not include model-refit
uncertainty. Ablation intervals are seed-level paired t intervals, a different
quantity.

## Platform model policy and rollback

`backend/app/services/bkt.py` is byte-preserved. `bkt-default-v1` is the only
enabled platform model. Optional server variable
`MATHMIND_KT_MODEL=bkt-default-v1` selects it explicitly; unknown versions fail
closed at startup. External calibrated BKT/PFA/DKT artifacts are research-only.
There is no automatic parameter loading from these results. No schema migration
or mastery rewrite occurs. Historical rows lacking model-version columns are
not represented as newly versioned observations.

The historical pre-validation revision was
`a5a72d38a4a1988c272beae426ea897664d554e3`. It predates mandatory student
accounts and must not be restored with its old anonymous-demo setting against
current records. Use an account-enforcing revision and the current
[rollback safeguards](../../docs/STUDENT_ACCOUNTS.md), preserving all research
files and PostgreSQL records. The model remains the original BKT; the later
account tables do not reinterpret historical mastery. A future model change requires SAT
transfer evidence, a separate version, explicit state interpretation and a
tested migration/replay or fresh-state policy before enablement.
