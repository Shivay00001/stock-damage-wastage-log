#!/usr/bin/env python3
"""Stock Damage & Wastage Log — item #69.

Log damaged / wasted stock: item, qty, unit cost, reason, date.
Value lost per line = qty x unit cost (the user's own figures).
Monthly summary groups by YYYY-MM. Reasons are a fixed, labelled
set — no rate or "standard wastage %" is invented anywhere.
"""
import datetime

REASONS = ("damaged", "expired", "theft", "transit", "spoilage", "other")
MAX_ENTRIES = 5000


def _parse_date(value, field):
    if not isinstance(value, str):
        raise ValueError("%s must be a YYYY-MM-DD date string" % field)
    try:
        return datetime.date.fromisoformat(value.strip())
    except ValueError:
        raise ValueError("%s must be a valid YYYY-MM-DD date" % field)


def _num(value, field, minimum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    return n


def parse_entry(payload):
    if not isinstance(payload, dict):
        raise ValueError("entry must be an object")
    item = str(payload.get("item", "") or "").strip()
    if not item:
        raise ValueError("item is required")
    if len(item) > 200:
        raise ValueError("item is too long (max 200 chars)")
    qty = _num(payload.get("qty", payload.get("quantity")), "qty", minimum=0)
    if qty == 0:
        raise ValueError("qty must be > 0")
    unit_cost = _num(payload.get("unit_cost", payload.get("cost")), "unit_cost", minimum=0)
    reason = str(payload.get("reason", "") or "").strip().lower()
    if reason not in REASONS:
        raise ValueError("reason must be one of %s" % (", ".join(REASONS),))
    date = _parse_date(payload.get("date", ""), "date")
    notes = str(payload.get("notes", "") or "")[:500]
    return {"item": item, "qty": qty, "unit_cost": round(unit_cost, 2),
            "reason": reason, "date": date.isoformat(),
            "value_lost": round(qty * unit_cost, 2), "notes": notes}


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    raw = payload.get("entries", payload.get("items", []))
    if isinstance(raw, dict):
        raw = [raw]
    if not isinstance(raw, list) or not raw:
        raise ValueError("entries must be a non-empty list of stock entries")
    if len(raw) > MAX_ENTRIES:
        raise ValueError("too many entries (max %d)" % MAX_ENTRIES)
    return {"entries": [parse_entry(e) for e in raw]}


def build(inp):
    entries = inp["entries"]
    total = round(sum(e["value_lost"] for e in entries), 2)
    total_qty = sum(e["qty"] for e in entries)
    by_reason, by_month, by_item = {}, {}, {}
    for e in entries:
        by_reason[e["reason"]] = round(by_reason.get(e["reason"], 0.0) + e["value_lost"], 2)
        month = e["date"][:7]
        by_month[month] = round(by_month.get(month, 0.0) + e["value_lost"], 2)
        by_item[e["item"]] = round(by_item.get(e["item"], 0.0) + e["value_lost"], 2)
    worst_item = max(by_item.items(), key=lambda kv: kv[1]) if by_item else ("", 0.0)
    worst_reason = max(by_reason.items(), key=lambda kv: kv[1]) if by_reason else ("", 0.0)
    return {
        "title": "Stock damage & wastage — %d entr(ies), Rs %s lost"
                 % (len(entries), _inr(total)),
        "count": len(entries),
        "total_qty": total_qty,
        "total_value_lost": total,
        "by_reason": dict(sorted(by_reason.items(), key=lambda kv: -kv[1])),
        "by_month": dict(sorted(by_month.items())),
        "by_item": dict(sorted(by_item.items(), key=lambda kv: -kv[1])),
        "worst_item": {"item": worst_item[0], "value_lost": worst_item[1]},
        "worst_reason": {"reason": worst_reason[0], "value_lost": worst_reason[1]},
        "entries": entries,
        "summary": [
            "%d entr(ies), %s unit(s), Rs %s lost in total." % (len(entries), _inr(total_qty), _inr(total)),
            "Biggest reason: %s (Rs %s)." % (worst_reason[0], _inr(worst_reason[1])),
            "Biggest item: %s (Rs %s)." % (worst_item[0], _inr(worst_item[1])),
        ],
        "footnotes": [
            "Value lost = qty x unit cost, using the unit cost you entered.",
            "No 'standard wastage %' is assumed — every figure comes from your own log.",
        ],
    }


def _inr(n):
    return "{:,.2f}".format(n)


def export_text(result, fmt):
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"])
        lines.append("")
        lines.append("**Total value lost:** Rs %s" % _inr(result["total_value_lost"]))
        lines.append("**Total qty:** %s" % _inr(result["total_qty"]))
        lines.append("")
        lines.append("## By reason")
        for k, v in result["by_reason"].items():
            lines.append("- %s: Rs %s" % (k, _inr(v)))
        lines.append("")
        lines.append("## Monthly summary")
        for k, v in result["by_month"].items():
            lines.append("- %s: Rs %s" % (k, _inr(v)))
        lines.append("")
        lines.append("## By item")
        for k, v in result["by_item"].items():
            lines.append("- %s: Rs %s" % (k, _inr(v)))
    else:
        lines.append(result["title"])
        lines.append("Total value lost: Rs %s" % _inr(result["total_value_lost"]))
        lines.append("Total qty: %s" % _inr(result["total_qty"]))
        lines.append("")
        for k, v in result["by_reason"].items():
            lines.append("%s: Rs %s" % (k, _inr(v)))
        lines.append("")
        for k, v in result["by_month"].items():
            lines.append("%s: Rs %s" % (k, _inr(v)))
    lines.append("")
    for f in result["footnotes"]:
        lines.append("- " + f)
    return "\n".join(lines) + "\n"
