# Market Basket Analysis Using Association Rules

Grocery stores sell products that customers often buy together. A list of popular products tells us which items appear frequently, but it does not tell us whether buying one product makes another more likely to appear in the same basket. That distinction matters when choosing items for joint promotions or deciding which product combinations deserve further investigation.

This project examines grocery purchase records from 2014 and 2015. It brings the item records together into customer-day baskets, identifies product pairs that occur frequently enough to examine, and compares their associations between years. The analysis also tests whether associations identified in 2014 remain useful in 2015.

![Comparison of grocery basket counts and average number of distinct products in 2014 and 2015](docs/basket-comparison.svg)

## Understanding the data

The original dataset, [Market Basket Analysis - Groceries_dataset.csv](Market%20Basket%20Analysis%20-%20Groceries_dataset.csv), contains 38,765 item records. Each record has three fields:

| Field | Meaning |
| --- | --- |
| `Member_number` | Identifier for a customer in the dataset. |
| `Date` | Recorded purchase date in day-month-year format. |
| `itemDescription` | Product description or category, such as whole milk or tropical fruit. |

Several rows can belong to the same member on the same day. The analysis treats these rows as one basket and represents each product once within that basket. There are 38,006 distinct member-day-product combinations, grouped into 14,963 baskets belonging to 3,898 members.

The distinction between an item record and a basket is important. The dataset has no receipt identifier or purchase time, so separate visits by one customer on a single day cannot be distinguished. Repeated product records also cannot be interpreted as quantities sold. Throughout this project, a basket means a member-day grouping.

The input is the original CSV stored in this repository. The pipeline checks its Git blob fingerprint before running, so a different input cannot silently replace the source. The original upstream publisher and redistribution licence have not been established. See [verification notes](docs/verification.md) for the fingerprint and execution details.

## How the analysis works

### 1. Building baskets

The data preparation module reads the CSV, parses dates explicitly, validates the required fields and groups records by member and date. Using a set of product names within each basket makes this a presence-based analysis: a customer either bought a particular product that day or did not.

The grouping is performed once. The 2014 and 2015 baskets are then separated using their actual dates rather than by processing the CSV through two independent loops. This prevents records from one year being used in the other year's analysis.

### 2. Finding product associations

An association rule has an antecedent and a consequent. For example, a rule from curd to sausage asks how often sausage appears in baskets that contain curd. The reverse rule asks a different question, even though it involves the same two products.

Three measures describe each rule:

- **Support** is the proportion of all baskets containing both products.
- **Confidence** is the proportion of baskets containing the first product that also contain the second.
- **Lift** compares that confidence with how frequently the second product appears in all baskets. A lift of 1 means the observed conditional frequency equals the overall frequency. A value above 1 indicates a positive association, while a value below 1 indicates a negative one.

The implementation counts individual product occurrences and unordered product pairs directly. Each pair can generate two directional rules. For this dataset, direct counting is a straightforward alternative to constructing a dense one-hot matrix and running a general-purpose Apriori algorithm. The scope is deliberately restricted to product pairs; higher-order associations would require additional mining.

The yearly analyses use a minimum support of 0.005 (0.5% of baskets). The combined analysis retains the original project's lower threshold of 0.003 (0.3%). Minimum confidence is 0.01 throughout. Rules with lift below 1 remain in the outputs because frequent co-occurrence alone should not be mistaken for a positive association.

### 3. Testing associations over time

The 2014 rules are identified using only 2014 data. Their support, confidence and lift are then recalculated on the 2015 baskets without choosing the rules again.

This is a chronological holdout evaluation: it gives us a separate period against which to assess historical associations. It is more informative than discovering rules across both years and evaluating them on the same records, although a single subsequent year is not enough to establish long-term stability.

## What the results show

The following results come from a successful Python execution against the verified source file.

| Measure | 2014 | 2015 | Both years |
| --- | ---: | ---: | ---: |
| Member-day baskets | 7,981 | 6,982 | 14,963 |
| Distinct products | 167 | 164 | 167 |
| Mean distinct products per basket | 2.26 | 2.86 | 2.54 |
| Directional rules meeting the thresholds | 18 | 186 | 210 |

Although there were fewer member-day baskets in 2015, they contained more distinct products on average. Whole milk was the most common product across the combined dataset, appearing in 2,363 baskets, followed by other vegetables (1,827) and rolls/buns (1,646).

The higher number of eligible rules in 2015 does not necessarily mean there were more commercially useful associations. Larger baskets have more opportunities for product pairs to occur, and the number of rules is sensitive to the support and confidence thresholds. The combined analysis also uses a different support threshold, so its rule count is not directly comparable with the yearly counts.

### A worked example

In 2015, curd and sausage occurred together in 39 of 6,982 baskets. Their support was approximately 0.56%. The confidence of the rule from curd to sausage was approximately 14.50%, with lift of 1.40.

In practical terms, sausage appeared about 40% more frequently among baskets containing curd than among the 2015 baskets overall. That is a candidate association worth examining, but the joint count is small and the rule was identified within the same data used to measure it. It does not demonstrate that promoting curd would increase sausage sales.

### Did the historical rules hold up?

All 18 rules discovered in 2014 appeared again in 2015. However, none of them achieved a lift above 1 in the 2015 holdout. In fact, the highest-ranked 2014 rule had a lift of approximately 0.75 in the discovery year itself.

This is a useful negative finding. A common combination of products can occur many times without the products being positively associated after their individual frequencies are taken into account. The 2014 rules do not provide convincing evidence for positive cross-selling associations in the following year.

## Run the project

The current pipeline uses only the Python standard library. Python 3.12 was used for the verified run. From the repository root:

```bash
python -m unittest -v test_basket_analysis test_original_data
python run_basket_analysis.py
```

To specify the output directory:

```bash
python run_basket_analysis.py --output results
```

By default, the analysis reads the original CSV beside the Python modules and checks its fingerprint. The output directory contains three rule tables, the chronological holdout table and a JSON summary.

| Output | Contents |
| --- | --- |
| `rules_2014.csv` | Directional product-pair rules discovered in 2014. |
| `rules_2015.csv` | Directional product-pair rules discovered in 2015. |
| `rules_combined.csv` | Rules from both years at the combined support threshold. |
| `holdout.csv` | 2014 rule metrics alongside their 2015 measurements. |
| `summary.json` | Dataset counts, product frequencies, leading rules and holdout summary. |

The repository's automated [verification workflow](.github/workflows/basket-analysis.yml) runs the tests and the full dataset analysis. The [recorded run](https://github.com/LeonardLeo/Market-Basket-Analysis---E-Commerce-Store--Deep-Analysis-/actions/runs/47718570873) includes the resulting outputs as a downloadable artifact, subject to GitHub's retention period.

## Repository structure

| Path | Purpose |
| --- | --- |
| `basket_data.py` | Source verification, validation and transaction grouping. |
| `association_analysis.py` | Product-pair counting, rule generation and holdout evaluation. |
| `run_basket_analysis.py` | Command-line entry point and report export. |
| `test_basket_analysis.py` | Regression tests for date grouping, duplicate handling, rule calculations and output generation. |
| `test_original_data.py` | Independent inverted-index check of the full-data rules and holdout counts. |
| `docs/` | Chart and verification notes. |
| `DataPreprocessing.py`, `AssociationRule.py` and original analysis scripts | Historical implementation retained for reference; not required by the current pipeline. |

## Limitations and further investigation

There are no product prices, quantities, promotion records, store identifiers or timestamps. It is therefore not possible to estimate the revenue effect of a product association, distinguish multiple visits in a day, or determine whether a seasonal event or promotion explains a pattern.

The lift values are descriptive rather than tests of statistical significance. Products bought by the same member on different days may also be dependent observations. Further work could quantify uncertainty using customer-level resampling and examine how candidate associations behave across several chronological windows. Any proposed store-layout or promotion change would still need experimental evaluation.

The project demonstrates how grocery item records can be turned into reproducible basket-level analysis while separating frequently purchased products from product combinations that show stronger evidence of association.
