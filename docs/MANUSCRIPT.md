# Manuscript and reproducibility artifacts

The final [GitHub release](https://github.com/isamdps6-glitch/mathmind-ai/releases/tag/mathmind-final-2026-12-20)
provides the completed documents and frozen research archive.

| Artifact | Version and purpose |
|---|---|
| [Editable Word](https://github.com/isamdps6-glitch/mathmind-ai/releases/download/mathmind-final-2026-12-20/MathMind_AI_manuscript.docx) | Final 20-page academic revision, including reproducibility appendix |
| [PDF](https://github.com/isamdps6-glitch/mathmind-ai/releases/download/mathmind-final-2026-12-20/MathMind_AI_manuscript.pdf) | Microsoft Word export of that revision |
| [Research archive](https://github.com/isamdps6-glitch/mathmind-ai/releases/download/mathmind-final-2026-12-20/Research_reproducibility.zip) | Unchanged frozen research source, inputs, aggregates, figures and portable verifier; contains earlier 17-page integration manuscript |
| [Checksums](https://github.com/isamdps6-glitch/mathmind-ai/releases/download/mathmind-final-2026-12-20/SHA256SUMS.txt) | SHA-256 hashes of release artifacts |
| [Verification record](manuscript-verification.json) | Delivered academic-pass record, with local machine paths omitted |

## Final manuscript

Title: **Evaluating an Adaptive Mathematics Learning System Using Bayesian
Knowledge Tracing**. Subtitle: **Design, Implementation, Simulation-Based and
Empirical Evaluation of MathMind AI**.

The academic editing pass preserved the nine main sections, original page/style
design, nine table contents and all 18 references. It provides six figures and
22 native editable equations. The verification record reports all 20 PDF pages
rendered and visually reviewed with Microsoft Word/Poppler. Numerical checks
cover eight models, 32 point estimates, 32 intervals, eight calibration values
and the eight main ablation rows. The editorial pass introduced no experiment,
website change or model/data modification.

The final dashboard capture excludes profile/navigation. Figure presentation
separates the same-policy simulation null from adaptive bonus assumptions.
External response prediction, simulated outcomes and participant educational
effectiveness remain clearly distinguished.

## Versioned reproducibility

The archive was frozen before the final academic editing and account follow-up.
Its `RELEASE.json` identifies its source checkpoint; its 17-page Word/PDF and
original targeted manuscript remain intact. The latest 20-page Word/PDF are
published alongside it, rather than inserted into an existing checksum manifest.
The GitHub release's source download supplies the completed platform source.

Unpack `Research_reproducibility.zip`, then run:

```powershell
python verify_archive.py
```

This verifies the archive's 233 hashed files, 44 preserved original files,
eight-model aggregate consistency and 48 policy/tracer summaries. Refitting
empirical models requires the permitted official Junyi download and the pinned
environment; it does not use synthetic replacements for real interactions.
No raw external rows, learner-level predictions, trained model checkpoints,
credentials or student databases are distributed.

Applicable Junyi-derived artifacts retain **CC BY-NC-SA 4.0** attribution,
noncommercial/share-alike terms and transformation notices. See
[publication terms](../research/finalization/PUBLICATION_TERMS.md) and the
[research guide](../research/README.md).
