"""Scenario and bid controls for the fixed-layout W3S2 test."""

from pathlib import Path


def test_ratio_controls(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(
        str(Path(__file__).resolve().parents[1] / "analysis/week3")
    )
    import w3s2_capped as u
    import w3s2_design as d
    import w3s2_one as s

    for m in [s, u, d]:
        monkeypatch.setattr(m, "OUT", tmp_path)
    u.validation()
    u.baseline()
    u.finalists()
    s.prepare()
    old = s.read("cap_eval")
    for m, n in [("grid", 7), ("exact", 14)]:
        panels = s.read("one_" + m)
        assert len(panels) == n
        for f, z in zip(old[:n], panels, strict=True):
            assert f["gaps"] == z["gaps"] and f["nearest"] == z["nearest"]
            assert len(z["teams"]) == 9
            for team, other in zip(f["teams"], z["teams"], strict=True):
                assert sum(x[1] for x in other) == 1500
                for a, b in zip(team, other, strict=True):
                    assert a[:2] == b[:2]
                    assert b[2] == (0 if m == "grid" else a[2])
                    assert b[3] == b[1]
                assert sum(x[3] for x in other) == 1500
    assert s.read("cap_eval") == old
    t = s.read("cap_all")["split_1500"]
    for key, team in (s.read("one_bids") | s.read("one_tune")).items():
        assert [x[:3] for x in team] == [x[:3] for x in t]
        assert abs(sum(x[3] for x in team) - float(key.split("_")[-1])) < 1e-6
        assert all(x[3] >= 0 for x in team)
    assert (
        next(x[3] for x in s.read("one_bids")["local_1495"] if x[0] == "1041") == 55.75
    )

    assert all(p <= c for b, c, g, p in s.read("one_tune")["ceiling_1495"])

    assert s.read("one_discount") == {"local_1470": s.read("one_tune")["local_1470"]}
