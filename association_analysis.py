"""Association rules for product pairs, with a chronological holdout."""
from collections import Counter
from itertools import combinations
from math import ceil


def counts(baskets):
    singles, pairs = Counter(), Counter()
    for basket in baskets:
        singles.update(basket)
        pairs.update(combinations(sorted(basket), 2))
    return singles, pairs


def mine(baskets, min_support=0.003, min_confidence=0.01):
    if not 0 < min_support <= 1 or not 0 <= min_confidence <= 1:
        raise ValueError("Invalid rule thresholds")
    n = len(baskets)
    if not n:
        raise ValueError("No baskets for mining")
    singles, pairs = counts(baskets)
    rules = []
    for (a, b), both in pairs.items():
        if both < ceil(n * min_support):
            continue
        for lhs, rhs in ((a, b), (b, a)):
            confidence = both / singles[lhs]
            if confidence >= min_confidence:
                rules.append({
                    "antecedent": lhs, "consequent": rhs, "joint_count": both,
                    "support": both / n, "confidence": confidence,
                    "lift": confidence / (singles[rhs] / n),
                })
    return sorted(rules, key=lambda r: (-r["lift"], -r["joint_count"],
                                        r["antecedent"], r["consequent"]))


def evaluate(rules, baskets):
    if not baskets:
        raise ValueError("No holdout baskets")
    singles, pairs = counts(baskets)
    n = len(baskets)
    evaluated = []
    for rule in rules:
        a, b = rule["antecedent"], rule["consequent"]
        both = pairs[tuple(sorted((a, b)))]
        confidence = both / singles[a] if singles[a] else None
        lift = (confidence / (singles[b] / n)
                if confidence is not None and singles[b] else None)
        evaluated.append({**rule, "holdout_joint_count": both,
                          "holdout_support": both / n,
                          "holdout_confidence": confidence, "holdout_lift": lift})
    return evaluated
