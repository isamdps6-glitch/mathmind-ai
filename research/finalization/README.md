# Manuscript finalisation and reproducibility distribution

This is the finalisation phase of the completed validation release, not a new
experiment or model upgrade. Empirical estimates and original synthetic files
remain frozen. The existing targeted-edit manuscript is updated directly after
keeping a byte-preserved baseline copy.

## Manuscript fidelity

`edit_manuscript.py` edits the retained 12-page targeted source. It preserves
the title, subtitle, author block, original nine main sections, Times New Roman
typography, styles, page geometry and all four original embedded figures.
It changes 16 original paragraphs for necessary consistency and retains the
text of the other 229, adding scoped methods/results within existing sections.

The complete methods, model equations, eight-model uncertainty table and two
additional figures expand the current Word-rendered manuscript to 17 pages;
the original body type is not reduced to force a 12-page limit. New full-width
research exhibits repeat the source's existing one/two-column pattern. Original
diagram bytes and styles.xml remain unchanged; native Word equations are editable.
Pagination repairs keep short tables, figure captions and references intact.

```powershell
python -m pip install python-docx==1.2.0
# Also install the separate scientific environment from validation/requirements.txt
python research/finalization/paper_figures.py --output paper-figures
python research/finalization/edit_manuscript.py --source original-targeted.docx --output final.docx --figures paper-figures --audit paper-audit
```

The archived PDF is exported through Microsoft Word, then rendered with Poppler
for every-page visual inspection. The bundled Windows runtime has no LibreOffice
binary; no claim of LibreOffice layout verification is made. Other renderers may
reflow pages. The original `.docx` is preserved separately and verified against
its original SHA-256 rather than against the revised file.

## Archive contents

`package_release.py` creates a portable distribution from tracked source files,
the revised editable Word/PDF, the preserved original manuscript, existing
synthetic reproducibility ZIP, source/reference checks and a SHA-256 manifest.
The archive verifier checks hashes, ZIP integrity and aggregate consistency.
The original scientific source/data and new prediction/ablation pipeline remain
separate. Raw educational records, learner-level predictions, trained
checkpoints, credentials, local databases, dependency directories and `.git`
are excluded.

The archive's README supplies full fetch/preprocess/train/evaluate/verify
commands and licence notices. Reproduction of empirical fitting requires the
permitted official data download; it does not substitute generated interactions
for the genuine records. Synthetic ablations can be regenerated offline once
their pinned Python environment is installed.

## Publication and deployment

See [publication terms](PUBLICATION_TERMS.md),
[verified references](REFERENCE_VERIFICATION.md) and
[production/rollback safeguards](../../docs/PRODUCTION_RELEASE.md).
The existing website receives the verified aggregate dashboard. It retains
`bkt-default-v1`, the PostgreSQL schema, student records, question bank, fixed
assessments and all existing environment values. No external model transfer or
new website feature is introduced by this finalisation work.
