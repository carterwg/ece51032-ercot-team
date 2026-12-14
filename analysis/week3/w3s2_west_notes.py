"""Compact evidence for the W3S2 West study. Run after w3s2_west_report.py."""

from w3s2_grid import read
from w3s2_west import LOC

rows = read(LOC / "summary.csv")
s = {int(r["mw"]): r for r in rows if r["profile"] == "spread"}
curves = {int(r["mw"]): r for r in rows if r["profile"] == "single"}
peak = read(LOC / "peak_lmps.csv")
dry = {
    r["profile"]: float(r["peak_limit"])
    for r in read(LOC / "static_capacity.csv")
    if r["fixed_team"] == "1500"
}
wet = {
    (r["profile"], r["power_per_load"]): float(r["limit"])
    for r in read(LOC / "storage_capacity.csv")
}


def money(r, k):
    return f"{float(r[k]):.2f}"


def span(r, mn, mx):
    return money(r, mn) + "–" + money(r, mx)


def results(group):
    lines = [
        "| Requested MW | Awarded MW, min–max | Full | Mean LMP | Bus LMP range | Peak LMP range | 1041 mean LMP |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for q, r in group.items():
        full = r["full"] + "/" + r["n"] if q else "—"
        a = (
            span(r, "awarded_min", "awarded_max")
            if float(r["awarded_min"]) < q - 1e-5
            else str(q)
        )
        lines.append(
            f"| {q} | {a} | {full} | {money(r, 'mean_lmp')} | {span(r, 'min_lmp', 'max_lmp')} | {span(r, 'min_peak', 'max_peak')} | {money(r, 'mean_1041')} |"
        )
    return lines


all_full = max(q for q, r in s.items() if q and r["full"] == r["n"])
first_cut = min(q for q, r in s.items() if q and r["full"] != r["n"])
page = [
    "# W3S2 · How much cheap power is available around 3038?",
    "",
    f"**Use about $21/MWh to evaluate an ordinary 75 MW rival bid.** The discount disappeared before most of the physical capacity was used. At 75 MW the seven-bus average was ${money(s[75], 'mean_lmp')}/MWh, with all 14 rival requests fully served. The baseline was ${money(s[0], 'mean_lmp')}/MWh. The 75 MW request is additional demand across the group, including any of our own new sites there.",
    "",
    "## Rival bids split equally among the seven buses",
    "",
    "These tests cover 3022, 3038, 3080, 3085, 3086, 3087 and 3128. Bus 3056 has its own export constraint. The seven buses contain 7.411 MW of W3S1 demand, already included. All LMPs are settlement prices in $/MWh. The mean weights the 120 periods using the game rules, then weights buses and scenarios equally. The bus range spans individual weighted averages over all seven buses and all scenarios. The peak range spans individual prices at period 109. Full counts refer to the rival’s new West block.",
    "",
    *results(s),
    "",
    f"At {all_full} MW, the rival received the entire block in every scenario. At {first_cut} MW, the next tested size, it received the entire block in {s[first_cut]['full']}/14 scenarios. This is a sample result under competition. Allocation can curtail a site to serve demand elsewhere before its local lines hit a physical limit.",
    "",
    f"The 3038–3037 line hit its export limit with a nonzero shadow price in {float(s[0]['export_share']):.1%} of the weighted baseline periods and {float(s[75]['export_share']):.1%} at 75 MW. Additional local demand consumes cheap generation that would otherwise be unable to leave the area. Larger imports can eventually hit other limits.",
    "",
    f"At a 250 MW request, the 3015–3128 line limited imports in all 120 hours of {s[250]['persistent_import_cases']} scenarios. In those cases bus averages were ${span(s[250], 'persistent_min', 'persistent_max')}/MWh. The rival actually received {span(s[250], 'awarded_min', 'awarded_max')} MW across the full set of scenarios.",
    "",
    f"At 75 MW in West, 1041 moved from ${money(s[0], 'mean_1041')} to ${money(s[75], 'mean_1041')}/MWh and 2091 moved from ${money(s[0], 'mean_2091')} to ${money(s[75], 'mean_2091')}/MWh. These changes include the effects of moving a rival from its original sites and reassigning capacity across all teams.",
    "",
    "## Rival bids concentrated at 3038",
    "",
    "Seven matched backgrounds, one from each rival family. The ranges still cover the seven buses, including those without new bids. The single-site results are sensitive to which bus is chosen.",
    "",
    *results(curves),
    "",
    "## Controlled peak-hour test",
    "",
    "These tests fix W3S1 and all nine of our sites at 1,500 MW and exclude other new requests outside the seven buses. All batteries are idle for this price test. The 3015–3128 line limits imports at 166.12 MW with an even split. At 400.96 MW, the 3038–3037 line reaches its reverse limit. Concentrating all demand at 3038 gives a first price jump at 192.11 MW. Concentrating it at 3080 instead hits its own feeder near 49.62 MW.",
    "",
    "| New load, MW | Peak LMP range across seven buses, $/MWh |",
    "|---:|---:|",
    *[
        f"| {r['mw']} | {span(r, 'min', 'max')} |"
        for r in peak
        if float(r["mw"]) in (0, 166, 166.13, 200, 300, 400, 401, 410)
    ],
    "",
    "## Physical hosting limits",
    "",
    "These are additional MW with our full nine-site plan fixed and no other new load outside the study area. Each column was checked across all 120 periods. The first column disables all storage. The remaining columns enable W3S1 and our batteries, with the specified battery power per MW of new West demand. Each row is an alternative, so individual limits cannot be added.",
    "",
    "| Placement | Idle | 0% | 75% | 100% |",
    "|---|---:|---:|---:|---:|",
    *[
        f"| { {'equal': 'Equal shares', 'free': 'Optimized shares', 'core': 'Equal on 3038, 3085, 3022 and 3128'}.get(k, k) } | {v:.2f} | {wet[k, '0']:.2f} | {wet[k, '0.75']:.2f} | {wet[k, '1']:.2f} |"
        for k, v in dry.items()
    ],
    "",
    "## Assumptions and checks",
    "",
    "These are modeled outcomes. For each background I moved fully awarded 1:1 battery sites from one rival outside West to the test buses, starting with the largest donor sites. The rival’s total requested MW and storage stayed fixed. All nine rivals had batteries capped at site grid demand. I kept our original nine-site request unchanged, including 75 MW at 1041. I recalculated all awards, including ours, then reran centralized dispatch. The model can allocate less than requested. The independent physical limits above assume our plan receives all 1,500 MW.",
    "",
    "Each zero-shift run reproduced the stored LMPs. Checks included allocation optimality tolerance, line limits, battery state of charge, settlement, daily energy balance and the awarded MW at the seven buses. The price ranges describe the scenarios tested. Different placements and battery ratios can produce different awards and prices.",
    "",
    "[Results by size](summary.csv) · [All scenarios](comparison_cases.csv) · [Peak prices](peak_lmps.csv) · [Line limits](peak_crossings.csv) · [Idle capacity](static_capacity.csv) · [Active storage](storage_capacity.csv)",
    "",
    "[Rival study](../../../analysis/week3/w3s2_west.py) · [Capacity tests](../../../analysis/week3/w3s2_west_capacity.py) · [Checks](../../../analysis/week3/w3s2_west_report.py)",
]
(LOC / "README.md").write_text("\n".join(page) + "\n")
