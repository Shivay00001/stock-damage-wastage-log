# Stock Damage & Wastage Log

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Log damaged / wasted stock (item, qty, unit cost, reason, date) -> total value lost, breakdown by reason and item, monthly summary.

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules

- Value lost per line = qty x unit cost, using the unit cost you entered.
- Reasons: damaged, expired, theft, transit, spoilage, other.
- Monthly summary groups by YYYY-MM.
- No "standard wastage %" is assumed — every figure comes from your own log.