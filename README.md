# Market Basket Analysis

I used grocery purchase records from 2014 and 2015 to find out which products customers tend to buy together. I was particularly interested in whether the combinations found in 2014 would still be useful a year later.

## The interactive report

![Current report showing the year-to-year comparison and searchable rule ledger](docs/report-desktop.jpg)

<details>
<summary>Mobile report preview</summary>

<img src="docs/report-mobile.jpg" alt="Mobile layout of the product-pair report" width="300">

</details>

The report opens directly in a browser without a server. It compares the 2014 and 2015 results, then lets you explore directional rules by product, period, lift, confidence and joint count.

## Results

| | 2014 | 2015 |
| --- | ---: | ---: |
| Member-day baskets | 7,981 | 6,982 |
| Distinct products | 167 | 164 |
| Mean distinct products per basket | 2.26 | 2.86 |
| Directional rules meeting the thresholds | 18 | 186 |

Whole milk appeared in 2,363 baskets across the two years, followed by other vegetables (1,827) and rolls/buns (1,646). Although there were fewer baskets in 2015, they contained more distinct products on average.

Curd and sausage appeared together in 39 baskets in 2015. Among baskets containing curd, 14.5% also contained sausage. That is about 1.40 times the overall purchase frequency of sausage. The joint count is small, so I would treat this as a combination to investigate rather than a recommendation to run a promotion.

## Comparing the same pairs across years

The 18 directional rules from 2014 represent nine distinct product pairs. All nine occurred again in 2015, but none had a lift above 1 in either year. These were relatively common combinations, not positive associations. The distinction matters when deciding which products might be worth promoting together.

I built an offline report to compare these pairs across both years. It shows each unordered pair once in the chronological comparison and retains both directions in the rule ledger. You can search by product, change the year, filter by minimum lift and sort the results by joint count, confidence or lift.

The report also estimates 95% marginal intervals for the 2015 lift using 500 bootstrap samples of customers. Each resampled customer contributes all their recorded daily baskets. These intervals describe uncertainty in the later period, conditional on the pairs found in 2014. They are not confidence intervals for the difference between years.

## Data and calculations

The [source CSV](Market%20Basket%20Analysis%20-%20Groceries_dataset.csv) contains 38,765 item records from 3,898 members. After removing repeated member-date-product entries, there are 38,006 distinct item occurrences in 14,963 baskets.

There is no receipt identifier, so I treat purchases by the same member on the same day as one basket. A product is counted once per basket. The records do not establish the quantity purchased.

For each product pair, I calculate:

- Support: the share of all baskets containing both products.
- Confidence: the share of baskets containing the first product that also contain the second.
- Lift: confidence divided by the overall frequency of the second product.

Lift above 1 indicates a positive association. Lift is the same in either direction, but confidence can differ. I use minimum support of 0.5% for each year and 0.3% for the combined dataset, with minimum confidence of 1%. The 2014 rules are evaluated on 2015 data without selecting them again.

The analysis covers pairs, not larger itemsets. There are no prices, purchase times, quantities or promotion records, and the original provider and redistribution licence have not been established. The results cannot tell us how much revenue a joint promotion would generate.

## Run locally

The analysis and report generator use the Python standard library.

```bash
python -m unittest -v test_basket_analysis test_original_data test_basket_report
python run_basket_analysis.py
python basket_report.py
```

Open `results/report.html` in a browser. No server is required.

| Output | Contents |
| --- | --- |
| `rules_2014.csv`, `rules_2015.csv`, `rules_combined.csv` | Product-pair rules by period |
| `holdout.csv` | 2014 rules measured again in 2015 |
| `summary.json` | Dataset and purchasing statistics |
| `report_metrics.json` | Aggregate rule and bootstrap results |
| `report.html` | Interactive comparison and rule ledger |

The repository also contains the analysis scripts and exported tables. The Python pipeline checks the input file fingerprint and compares its rule calculations with an independent inverted-index implementation. See the [verification details](docs/verification.md) and [automated workflow](.github/workflows/basket-analysis.yml).
