import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def read_csv(name):
    with (ROOT / name).open(newline="", encoding="utf-8-sig") as source:
        return list(csv.DictReader(source))


def write_svg(name, content):
    (ROOT / name).write_text(content, encoding="utf-8")


def hosting_chart():
    groups = [
        ("500 MW release", read_csv("hosting_capacity_500mw_top10.csv"), "#2563eb"),
        ("1,500 MW release", read_csv("hosting_capacity_1500mw_top10.csv"), "#0f766e"),
    ]
    width, height = 1180, 620
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#172033}.title{font-size:25px;font-weight:bold}.sub{font-size:13px;fill:#475569}.head{font-size:18px;font-weight:bold}.row{font-size:13px}.note{font-size:12px;fill:#475569}</style>',
        '<text x="34" y="38" class="title">Worst-period one-bus hosting-capacity screens</text>',
        '<text x="34" y="61" class="sub">MW; independent screens under different release/grid snapshots. Not a joint-allocation guarantee.</text>',
    ]
    panel_xs = [36, 610]
    panel_w = 540
    max_value = 10500
    for (heading, rows, color), x in zip(groups, panel_xs):
        parts.append(f'<text x="{x}" y="104" class="head">{heading}</text>')
        bar_x = x + 72
        bar_w = 310
        for i, row in enumerate(rows):
            y = 132 + i * 40
            value = float(row["min_hosting_capacity_mw"])
            scaled = bar_w * value / max_value
            parts.append(f'<text x="{x}" y="{y + 15}" class="row">{int(row["rank"]):02d} · {row["bus"]}</text>')
            parts.append(f'<rect x="{bar_x}" y="{y}" width="{scaled:.1f}" height="22" rx="3" fill="{color}"/>')
            parts.append(f'<text x="{bar_x + scaled + 8:.1f}" y="{y + 15}" class="row">{value:,.1f}</text>')
        parts.append(f'<text x="{x}" y="548" class="note">All 10 minima occur in period 109. Branch attribution is unavailable in these outputs.</text>')
    parts += [
        '<line x1="36" y1="570" x2="1144" y2="570" stroke="#cbd5e1"/>',
        '<text x="36" y="593" class="note">500 MW source: team project all-bus screen. 1,500 MW source: instructor recovered 2,000-bus run (240,000/240,000 optimal points).</text>',
        '</svg>',
    ]
    write_svg("hosting_capacity_top10.svg", "\n".join(parts))


def waterfall_chart():
    width, height = 980, 500
    scale = 3.5
    base_y = 410
    def y(value):
        return base_y - value * scale

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#172033}.title{font-size:24px;font-weight:bold}.sub{font-size:13px;fill:#475569}.label{font-size:14px}.value{font-size:15px;font-weight:bold}.small{font-size:12px;fill:#475569}</style>',
        '<text x="34" y="36" class="title">Observed score evidence (USD billions)</text>',
        '<text x="34" y="59" class="sub">Week 1 is total-only; Week 2 S1 components are rounded instructor feedback. Week 2 S2 score was not provided.</text>',
        '<line x1="50" y1="410" x2="930" y2="410" stroke="#64748b"/>',
    ]
    # Week 1 is shown as a total bar only; its class feedback is not decomposed here.
    x = 95
    w = 115
    val = 17.930236
    parts += [
        f'<rect x="{x}" y="{y(val):.1f}" width="{w}" height="{val * scale:.1f}" fill="#64748b"/>',
        f'<text x="{x + 8}" y="{y(val) - 10:.1f}" class="value">${val:.3f}B</text>',
        f'<text x="{x - 3}" y="438" class="label">Week 1 S1</text>',
        '<text x="90" y="462" class="small">practice; total only</text>',
    ]
    # W2 S1 waterfall: IT value, site cost, final score.
    x0 = 330
    barw = 118
    it = 92.290
    site_cost = 37.500
    final = 54.790
    parts += [
        f'<rect x="{x0}" y="{y(it):.1f}" width="{barw}" height="{it * scale:.1f}" fill="#2563eb"/>',
        f'<text x="{x0 + 13}" y="{y(it) - 10:.1f}" class="value">+${it:.3f}B</text>',
        f'<text x="{x0 + 5}" y="438" class="label">IT value</text>',
        f'<rect x="{x0 + 150}" y="{y(it):.1f}" width="{barw}" height="{site_cost * scale:.1f}" fill="#dc2626"/>',
        f'<text x="{x0 + 153}" y="{y(it) + site_cost * scale / 2:.1f}" class="value">−${site_cost:.3f}B</text>',
        f'<text x="{x0 + 143}" y="438" class="label">Site cost</text>',
        f'<line x1="{x0 + barw}" y1="{y(it):.1f}" x2="{x0 + 150}" y2="{y(it):.1f}" stroke="#64748b" stroke-dasharray="4 4"/>',
        f'<rect x="{x0 + 300}" y="{y(final):.1f}" width="{barw}" height="{final * scale:.1f}" fill="#0f766e"/>',
        f'<text x="{x0 + 306}" y="{y(final) - 10:.1f}" class="value">${final:.3f}B</text>',
        f'<text x="{x0 + 308}" y="438" class="label">W2 S1 score</text>',
        f'<line x1="{x0 + 150 + barw}" y1="{y(final):.1f}" x2="{x0 + 300}" y2="{y(final):.1f}" stroke="#64748b" stroke-dasharray="4 4"/>',
        '<text x="325" y="471" class="small">Generator, storage and grid-energy charges: $0 for this submitted grid-only plan.</text>',
        '<rect x="840" y="180" width="100" height="160" rx="6" fill="#f1f5f9" stroke="#94a3b8"/>',
        '<text x="850" y="213" class="label">W2 S2</text>',
        '<text x="849" y="239" class="small">score not</text>',
        '<text x="849" y="258" class="small">provided;</text>',
        '<text x="849" y="277" class="small">no total</text>',
        '<text x="849" y="296" class="small">inferred</text>',
        '</svg>',
    ]
    write_svg("score_waterfalls.svg", "\n".join(parts))


def constraints_chart():
    width, height = 1020, 410
    bars = [
        ("W1 supply headroom at peak", 3.024604, "GW", "#64748b", "screen; period 109"),
        ("W2 class request", 15.0, "GW", "#2563eb", "10 × 1.5 GW"),
        ("W2 aggregate generation headroom", 18.114244, "GW", "#0f766e", "period 109; pre-request"),
        ("W2 class allocation reported", 12.66, "GW", "#d97706", "observed; 84.4%"),
    ]
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#172033}.title{font-size:22px;font-weight:bold}.label{font-size:14px}.small{font-size:12px;fill:#475569}</style>',
        '<text x="30" y="34" class="title">Generation headroom is not deliverability</text>',
        '<text x="30" y="57" class="small">System-wide arithmetic and observed class allocation are distinct quantities; no class branch-flow record was located.</text>',
    ]
    maxv = 19
    for i, (label, value, unit, color, note) in enumerate(bars):
        y = 95 + i * 62
        x0 = 360
        barw = 420 * value / maxv
        parts += [
            f'<text x="30" y="{y + 18}" class="label">{label}</text>',
            f'<rect x="{x0}" y="{y}" width="{barw:.1f}" height="27" rx="3" fill="{color}"/>',
            f'<text x="{x0 + barw + 8:.1f}" y="{y + 18}" class="label">{value:.3f} {unit}</text>',
            f'<text x="860" y="{y + 18}" class="small">{note}</text>',
        ]
    parts += [
        '<line x1="30" y1="350" x2="990" y2="350" stroke="#cbd5e1"/>',
        '<text x="30" y="375" class="small">Separate conditional diagnostic: branch b02389 (7077→7078), 198 MW rating, binds in a modeled hub-heavy field at period 109.</text>',
        '<text x="30" y="394" class="small">This branch example is not an observed class flow and is not attributed to the actual Team 7 awards.</text>',
        '</svg>',
    ]
    write_svg("constraint_evidence.svg", "\n".join(parts))


if __name__ == "__main__":
    hosting_chart()
    waterfall_chart()
    constraints_chart()
