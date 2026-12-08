# Market Basket Analysis

Whole milk and yogurt appeared together in 48 baskets in 2014 and 119 in 2015. Despite the increase, the two products were bought together less often than expected from their individual purchase rates in both years. Using 14,963 daily grocery baskets, I compared product popularity, basket composition and association rules to see which combinations persisted from one year to the next.

![Interactive product-pair matrix and comparison of observed and expected purchases](docs/screenshots/desktop-matrix.jpg)

[Basket composition](docs/screenshots/desktop-composition.jpg) | [Year-to-year check](docs/screenshots/desktop-year-check.jpg) | [Rule ledger](docs/screenshots/desktop-ledger.jpg)

Mobile: [Pair explorer](docs/screenshots/mobile-matrix.jpg) | [Basket sizes](docs/screenshots/mobile-composition.jpg) | [Year check](docs/screenshots/mobile-year-check.jpg) | [Rule ledger](docs/screenshots/mobile-ledger.jpg)

## The grocery records

The [source CSV](Market%20Basket%20Analysis%20-%20Groceries_dataset.csv) contains 38,765 item records from 3,898 members. Removing repeated member-date-product entries leaves 38,006 distinct item occurrences. Since there is no receipt identifier, a basket represents the distinct products recorded for a member on one date. The records do not establish how many units were bought or whether purchases on that date came from a single visit.

| Measure | 2014 | 2015 |
| --- | ---: | ---: |
| Member-day baskets | 7,981 | 6,982 |
| Distinct products | 167 | 164 |
| Mean distinct products per basket | 2.26 | 2.86 |
| Baskets containing at least three products | 22.24% | 42.55% |
| Directional rules meeting the annual thresholds | 18 | 186 |

![Basket-size distribution and product frequency across both years](docs/screenshots/desktop-composition.jpg)

Two-product baskets were the most common in both years, although their share fell from 76.19% to 56.30%. The proportion containing at least three products nearly doubled. This matters when comparing association rules because larger baskets provide more opportunities for product pairs to occur.

Whole milk appeared in 2,363 baskets across both years, followed by other vegetables (1,827) and rolls/buns (1,646). The share of baskets containing sausage increased from 2.3% to 10.4%, while bottled water remained near 6% in both years.

## Comparing product pairs

The matrix covers the ten most frequent products across both years, giving 45 distinct pairs. Each cell shows lift for the selected period. Selecting a cell or using the product selectors reveals the observed and expected counts, support, lift and confidence in both directions.

| Whole milk and yogurt | 2014 | 2015 |
| --- | ---: | ---: |
| Baskets containing whole milk | 1,002 | 1,361 |
| Baskets containing yogurt | 621 | 664 |
| Observed joint count | 48 | 119 |
| Expected joint count under marginal independence | 78.0 | 129.4 |
| Lift | 0.62 | 0.92 |
| Confidence, milk to yogurt | 4.79% | 8.74% |
| Confidence, yogurt to milk | 7.73% | 17.92% |

The increase in joint count reflects changes in the individual purchase rates as well as co-occurrence. Neither year's lift exceeds 1.

For products A and B, I calculate:

- Support: joint count divided by the total number of baskets.
- Confidence: joint count divided by the number of baskets containing A.
- Expected joint count: count of A multiplied by count of B, divided by the total number of baskets.
- Lift: observed joint count divided by expected joint count.

Lift is symmetric; confidence is directional. A lift above 1 means the pair occurs more often than expected under marginal independence. It does not establish that purchasing one product causes someone to purchase the other.

## Which rules persist across years?

![Discovery-year screening and customer-level bootstrap comparison](docs/screenshots/desktop-year-check.jpg)

The annual rule ledger uses minimum support of 0.5% and minimum confidence of 1%. For the combined dataset, the support threshold is 0.3%.

I selected pairs using 2014 records and measured them again in 2015 without selecting new pairs in the later year. The screening controls examine five support thresholds and four lift filters, keeping minimum confidence at 1% in at least one direction.

| 2014 selection | Distinct pairs | Observed in 2015 | 2015 lift above 1 |
| --- | ---: | ---: | ---: |
| Support ≥ 0.25%, all lifts | 67 | 67 | 13 |
| Support ≥ 0.30%, all lifts | 40 | 40 | 8 |
| Support ≥ 0.50%, all lifts | 9 | 9 | 0 |
| Support ≥ 0.75%, all lifts | 2 | 2 | 0 |
| Support ≥ 0.25%, lift > 1 | 2 | 2 | 1 |

At the original 0.5% support threshold, all nine pairs occurred in both years but none had positive association in either year. Lowering support to 0.25% finds more pairs, including two with lift above 1 in 2014. Only one of those two retained lift above 1 in 2015.

For the fixed nine-pair cohort, I also estimate marginal 95% intervals for 2015 lift using 500 customer-level bootstrap samples. Each resampled customer contributes all their recorded daily baskets. These intervals describe uncertainty in the later period conditional on the earlier selection. They are not intervals for changes in lift between years or simultaneous confidence intervals across pairs. The other screening scenarios are descriptive.

## Exploring the directional rules

![Searchable product-pair ledger showing the 2015 directional rules](docs/screenshots/desktop-ledger.jpg)

The rule ledger lets you select the year, search for a product, filter by lift and sort by joint count, confidence or lift. It keeps both directions of a rule visible so the difference in confidence is not lost.

Curd and sausage appeared together in 39 baskets in 2015. Among curd baskets, 14.5% also contained sausage; among sausage baskets, 5.39% contained curd. The lift is 1.40 in both directions. The joint count is small, and these records alone are not sufficient to justify a promotion.

## Run the analysis

The Python analysis and report generator use the standard library. Python 3.12 is used in the automated workflow.

```bash
python -m unittest -v test_basket_analysis test_original_data test_basket_report test_basket_workbench
python run_basket_analysis.py
python basket_report.py
```

Open `results/report.html` in a browser. The report runs offline and includes aggregate results only, without member identifiers or individual baskets.

| Output | Contents |
| --- | --- |
| `rules_2014.csv`, `rules_2015.csv`, `rules_combined.csv` | Directional product-pair rules |
| `holdout.csv` | Fixed 2014 rules evaluated on 2015 baskets |
| `summary.json` | Dataset and purchase statistics |
| `report_metrics.json` | Pair matrix, basket composition, screening and bootstrap results |
| `report.html` | Interactive report |

The source file fingerprint is checked before analysis. The rule calculations are compared with an independent inverted-index implementation. See the [verification details](docs/verification.md) and [automated validation](https://github.com/LeonardLeo/E-Commerce-Market-Basket-Analysis/actions/runs/47957905187).

The analysis covers product pairs rather than larger itemsets. Prices, quantities, transaction times and promotion records are not available, and the original source provider and redistribution licence have not been established.
