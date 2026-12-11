# Finalized round settings

`week2_release_1500mw.json` is the default team profile for Weeks 2 and 3.
It uses grid revision 2 and the instructor's scoring rules. The cap is **1,500 MW
per team per submission**. Week 2 has no grid energy charge. Week 3 uses the bus
LMP, with a settlement cap of **$5,000/MWh**.

`finalized_release_500mw.json` is the Week 1 and historical experiment profile.
Its grid snapshot under `configs/scenarios/activsg2000_week1/` is from team
commit `adc95b0` and matches the fingerprint recorded by the historical Part 1
hosting-capacity study.

Each week's first submission starts from that week's base grid. The
[current Submission 2 rules](../../README.md#current-submission-2-rules)
supersede the fixed-withdrawal carryover described by the bundled release JSON.
For the updated Week 2 round, use the revised 12,750 MW baseline before
battery dispatch and an evaluator that retains Submission 1 assets. Run
private generators at full awarded output, jointly dispatch the batteries
from both submissions, and allow cuts only to new Submission 2 sites.
