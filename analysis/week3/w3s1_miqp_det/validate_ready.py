"""Prevalidate exact awarded fields in one available compute slot."""
import argparse
import json

from ..w3s1_miqp.inputs import A, B, candidate_buses, fields, write_bid
from ..w3s1_miqp.jobs import key, save_json
from .awards import AwardedField, DET, RIVALS, frozen_exact, settings, signature
from .workers import json_cache, study_full


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--while-campaign-phase")
    args = p.parse_args()
    dest = DET / "validation_ready.json"
    recorded = json.loads(dest.read_text()) if dest.is_file() else {}
    buses = candidate_buses()[0]
    staged = [(name, AwardedField(spec["path"],RIVALS/name)) for name,spec in fields().items()
              if (RIVALS/name/"awards.json").is_file() and name != "L0-0"]
    for name,field in staged:
        if args.while_campaign_phase and json.loads((DET/"campaign.json").read_text())["phase"] != args.while_campaign_phase:
            print("Primary campaign moved on. Returning the extra slot.",flush=True)
            break
        if name in recorded and recorded[name].get("status") == "match":
            continue
        try:
            check = settings(field)
            lay = A if check["our_bid"] == "A" else B
            bid = DET/"bids"/key(lay)/"team07_week3_sub1.csv"
            if not bid.exists():
                write_bid(bid,lay)
            rel = bid.parent.relative_to(DET/"bids")
            cached, _ = json_cache((DET/"exact"/rel/f"{name}.json").relative_to(DET),signature(field))
            if cached is None:
                cached = frozen_exact((name,field,lay,buses),numerical="warm")
            if not study_full(cached):
                raise ValueError(cached.get("proof", "reference Team 07 full award did not resolve"))
            err = (cached["bill_usd"]-check["course_bill_usd"])/check["course_bill_usd"]
            check.update(status="match" if abs(err)<=.01 else "mismatch",
                         replay_bill_usd=cached["bill_usd"],replay_rank=cached["rank"],
                         error_fraction=err,numerical=cached.get("numerical","reference"))
            print(f"{name} {check['our_bid']} {check['status']} {err:+.5%}",flush=True)
        except Exception as exc:
            check = dict(status="unresolved",reason=f"{type(exc).__name__}: {exc}")
            print(f"{name} {check['reason']}",flush=True)
        recorded[name] = check
        save_json(dest,recorded)


if __name__ == "__main__":
    main()
