"""Adopt verified, recentered tie-break solutions for failed jobs only."""

import fcntl
import json
import shutil

from w3s2_grid import OUT
from w3s2_results import read_case
from w3s2_review import verify


def adopt(group="one_grid"):
    original = OUT / group
    alternate = OUT / (group + "_centered")
    fields = {f["id"]: f for f in json.loads((original / "fields.json").read_text())}
    bids = json.loads((original / "bids.json").read_text())
    locks = original / "unresolved" / "locks"
    locks.mkdir(parents=True, exist_ok=True)
    for path in sorted(alternate.glob("*__*.json")):
        target = original / path.name
        with (locks / (path.name + ".lock")).open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                continue
            old = json.loads(target.read_text())
            if "error" not in old:
                continue
            k = old["name"]
            r, status = read_case(alternate, k, bids[k], fields[old["field"]])
            if not r:
                print(path.name, status)
                continue
            assert r["options"] == old["options"] and r["field_sha"] == old["field_sha"]
            verify(r)
            archive = original / "unresolved" / "centered" / path.name
            archive.parent.mkdir(parents=True, exist_ok=True)
            if not archive.exists():
                shutil.copy2(target, archive)
            r["conditioning"] = "centered"
            tmp = target.with_suffix(".adopt")
            tmp.write_text(json.dumps(r, allow_nan=False))
            tmp.replace(target)
            print("Verified", path.name, r["award"])


if __name__ == "__main__":
    adopt()
