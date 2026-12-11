"""Three 1,500 MW rivals stacked on one of A's buses, on realistic L1 backgrounds (Dec 10, 8:40 PM)."""
import os
import sys
sys.argv = sys.argv[:1]
import headtohead as h

KEYS = tuple(os.environ.get("KEYS", "A"))
jobs = []
for bus in ("6292", "6197", "5358"):
    for seed in (301, 302, 310):
        fid = f"C4-L1-{seed}-three-{bus}"
        field = h.background("L1", seed)
        for j, battery in zip((1, 2, 3), (0, 5, 0)):
            field[-j] = h.wc.sites(field[-j][0]["team_id"], ((bus, 1500),), battery)
        meta = dict(kind="three-rivals-on-bus", bus=bus, background=f"L1-{seed}",
                    rivals="3 x 1500 MW grid-only, middle one with 5 MW / 20 MWh battery")
        path = h.make_field(fid, field, "C4", seed, meta)
        for key in KEYS:
            jobs.append((h.candidate(key), path, "C4", seed, 1800, "economic"))
h.wc.run_prepared_jobs(jobs, 9, h.NEW / "results.csv")
