"""Pilot storage relocation diagnostic. All controls bypass endogenous allocation."""

import csv
import hashlib
import json

import numpy as np
from w3s2_campaign import OUT, WEIGHT, Study, dispatch_day

PILOT = OUT / "pilot"
ROOT = OUT / "placement"
SIDES = ("west", "coast")
WINDOW = np.arange(107, 112)


def read_pair(f, site):
    pair = []
    sha = hashlib.sha256(json.dumps(f, sort_keys=True).encode()).hexdigest()
    for side in SIDES:
        file = PILOT / f"placement_{site}_{side}__{f['id']}.json"
        r = json.loads(file.read_text())
        assert r["field_sha"] == sha and r["hours"] == 120
        pair.append(r)
    west, coast = [r["team"] for r in pair]
    assert west[0] == coast[0] and [x[:3] for x in west] == [x[:3] for x in coast]
    assert [x[3] for x in west] == [375, 375, 0] and [x[3] for x in coast] == [375, 0, 375]
    return pair


def fixed(f, site, pair, ratio):
    studies = [Study([r["team"]] + f["teams"], strict=True) for r in pair]
    s = studies[0]
    assert np.array_equal(np.sort(np.argsort(s.z.reserve)[:5]), WINDOW)
    # Set fractions once, identically for both variants. No post-hoc
    # tolerances on these exogenous fractions, and no site reallocation.
    a = np.where((s.owner == 0) | (s.net == 0), 1.0, ratio)
    days = [{}, {}]
    for k in (4, 3, 2, 1, 0):
        for j, study in enumerate(studies):
            days[j][k] = dispatch_day(study, a, k)
    rows = {}
    for side, study, data in zip(SIDES, studies, days):
        price = np.vstack([data[k][0] for k in range(5)])
        power = np.vstack([data[k][1] for k in range(5)])
        q = np.tile(a * study.net, (120, 1))
        q[:, study.new] -= power
        assert q.min() >= -1e-5 and np.max(abs(power.reshape(5, 24, -1).sum(1))) <= 1e-5
        viol = max(v[3] for v in data.values())
        assert viol <= 1e-5
        rows[side] = dict(price=price.tolist(), q=q.clip(min=0).tolist(), max_viol=float(viol))
    result = dict(field=f["id"], site=site, ratio=ratio, alphas=s.nested(a), **rows)
    print(f["id"], site, ratio, a @ s.net, flush=True)
    return result


def path(site, f, ratio):
    tag = "" if ratio == 0.25 else "_light"
    return f"{site}_{f['id']}{tag}.json"


def compute(ratio=0.25):
    ROOT.mkdir(exist_ok=True)
    for f in json.loads((PILOT / "fields.json").read_text()):
        for site in ("east", "north"):
            pair = read_pair(f, site)
            data = fixed(f, site, pair, ratio)
            data["field_sha"] = pair[0]["field_sha"]
            data["teams"] = [r["team"] for r in pair]
            (ROOT / path(site, f, ratio)).write_text(json.dumps(data, allow_nan=False))


def difference(f, site, pair, ratio, breakdown):
    d = json.loads((ROOT / path(site, f, ratio)).read_text())
    assert d["field_sha"] == pair[0]["field_sha"] and d["teams"] == [r["team"] for r in pair]
    assert d["ratio"] == ratio and d["site"] == site
    firms = [pair[0]["team"]] + f["teams"]
    sites = [row for firm in firms for row in firm]
    owner = np.repeat(np.arange(len(firms)), list(map(len, firms)))
    net = np.array([c - g for _, c, g, p in sites])
    a = np.concatenate(d["alphas"])
    np.testing.assert_allclose(a, np.where((owner == 0) | (net == 0), 1.0, ratio))
    pw, qw, pc, qc = [np.array(d[j][k]) for j in SIDES for k in ("price", "q")]
    for q in (qw, qc):
        np.testing.assert_allclose(q.reshape(5, 24, -1).mean(1), np.tile(a * net, (5, 1)), atol=1e-6)
    w = WEIGHT[:, None]
    bill_w, bill_c = w * qw * pw, w * qc * pc
    timing, price = w * (qc - qw) * pw, w * qc * (pc - pw)
    change = bill_c - bill_w
    np.testing.assert_allclose(timing + price, change, atol=1e-5)
    tag = dict(field=f["id"], family=f["family"], anchor=sites[0][0], ratio=ratio)
    charge = ((qw[:, :3] > net[:3] + 1e-6) | (qc[:, :3] > net[:3] + 1e-6)).any(1)
    scarce = np.isin(np.arange(120), WINDOW)
    slices = {
        "all": np.ones(120, bool),
        "scarce": scarce,
        "charging": charge & ~scarce,
        "other": ~charge & ~scarce,
    }
    nearest = 1 + f["nearest"]
    assert f["gaps"][nearest - 1] == 0
    groups = {
        **{sites[i][0]: np.arange(len(sites)) == i for i in range(3)},
        "ours": owner == 0,
        "rivals": owner > 0,
        **{f"rival_{k}": owner == k for k in range(1, len(firms))},
    }
    for label, mask in groups.items():
        for phase, h in slices.items():
            ix = np.ix_(h, mask)
            breakdown.append(
                dict(
                    **tag,
                    group=label,
                    phase=phase,
                    n=sum(h),
                    west_usd=bill_w[ix].sum(),
                    coast_usd=bill_c[ix].sum(),
                    delta_usd=change[ix].sum(),
                    timing_usd=timing[ix].sum(),
                    price_usd=price[ix].sum(),
                )
            )
    own = change[:, :3].sum()
    other = change[:, owner == nearest].sum()
    result = dict(
        **tag,
        new_net_grid_mw=a @ net,
        nearest=f"rival_{nearest}",
        main_price_usd=price[:, 0].sum(),
        main_timing_usd=timing[:, 0].sum(),
        main_delta_usd=change[:, 0].sum(),
        delta_1048_usd=change[:, 1].sum(),
        delta_7080_usd=change[:, 2].sum(),
        us_delta_usd=own,
        nearest_delta_usd=other,
        us_margin_delta_usd=other - own,
        rivals_delta_usd=change[:, 3:].sum(),
        main_lmp_delta=WEIGHT @ (pc - pw)[:, 0] / WEIGHT.sum(),
        main_peak_west=pw[109, 0],
        main_peak_coast=pc[109, 0],
        charge_delta_usd=change[slices["charging"], :3].sum(),
        scarce_delta_usd=change[scarce, :3].sum(),
        other_delta_usd=change[slices["other"], :3].sum(),
    )
    for side, q, p, i in [("west", qw, pw, 1), ("coast", qc, pc, 2)]:
        extra = (q[:, i] - net[i]).clip(min=0)
        result[side + "_moved_charge_mwh"] = extra.sum()
        result[side + "_moved_charge_lmp"] = (WEIGHT * extra) @ p[:, i] / (WEIGHT @ extra)
        result[side + "_moved_scarce_discharge_mwh"] = (net[i] - q[scarce, i]).clip(min=0).sum()
    return result


def write_csv(name, rows):
    with (ROOT / name).open("w", newline="") as stream:
        out = csv.DictWriter(stream, fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)


def report():
    result, breakdown, pilot = [], [], []
    for f in json.loads((PILOT / "fields.json").read_text()):
        for site in ("east", "north"):
            pair = read_pair(f, site)
            assert not np.allclose(np.concatenate(pair[0]["alphas"]), np.concatenate(pair[1]["alphas"]))
            pilot.append(
                f"| {f['family']} | {pair[0]['team'][0][0]} | "
                + " | ".join(" / ".join(f"{v:g}" for v in np.round(r["site_awards"], 2)) for r in pair)
                + f" | {pair[0]['rank']} → {pair[1]['rank']} |"
            )
            for ratio in (0.25, 0.10):
                result.append(difference(f, site, pair, ratio, breakdown))
    write_csv("impact.csv", result)
    write_csv("decomposition.csv", breakdown)
    return result, pilot


def summarize(rows, pilot):
    def count(key, positive):
        return sum(r[key] * (1 if positive else -1) > 0 for r in rows)

    def num(r, key):
        return f"{r[key] / 1e6:+.2f}" if abs(r[key]) >= 5000 else "≈0"

    lines = [
        "# Moving 375 MW of storage from Far West to Coast",
        "",
        f"**Keep the Far West option.** At identical site awards the unchanged site's bill rises "
        f"in {count('main_delta_usd', True)} of {len(rows)} comparisons. Moving to Coast reduces our total bill "
        f"in {count('us_delta_usd', False)} and improves our margin against the zero-lead rival in "
        f"{count('us_margin_delta_usd', True)}. These comparisons reuse three pilot fields and describe "
        "sensitivity to the assumed awards. They cannot estimate a win rate.",
        "",
        "The unchanged site is 750 MW of load and 375 MW of storage at 8057 (East) or 2021 (North). "
        "Both 1048 (Far West) and 7080 (Coast) have 375 MW of load. We move the other 375 MW of storage "
        "between them. Total requested load stays at 1,500 MW with 750 MW of storage and no generation.",
        "",
        "## Pilot with allocation enabled",
        "",
        "Each cell reports awarded MW at the unchanged site / 1048 / 7080. In the low-price field the "
        "total is unchanged but the sites differ. None of the six comparisons preserves all awards.",
        "",
        "| Field | Unchanged site | Far West | Coast | Rank change |",
        "|---|---:|---:|---:|---:|",
        *pilot,
        "",
        "## Matched dispatch controls",
        "",
        "Fix our three fractions at 100%. Give every grid-dependent rival site 25% or 10% of its request "
        "and every self-powered site 100%. Keep rival bids and all fractions identical within each pair. "
        "Use strict site discharge caps and optimize all storage jointly for each of five days. "
        "Both controls are feasible but bypass the allocation process.",
        "",
        "Values are Coast minus Far West in millions of ten-year present-value dollars. Positive bill "
        "changes cost more. The margin gain equals the closest rival's bill change minus ours. "
        "The main price effect applies the change in LMP to Coast-case purchases. The remaining timing effect "
        "values purchase changes at the Far West-case LMP. The two add up to the unchanged site's bill change.",
        "",
        "| Field | Site | Rival % | Main price | Main timing | 1048 bill | 7080 bill | Our bill | All rivals | Closest | Margin gain |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    regular = sorted(rows, key=lambda r: (-r["ratio"], r["field"], -int(r["anchor"])))
    keys = (
        "main_price_usd",
        "main_timing_usd",
        "delta_1048_usd",
        "delta_7080_usd",
        "us_delta_usd",
        "rivals_delta_usd",
        "nearest_delta_usd",
        "us_margin_delta_usd",
    )
    for r in regular:
        lines.append(
            f"| {r['family']} | {r['anchor']} | {r['ratio']:.0%} | "
            + " | ".join(num(r, k) for k in keys)
            + " |"
        )
    better = [r for r in regular if r["us_delta_usd"] < 0]
    if better and all(r["main_delta_usd"] > 0 and r["delta_1048_usd"] > 0 for r in better):
        lines.extend(
            [
                "",
                "In every case where moving to Coast saves money, the savings come from 7080. "
                "Costs rise at the unchanged site and 1048.",
            ]
        )
    cheap = sum(r["coast_moved_charge_lmp"] < r["west_moved_charge_lmp"] for r in rows)
    lines.extend(
        [
            "",
            "## Charging and scarce hours",
            "",
            f"The moved battery charges at a lower weighted LMP at the Coast site in {cheap} of {len(rows)} pairs. "
            f"Our three-site bill during periods 107–111 rises in {count('scarce_delta_usd', True)} of {len(rows)}. "
            "These five hours have the least system headroom. Each receives only "
            f"{WEIGHT[109]:.2f} weighted hours versus {WEIGHT[:96].min():.0f}–{WEIGHT[:96].max():.0f} "
            "per hour on the four other days.",
            "",
            "Arrows show Far West to Coast. LMPs are dollars per MWh. Discharge is the moved battery's physical MWh "
            "during 107–111. Bill changes cover all three sites in millions of dollars. The charging column covers "
            "non-scarce hours when any of our batteries charges in either case. The last three columns sum to our total bill change.",
            "",
            "| Field | Site | Rival % | Charge LMP | Discharge MWh | Main LMP at 109 | Charging | Scarce | Other |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for r in regular:
        lines.append(
            f"| {r['family']} | {r['anchor']} | {r['ratio']:.0%} | "
            f"{r['west_moved_charge_lmp']:.2f} → {r['coast_moved_charge_lmp']:.2f} | "
            f"{r['west_moved_scarce_discharge_mwh']:.0f} → {r['coast_moved_scarce_discharge_mwh']:.0f} | "
            f"{r['main_peak_west']:.2f} → {r['main_peak_coast']:.2f} | "
            + " | ".join(num(r, k) for k in ("charge_delta_usd", "scarce_delta_usd", "other_delta_usd"))
            + " |"
        )
    lines.extend(
        [
            "",
            "The exact dispatch and dual prices can vary across equally optimal solutions. "
            "Rival numbers in the [decomposition](decomposition.csv) follow each field's one-based "
            "input order. The [pair summary](impact.csv) identifies the closest rival. The JSON files "
            "retain both hourly settlement price and purchased MW by site. To regenerate, run "
            "`.venv/bin/python analysis/week3/w3s2_placement.py` after the pilot.",
            "",
        ]
    )
    (ROOT / "README.md").write_text("\n".join(lines))


if __name__ == "__main__":
    for ratio in (0.25, 0.10):
        compute(ratio)
    summarize(*report())
