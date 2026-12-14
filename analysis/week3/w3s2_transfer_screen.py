"""Peak-day allocation filter for bus transfers. Only full dispatch results count."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from time import monotonic

from w3s2_grid import Study, allocation
from w3s2_one_centered import centered
from w3s2_transfers import DEST, fields, plan

FOLDER = DEST / "screen"


def probe(n, f):
    t = plan(n)
    path = FOLDER / (n + "__" + f["id"] + ".json")
    if path.exists():
        x = json.loads(path.read_text())
        if x.get("team") == t:
            return x
    s = Study([t] + f["teams"], True)
    try:
        a, _ = allocation(s)
    except RuntimeError:
        a, _ = centered(s)
    a[a >= 1 - 1e-5] = 1
    awards = s.totals(s.c * a)
    row = {
        "team": t,
        "field": f["id"],
        "name": n,
        "awards": awards.tolist(),
        "sites": (s.c * a)[s.owner == 0].tolist(),
    }
    path.write_text(json.dumps(row))
    return row


def run(names, ids, workers):
    FOLDER.mkdir(exist_ok=True, parents=True)
    tasks = [(n, f) for f in fields(ids) for n in names]
    print("trials", len(tasks), flush=True)
    start = monotonic()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        fs = {ex.submit(probe, n, f): (n, f) for n, f in tasks}
        for i, fut in enumerate(as_completed(fs), 1):
            n, f = fs[fut]
            try:
                r = fut.result()
                print(
                    i,
                    round(monotonic() - start, 1),
                    n,
                    f["id"],
                    *(round(x, 3) for x in r["awards"]),
                    flush=True,
                )
            except RuntimeError as err:
                print(n, f["id"], repr(err), flush=True)
                raise


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("names", nargs="+")
    p.add_argument("--ids", nargs="+", type=int, required=True)
    p.add_argument("--workers", type=int, default=3)
    a = p.parse_args()
    run(a.names, a.ids, a.workers)
