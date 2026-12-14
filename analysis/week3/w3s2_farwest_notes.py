"""Write the 1041 study note using reconciled results. Run after w3s2_farwest_report.py."""

from w3s2_farwest import OTHER, OUT
from w3s2_grid import read


def numeric(row):
    out = {}
    for k, v in row.items():
        if k in ("profile", "field", "family"):
            out[k] = v
        else:
            out[k] = float(v) if v else None
    return out


rows = [numeric(r) for r in read(OUT / "summary.csv")]


def table(label):
    return {
        r["mw"]: r
        for r in rows
        if r["profile"] == label and r["power"] == 55.75 and r["ratio"] == 1
    }


direct = table("direct")
near = table("near")
ref = direct[0]


def prices(g):
    out = [
        "| Rival request | Rival award | 1041 mean LMP | LMP range | Our mean MW | Our worst MW | Full 75 MW | Full & ≤$15/MWh | Team first |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for q, r in g.items():
        out.append(
            f"| {q:g} | {r['rival_awarded']:.2f} | {r['lmp']:.2f} | {r['min_lmp']:.2f}–{r['max_lmp']:.2f} | {r['site_mw']:.2f} | {r['min_site']:.2f} | {r['full']:.0f}/{r['n']:.0f} | {r['full_le_15']:.0f}/{r['n']:.0f} | {r['wins']:.0f}/{r['n']:.0f} |"
        )
    return out


base = direct[75]
protect = [r for r in rows if r["profile"] == "direct" and r["mw"] in (0, 35, 75)]
s = next(r for r in protect if r["power"] == 76 and r["mw"] == 75)
neighbors_protected = next(
    r for r in rows if r["profile"] == "near" and r["power"] == 76 and r["mw"] == 75
)
peak = read(OUT / "physical_peak_events.csv")
limits = read(OUT / "physical_capacity.csv")
first = {
    k: next(q for q, r in g.items() if r["new_cuts"])
    for k, g in (("direct", direct), ("near", near))
}
price15 = {
    k: next(q for q, r in g.items() if r["lmp"] >= 15)
    for k, g in (("direct", direct), ("near", near))
}
page = [
    "# W3S2 · Rival demand at 1041",
    "",
    f"**Local competition puts both the discount and our allocation at risk.** The original plan requested 75 MW at 1041 with 55.75 MW of four-hour storage. Before adding any local rival, the LMP averaged ${ref['lmp']:.2f}/MWh. We received all 75 MW in {ref['full']:.0f} of 14 scenarios. The other two already had cuts.",
    "",
    f"The first new cuts among the 12 initially full awards occurred at {first['direct']:g} MW directly and {first['near']:g} MW spread across neighboring buses. The mean LMP first reached $15/MWh at {price15['direct']:g} MW directly and {price15['near']:g} MW nearby. These are tested sizes. Some individual cases lost the discount sooner.",
    "",
    f"With 75 MW of direct competition, changing only our battery from 55.75 MW to 76 MW increased our average award from {base['site_mw']:.2f} to {s['site_mw']:.2f} MW. The price rose from ${base['lmp']:.2f} to ${s['lmp']:.2f}/MWh as more load was served.",
    "",
    "## A rival bidding at 1041",
    "",
    "All MW in the first two columns are additional rival demand. The 75 MW baseline request remains in place. LMPs are $/MWh, weighted across all 120 representative periods. The range gives the lowest and highest scenario averages. A bus can still have an LMP when our load is cut. The full-and-cheap column counts scenarios meeting both conditions.",
    "",
    *prices(direct),
    "",
    "## A rival spreading its demand around 1041",
    "",
    "Each request is split equally among "
    + ", ".join(OTHER[:-1])
    + " and "
    + OTHER[-1]
    + ". The rival places nothing directly at 1041. These buses share the 1025–1020 export constraint with 1041.",
    "",
    *prices({0: ref, **near}),
    "",
    "## Location matters",
    "",
    "For the first seven backgrounds, one per rival family, I also concentrated the rival at individual neighbors. The baseline 1041 award was full in six of these seven backgrounds.",
]
for b in ("1061", "1025"):
    page += ["", f"### Rival at {b}", "", *prices(table(b))]
page += [
    "",
    "## Battery sensitivity",
    "",
    "Only this comparison changes our storage at 1041 or the ratio at the rival’s local block. The original layout has 1,495 MW of storage across the nine sites. An increase from 55.75 to 76 MW at 1041 costs an extra $28.35M if fully awarded. All ratings correspond to four hours of storage. The 75% rival comparison reduces the rival’s total battery power by 18.75 MW.",
    "",
    "| Rival request | Rival battery ratio | Our battery MW | Our mean MW | Full 75 MW | Full team | Mean LMP | Mean paid rate | Team first | Δ score ($M) |",
    "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
]
for r in sorted(protect, key=lambda r: (r["mw"], r["ratio"], r["power"])):
    delta = r["score_m"] - direct[r["mw"]]["score_m"]
    page.append(
        f"| {r['mw']:g} | {r['ratio']:.0%} | {r['power']:g} | {r['site_mw']:.2f} | {r['full']:.0f}/14 | {r['team_full']:.0f}/14 | {r['lmp']:.2f} | {r['paid']:.2f} | {r['wins']:.0f}/14 | {delta:+.2f} |"
    )
page += [
    "",
    "Each score difference uses the original 55.75 MW battery and the same rival MW with a 1:1 battery as the reference. Paid rates are based on purchases after dispatch at 1041, averaged across cases with purchases. Full team means all 1,500 MW awarded. First place assumes zero lead over the nearest competitor.",
    "",
    f"When the same 75 MW rival block was split across neighbors, our 76 MW battery delivered {neighbors_protected['full']:.0f}/14 full site awards at a mean LMP of ${neighbors_protected['lmp']:.2f}/MWh. With 55.75 MW of storage we earned {near[75]['full']:.0f}/14 full awards. No simulated frequency guarantees a result against unknown bids.",
    "",
    "## Peak-hour mechanism and physical limits",
    "",
    f"The 1025–1020 line limited exports during {ref['export_share']:.1%} of weighted periods in the baseline competitive simulations. More local demand uses generation that would otherwise be trapped behind that limit. As the export constraint eases, so does the price discount. At heavier demand, import constraints can raise prices further. An allocation cut may leave the observed LMP low because some demand was removed.",
    "",
    "The following controlled test keeps W3S1 and our entire request connected and excludes other new bidders outside the test. It isolates period 109 with all batteries idle. At the quantities shown, 1041’s price jumps from $14.17 to $25.68/MWh. Physical limits are additional load beyond our own 75 MW, with feasibility checked for the full 120 periods.",
    "",
    "| Rival location | First peak price jump (MW) | Physical limit, idle (MW) | Physical limit, 1:1 storage (MW) |",
    "|---|---:|---:|---:|",
]
for r in limits:
    p = next(x for x in peak if x["profile"] == r["profile"])
    page.append(
        f"| {r['profile']} | {float(p['extra_mw']):.2f} | {float(r['idle_all']):.2f} | {float(r['active_1']):.2f} |"
    )
page += [
    "",
    "## Assumptions and checks",
    "",
    "The same nine-site request, W3S1 carryover and 14 modeled fields as the West study were used. There were no rival W3S2 bids on these 15 buses in the baseline. Each test moved a block of one rival’s initially fully served 1:1 load from outside both West and Far West. All teams' awards and storage dispatch were recalculated. Results depend on the assumed bids, including where demand was removed. These scenarios are sensitivity tests and do not estimate the probability of actual rival bids.",
    "",
    "Checks cover the matched starting prices and awards, battery state of charge, settlement, tie-break precision, line flows and separate accounting for our site and any rival at the same bus.",
    "",
    "[All summaries](summary.csv) · [Scenario pairs](paired.csv) · [Peak price events](physical_peak_events.csv) · [Physical limits](physical_capacity.csv) · [Idle price tests](physical_idle_lmp.csv)",
    "",
    "[Rival study](../../../analysis/week3/w3s2_farwest.py) · [Physical study](../../../analysis/week3/w3s2_farwest_capacity.py) · [Checks](../../../analysis/week3/w3s2_farwest_report.py)",
    "",
    "From the team root, use the project Python with `PYTHONPATH=analysis/week3:ercot-connection-game`. Run `w3s2_farwest.py` with each of `main`, `other`, `defense`, and `nearby`, then run `w3s2_farwest_capacity.py`, `w3s2_farwest_report.py`, and `w3s2_farwest_notes.py`. The scripts are in `analysis/week3`.",
]
(OUT / "README.md").write_text("\n".join(page) + "\n")
