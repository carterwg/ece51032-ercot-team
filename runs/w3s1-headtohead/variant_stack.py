"""Run given keys on the C4/C5 stacked-rival fields (fields already built)."""
import os, sys
sys.argv = sys.argv[:1]
import headtohead as h
keys = os.environ.get("KEYS", "VX")
fields = sorted(p for p in (h.NEW / "fields").iterdir() if p.name.startswith(("C4-", "C5-")))
jobs = [(h.candidate(k), p, "C4", int(p.name.split("-")[2]), 1800, "economic") for k in keys for p in fields]
h.wc.run_prepared_jobs(jobs, int(os.environ.get("WORKERS", "5")), h.NEW / "results.csv")
