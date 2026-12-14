"""Reconcile every solved finalist and extract cuts, contingencies and paired results.

Use after w3s2_campaign.py and w3s2_results.py. Runs no optimization.
"""

import argparse
import json
from collections import defaultdict

import numpy as np
from w3s2_grid import OUT, WEIGHT
from w3s2_results import ranking, read_case, write_csv


def verify(r):
    """Recover storage and settlement from our site's hourly purchases only."""
    assert r["hours"] == 120 and r["options"]["verify_raw"]
    assert r["max_viol"] <= 1e-5 and r["tie_gap"] < 1e-6
    prices = np.array(r["price"])
    assert prices.shape == (120, len(r["team"])) and np.all((0 <= prices) & (prices <= 5000))
    q = np.array(r["purchases"])
    assert q.shape == prices.shape and np.min(q) >= 0
    # Inferring battery output from purchases requires no discharge beyond S2 load.
    # A repeat bus is safe if even maximum battery power fits the new net load.
    assert all(b not in {"5358", "6292", "6197"} or p <= c - g for b, c, g, p in r["team"])
    assert all(site[2] == 0 and site[3] > 0 for site in r["team"])
    c, _, p = np.array([s[1:] for s in r["team"]]).T
    a = np.array(r["alphas"][0])
    raw = np.array(r["raw_alphas"][0])
    scale = r["margin_factor"]
    expected = np.where(raw >= 1 - 1e-5, 1.0, 0.9999 * raw) if scale == 0.9999 else scale * raw
    assert np.allclose(expected, a, atol=1e-10, rtol=0)
    assert bool(np.all(a == 1)) == r["full"]
    assert np.max(abs(a * c - r["site_awards"])) < 1e-6
    assert abs(sum(a * c) - r["award"]) < 1e-6 and abs(sum(a * p) - r["battery"]) < 1e-6
    net = q - a * c
    assert np.max(abs(net) - a * p) < 1e-5
    traj = np.cumsum(net.reshape(5, 24, -1), axis=1)
    assert np.max(abs(traj[:, -1, :])) < 1e-5
    assert np.max(abs(traj) - 2 * a * p) < 1e-5
    assert np.max(abs(traj[:, :-1] - np.array(r["soc"]))) < 1e-5
    bills = WEIGHT @ (q * prices)
    delta = abs(bills.sum() - r["bill"])
    # Saved hourly prices and purchases were rounded to 8 decimal places.
    assert delta < 2.0
    recomputed = r["award"] * (WEIGHT.sum() * 1000 - 25e6) - r["battery"] * 1.4e6 - r["bill"]
    assert abs(recomputed - r["score"]) < 0.01
    rank = ranking(r["scores"], r["gaps"])
    assert rank["win"] == r["first"] and rank["severe"] == r["severe"] and rank["rank_best"] == r["rank"]
    return delta, rank


def review(group):
    folder = OUT / group
    fields = json.loads((folder / "fields.json").read_text())
    bids = json.loads((folder / "bids.json").read_text())
    rows = []
    cuts = []
    errors = []
    for f in fields:
        for bid, sites in bids.items():
            r, status = read_case(folder, bid, sites, f)
            if not r:
                errors.append((f["id"], bid, status))
                continue
            delta, rank = verify(r)
            i = rank["leader_rival"]
            rival = f["teams"][i - 1]
            entry = dict(
                field=f["id"],
                family=f["family"],
                bid=bid,
                won=r["first"],
                severe=r["severe"],
                J=r["first"] - 2 * r["severe"],
                rank=r["rank"],
                margin=r["margin"],
                rival=i,
                rival_generator=sum(t[2] for t in rival),
                rival_power=sum(t[3] for t in rival),
                rival_award=r["awards"][i],
                rival_score=r["scores"][i],
                prior_gap=f["gaps"][i - 1],
                full=int(r["full"]),
                award=r["award"],
                cut=1500 - r["award"],
                score=r["score"],
                bill=r["bill"],
                bill_error=delta,
                tie_gap=r["tie_gap"],
                max_viol=r["max_viol"],
                scale=r["margin_factor"],
                active=" ".join(map(str, r["active"])),
                forced_gap=r.get("forced_gap", r.get("force_error", "")),
                closest_raw_to_snap=min(abs(1 - 1e-5 - x) for x in r["raw_alphas"][0]),
            )
            rows.append(entry)
            if not r["full"]:
                for (b, c, g, p), x, raw, adj in zip(
                    sites, r["site_awards"], r["raw_alphas"][0], r["alphas"][0], strict=True
                ):
                    if adj < 1:
                        cuts.append(
                            {
                                **entry,
                                "bus": b,
                                "requested": c,
                                "site_award": x,
                                "raw_fraction": raw,
                                "awarded_fraction": adj,
                            }
                        )
    if not rows:
        raise ValueError("No resolved cases")
    write_csv(folder / "review.csv", rows)
    if cuts:
        write_csv(folder / "cuts.csv", cuts)
    groups = defaultdict(list)
    for row in rows:
        groups[row["family"], row["bid"]].append(row)
    stats = []
    for (family, bid), cases in sorted(groups.items()):
        stats.append(
            dict(
                family=family,
                bid=bid,
                solved=len(cases),
                **{k: sum(x[k] for x in cases) for k in ["full", "won", "severe", "J"]},
                max_cut=max(x["cut"] for x in cases),
            )
        )
    write_csv(folder / "families.csv", stats)
    print(
        group,
        "reconciled",
        len(rows),
        "errors",
        len(errors),
        "max bill error",
        max(x["bill_error"] for x in rows),
        "max flow excess",
        max(x["max_viol"] for x in rows),
        "active days",
        set(x["active"] for x in rows),
        "scale",
        set(x["scale"] for x in rows),
    )
    if errors:
        print(errors[:10])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("groups", nargs="+")
    for group in cli.parse_args().groups:
        review(group)
