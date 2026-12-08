"""Aggregate basket composition and fixed discovery-year screening diagnostics."""
from collections import Counter
from itertools import combinations
from association_analysis import counts, mine

SUPPORTS = (.0025,.003,.005,.0075,.01)
LIFTS = (0,1,1.1,1.25)

def pair_stats(n, singles, pairs, a, b):
    first, second = singles[a], singles[b]
    joint = pairs[tuple(sorted((a,b)))]
    expected = first*second/n
    return {"n":n,"first":first,"second":second,"joint":joint,
            "expected":expected,"support":joint/n,
            "lift":joint/expected if expected else None,
            "confidence_ab":joint/first if first else None,
            "confidence_ba":joint/second if second else None}

def composition(baskets, limit=10):
    groups={str(y):[v for (_,day),v in baskets.items() if day.year==y] for y in (2014,2015)}
    groups["combined"]=list(baskets.values())
    count={k:counts(v) for k,v in groups.items()}
    products=[p for p,_ in sorted(count["combined"][0].items(),key=lambda x:(-x[1],x[0]))[:limit]]
    matrix=[]
    for a,b in combinations(products,2):
        matrix.append({"a":a,"b":b,"periods":{
            k:pair_stats(len(g),*count[k],a,b) for k,g in groups.items()}})
    sizes={}
    for k,g in groups.items():
        hist=Counter(min(len(v),6) for v in g)
        sizes[k]={"n":len(g),"mean":sum(map(len,g))/len(g),
                  "counts":[hist[i] for i in range(1,7)],
                  "products":{p:count[k][0][p] for p in products}}
    return {"products":products,"matrix":matrix,"sizes":sizes}

def screening(baskets):
    first=[v for (_,day),v in baskets.items() if day.year==2014]
    later=[v for (_,day),v in baskets.items() if day.year==2015]
    s1,p1=counts(first);s2,p2=counts(later)
    scenarios=[]
    for support in SUPPORTS:
        candidates=sorted({tuple(sorted((r["antecedent"],r["consequent"]))) for r in mine(first,support)})
        for lift in LIFTS:
            rows=[]
            for a,b in candidates:
                x=pair_stats(len(first),s1,p1,a,b)
                if x["lift"] is None or (lift and x["lift"]<=lift):
                    continue
                y=pair_stats(len(later),s2,p2,a,b)
                rows.append({"a":a,"b":b,"discovery":x["lift"],"holdout":y["lift"],
                             "joint_2014":x["joint"],"joint_2015":y["joint"]})
            rows.sort(key=lambda x:(-x["discovery"],x["a"],x["b"]))
            scenarios.append({"support":support,"lift":lift,"selected":len(rows),
                "observed":sum(x["joint_2015"]>0 for x in rows),
                "positive":sum(x["holdout"] is not None and x["holdout"]>1 for x in rows),
                "undefined":sum(x["holdout"] is None for x in rows),
                "rows":rows})
    return scenarios
