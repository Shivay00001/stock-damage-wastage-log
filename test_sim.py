#!/usr/bin/env python3
"""Sim tests for stock-damage-wastage-log (no server, no LLM)."""
import sys

import damage_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():
    entries = [
        {"item": "Rice 1kg", "qty": 12, "unit_cost": 55, "reason": "damaged", "date": "2026-11-05"},
        {"item": "Milk 500ml", "qty": 20, "unit_cost": 28, "reason": "expired", "date": "2026-11-06"},
        {"item": "Rice 1kg", "qty": 3, "unit_cost": 55, "reason": "theft", "date": "2026-10-20"},
    ]
    # (a) totals: 12*55=660, 20*28=560, 3*55=165 -> 1385
    r = damage_engine.build(damage_engine.parse_inputs({"entries": entries}))
    check("a: total 1385", r["total_value_lost"] == 1385, str(r["total_value_lost"]))
    check("a: total qty 35", r["total_qty"] == 35, str(r["total_qty"]))
    check("a: by reason damaged 660", r["by_reason"]["damaged"] == 660)
    check("a: by month 2026-11 = 1220", r["by_month"]["2026-11"] == 1220, str(r["by_month"]))
    check("a: by month 2026-10 = 165", r["by_month"]["2026-10"] == 165)
    check("a: worst item Rice 825", r["worst_item"] == {"item": "Rice 1kg", "value_lost": 825}, str(r["worst_item"]))
    check("a: worst reason damaged", r["worst_reason"]["reason"] == "damaged")
    # (b) single entry
    r = damage_engine.build(damage_engine.parse_inputs({"entries": [entries[0]]}))
    check("b: single 660", r["total_value_lost"] == 660)
    # (c) zero unit cost allowed (donated/zero-value stock)
    r = damage_engine.build(damage_engine.parse_inputs({"entries": [
        {"item": "Sample", "qty": 5, "unit_cost": 0, "reason": "other", "date": "2026-11-01"}]}))
    check("c: zero cost 0", r["total_value_lost"] == 0)
    # validation
    for bad, why in [
            ({"entries": [{"item": "", "qty": 1, "unit_cost": 1, "reason": "damaged", "date": "2026-11-01"}]}, "empty item"),
            ({"entries": [{"item": "X", "qty": 0, "unit_cost": 1, "reason": "damaged", "date": "2026-11-01"}]}, "zero qty"),
            ({"entries": [{"item": "X", "qty": -1, "unit_cost": 1, "reason": "damaged", "date": "2026-11-01"}]}, "negative qty"),
            ({"entries": [{"item": "X", "qty": 1, "unit_cost": -1, "reason": "damaged", "date": "2026-11-01"}]}, "negative cost"),
            ({"entries": [{"item": "X", "qty": 1, "unit_cost": 1, "reason": "mice", "date": "2026-11-01"}]}, "bad reason"),
            ({"entries": [{"item": "X", "qty": 1, "unit_cost": 1, "reason": "damaged", "date": "01-11-2026"}]}, "bad date"),
            ({"entries": []}, "empty list"),
            ("not a dict", "non-dict"),
    ]:
        try:
            damage_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    # export renders
    r = damage_engine.build(damage_engine.parse_inputs({"entries": entries}))
    md = damage_engine.export_text(r, "md")
    check("export md has total", "1,385.00" in md, md[:200])
    txt = damage_engine.export_text(r, "txt")
    check("export txt has month", "2026-11" in txt)

    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
