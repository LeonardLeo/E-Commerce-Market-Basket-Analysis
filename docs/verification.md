# Verification

Original source commit: [5457688aa96333395eb902e048cd47eadcc22798](https://github.com/LeonardLeo/Market-Basket-Analysis---E-Commerce-Store--Deep-Analysis-/commit/5457688aa96333395eb902e048cd47eadcc22798).

Source: `Market Basket Analysis - Groceries_dataset.csv`, Git blob `9f32208f50069a272d42131d0969cff2b9d0f850`. The file is the existing repository input; original upstream publisher and redistribution licence have not been established. No extra raw data was copied or published.

The [Python 3.12 CI run](https://github.com/LeonardLeo/Market-Basket-Analysis---E-Commerce-Store--Deep-Analysis-/actions/runs/47718570873) passed the unit/regression suite and original-data analysis. It produced [five output files](https://github.com/LeonardLeo/Market-Basket-Analysis---E-Commerce-Store--Deep-Analysis-/actions/runs/47718570873/artifacts/16015404061). Workflow commit: `ed27f32bde377af93d19142597e84d1eb31aaab6`.

The original 2015 preprocessing loop read the 2014 dictionary. The new grouping uses parsed dates and a member-day key. Legacy scripts and encoded exports remain historical files, not inputs to the new analysis. The analysis deliberately restricts itemsets to pairs, rather than claiming to reproduce higher-order Apriori rules.

| Check | Result |
| --- | ---: |
| Item records | 38,765 |
| Distinct member-day-product records | 38,006 |
| Members | 3,898 |
| Baskets | 14,963 |
| 2014 baskets | 7,981 |
| 2015 baskets | 6,982 |
| Combined directional rules | 210 |
| 2014 rules tested in 2015 | 18 |
| 2014 rules observed again in 2015 | 18 |
| Holdout rules with lift above one | 0 |

The [later full-data verification run](https://github.com/LeonardLeo/Market-Basket-Analysis---E-Commerce-Store--Deep-Analysis-/actions/runs/47719301798) passed all seven tests, including an independent inverted-index reference calculation for every rule and a check of held-out joint counts, and reran the complete Python pipeline. The source file remained unchanged. No independent statistical inference or external retail evaluation has been performed.

## Offline report

The [report validation run](https://github.com/LeonardLeo/E-Commerce-Market-Basket-Analysis/actions/runs/47906732056) passed ten Python tests, the original-data pipeline and Chromium checks at 1366 × 900 and 390 × 844. Browser checks cover period selection, filtering, sorting, pagination, the empty state, chart description, navigation and horizontal overflow. The desktop and mobile screenshots in the README were captured in this run from the original dataset.
