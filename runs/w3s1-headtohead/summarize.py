"""Summarize runs/w3s1-headtohead/results.csv into per-finalist tables (summary.md, summary.csv)."""

import collections
import csv
from pathlib import Path
import statistics
import sys

HERE = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]
import headtohead as h  # noqa: E402

FULL = 1499.9
rows = list(csv.DictReader((HERE / "results.csv").open()))
sets = h.field_sets()
set_of = {fid: name for name, items in sets.items() for fid, *_ in items}
name_key = {v[0]: k for k, v in h.FINALISTS.items()}

# Latest row per (candidate, field): ok beats anything; otherwise the last attempt.
best = {}
for r in rows:
    k = (r["candidate_id"], r["field_id"])
    if k not in best or best[k]["status"] != "ok":
        best[k] = r


def ftype(key, fid):
    s = set_of[fid]
    if s in ("L0", "L1"):
        return s
    if s.startswith("two-"):
        return "C2-two-rivals" if s in h.own_sets(key) else "C2-cross"
    return "C1-own" if s in h.own_sets(key) else "C1-cross"


TYPES = ("L0", "L1", "C1-own", "C2-two-rivals", "C1-cross")
out = []
lines = ["# W3S1 exact head-to-head (120 h, economic generation)\n"]
for key, (name, _, layout) in h.FINALISTS.items():
    lines.append(f"\n## {key}: {name}  ({', '.join(f'{b} x{m}' for b, m in layout)})\n")
    lines.append("| field type | full/resolved | unresolved | worst award MW | mean bill @full ($M) | ranks | 1st | mean gap to top ($M) | max gap ($M) |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for t in TYPES + ("ALL-own",):
        rs = [r for (c, fid), r in best.items() if c == name and fid in set_of
              and (ftype(key, fid) == t or (t == "ALL-own" and ftype(key, fid) != "C1-cross"))]
        if not rs:
            continue
        ok = [r for r in rs if r["status"] == "ok"]
        full = [r for r in ok if float(r["our_award_mw"]) >= FULL]
        ranks = collections.Counter(int(r["our_rank"]) for r in ok)
        gaps = [float(r["score_gap_to_top"]) / 1e6 for r in ok]
        rec = dict(finalist=key, candidate=name, type=t, n=len(rs), resolved=len(ok), full=len(full),
                   unresolved=len(rs) - len(ok),
                   worst_award=round(min((float(r["our_award_mw"]) for r in ok), default=float("nan")), 3),
                   mean_bill_full_musd=round(statistics.mean(float(r["our_energy_cost"]) for r in full) / 1e6, 2) if full else "",
                   ranks=" ".join(f"{k}:{v}" for k, v in sorted(ranks.items())), firsts=ranks.get(1, 0),
                   mean_gap_musd=round(statistics.mean(gaps), 2) if gaps else "",
                   max_gap_musd=round(max(gaps), 2) if gaps else "")
        out.append(rec)
        lines.append(f"| {t} | {rec['full']}/{rec['resolved']} | {rec['unresolved']} | {rec['worst_award']} | "
                     f"{rec['mean_bill_full_musd']} | {rec['ranks']} | {rec['firsts']} | {rec['mean_gap_musd']} | {rec['max_gap_musd']} |")
    bad = [(fid, r["status"], r["our_award_mw"][:9], r["our_rank"]) for (c, fid), r in sorted(best.items())
           if c == name and (r["status"] != "ok" or float(r["our_award_mw"]) < FULL)]
    if bad:
        lines.append("\nCuts / unresolved: " + "; ".join(f"{f} {s} {a} rank {k}" for f, s, a, k in bad))

# Paired comparison on fields every finalist resolved (score vs A).
lines.append("\n## Paired comparison vs A on commonly resolved fields\n")
lines.append("| finalist | common fields | mean score - A ($M) | wins vs A | mean bill - A ($M) |")
lines.append("|---|---|---|---|---|")
a_name = h.FINALISTS["A"][0]
for key, (name, _, _) in h.FINALISTS.items():
    if key == "A":
        continue
    common = [fid for (c, fid), r in best.items() if c == name and r["status"] == "ok"
              and best.get((a_name, fid), {}).get("status") == "ok"]
    if not common:
        continue
    d = [(float(best[(name, f)]["our_score"]) - float(best[(a_name, f)]["our_score"])) / 1e6 for f in common]
    b = [(float(best[(name, f)]["our_energy_cost"]) - float(best[(a_name, f)]["our_energy_cost"])) / 1e6 for f in common]
    lines.append(f"| {key} | {len(common)} | {statistics.mean(d):.2f} | {sum(x > 0 for x in d)} | {statistics.mean(b):.2f} |")

with (HERE / "summary.csv").open("w", newline="") as stream:
    w = csv.DictWriter(stream, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)
(HERE / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
