# Manuscript finalisation and reproducibility distribution

The manuscript and reproducibility distribution are complete. Empirical
estimates and original synthetic files remain frozen; academic editing did not
introduce new experiments or change the deployed model.

The [final release](https://github.com/isamdps6-glitch/mathmind-ai/releases/tag/mathmind-final-2026-12-20)
provides the editable **20-page Word manuscript**, PDF and frozen research ZIP.
The final editorial revision has six figures, nine tables, 22 native editable
equations and 18 references. Its verification record confirms the eight-model
values, intervals, calibration and ablation findings. See
[artifact versions and checksums](../../docs/MANUSCRIPT.md) and
[manuscript verification](../../docs/manuscript-verification.json).

The ZIP intentionally retains the earlier **17-page research-integration
checkpoint**, with its source and checksum manifest. The final Word/PDF are
separate assets. Keep the original targeted source, integration checkpoint and
later academic revision distinct rather than silently replacing frozen inputs.

## Research-integration checkpoint

`edit_manuscript.py` edits the retained 12-page targeted source. It preserves
the title, subtitle, author block, original nine main sections, Times New Roman
typography, styles, page geometry and all four original embedded figures.
It changes 16 original paragraphs for necessary consistency and retains the
text of the other 229, adding scoped methods/results within existing sections.

The complete methods, model equations, eight-model uncertainty table and two
additional figures expanded that Word-rendered checkpoint to 17 pages;
the original body type is not reduced to force a 12-page limit. New full-width
research exhibits repeat the source's existing one/two-column pattern. Original
diagram bytes and styles.xml remain unchanged; native Word equations are editable.
Pagination repairs kept short tables, figure captions and references intact.
These scripts reproduce the integration checkpoint, not the subsequent
20-page academic editing pass. The final revision's separate verification
record documents its typography, six figures, unchanged tables/references and
every-page Word/Poppler review.

```powershell
python -m pip install python-docx==1.2.0
# Also install the separate scientific environment from validation/requirements.txt
python research/finalization/paper_figures.py --output paper-figures
python research/finalization/edit_manuscript.py --source original-targeted.docx --output final.docx --figures paper-figures --audit paper-audit
```

Both delivered PDF revisions were exported through Microsoft Word, then rendered with Poppler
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
The website serves the verified aggregate dashboard and retains
`bkt-default-v1`, student records, question bank, fixed assessments and existing
environment values. The subsequent individual-account release added auth tables
without rewriting historical learning records; its
[current deployment and rollback rules](../../docs/STUDENT_ACCOUNTS.md) supersede
the older anonymous-demo procedure. No external model transfer was introduced.
