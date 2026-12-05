# Exposure ledger

Which seeds were looked at, when, and for what. Evaluation seeds stay unseen until the sealed runner uses them.

| Date | Seeds | Script | Purpose | Saw outcome? |
|---|---|---|---|---|
| 2026-12-01 | 1000000 to 1000002, 2000000 to 2000002, 4000000 to 4000002, 11000000 to 11000002 | scripts/run_baseline.py | baseline fidelity, constant schedule | yes |
| 2026-12-01 | 10 to 17 | scripts/power_check.py | discriminating-power check, all three schedules at n = 10 | yes (dev ratio 1.96) |
| reserved | 100 to 119 | scripts/run_extension.py | sealed evaluation cohort | no, unrun |
