# Synthetic data — input folder

> **SYNTHETIC — NOT REAL RESEARCH DATA.**
> Nothing in this folder is collected from real students. It is never loaded
> into the live MathMind application database. See `../../README.md` (Part C
> integrity rules) and `../analysis/README.md`.

Place the synthetic study CSV(s) here. The analysis pipeline
(`../analysis/analyze.py`) expects **one wide CSV** by default:

## `assessments.csv`

One row per (synthetic) student.

| column       | type    | constraint                                    |
|--------------|---------|-----------------------------------------------|
| `student_id` | string  | non-empty, **unique**                         |
| `group`      | string  | one of `adaptive`, `control`                  |
| `pre_test`   | number  | within the score range (default `0`–`100`)    |
| `post_test`  | number  | within the score range (default `0`–`100`)    |
| `attempts`   | integer | `>= 0` (number of practice attempts logged)   |

Example:

```csv
student_id,group,pre_test,post_test,attempts
s001,adaptive,42,61,38
s002,control,45,52,25
s003,adaptive,38,59,41
```

If your column names or file name differ, override them in the `CONFIG` block
at the top of `../analysis/analyze.py` — no other code changes are needed.

A seeded generator (`../analysis/make_sample_data.py`) can produce a throwaway
file in this exact shape so you can try the pipeline before your real synthetic
data is ready.
