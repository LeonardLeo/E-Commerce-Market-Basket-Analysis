"""Customer-cluster bootstrap for previously selected product pairs."""
from collections import defaultdict
from math import isfinite
from random import Random


def unique_pairs(rules):
    return sorted({tuple(sorted((r["antecedent"], r["consequent"]))) for r in rules})


def lift_interval(baskets, rules, repeats=500, seed=2026):
    """Resample members with replacement, retaining all their baskets.

    Intervals are marginal, conditional on discovery-year pair selection.
    Undefined resamples are counted rather than replaced with zero.
    """
    if repeats < 20:
        raise ValueError("At least 20 resamples are required")
    pairs = unique_pairs(rules)
    if not pairs:
        return []
    by_member = defaultdict(list)
    for (member, _), items in baskets.items():
        by_member[member].append(items)
    if not by_member:
        raise ValueError("No members in evaluation period")
    profiles = []
    for member in sorted(by_member):
        days = by_member[member]
        profiles.append((len(days), [
            (sum(a in day for day in days), sum(b in day for day in days),
             sum(a in day and b in day for day in days)) for a, b in pairs
        ]))
    rng = Random(seed)
    values = [[] for _ in pairs]
    for _ in range(repeats):
        n = 0
        totals = [[0, 0, 0] for _ in pairs]
        for _ in profiles:
            size, profile = profiles[rng.randrange(len(profiles))]
            n += size
            for i, (a, b, both) in enumerate(profile):
                t = totals[i]
                t[0] += a
                t[1] += b
                t[2] += both
        for v, (a, b, both) in zip(values, totals):
            if a and b:
                v.append(n * both / (a * b))
    def quantile(v, p):
        k = (len(v) - 1) * p
        lower = int(k)
        return v[lower] + (v[min(lower+1, len(v)-1)]-v[lower]) * (k-lower)
    out = []
    for pair, v in zip(pairs, values):
        v.sort()
        enough = len(v) >= .95 * repeats
        out.append({"products": list(pair), "valid": len(v), "repeats": repeats,
                    "lower": quantile(v, .025) if enough else None,
                    "upper": quantile(v, .975) if enough else None})
    return out
