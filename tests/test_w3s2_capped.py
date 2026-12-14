"""Check the revised W3S2 fixture design without invoking the optimizer."""

import json
from pathlib import Path


def test_cap_panel_and_inputs(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(
        str(Path(__file__).resolve().parents[1] / "analysis/week3")
    )
    import w3s2_capped as cap
    import w3s2_design as design

    monkeypatch.setattr(cap, "OUT", tmp_path)
    monkeypatch.setattr(design, "OUT", tmp_path)
    for step in [
        cap.pilot,
        cap.geography,
        cap.price,
        cap.hybrid,
        cap.screen,
        cap.validation,
        cap.baseline,
        cap.finalists,
        cap.refinement,
    ]:
        step()

    def get(name):
        return json.loads((tmp_path / (name + ".json")).read_text())

    main = get("cap_eval")
    stress = get("cap_stress")
    assert len(main) == 49 and len(stress) == 7
    assert len({s["id"] for s in main + stress}) == 56
    for f in main:
        assert len(f["teams"]) == 9 and len(f["gaps"]) == 9
        assert f["gaps"][f["nearest"]] == 0
        for team in f["teams"]:
            assert sum(c for b, c, g, p in team) == 1500
            assert all(0 <= p <= c - g for b, c, g, p in team)
    for a, b in zip(main[-7:], stress, strict=True):
        assert a["gaps"] == b["gaps"]
        changes = [
            (t, v) for t, v in zip(a["teams"], b["teams"], strict=True) if t != v
        ]
        assert len(changes) == 1
        t, v = changes[0]
        assert sum(x[3] for x in t) == 1500
        assert sum(x[3] for x in v) == 1800
        assert [x[:3] for x in t] == [x[:3] for x in v]
    bids = get("cap_all")
    assert len(bids) == 6
    for key, team in bids.items():
        assert abs(sum(x[3] for x in team) - float(key.split("_")[-1])) < 1e-6
        assert sum(x[1] for x in team) == 1500
        assert len(set(x[0] for x in team)) == len(team)
    assert [x[:3] for x in bids["split_1500"]] == [x[:3] for x in bids["split_1508"]]
    assert all(x[3] == x[1] * 0.75 for x in bids["w2_ten_1125"])

    fresh = get("cap_fresh")
    assert len(fresh) == 25
    assert len({f["id"] for f in main + fresh}) == 74
    assert all(p <= c - g for f in fresh for t in f["teams"] for b, c, g, p in t)
    more = get("cap_refine")
    assert more["lp_trim_1520"] == bids["lp_trim_1520"]
    assert all(p == c + 1 for b, c, g, p in more["plus1_1508"])
    for name, team in more.items():
        if name != "shift_1515":
            assert [s[:3] for s in team] == [s[:3] for s in bids["lp_trim_1520"]]
        assert abs(sum(x[3] for x in team) - float(name.split("_")[-1])) < 1e-6
