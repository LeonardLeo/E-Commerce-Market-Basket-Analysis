"""Run the original grocery analysis without altering the source CSV."""
import argparse
import csv
import json
from pathlib import Path

from basket_data import SOURCE, git_blob_sha, read_baskets
from association_analysis import counts, evaluate, mine


def write_rules(path, rules, columns):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rules)


def run(source, output, require_original=True):
    baskets, rows = read_baskets(source, require_original)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    groups = {"2014": [], "2015": []}
    for (_, day), products in baskets.items():
        groups[str(day.year)].append(products)
    groups["combined"] = list(baskets.values())
    summary = {"source_blob": git_blob_sha(source), "item_rows": rows,
               "unique_member_day_product_records": sum(map(len, baskets.values())),
               "members": len({member for member, _ in baskets}), "periods": {}}
    columns = ["antecedent", "consequent", "joint_count", "support", "confidence", "lift"]
    for period, group in groups.items():
        threshold = 0.003 if period == "combined" else 0.005
        rules = mine(group, threshold)
        singles, _ = counts(group)
        summary["periods"][period] = {
            "baskets": len(group), "products": len(singles),
            "mean_distinct_products": sum(map(len, group)) / len(group),
            "rules": len(rules), "min_support": threshold,
            "most_common_products": sorted(singles.items(), key=lambda item: (-item[1], item[0]))[:10],
            "top_rules": rules[:5],
        }
        write_rules(output / f"rules_{period}.csv", rules, columns)
    held_out = evaluate(mine(groups["2014"], 0.005), groups["2015"])
    write_rules(output / "holdout.csv", held_out, columns + [
        "holdout_joint_count", "holdout_support", "holdout_confidence", "holdout_lift"])
    summary["holdout"] = {"rules": len(held_out),
                          "observed_again": sum(r["holdout_joint_count"] > 0 for r in held_out),
                          "lift_above_one": sum(r["holdout_lift"] is not None and
                                                r["holdout_lift"] > 1 for r in held_out)}
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    run(args.source, args.output)
