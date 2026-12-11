# Data-driven presentation package

This directory contains a concise evidence-based report, a 7-minute slide framework, tabular plan/hosting-capacity/score data, presentation-ready SVG charts, and a source provenance manifest.

- Start with [report.md](report.md) for the findings and caveats.
- Use [slides.md](slides.md) for the timed talk and Q&A.
- [plan_inventory.csv](plan_inventory.csv) separates actual/reported plans from candidates and synthetic conditional results.
- The hosting-capacity CSVs distinguish the 500 MW and 1,500 MW releases; [hosting_capacity_selected_buses.csv](hosting_capacity_selected_buses.csv) includes selected buses outside each top ten.
- [score_waterfall_data.csv](score_waterfall_data.csv) records the available components and explicitly leaves Week 2 S2 unknown.
- [provenance.json](provenance.json) records revisions, source hashes, evidence labels, and known discrepancies.

From the team-repository root, regenerate the SVG charts with Python's standard library:

```powershell
python .\analysis\final_project_data_driven_20261209\build_charts.py
```

No simulation was run. Existing scenario-study results are identified as conditional. The source repositories, release configs, submissions, and prior run outputs were not modified.
