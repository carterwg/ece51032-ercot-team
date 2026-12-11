"""Trade-off table across all finalists (exact full-evaluator rows in results.csv)."""
import csv
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = {"hedge-5358-0": "A", "anchor-5358-750": "B", "anchor-6003-500": "C", "single-6161": "D",
         "anchor-5358-750-7422": "E", "miqp-robust-4430de": "F", "W2S1": "W"}
best = {}
for r in csv.DictReader((HERE / "results.csv").open()):
    if r["candidate_id"] not in NAMES or r["field_id"].endswith("-gfull"):
        continue
    k = (NAMES[r["candidate_id"]], r["field_id"])
    if k not in best or best[k]["status"] != "ok":
        best[k] = r


def stats(key, fields=None):
    rows = [r for (c, f), r in best.items() if c == key and (fields is None or f in fields)]
    ok = [r for r in rows if r["status"] == "ok"]
    if not ok:
        return None
    aw = [float(r["our_award_mw"]) for r in ok]
    sc = [float(r["our_score"]) / 1e9 for r in ok]
    full = [r for r in ok if float(r["our_award_mw"]) >= 1499.9]
    ranks = [int(r["our_rank"]) for r in ok]
    return dict(n=len(rows), res=len(ok), full=len(full), cuts=len(ok) - len(full), worst=min(aw),
                score=st.mean(sc), worst_score=min(sc),
                bill=st.mean(float(r["our_energy_cost"]) / 1e6 for r in full) if full else float("nan"),
                first=ranks.count(1), rank=st.mean(ranks),
                gap=st.mean(float(r["score_gap_to_top"]) / 1e6 for r in ok))


def table(title, fields=None, keys="ABFWCDE"):
    print(f"\n### {title}\n")
    print("| bid | resolved | full | cuts | worst MW | mean score $B | worst score $B | mean bill $M (full) | 1st places | mean rank | mean gap to top $M |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for k in keys:
        s = stats(k, fields)
        if s:
            print(f"| {k} | {s['res']}/{s['n']} | {s['full']} | {s['cuts']} | {s['worst']:.0f} | {s['score']:.3f} | "
                  f"{s['worst_score']:.3f} | {s['bill']:.1f} | {s['first']} | {s['rank']:.2f} | {s['gap']:.1f} |")


table("All resolved exact fields per bid (each bid's own coverage)")
common = None
for k in "ABFW":
    fs = {f for (c, f), r in best.items() if c == k and r["status"] == "ok"}
    common = fs if common is None else common & fs
table(f"Paired: the {len(common)} fields resolved for all of A, B, F, W", common, "ABFW")
