#!/usr/bin/env python3
"""Write data/fixtures/sample.synthetic.json: made-up numbers in the real schema.
Nothing here comes from the hackathon data. Team names are fictional."""
import json, os, random

rng = random.Random(7)
TYPES = [("pistol_site", "Pistol round site"), ("after_pistol_loss", "Round after a pistol loss"),
         ("default_20s", "Default at 20 seconds"), ("fav_site_buy", "Favourite site by buy"),
         ("op_holder", "Operator holder")]
MAPS = ["Ascent", "Bind", "Haven"]

def probs(k):
    w = [rng.random() + 0.2 for _ in range(k)]
    s = sum(w)
    return [round(v / s, 3) for v in w]

def counts(n, k):
    c = [0] * k
    for _ in range(n):
        c[rng.randrange(k)] += 1
    return {"n": n, "counts": c}

ledger = []
for t, label in TYPES:
    b = round(rng.uniform(-0.1, 0.06), 3)
    ledger.append({"lineType": t, "label": label, "evaluations": rng.randint(500, 40000),
                   "series": rng.randint(300, 600), "bss": b, "ciLow": round(b - 0.03, 3),
                   "ciHigh": round(b + 0.03, 3), "grade": "beats_league" if b - 0.03 > 0 else
                   ("worse_than_league" if b + 0.03 < 0 else "no_better")})

lines = []
for m in MAPS:
    for t, _ in TYPES:
        classes = ["Site A", "Site B", "Site C"] if t != "op_holder" else ["Operator", "No Operator"]
        k = len(classes)
        tp, lp = probs(k), probs(k)
        hist, inm = counts(rng.randint(3, 20), k), counts(rng.randint(0, 6), k)
        sheet = classes[tp.index(max(tp))]
        league = classes[lp.index(max(lp))]
        def label(pick):
            if inm["n"] < 2:
                return "not_tested"
            top = max(inm["counts"])
            modal = [classes[i] for i, c in enumerate(inm["counts"]) if c == top]
            if len(modal) > 1:
                return "not_tested"
            return "consistent" if modal[0] == pick else "inconsistent"
        lines.append({"lineType": t, "map": m, "context": "any buy", "classes": classes, "history": hist,
                      "teamProb": tp, "leagueProb": lp, "sheetPick": sheet, "leaguePick": league,
                      "inMatch": inm, "labelSheet": label(sheet), "labelLeague": label(league),
                      "grade": next(r["grade"] for r in ledger if r["lineType"] == t)})

review = []
for t, _ in TYPES:
    n = rng.randint(200, 3000)
    a, b = rng.randint(n // 3, n // 2), rng.randint(n // 3, n // 2)
    d = round((a - b) / n, 3)
    review.append({"lineType": t, "testedLines": n, "series": rng.randint(100, 600), "consistentSheet": a,
                   "consistentLeague": b, "shareSheet": round(a / n, 3), "shareLeague": round(b / n, 3),
                   "diff": d, "ciLow": round(d - 0.04, 3), "ciHigh": round(d + 0.04, 3)})

doc = {"schemaVersion": "1", "kind": "noise-floor-aggregates", "synthetic": True,
       "source": {"label": "Synthetic fixture", "note": "Made-up numbers for building and testing the app. Not real results."},
       "ledger": {"method": "Synthetic.", "rows": ledger},
       "coverage": {"seriesTotal": 28, "seriesWithEnough": 20, "threshold": 6, "median": 6.0},
       "example": {"matchLabel": "Team Alpha vs Team Bravo", "date": "2025-01-01", "tournament": "Synthetic Cup",
                   "teamScouted": "Team Bravo", "teamPreparing": "Team Alpha", "maps": MAPS, "lines": lines},
       "review": {"method": "Synthetic.", "rows": review,
                  "overall": {"testedLines": 5000, "series": 400, "shareSheet": 0.61, "shareLeague": 0.63,
                              "diff": -0.02, "ciLow": -0.03, "ciHigh": -0.01}}}
out = os.path.join(os.path.dirname(__file__), "..", "data", "fixtures", "sample.synthetic.json")
with open(out, "w") as f:
    json.dump(doc, f, indent=1)
print("wrote", os.path.normpath(out))
