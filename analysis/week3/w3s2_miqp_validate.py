"""Fresh seeds, four replications of the same seven capped W3S2 rival families.
The bids for this check are recorded before launching the dispatch jobs.
"""

import argparse
import json
import random
from unittest.mock import patch

import w3s2_miqp_eval as ev
from w3s2_capped import cap
from w3s2_fields import FAMILIES, _draw, _standings


def fresh(offset=0):
    records = []
    for j in range(offset, offset + 4 * len(FAMILIES)):
        family = FAMILIES[j % len(FAMILIES)]
        rng = random.Random(f"w3s2-miqp-510320726-{j}")
        teams = _draw(rng, family)
        rng.shuffle(teams)
        gaps, nearest = _standings(rng, teams, 2 + j % 3)
        records.append(
            {
                "id": f"fresh_{j + 1:03d}",
                "family": family,
                "teams": teams,
                "gaps": gaps,
                "nearest": nearest,
            }
        )
    chosen = cap(records)
    for r in chosen:
        assert all(sum(s[1] for s in t) == 1500 for t in r["teams"])
        assert all(0 <= s[3] <= s[1] - s[2] for t in r["teams"] for s in t)
    assert len({json.dumps(f["teams"]) for f in chosen}) == len(chosen)
    assert not any(
        f["teams"] == ex["teams"] for ex in ev.BY_ID.values() for f in chosen
    )
    return dict(enumerate(chosen, 1 + offset))


def freeze(path, data):
    if path.exists():
        assert json.loads(path.read_text()) == data
    else:
        path.write_text(json.dumps(data, indent=1))


def validate(names, n, seconds, tiebreak=False):
    checks = fresh(28 if tiebreak else 0)
    tag = "tiebreak" if tiebreak else "validation"
    bids = ev.plans(names)
    bids = {"original": bids["base"], **{k: v for k, v in bids.items() if k != "base"}}
    if tiebreak:
        initial = json.loads((ev.ROOT / "validation_bids.json").read_text())
        assert all(initial[k] == v for k, v in bids.items())
        assert not any(
            x["teams"] == y["teams"] for x in fresh().values() for y in checks.values()
        )
    freeze(ev.ROOT / f"{tag}_fields.json", list(checks.values()))
    freeze(ev.ROOT / f"{tag}_bids.json", bids)
    with patch.multiple(ev, BY_ID=checks, CASES=ev.ROOT / "fresh_cases"):
        ev.run(bids, list(checks), n, seconds)
        summaries = []
        rows = []
        for name, t in bids.items():
            group = []
            missing = []
            for i in checks:
                r, status = ev.cached(name, t, i)
                base, bs = ev.cached("original", ev.OURS, i)
                if status != "ok" or bs != "ok":
                    print(name, i, status, bs)
                    missing.append(i)
                else:
                    group.append(ev.compare(name, i, t, r, base))
            rows.extend(group)
            s = ev.totals(name, group, missing)
            summaries.append(s)
            print(
                name,
                {
                    k: s.get(k)
                    for k in [
                        "n",
                        "overall_wins",
                        "round_wins",
                        "full",
                        "avg_mw",
                        "min_mw",
                        "severe",
                        "mean_delta_m",
                        "loss_ids",
                    ]
                },
            )
        assert not any(s["unresolved"] for s in summaries), "Resume incomplete check"
        ev.write_csv(ev.ROOT / f"{tag}_summary.csv", summaries)
        ev.write_csv(ev.ROOT / f"{tag}_details.csv", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bids", nargs="+", required=True)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--seconds", type=int, default=550)
    parser.add_argument("--tiebreak", action="store_true")
    a = parser.parse_args()
    validate(a.bids, a.workers, a.seconds, a.tiebreak)
