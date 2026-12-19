# Synthetic study analysis report

> **SYNTHETIC — NOT REAL RESEARCH DATA.** Generated 2026-12-17 20:35 UTC. These are simulated results and must not be reported as genuine findings.

## Data validation

- Loaded 60 rows from assessments.csv
- student_id: 60 unique, no duplicates
- group sizes: adaptive=30, control=30
- pre/post scores within [0.0, 100.0]
- attempts: min=60, max=60, mean=60.0

## Group descriptives

| group    |   n |   pre_mean |   pre_sd |   post_mean |   post_sd |   gain_mean |   gain_sd |   gain_median |   attempts_mean |
|:---------|----:|-----------:|---------:|------------:|----------:|------------:|----------:|--------------:|----------------:|
| adaptive |  30 |     42     |   14.716 |        57.5 |    12.509 |      15.5   |    15.885 |            20 |              60 |
| control  |  30 |     44.833 |   15.34  |        59   |    15.166 |      14.167 |    15.761 |            20 |              60 |

## Within-group pre vs post (paired t-test)

| group    |   n |   mean_gain |   t_paired |   p_value |   cohens_dz |
|:---------|----:|------------:|-----------:|----------:|------------:|
| adaptive |  30 |      15.5   |      5.345 |     1e-05 |       0.976 |
| control  |  30 |      14.167 |      4.923 |     3e-05 |       0.899 |

## Primary: baseline-adjusted group comparison (ANCOVA)

|                                             | 0                                              |
|:--------------------------------------------|:-----------------------------------------------|
| method                                      | ANCOVA: post ~ group + pre (baseline-adjusted) |
| adjusted_mean_diff_(adaptive_minus_control) | -0.442                                         |
| ci_low                                      | -7.104                                         |
| ci_high                                     | 6.221                                          |
| t                                           | -0.133                                         |
| p_value                                     | 0.89487                                        |
| baseline_coef_pre                           | 0.374                                          |
| model_r_squared                             | 0.166                                          |
| n                                           | 60                                             |

Interpretation: after adjusting post-test for pre-test, the adaptive group's adjusted mean differs from control by **-0.442** points (95% CI [-7.104, 6.221], p=0.89487). A CI that excludes 0 indicates a statistically detectable difference *in this synthetic dataset*.

## Secondary: raw gain comparison (Welch t-test)

|                    | 0                                    |
|:-------------------|:-------------------------------------|
| method             | Welch t-test on raw gain (secondary) |
| mean_gain_adaptive | 15.5                                 |
| mean_gain_control  | 14.167                               |
| gain_diff          | 1.333                                |
| ci_low             | -6.845                               |
| ci_high            | 9.511                                |
| t_welch            | 0.326                                |
| p_value            | 0.74533                              |
| cohens_d           | 0.084                                |
| d_ci_low           | -0.422                               |
| d_ci_high          | 0.591                                |

Effect size on gains: Cohen's d = **0.084** (95% CI [-0.422, 0.591]).

## Figures

- `figures/fig1_pre_post_means.png`
- `figures/fig2_gain_distribution.png`
- `figures/fig3_post_vs_pre.png`

## Interpretation guide

- **ANCOVA is the primary test** because it compares post-test scores while holding baseline (pre-test) constant, which is the appropriate way to compare groups that may differ at baseline.
- The **adjusted mean difference** is the estimated effect of being in the adaptive group, net of starting ability.
- **Confidence intervals** that exclude 0 (ANCOVA/gain) suggest a detectable difference; **Cohen's d** gives its standardised magnitude (~0.2 small, ~0.5 medium, ~0.8 large).
- All numbers describe SIMULATED students only.