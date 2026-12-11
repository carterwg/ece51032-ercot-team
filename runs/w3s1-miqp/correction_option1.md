CORRECTION from Saket (decision, Dec 10 ~3:22 PM Eastern). Your process was stopped so this can be applied; continue from your existing code, do not start over.

Assumption A1 is replaced: alpha = 1 for US only. Each RIVAL site is held at the MW the full course evaluator actually awarded it in that field (in realistic L1/crowd fields the class only gets 10.3-13.9 GW of 15 GW because rivals sit on weak buses; we always got our full 1,500 MW there). Do NOT drop fields for failing full award any more.

Rival awards: Claude is extracting them now with the full course evaluator, our bid = finalist B (finalist A for L1-301, L1-305, C1-305-nbr-5279 where B never resolved). Output, one folder per field:
  /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-w3s1-miqp/runs/w3s1-miqp/rival_awards/fields_awarded/<field_id>/team-00k.csv  (rival CSVs, connection_capacity_mw already scaled to awarded MW; column awarded_fraction added; generator/storage capped at the new capacity)
  .../<field_id>/awards.json  (per-site fractions, per-team served MW, energy cost and rank in that exact run)
Progress log: /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-w3s1-miqp/runs/w3s1-miqp/rival_awards/extract.log. L0-0 is done already (all full). The 21 L1 and crowd fields take 1-30 min each with 8 workers; expect most within ~45 min. Use a field as soon as its awards.json exists. If a field ends 'timeout' or 'fail' in extract.log, leave it out and list it. The bruteforce replay fields you already screened as full (L3-1014/1015/1107) keep their original rivals.

While extraction runs, use at most 2 parallel workers (the extraction uses 8 of the 10 cores); after extract.log shows all 21 fields finished, return to your normal worker count.

Then rebuild lambda0/Gamma on all usable fields with rivals at their awarded MW. Validate: B's dispatch bill per field must match the exact head-to-head bill (energy_cost for team07 in awards.json, or our_energy_cost in /results.csv) within about 1%; report the per-field error. Investigate before optimising if it is off.

Report note: rival awards are held at their B-run (A-run) values, so a layout that would change rivals' allocation is not captured. The two-rival gate on the full evaluator stays. Time: target 9:30 PM Eastern; if it will slip past 10 PM Eastern, write partial results then (upload deadline 11:59 PM).
