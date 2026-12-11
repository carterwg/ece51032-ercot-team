"""Crowd fields around F's non-anchor sites (6102, 1048, 7080, 6067); run F and B (paired control). Dec 10."""
import sys
sys.argv = sys.argv[:1]
import headtohead as h

KEYS = tuple(__import__("os").environ.get("KEYS", "FB"))
CASES = (  # (target site, rival bus, background seed)
    ("6102", "6004", 310), ("1048", "1081", 310), ("7080", "7076", 311), ("6067", "6066", 311),
    ("6102", "6102", 311),
)
jobs = []
for site, rival, seed in CASES:
    kind = "direct" if site == rival else "nbr"
    fid = f"C3-{seed}-{kind}-{rival}-for-{site}"
    field = h.background("L1", seed)
    field[-1] = h.wc.sites(field[-1][0]["team_id"], ((rival, 1500),), 0)
    meta = dict(kind=f"new-site-crowd-{kind}", target_site=site, background=f"L1-{seed}", rival=((rival, 1500),))
    path = h.make_field(fid, field, "C3", seed, meta)
    for key in KEYS:
        jobs.append((h.candidate(key), path, "C3", seed, 1800, "economic"))
h.wc.run_prepared_jobs(jobs, 3, h.NEW / "results.csv")
