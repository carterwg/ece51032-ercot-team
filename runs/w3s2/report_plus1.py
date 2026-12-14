"""Build a compact readout of the +1 MW test. Runs no dispatch."""

from compare_plus1 import A, B, OUT, load, paired, read_case, verify, write_csv
from statistics import fmean, median
from collections import Counter


def controls():
    result = []
    for f in load("plus1_controls", "fields") + load("plus1_worst", "fields"):
        diag = "plus1_worst" if f["id"] in ("holdout_048", "holdout_078") else "plus1_controls"
        dev = f["id"].startswith("dev_")
        entries = [
            ("plus1_dev" if dev else "holdout", A),
            ("plus1_dev" if dev else "plus1", B),
            (diag, "proportional_1508"),
            (diag, "equal_extra_1520"),
        ]
        row = {"field": f["id"]}
        for group, bid in entries:
            t = load(group, "bids")[bid]
            r, status = read_case(OUT / group, bid, t, f)
            assert status == "ok", (group, bid, f["id"], status)
            verify(r)
            row[bid + "_award"] = r["award"]
            row[bid + "_rank"] = r["rank"]
            row[bid + "_7080"] = r["site_awards"][3]
        result.append(row)
    write_csv(OUT / "plus1_controls" / "comparison.csv", result)
    return result


def table(label, rs):
    lines = [
        f"## {label}",
        "",
        "| Storage | Outright first | Fourth or worse | Full awards | Mean award | Lowest award | Wins minus twice severe losses |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for key in ["1520", "1508"]:

        def get(name):
            return [r[name + "_" + key] for r in rs]

        lines.append(
            f"| {int(key):,} MW | {sum(get('first'))} | {sum(get('severe'))} | {sum(get('full'))} | {fmean(get('award')):,.2f} MW | {min(get('award')):,.2f} MW | {sum(get('points'))} |"
        )
    return lines


def report():
    rs = paired("holdout", "plus1")
    dev = paired("plus1_dev", "plus1_dev")
    stress = paired("stress", "plus1_stress")
    demo = controls()
    full = [x for x in rs if x["full_1520"] and x["full_1508"]]
    changes = [x for x in rs if x["rank_change"]]
    cuts = Counter()
    for r in rs:
        a = load("holdout", A + "__" + r["scenario"])
        b = load("plus1", B + "__" + r["scenario"])
        for site, x, y in zip(a["team"], a["site_awards"], b["site_awards"], strict=True):
            if x - y > 1e-5:
                cuts[site[0]] += x - y
    lines = [
        "# W3S2 · One extra MW at each site",
        "",
        "We held the eight bus requests at 1,500 MW total, with no private generation. Both bids faced identical rivals, the same starting gaps and all 120 periods. The 105 cases reuse the comparison set from the original study. The ranking assumes zero prior lead over the closest rival. These are modeled outcomes.",
        "",
        "| Bus | Requested MW | Original storage MW | Proposed storage MW | Proposed MWh |",
        "|---|---:|---:|---:|---:|",
    ]
    for b, c, _, p in load("holdout", "bids")[A]:
        lines.append(f"| {b} | {c} | {p:.3f} | {c + 1} | {4 * (c + 1)} |")
    lines += ["| **Total** | **1,500** | **1,520** | **1,508** | **6,032** |", ""] + table(
        "105 paired scenarios", rs
    )
    lines += [
        "",
        f"Both designs received 1,500 MW in {len(full)} cases. The +1 design saved $16.8M of capital per full award. On those matched full awards its ten-year score changed by an average of {fmean(r['score_change'] for r in full) / 1e6:+.2f} million dollars including electricity. Across all cases the mean score change was {fmean(r['score_change'] for r in rs) / 1e6:+.2f} million dollars. Each case gets equal weight.",
        "",
        f"Rank was unchanged in {len(rs) - len(changes)} cases. Awarded MW at every site matched to within 0.00001 MW in {sum(r['same_sites'] for r in rs)}. The +1 design gained {sum(r['first_change'] == 1 for r in rs)} first places and lost {sum(r['first_change'] == -1 for r in rs)}. It retained the full award in {len(full)} of the {sum(r['full_1520'] for r in rs)} cases where the original bid received it.",
        "",
        "In cases 048 and 078, the +1 design lost the entire 675 MW request at 7080. The other seven sites kept their full awards. The original bid received all 1,500 MW and finished first in both cases.",
        "",
        f"At 7080, storage changes from 684 to 676 MW, removing 32 MWh of the 48 MWh reduction. Bus 7080 accounts for {100 * cuts['7080'] / sum(cuts.values()):.1f}% of gross reductions in awarded site MW across the 105 pairs, before any offsetting gains at other sites. The allocator considers multi-hour energy and network constraints, so P greater than load alone does not guarantee the same award.",
        "",
        "## Cases where cumulative rank changed",
        "",
        "| Case | Rival mix | Award with 1,520 MW | Award with 1,508 MW | Original rank | +1 rank |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for x in changes:
        lines.append(
            f"| {x['scenario']} | {x['family']} | {x['award_1520']:,.3f} | {x['award_1508']:,.3f} | {x['rank_1520']} | {x['rank_1508']} |"
        )
    lines += [
        "",
        "## Separating total storage and placement",
        "",
        "These diagnostic examples include the two cases from our earlier discussion and six selected cases where the rank changed, including two complete cuts at 7080. The cells show awarded MW and rank. Proportional storage keeps the same battery-to-load ratio at each bus. Equal extra storage adds the same MW per bus. None of these examples count as additional independent trials.",
        "",
        "| Case | 1,520 proportional | 1,508 with +1 per site | 1,508 proportional | 1,520 with +2.5 per site |",
        "|---|---:|---:|---:|---:|",
    ]
    for x in demo:
        lines.append(
            "| "
            + x["field"]
            + " | "
            + " | ".join(
                f"{x[k + '_award']:,.2f} / #{x[k + '_rank']}"
                for k in [A, B, "proportional_1508", "equal_extra_1520"]
            )
            + " |"
        )
    lines += [""] + table("20 additional stress tests including one control", stress)
    lines += [
        "",
        "These variants reuse one rival background and deliberately cause collisions. They are excluded from the 105-scenario decision.",
        "",
        "[All 105 matched cases](paired.csv) · [Site awards](paired_sites.csv) · [Starting standings](paired_standings.csv) · [Stress pairs](../plus1_stress/paired.csv) · [Original recommendation](../choices/lp_trim_1520/team07_week3_sub2.csv) · [Test CSV](../choices/plus1_1508/team07_week3_sub2.csv)",
    ]
    (OUT / "plus1" / "comparison.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    report()
