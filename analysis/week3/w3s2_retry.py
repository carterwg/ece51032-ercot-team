"""Repeat only cases with solver failures, preserving the failed records."""

import argparse
import json
import os
import shutil


def retry(groups, attempt):
    os.environ["W3S2_RETRY"] = str(attempt)
    from w3s2_campaign import OUT, job

    for name in groups:
        folder = OUT / name
        fields = {f["id"]: f for f in json.loads((folder / "fields.json").read_text())}
        for path in sorted(folder.glob("*__*.json")):
            case = json.loads(path.read_text())
            if "error" not in case:
                continue
            archive = folder / "unresolved" / str(attempt)
            archive.mkdir(parents=True, exist_ok=True)
            old = archive / path.name
            if old.exists():
                continue
            shutil.copy2(path, old)
            r = job((case["name"], case["team"], fields[case["field"]], folder, case["options"]))
            r["retry"] = attempt
            path.write_text(json.dumps(r, allow_nan=False))
            print(name, path.name, r.get("award", r.get("error", "").splitlines()[-1:]), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("groups", nargs="+")
    cli.add_argument("--attempt", type=int, choices=[1, 2], default=1)
    args = cli.parse_args()
    retry(args.groups, args.attempt)
