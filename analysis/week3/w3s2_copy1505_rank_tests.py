"""Check whether more teams can beat the matched pair using previously simulated bids."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy

from w3s2_copy1505 import BY_ID, OURS, job
from w3s2_copy1505_group import CHECK, solve
from w3s2_copy1505_spread import cases
from w3s2_results import read_case


def exchange(ts, i, j, bs, other):
    # Exchange equally sized blocks of fully storage-backed requests.
    a, b = ts[i - 1], ts[j - 1]
    for k, w in bs:
        a.remove([k, w, 0, w])
        b.append([k, w, 0, w])
    amount = sum(w for _, w in bs)
    s = next(s for s in b if s[0] == other)
    assert amount <= s[1] == s[3] and s[2] == 0
    s[1] -= amount
    s[3] -= amount
    if not s[1]:
        b.remove(s)
    a.append([other, amount, 0, amount])


def power(t):
    return [[b, c, c, 0] for b, c, _, _ in t]


def stresses():
    source = next(j[2] for j in cases("spread1") if j[2]["id"] == "spread_08")
    for label in (
        "move8",
        "move9",
        "both",
        "both_power",
        "both_power47",
        "power4",
        "power47",
        "power457",
        "power2457",
        "power24578",
        "tight5",
        "tight6",
    ):
        f = deepcopy(source)
        t = f["teams"]
        if label in ("move8", "both", "both_power", "both_power47", "tight5", "tight6"):
            exchange(t, 2, 8, [("3135", 187.5), ("1063", 187.5)], "7150")
        if label in ("move9", "both", "both_power", "both_power47", "tight5", "tight6"):
            exchange(t, 9, 5, [("8075", 150), ("8078", 150)], "3056")
        if label in ("both_power", "both_power47", "tight6"):
            t[3] = power(t[3])
        if label == "both_power47":
            t[6] = power(t[6])
        if label in ("tight5", "tight6"):
            # Deliberately put the more successful portfolios close in the standings.
            # Prior scores do not participate in allocation or dispatch.
            order = (
                [1, 6, 3, 4, 8, 9, 7, 5, 2]
                if label == "tight6"
                else [1, 6, 3, 8, 9, 4, 7, 5, 2]
            )
            for i, g in zip(order, sorted(BY_ID[210]["gaps"]), strict=True):
                f["gaps"][i - 1] = g
            if label == "tight6":
                z = next(s for s in t[8] if s[0] == "5359")
                assert z == ["5359", 150, 0, 150]
                z[2:] = [150, 0]
        if label in ("both", "tight5"):

            def totals(teams):
                return {
                    b: tuple(
                        sum(s[i] for m in teams for s in m if s[0] == b)
                        for i in (1, 2, 3)
                    )
                    for team in teams
                    for b, *_ in team
                }

            assert totals(t) == totals(source["teams"])
        if label.startswith("power"):
            for who in label[5:]:
                t[int(who) - 1] = power(t[int(who) - 1])
        assert t[0] == OURS
        assert all(
            sum(s[1] for s in team) == 1500 and len({s[0] for s in team}) == len(team)
            for team in t
        )
        yield job("rank_" + label, f)


def run():
    with ProcessPoolExecutor(max_workers=5) as pool:
        tasks = {pool.submit(solve, j): j for j in stresses()}
        for ft in as_completed(tasks):
            j = tasks[ft]
            print(j[0], ft.result(), flush=True)
            r, status = read_case(CHECK, *j[:3])
            assert status == "ok", status
            print(
                j[0],
                [round(x, 1) for x in r["awards"]],
                [round(v / 1e9, 3) for v in r["scores"]],
                flush=True,
            )


if __name__ == "__main__":
    run()
