"""Validate rival snapshots as they land, using at most two live workers."""
from concurrent.futures import ProcessPoolExecutor, FIRST_COMPLETED, wait
from datetime import datetime, time
import argparse
import multiprocessing as mp
from time import sleep

from .awarded_workers import STUDY, EXTRACT, REPLAY_COPIER, awarded_validation, probe
from .campaign import ET
from .inputs import B, candidate_buses, fields
from .jobs import save_json


def extraction_status():
    path = EXTRACT/"extract.log"
    data = {}
    if path.exists():
        for line in path.read_text().splitlines():
            parts = line.split(maxsplit=2)
            if len(parts) > 1 and parts[0].startswith(("L1-","C1-","L0-")):
                flag = parts[1].rstrip(":")
                if flag in {"ok","timeout","fail"}:
                    data[parts[0]] = flag
    return data


def intake(workers, *, early_probes=True):
    buses, _, _ = candidate_buses()
    scenario = fields()
    tracked = {n for n in scenario if n.startswith(("L1-","C1-"))}
    if workers > 2 and not tracked <= extraction_status().keys():
        raise ValueError("more than two workers requires terminal extraction status on all 21 fields")
    futures, submitted, validated, probed, issues = {}, set(), {}, {}, {}
    with ProcessPoolExecutor(workers, mp_context=mp.get_context("spawn")) as pool:
        while datetime.now(ET).time() < time(20,30):
            state = extraction_status()
            exclusions = {n: state[n] for n in tracked if state.get(n) in {"timeout","fail"}}
            ready = {n for n in scenario if n not in exclusions and (
                n.startswith(REPLAY_COPIER) or (EXTRACT/"fields_awarded"/n/"awards.json").exists()
            )}
            complete = (tracked <= state.keys() and tracked <= (ready | set(exclusions))
                        and set(scenario)-tracked <= ready)
            for n in sorted(ready-submitted):
                if len(futures) >= workers:
                    break
                job = (n, scenario[n]["path"], B, buses)
                futures[pool.submit(awarded_validation, job)] = (n,"validate")
                submitted.add(n)
            # Take the expensive initial probes only when no ready validation
            # is queued. No extra worker starts while extraction is running.
            if early_probes and not complete:
                for n in sorted(set(validated)-set(probed)):
                    if len(futures) >= workers:
                        break
                    if validated[n]["status"] != "validated" or validated[n]["b_status"] != "full":
                        continue
                    if any((n,"probe") == label for label in futures.values()):
                        continue
                    job = (n,scenario[n]["path"],B,buses,tuple(range(len(buses))))
                    futures[pool.submit(probe, job)] = (n,"probe")
            save_json(STUDY/"intake.json", dict(complete=complete, validations=validated,
                                               failures=exclusions, issues=issues, progress=state,
                                               pending=sorted(set(scenario)-ready-set(exclusions)),
                                               b_probes=probed))
            if complete and not futures and ready <= set(validated)|set(issues):
                return
            if not futures:
                # No long blocking API call: poll the caller's extraction log.
                sleep(5)
                continue
            finished, _ = wait(futures, timeout=5, return_when=FIRST_COMPLETED)
            for future in finished:
                n, stage = futures.pop(future)
                try:
                    record = future.result()
                except Exception as exc:
                    issues[n] = f"{stage}: {type(exc).__name__}: {exc}"
                    if stage == "probe":
                        probed[n] = "failed"
                    print(n, issues[n], flush=True)
                    continue
                if stage == "validate":
                    validated[n] = record
                    print(n, record["status"], "control", record["control"], "relative error",
                          record["relative_error"], "B", record["b_status"], flush=True)
                else:
                    probed[n] = record["status"]
                    print(n, "early probes", record["status"], f"{record['runtime_s']:.1f}s", flush=True)
        if futures:
            pool.kill_workers()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=range(1,9), default=2)
    args = parser.parse_args()
    intake(args.workers)


if __name__ == "__main__":
    main()
