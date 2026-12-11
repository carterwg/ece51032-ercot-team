"""Run the independent full-award screen and initial finite differences."""
from concurrent.futures import ProcessPoolExecutor, as_completed
import argparse
import multiprocessing as mp

from .inputs import B, candidate_buses, fields, rival_start
from .jobs import screen, sensitivities


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    buses, _, _ = candidate_buses()
    scenario = fields()
    with ProcessPoolExecutor(args.workers, mp_context=mp.get_context("spawn")) as pool:
        tasks = {pool.submit(screen, (n, row["path"], B, buses)): n for n, row in scenario.items()}
        more = {}
        for future in as_completed(tasks):
            name = tasks[future]
            try:
                row = future.result()
            except Exception as exc:
                print(f"screen {name} UNRESOLVED {exc}", flush=True)
                continue
            print(f"screen {name} {row}", flush=True)
            if row["status"] == "full":
                for layout in (B, rival_start()):
                    f = pool.submit(sensitivities, (name, scenario[name]["path"], layout, buses, tuple(range(len(buses)))))
                    more[f] = (name, layout)
        for future in as_completed(more):
            try:
                print(future.result(), flush=True)
            except Exception as exc:
                print(f"sensitivity error for {more[future]}: {exc}", flush=True)


if __name__ == "__main__":
    main()
