from __future__ import annotations

import csv
import hashlib
import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
BUS_SUMMARY = ROOT / "analysis" / "week2" / "public_results" / "new_installations_by_bus_w2s1.csv"
SCENARIO_RESULTS = (
    ROOT
    / "analysis"
    / "week2"
    / "results"
    / "submission2"
    / "single_site_186"
    / "scenario_awards_and_ranks.csv"
)
W2S2_CANDIDATE = (
    ROOT / "analysis" / "week2" / "results" / "submission2" / "candidates" / "1x1500_bus_6161.csv"
)
TEAM7_W2S1_UPLOAD_SHA256 = "7abeb4c591b5e1cd83faf8ed133388b29b0c705602712157cf3911b3c63bc7c2"
TEAM7_W2S1_BUSES = {"2011", "5015", "5179", "5358", "8155"}
TEAM7_ID = "team07"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def text(x: float, y: float, value: str, *, size: int = 16, fill: str = "#263238", weight: str = "normal") -> str:
    return (
        f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}">{html.escape(value)}</text>'
    )


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def make_bus_figure() -> dict[str, object]:
    records = read_csv(BUS_SUMMARY)
    if len(records) != 119:
        raise ValueError(f"Expected 119 W2S1 aggregate bus rows, found {len(records)}")
    by_bus = {row["bus_id"]: row for row in records}
    missing = TEAM7_W2S1_BUSES.difference(by_bus)
    if missing:
        raise ValueError(f"Team 7 buses missing from aggregate summary: {sorted(missing)}")

    top_buses = {row["bus_id"] for row in sorted(records, key=lambda row: float(row["load_mw"]), reverse=True)[:12]}
    selected = sorted(top_buses | TEAM7_W2S1_BUSES, key=lambda bus: float(by_bus[bus]["load_mw"]), reverse=True)
    total_load = sum(float(row["load_mw"]) for row in records)

    width = 1120
    row_height = 29
    top = 150
    height = top + row_height * len(selected) + 115
    label_x = 40
    bar_x = 290
    bar_max = 600
    value_x = bar_x + bar_max + 12
    maximum = max(float(by_bus[bus]["load_mw"]) for bus in selected)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        text(40, 42, "Week 2 S1: aggregate load by bus", size=26, weight="bold"),
        text(40, 72, "Top 12 reported bus totals, plus all five Team 7 site buses", size=17, fill="#52616b"),
        text(40, 102, "Orange marks a Team 7 site location; each bar remains the all-team bus aggregate.", size=15, fill="#52616b"),
    ]

    for index, bus in enumerate(selected):
        row = by_bus[bus]
        y = top + index * row_height
        load = float(row["load_mw"])
        is_team7 = bus in TEAM7_W2S1_BUSES
        color = "#d97706" if is_team7 else "#4b78a8"
        label = f'{bus}  {row["bus_name"]}'
        parts.append(text(label_x, y + 17, label[:31], size=14, fill="#263238", weight="bold" if is_team7 else "normal"))
        parts.append(f'<rect x="{bar_x}" y="{y}" width="{bar_max * load / maximum:.2f}" height="19" rx="3" fill="{color}"/>')
        parts.append(text(value_x, y + 16, f"{load:,.3f} MW", size=13))

    note_y = top + row_height * len(selected) + 35
    parts.extend(
        [
            text(40, note_y, f"Source rows: {len(records)} | Sum of reported load_mw: {total_load:,.3f} MW", size=14, weight="bold"),
            text(40, note_y + 24, "The aggregate does not identify site-level awards, owner-specific load, or hourly net grid withdrawal.", size=14, fill="#52616b"),
            text(40, note_y + 48, "Team 7's uploaded W2S1 CSV requests 300 MW at each highlighted bus; do not read 300 MW as the bar value.", size=14, fill="#52616b"),
            "</svg>",
        ]
    )
    (OUT / "w2s1_aggregate_bus_load.svg").write_text("\n".join(parts), encoding="utf-8")
    return {
        "rows": len(records),
        "unique_buses": len(by_bus),
        "load_mw_sum": round(total_load, 3),
        "team7_site_buses": sorted(TEAM7_W2S1_BUSES, key=int),
        "chart_rows": len(selected),
    }


def make_s2_figure() -> dict[str, object]:
    rows = read_csv(SCENARIO_RESULTS)
    if len(rows) != 186:
        raise ValueError(f"Expected 186 matched scenario rows, found {len(rows)}")

    single_awards = [float(row["award_mw"]) for row in rows]
    split_awards = [float(row["three_site_award_mw"]) for row in rows]
    single_ranks = [int(row["score_rank"]) for row in rows]
    split_ranks = [int(row["three_site_score_rank"]) for row in rows]
    single_firsts = sum(row["first_place"] == TEAM7_ID for row in rows)
    split_firsts = sum(row["three_site_first_place"] == TEAM7_ID for row in rows)
    full_threshold = 1499.999
    metrics = [
        ("Full 1,500 MW awards", sum(value >= full_threshold for value in single_awards), sum(value >= full_threshold for value in split_awards)),
        ("First-place finishes", single_firsts, split_firsts),
    ]

    width = 1120
    height = 560
    left = 300
    bar_max = 490
    rows_y = [190, 245, 355, 410]
    labels = [
        ("1 x 1,500 MW at 6161", "#2463a5"),
        ("3 x 500 MW at 2011/5015/5179", "#d97706"),
        ("1 x 1,500 MW at 6161", "#2463a5"),
        ("3 x 500 MW at 2011/5015/5179", "#d97706"),
    ]
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        text(40, 42, "Week 2 S2: conditional scenario comparison", size=26, weight="bold"),
        text(40, 72, "Matched modeled rival fields; 186 total scenarios", size=17, fill="#52616b"),
        text(40, 112, "FULL 1,500 MW AWARD", size=14, fill="#52616b", weight="bold"),
        text(40, 292, "FIRST-PLACE FINISH", size=14, fill="#52616b", weight="bold"),
    ]

    for offset, (metric, single, split) in enumerate(metrics):
        y0 = rows_y[offset * 2]
        values = [single, split]
        for j, value in enumerate(values):
            y = rows_y[offset * 2 + j]
            label, color = labels[offset * 2 + j]
            parts.append(text(40, y + 17, label, size=14, weight="bold" if j == 0 else "normal"))
            parts.append(f'<rect x="{left}" y="{y}" width="{bar_max * value / len(rows):.2f}" height="22" rx="3" fill="{color}"/>')
            parts.append(text(left + bar_max + 14, y + 17, f"{value}/186 ({100 * value / len(rows):.1f}%)", size=14, weight="bold"))
        if offset == 0:
            parts.append(f'<line x1="40" y1="315" x2="{width - 40}" y2="315" stroke="#d7dee5" stroke-width="1"/>')

    single_full = sum(value >= full_threshold for value in single_awards)
    split_full = sum(value >= full_threshold for value in split_awards)
    single_wins = sum(a > b + 0.001 for a, b in zip(single_awards, split_awards))
    split_wins = sum(b > a + 0.001 for a, b in zip(single_awards, split_awards))
    stats = {
        "scenario_count": len(rows),
        "single_site": {
            "full_awards": single_full,
            "first_place_finishes": single_firsts,
            "minimum_award_mw": round(min(single_awards), 3),
            "average_rank": round(sum(single_ranks) / len(single_ranks), 2),
        },
        "three_site": {
            "full_awards": split_full,
            "first_place_finishes": split_firsts,
            "minimum_award_mw": round(min(split_awards), 3),
            "average_rank": round(sum(split_ranks) / len(split_ranks), 2),
        },
        "paired_award_wins_single_site": single_wins,
        "paired_award_wins_three_site": split_wins,
    }
    note_y = 470
    parts.extend(
        [
            text(40, note_y, f"Mean score rank: 6161 = {stats['single_site']['average_rank']:.2f}; three-site = {stats['three_site']['average_rank']:.2f}.", size=14, weight="bold"),
            text(40, note_y + 24, "Both bids request 1,500 MW connection and 1,500 MW storage power / 6,000 MWh energy; no generator.", size=14, fill="#52616b"),
            text(40, note_y + 48, "Conditional simulations only: inferred S1 carryover and hypothetical rivals; not an observed class result.", size=14, fill="#9b2c2c", weight="bold"),
            "</svg>",
        ]
    )
    (OUT / "w2s2_conditional_scenario_comparison.svg").write_text("\n".join(parts), encoding="utf-8")
    return stats


def main() -> None:
    bus_summary = make_bus_figure()
    s2_summary = make_s2_figure()
    candidate = read_csv(W2S2_CANDIDATE)
    if len(candidate) != 1 or candidate[0]["bus_id"] != "6161":
        raise ValueError("The saved S2 candidate does not match the one-site 6161 plan described in the report")

    manifest = {
        "description": "Reproducible, presentation-ready figures for the ERCOT final project report.",
        "scope": "No new simulations; figures summarize saved aggregate data and conditional scenario results.",
        "inputs": {
            "w2s1_aggregate_bus_summary": {
                "path": str(BUS_SUMMARY.relative_to(ROOT)),
                "sha256": sha256(BUS_SUMMARY),
            },
            "w2s2_scenario_comparison": {
                "path": str(SCENARIO_RESULTS.relative_to(ROOT)),
                "sha256": sha256(SCENARIO_RESULTS),
            },
            "w2s2_single_site_candidate": {
                "path": str(W2S2_CANDIDATE.relative_to(ROOT)),
                "sha256": sha256(W2S2_CANDIDATE),
            },
            "actual_w2s1_upload_sha256": TEAM7_W2S1_UPLOAD_SHA256,
        },
        "w2s1_aggregate_summary": bus_summary,
        "w2s2_conditional_summary": s2_summary,
        "outputs": [
            "w2s1_aggregate_bus_load.svg",
            "w2s2_conditional_scenario_comparison.svg",
        ],
        "reproduce": "From the team repository root: python .\\analysis\\final_project_content_20261208\\build_presentation_figures.py",
    }
    (OUT / "figure_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
