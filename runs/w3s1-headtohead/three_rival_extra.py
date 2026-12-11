"""Extra stacked-rival fields for A: three-on-bus on L1-311, and joint 6292/6197 corridor crowd (Dec 10, 8:45 PM)."""
import sys
sys.argv = sys.argv[:1]
import headtohead as h

jobs = []
def add(fid, field, seed, meta):
    path = h.make_field(fid, field, "C4", seed, meta)
    jobs.append((h.candidate("A"), path, "C4", seed, 1800, "economic"))

for bus in ("6292", "6197", "5358"):
    field = h.background("L1", 311)
    for j, battery in zip((1, 2, 3), (0, 5, 0)):
        field[-j] = h.wc.sites(field[-j][0]["team_id"], ((bus, 1500),), battery)
    add(f"C4-L1-311-three-{bus}", field, 311, dict(kind="three-rivals-on-bus", bus=bus, background="L1-311"))
for seed in (301, 311):
    field = h.background("L1", seed)
    field[-1] = h.wc.sites(field[-1][0]["team_id"], (("6292", 1500),), 0)
    field[-2] = h.wc.sites(field[-2][0]["team_id"], (("6197", 1500),), 5)
    field[-3] = h.wc.sites(field[-3][0]["team_id"], (("6062", 500), ("6075", 500), ("6078", 500)), 0)
    add(f"C5-L1-{seed}-corridor-6292-6197-spread6", field, seed,
        dict(kind="joint-corridor-crowd", background=f"L1-{seed}",
             rivals="6292x1500; 6197x1500 (+5 MW battery); 6062/6075/6078 x500"))
h.wc.run_prepared_jobs(jobs, 4, h.NEW / "results.csv")
