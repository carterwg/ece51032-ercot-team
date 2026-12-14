"""Recondition only failed, completed cases. Never relax the acceptance thresholds."""

import argparse
import fcntl
import json
import os
import shutil
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path


def rerun(path):
    archive = path.parent / "unresolved" / "locks"
    archive.mkdir(exist_ok=True, parents=True)
    with (archive / (path.name + ".lock")).open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return path.name, "another worker is retrying this case"
        return retry_case(path)


def retry_case(path):
    # No third-party imports in the parent, so each worker starts with its own env.
    os.environ["W3S2_RETRY"] = "2"
    import w3s2_grid as grid
    from w3s2_campaign import job
    from w3s2_results import read_case

    folder = path.parent
    fset = json.loads((folder / "fields.json").read_text())
    initial = json.loads(path.read_text())
    f = next(x for x in fset if x["id"] == initial["field"])
    passed, _ = read_case(folder, initial["name"], initial["team"], f)
    if passed:
        return path.name, passed["award"]
    case = initial
    original = grid.model

    def precise(name):
        m = original(name)
        if name == "allocation":
            m.Params.FeasibilityTol = 1e-9
            m.Params.OptimalityTol = 1e-9
        return m

    try:
        for attempt in ("tight", "scaled", "alternate"):
            archived = folder / "unresolved" / attempt / path.name
            if archived.exists():
                continue
            archived.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, archived)
            grid.RETRY = 1 if attempt == "alternate" else 2
            grid.model = original if attempt == "scaled" else precise
            case = job(
                (initial["name"], initial["team"], f, folder, initial["options"])
            )
            case["conditioning"] = attempt
            buf = path.with_suffix(".retry")
            buf.write_text(json.dumps(case, allow_nan=False))
            buf.replace(path)
            if "error" not in case:
                break
    finally:
        grid.model = original
    return path.name, case.get("award", case.get("error", "").splitlines()[-1:])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("groups", nargs="+")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2] / "runs/w3s2"
    tasks = [
        p
        for g in args.groups
        for p in sorted((root / g).glob("*__*.json"))
        if "error" in json.loads(p.read_text())
    ]
    print(len(tasks), "failed records to retry", flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for job in as_completed([pool.submit(rerun, p) for p in tasks]):
            print(*job.result(), flush=True)
