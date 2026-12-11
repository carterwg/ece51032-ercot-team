# Week 2 hosting capacity

The [Week 2 release](../../configs/rounds/week2_release_1500mw.json) uses a
1,500 MW cap per team per submission and grid revision 2. The hosting-capacity
screen uses the base grid before Submission 1 and the 101 buses recorded in the
[team's Part 1 candidate set](../../analysis/clustering/part1/manifest.json).
Each number estimates how much additional standalone load the grid can serve at
one bus. Joint submissions compete for the same network capacity.

The [bus summary](../../analysis/week2/hosting_capacity_by_bus.csv) uses the
minimum over all 120 representative hours. The
[run manifest](../../analysis/week2/hosting_capacity_manifest.json) identifies
the grid and solver. All 12,120 bus-hour solves were optimal. Of the 101 buses,
95 can host 1,500 MW in every representative hour when tested individually.
Bus `6141` has a minimum of 3,998.18 MW at period 109.

From the team repository root, reproduce the hourly matrix with:

```bash
jq -r '.candidate_pool.candidates[] | "--bus-id", .bus_id' \
  analysis/clustering/part1/manifest.json |
  xargs .venv/bin/ercot-game-hosting-capacity \
    --artifact-dir ercot-connection-game/data/processed/activsg2000_representative_v1 \
    --horizon 120 --workers 8 --solver-backend auto \
    --output-dir runs/week2-hosting-capacity-new
```

For Submission 2, run the screen on the carried-base-load package for this
week's Submission 1 when it becomes available.
