"""Step 0c (run by scripts/build_data.py). Write the two price tables, from lib/prices.py and
data/prompt_lengths.csv.

data/price_history.csv: everything lib/prices.py records, one row per model, seller and
price period. Each row gives the model (its release date, developer and collection service),
the seller and its role under the rule (the collection service, the developer's own service,
or Together AI as the fallback), the seller's first and last day on sale with sources, the day the seller removed it
from sale (also when that came after January 2025), the period the
price was in force, the list price, the prompt length the price is applied to (tokens or
characters, whichever the seller charged by), the price per 1,000 questions over the
whole benchmark and over each supercategory and subject, the days on which the rule picks
that row, and the days the model is in the markets. A model that is
in no market (no seller) has one row with its reason. data/RULES.md explains every
column and rule.

data/prices_by_market.csv: one row per model and market date (the five quarterly dates in
prices.MARKET_DATES), with the seller the rule picked, the list price and its unit, the
prompt length used, the cost per 1,000 questions in dollars (over the whole benchmark,
then over each of the 4 supercategories and the 57 subjects), and the source of the price.
A model that no seller sold on a date has an empty cost.

Days are counted from each model's first offer to LAST_DAY (2025-01-01), the last market
date.

Run from the repo root:  python scripts/price_table.py
"""
from __future__ import annotations

import csv
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import prices          # noqa: E402
from lib.data import DATA       # noqa: E402

LAST_DAY = date(2025, 1, 1)
ROLE = {"collection": "collection service", "developer": "developer's own service", "together": "Together AI (fallback)"}
UNIT = {"token": "$ per 1M tokens", "char": "$ per 1,000 characters"}
# one cost column per group of questions after the whole benchmark: the four
# supercategories, then the 57 subjects in alphabetical order
GROUP_COLS = {g: "cost_per_1k_" + g.replace(":", "_") for g in prices.GROUPS[1:]}


def group_costs(m, picked):
    """Price per 1,000 questions of each supercategory and subject, for one (offer, row)."""
    return {col: per_1k(prices._cost(m, picked, g)) for g, col in GROUP_COLS.items()}


def per_1k(dollars_per_question):
    """Price per 1,000 questions, to six significant digits."""
    return float(f"{dollars_per_question * 1000:.6g}")


def removed_from_sale(o):
    """The first day the seller no longer sold the model to new customers, when known.
    For offers that ended by 2025-01-01 it is the day after the offer's last day; for
    later withdrawals, the date the seller's notice gives (the last date in the source)."""
    if o["end"]:
        return (o["end"] + timedelta(1)).isoformat()
    if "later moved to 2025-04" in o["end_src"]:
        return "2025-04 (first set for 2025-02-15)"
    later = [d for d in re.findall(r"\d{4}-\d{2}-\d{2}", o["end_src"]) if d > "2025-01-01"]
    return later[-1] if later else ""


def ranges(days):
    """Sorted dates -> 'first to last; first to last' over runs of consecutive days."""
    out, run = [], []
    for d in days:
        if run and (d - run[-1]).days != 1:
            out.append(run)
            run = []
        run.append(d)
    if run:
        out.append(run)
    return "; ".join(r[0].isoformat() if len(r) == 1 else f"{r[0]} to {r[-1]}" for r in out)


def history():
    rows = []
    for m, spec in prices.MODELS.items():
        base = dict(model=m, developer=spec["developer"], open_weights="yes" if spec["open"] else "no",
                    released=spec["release"].isoformat(), released_source=spec["release_src"],
                    collection_service=spec["collection_service"])
        if not spec["offers"]:
            rows.append(dict(base, in_markets="never", note=spec["note"]))
            continue
        first = min(o["start"] for o in spec["offers"])
        days = [first + timedelta(k) for k in range((LAST_DAY - first).days + 1)]
        picked = {}
        for d in days:
            pk = prices.seller_on(m, d)
            if pk:
                picked.setdefault((id(pk[0]), pk[1][0]), []).append(d)
        in_markets = ranges([d for v in picked.values() for d in v]) if picked else "never"
        for o in spec["offers"]:
            for i, (start, p_in, p_out, src) in enumerate(o["prices"]):
                nxt = o["prices"][i + 1][0] - timedelta(1) if i + 1 < len(o["prices"]) else None
                until = min(x for x in (nxt, o["end"]) if x) if (nxt or o["end"]) else None
                n = prices.LENGTHS[m]
                length = n["tokens"] if o["unit"] == "token" else n["chars"]
                cost = prices._cost(m, (o, (start, p_in, p_out, src)))
                rows.append(dict(**group_costs(m, (o, (start, p_in, p_out, src))), **dict(
                    base, seller=o["seller"], role=ROLE[o["role"]], unit=UNIT[o["unit"]],
                    seller_first_day=o["start"].isoformat(), seller_first_day_source=o["start_src"],
                    seller_last_day=o["end"].isoformat() if o["end"] else "",
                    seller_last_day_source=o["end_src"], removed_from_sale=removed_from_sale(o),
                    price_from=start.isoformat(), price_until=until.isoformat() if until else "",
                    input_price=p_in, output_price=p_out,
                    prompt_length=round(length, 2), output_length=prices.OUTPUT_TOKENS,
                    cost_per_1k_questions=per_1k(cost),
                    stand_in="yes" if src.startswith("stand-in") else "", price_source=src,
                    days_rule_picks_this_price=ranges(picked.get((id(o), start), [])),
                    in_markets=in_markets, note=spec["note"])))
    cols = ["model", "developer", "open_weights", "released", "released_source", "collection_service", "in_markets",
            "seller", "role", "unit", "seller_first_day", "seller_first_day_source", "seller_last_day",
            "seller_last_day_source", "removed_from_sale", "price_from", "price_until", "input_price", "output_price",
            "prompt_length", "output_length", "cost_per_1k_questions", "stand_in", "price_source",
            "days_rule_picks_this_price", "note"] + list(GROUP_COLS.values())
    with open(DATA / "price_history.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, restval="")
        w.writeheader()
        w.writerows(rows)
    print(f"price_history.csv: {len(rows)} rows, {len(prices.MODELS)} models")


def main():
    rows = []
    for m, spec in prices.MODELS.items():
        for when in prices.MARKET_DATES:
            picked = prices.seller_on(m, when)
            row = dict(model=m, market=when.isoformat(), seller="", role="", unit="", input_price="",
                       output_price="", prompt_length="", cost_per_1k_questions="", stand_in="", source="",
                       **{col: "" for col in GROUP_COLS.values()})
            if picked:
                o, (_, p_in, p_out, src) = picked
                n = prices.LENGTHS[m]
                row.update(seller=o["seller"], role=o["role"],
                           unit="$ per 1M tokens" if o["unit"] == "token" else "$ per 1,000 characters",
                           input_price=p_in, output_price=p_out,
                           prompt_length=round(n["tokens"] if o["unit"] == "token" else n["chars"], 2),
                           cost_per_1k_questions=per_1k(prices.cost_per_query(m, when)),
                           stand_in="yes" if src.startswith("stand-in") else "", source=src,
                           **group_costs(m, picked))
            rows.append(row)
    with open(DATA / "prices_by_market.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for when in prices.MARKET_DATES:
        print(when, len(prices.menu(when)), "models on sale")
    history()


if __name__ == "__main__":
    main()
