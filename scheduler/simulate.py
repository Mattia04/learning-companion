#!/usr/bin/env python3
"""Simulate N days of use with random grades and print daily load stats.

  python3 scheduler/simulate.py [--days 180] [--per-day 2] [--seed 1]
"""
import argparse
import random
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import schedule as S  # noqa: E402


def run(days=180, per_day=2, seed=1, skip=()):
    rng = random.Random(seed)
    st = {"items": {}, "queue": [], "costs": dict(S.DEFAULT_COSTS), "topics": {}}
    topics = ["ode", "monte-carlo", "git", "linalg", "quantum", "cpp"]
    d0, k, rows = date(2027, 1, 1), 0, []
    for day in range(days):
        today = d0 + timedelta(day)
        for _ in range(per_day):
            iid = f"i{k}"; k += 1
            st["items"][iid] = S.new_item_state(iid, rng.choice(topics), added=today)
            st["queue"].append(iid)
        if day in skip:
            rows.append((str(today), 0, 0.0, 0, len(st["queue"]))); continue
        todays = S.plan(st, today, days=30).get(str(today), [])
        mins = sum(S.item_cost(st, st["items"][i]) for i in todays)
        new = sum(1 for i in todays if i in st["queue"])
        for iid in todays:
            g = rng.choices(["miss", "hard", "good", "easy"], [15, 20, 50, 15])[0]
            band = S.item_band(st, st["items"][iid])
            st["items"][iid] = S.apply_grade(st["items"][iid], g, today)
            S.update_topic(st["topics"], st["items"][iid]["topic"], g, band)
            if iid in st["queue"]:
                st["queue"].remove(iid)
        rows.append((str(today), len(todays), mins, new, len(st["queue"])))
    return rows, st


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=180)
    ap.add_argument("--per-day", type=int, default=2)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rows, st = run(a.days, a.per_day, a.seed, skip=range(60, 65))
    for r in rows[::10] + rows[58:68]:
        print("%s  items=%2d  min=%4.2f  new=%d  queue=%d" % r)
    active = [r for r in rows if r[1]]
    print(f"\nmax load {max(r[2] for r in rows):.2f} min, mean {sum(r[2] for r in active)/len(active):.2f} min, "
          f"reviewed items {sum(r[1] for r in rows)}, introduced {sum(r[3] for r in rows)}")
    print({t: (v['stage'], v['score']) for t, v in st['topics'].items()})
