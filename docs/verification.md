# Analysis verification

The source file is `Market Basket Analysis - Groceries_dataset.csv`, Git blob `9f32208f50069a272d42131d0969cff2b9d0f850`. The original upstream publisher and redistribution licence remain unverified.

The automated workflow runs the Python 3.12 unit and regression tests, the original-data analysis, offline report generation and Chromium browser checks at 1366 × 900 and 390 × 844. The [validated report run](https://github.com/LeonardLeo/E-Commerce-Market-Basket-Analysis/actions/runs/47957905187) passed all 14 Python tests and the desktop and mobile browser checks. The README screenshots were captured in that run.

| Reconciliation | Result |
| --- | ---: |
| Item records | 38,765 |
| Distinct member-day-product records | 38,006 |
| Members | 3,898 |
| Baskets | 14,963 |
| 2014 baskets | 7,981 |
| 2015 baskets | 6,982 |
| Combined directional rules | 210 |
| Fixed 2014 pairs at 0.5% support | 9 |
| Fixed pairs observed in 2015 | 9 |
| Fixed pairs with 2015 lift above 1 | 0 |
| Matrix pairs | 45 |
| Screening scenarios | 20 |

The regression tests include independent inverted-index checks of directional rules, held-out joint counts, source fingerprints, reproducible member-cluster resampling, pair counts and directional confidence, basket-size reconciliation, and discovery-only candidate selection. Browser checks exercise matrix selection, year filters, product selectors, expandable details, screening thresholds, pagination, rule search, sorting and horizontal overflow with network access blocked.

No external retail evaluation or causal promotion study is implied by these checks.
