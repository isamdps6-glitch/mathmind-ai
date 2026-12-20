# Dataset provenance and permitted use

This work is noncommercial educational research. The application does not ship
learner records or an externally trained model.

## Analysed: Junyi Academy publisher release, version 9

- Publisher: Junyi Academy Foundation; release authors P. J. Chen, M. E. Hsieh,
  T. Y. Tsai (2020), *Junyi Academy Online Learning Activity Dataset*.
- [Publisher dataset](https://www.kaggle.com/datasets/junyiacademy/learning-activity-public-dataset-by-junyi-academy).
- [Public metadata endpoint](https://www.kaggle.com/api/v1/datasets/view/junyiacademy/learning-activity-public-dataset-by-junyi-academy).
  Inspected publisher `ownerRef=junyiacademy`, version 9, and the licence and
  acknowledgement sections. They explicitly specify **CC BY-NC-SA 4.0**.
- [Licence](https://creativecommons.org/licenses/by-nc-sa/4.0/),
  [legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en),
  [publisher policy linked by release](https://www.junyiacademy.org/about/policy).
  The policy page was not retrievable here; the release itself supplies explicit
  permitted-use text. Attribution, noncommercial use and share-alike apply.
  No endorsement or rights to logos/trademarks are implied. The publisher
  disclaims warranties and can stop supplying the data.
- Only `Log_Problem.csv` and `Info_Content.csv` downloaded using the official
  public file API. No demographic/user profile file acquired. Download SHA-256
  digests and byte counts are in `outputs/preprocessing.json`.
- Changes: whole-student subsampling, event cleaning, timestamp-batch sampling,
  chronological truncation, skill proxy encoding and aggregate analysis.
  Derived data/aggregate result artifacts in this directory are provided under
  CC BY-NC-SA 4.0 to the extent that the dataset licence applies. Preserve this
  attribution and transformation notice when reusing them. Raw data and
  per-learner predictions are not redistributed.
- The release description says 72,630 students. The downloaded v9 log contains
  72,758 distinct identifiers; report the measured count rather than silently
  reconciling it. This discrepancy is an unresolved provenance limitation.

## Prioritised, not analysed

**ASSISTments 2009–2010 corrected skill-builder data.** The
[official page](https://sites.google.com/site/assistmentsdata/home/2009-2010-assistment-data/skill-builder-data-2009-2010)
warns about duplicate older files and links a corrected collapsed release.
That corrected artifact was downloaded for access verification only, SHA-256
`162ef8d2d28bcbfea6591a282994062bd8d5eaa00636544292a0d268dca6e5da`.
The [full linked terms](https://docs.google.com/file/d/0B2X0QD6q79ZJd05rWl9kcWtoSjg/edit)
redirected to Google sign-in. Processing is on hold pending verifiable terms;
no mirror was substituted. No empirical result uses this file.

**KDD Cup 2010.** Inspected official
[data description](https://www.kdd.org/kdd-cup/view/kdd-cup-2010-student-performance-evaluation/Data)
and [rules](https://www.kdd.org/kdd-cup/view/kdd-cup-2010-student-performance-evaluation/Rules).
DataShop access timed out and no applicable full reuse licence was verified.
No KDD data was acquired or analysed. Competition registration rules alone
were not treated as an unrestricted licence.
