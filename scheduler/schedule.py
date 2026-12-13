#!/usr/bin/env python3
"""Learning-companion scheduler: the single authority on what is reviewed when.

Standard library only. State lives in a learning-log folder:
  state.json     per-item scheduling state
  topics.json    topic -> score (0-100: how much of the topic is known and retained),
                 size (estimated key ideas in the whole topic), work_level, stage
  queue.json     approved new items waiting for a free slot (ordered)
  costs.json     learned minutes per question band
  schedule.json  planned calendar: date -> ordered item ids

Usage (all commands accept --log DIR and --today YYYY-MM-DD):
  schedule.py add ITEM_ID --topic TOPIC     queue a new item
  schedule.py promote ITEM_ID               move a queued item to the front
  schedule.py ingest SESSION.json           apply graded results, then replan
  schedule.py plan [--days 90]              rebuild schedule.json
  schedule.py today                         JSON {core, bonus, background}: today's questions, in order
  schedule.py observe TOPIC GRADE [--band N]  work-time evidence about a topic level
  schedule.py topics                        JSON: topic -> score, stage
  schedule.py size TOPIC N                  set how many key ideas the whole topic has
  schedule.py queue                         JSON: queued items with waiting days
  schedule.py drop ITEM_ID                  remove an item (pruning)
  schedule.py bonus accept|decline          record the answer to today's bonus offer
  schedule.py forecast [--days 30]          daily load and next review per topic
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

# Successful-review windows in days (any day inside is fine), indexed by step.
LADDER = [(1, 1), (2, 4), (5, 9), (15, 27), (40, 70), (90, 150)]
MISS_WINDOW = (3, 10)
GRADES = ("miss", "hard", "good", "easy")
# The learner-facing scale (review skill) and the scheduling grade each one maps to.
#   perfect   = no errors at all             correct = no errors, small imprecisions
#   imprecise = one imprecision that isn't small
#   partial   = correct, but doesn't cover everything the question asked
#   wrong     = everything else
GRADE_ALIASES = {"perfect": "easy", "correct": "good", "imprecise": "hard",
                 "partial": "hard", "wrong": "miss"}
ALL_GRADES = GRADES + tuple(GRADE_ALIASES)


def canonical_grade(grade: str) -> str:
    """Map a learner-facing grade (perfect/correct/...) to a scheduling grade."""
    g = GRADE_ALIASES.get(grade, grade)
    if g not in GRADES:
        raise ValueError(f"grade must be one of {ALL_GRADES}, got {grade!r}")
    return g

# Question bands: 0 = scaffolded (fill-step, reorder, explain-why, free recall)
#                 1 = production (mini-problem, what-breaks-if, compare, estimate, ...)
#                 2 = transfer (transfer, choose-the-method, critique, analogy, real code)
MAX_LEVEL = 2
DEFAULT_COSTS = {"0": 0.75, "1": 1.5, "2": 2.0}  # minutes per question
COST_ALPHA = 0.3  # learning rate for cost estimates

DEFAULT_BUDGET = 5.0  # minutes per day
DEFAULT_NEW_CAP = 2  # new items per day
NEW_HEADROOM = 0.8  # new items only fill up to this share of the budget

STAGES = [(75, "expert"), (50, "proficient"), (25, "developing"), (0, "novice")]
# Item level already gates the band; the topic stage only keeps experts off band 0.
BAND_LIMITS = {"novice": (0, 2), "developing": (0, 2), "proficient": (0, 2), "expert": (1, 2)}

# Topic score = knowledge, not quiz performance:
#   100 * sum(mastery of each idea) / max(size, number of ideas)
# An idea's mastery grows with the retention it has *proven*: the ladder step it
# reached (step 0 = remembered after 1 day ... step 5 = after 3-5 months). A fresh
# idea answered perfectly is still mostly unproven, so one good quiz moves little.
MASTERY = {-1: 0.0, 0: 0.15, 1: 0.3, 2: 0.45, 3: 0.65, 4: 0.85, 5: 1.0}
BACKGROUND_KNOWN = 0.3  # a background question answered well once: known, not yet proven
DEFAULT_TOPIC_SIZE = 40  # key ideas in a whole subject (about a university course)

# Work-time evidence (observe) keeps a separate level, used only to pick the
# explanation depth for topics with little review history.
GRADE_DELTA = {"miss": -8.0, "hard": 2.0, "good": 5.0, "easy": 8.0}
BAND_WEIGHT = {0: 0.6, 1: 1.0, 2: 1.4}


# ---------------------------------------------------------------- item state

def new_item_state(iid: str, topic: str, added: date) -> dict:
    return {"id": iid, "topic": topic, "added": str(added), "step": -1, "level": 0,
            "streak": 0, "misses": 0, "pref": "mid", "due_from": None, "due_to": None,
            "last_review": None, "history": []}


def apply_grade(item: dict, grade: str, day: date) -> dict:
    """Return the item's new state after a review graded `grade` on `day`."""
    grade = canonical_grade(grade)
    it = dict(item)
    step = it["step"]
    if grade == "miss":
        it["step"] = max(0, step - 1)
        it["level"] = max(0, it["level"] - 1)
        it["streak"] = 0
        it["misses"] += 1
        it["pref"] = "mid"
        lo, hi = MISS_WINDOW
    else:
        if grade == "hard":
            it["step"] = max(0, step)
            it["pref"] = "early"
            gain = 1
        else:
            it["step"] = min(step + 1, len(LADDER) - 1)
            it["pref"] = "late" if grade == "easy" else "mid"
            gain = 2 if grade == "easy" else 1
        it["streak"] += gain
        if it["streak"] >= 2:
            it["level"] = min(MAX_LEVEL, it["level"] + 1)
            it["streak"] = 0
        lo, hi = LADDER[it["step"]]
    it["due_from"] = str(day + timedelta(lo))
    it["due_to"] = str(day + timedelta(hi))
    it["last_review"] = str(day)
    return it


# ---------------------------------------------------------------- topics

def stage_of(score: float) -> str:
    for threshold, name in STAGES:
        if score >= threshold:
            return name
    return "novice"


def effective_band(level: int, stage: str) -> int:
    lo, hi = BAND_LIMITS[stage]
    return max(lo, min(hi, level))


def new_topic() -> dict:
    return {"score": 0.0, "size": DEFAULT_TOPIC_SIZE, "work_level": 0.0,
            "stage": "novice", "history": []}


def update_topic(topics: dict, topic: str, grade: str, band: int) -> None:
    """Work-time evidence (observe): moves work_level, never the knowledge score."""
    t = topics.setdefault(topic, new_topic())
    w = t.get("work_level", 0.0)
    delta = GRADE_DELTA[canonical_grade(grade)] * BAND_WEIGHT.get(band, 1.0)
    if delta > 0:
        delta *= 1 - w / 110  # diminishing gains near the top
    t["work_level"] = round(max(0.0, min(100.0, w + delta)), 2)
    t["stage"] = stage_of(max(t.get("score", 0.0), t["work_level"]))


def knowledge_scores(state: dict, background_asked: list | None = None) -> None:
    """Recompute every topic's knowledge score and stage from the items' proven
    retention (plus background questions answered well, which have no item)."""
    topics = state.setdefault("topics", {})
    mastery: dict[str, list] = {}
    for it in state["items"].values():
        mastery.setdefault(it["topic"], []).append(MASTERY[it["step"]])
    for r in background_asked or []:
        if r.get("item") not in state["items"] and canonical_grade(r["grade"]) in ("good", "easy"):
            mastery.setdefault(r["topic"], []).append(BACKGROUND_KNOWN)
    for name in set(topics) | set(mastery):
        t = topics.setdefault(name, new_topic())
        for k, v in new_topic().items():
            t.setdefault(k, v)
        ms = mastery.get(name, [])
        t["score"] = round(100 * sum(ms) / max(t["size"], len(ms), 1), 1)
        # the stage sets question bands and explanation depth: work evidence counts too
        t["stage"] = stage_of(max(t["score"], t["work_level"]))


def topic_stage(state: dict, topic: str) -> str:
    return state.get("topics", {}).get(topic, {}).get("stage", "novice")


def item_band(state: dict, item: dict) -> int:
    return effective_band(item["level"], topic_stage(state, item["topic"]))


def item_cost(state: dict, item: dict) -> float:
    return state["costs"][str(item_band(state, item))]


# ---------------------------------------------------------------- planner

def _d(s: str) -> date:
    return date.fromisoformat(s)


def _pref_rank(day: date, lo: date, hi: date, pref: str) -> float:
    """0 = ideal position inside the window, 1 = worst."""
    span = max((hi - lo).days, 1)
    pos = (day - lo).days / span
    return {"early": pos, "late": 1 - pos, "mid": abs(pos - 0.5) * 2}[pref]


def plan(state: dict, today: date, days: int = 90, budget: float = DEFAULT_BUDGET,
         new_cap: int = DEFAULT_NEW_CAP, today_budget: float | None = None,
         today_new_cap: int | None = None, new_budget: float | None = None) -> dict:
    """Assign every scheduled item a date, then release queued new items. Returns
    {iso_date: [ordered item ids]} covering at least `days` days from `today`.
    `budget` is the expected daily capacity in minutes; `today_budget` and
    `today_new_cap` override it for today only (used to build the bonus block).
    `new_budget` (default `budget`) is the capacity new items may fill on future days:
    reviews are planned against the guaranteed base, intake against the expected one."""
    def cap(day):
        return today_budget if (day == today and today_budget is not None) else budget

    def ncap(day):
        return today_new_cap if (day == today and today_new_cap is not None) else new_cap
    load: dict[date, float] = {}
    topics_on: dict[date, dict] = {}
    placed: dict[date, list] = {}

    def put(it, day):
        c = item_cost(state, it)
        load[day] = load.get(day, 0.0) + c
        topics_on.setdefault(day, {})
        topics_on[day][it["topic"]] = topics_on[day].get(it["topic"], 0) + 1
        placed.setdefault(day, []).append(it["id"])

    def fits(it, day, share=1.0, limit=None):
        return load.get(day, 0.0) + item_cost(state, it) <= (limit or cap(day)) * share + 1e-9

    def new_limit(day):
        return cap(day) if (day == today or new_budget is None) else new_budget

    reviews = [it for it in state["items"].values() if it.get("due_to")]
    overdue = [it for it in reviews if _d(it["due_to"]) < today]
    on_time = [it for it in reviews if _d(it["due_to"]) >= today]

    # 1. Overdue: most overdue relative to its interval first, first day with room.
    def urgency(it):
        last = _d(it["last_review"]) if it.get("last_review") else _d(it["due_from"])
        interval = max((_d(it["due_to"]) - last).days, 1)
        return -(today - _d(it["due_to"])).days / interval

    for it in sorted(overdue, key=lambda i: (urgency(i), i["id"])):
        day = today
        while not fits(it, day) and day < today + timedelta(days):
            day += timedelta(1)
        put(it, day)

    # 2. On time: earliest deadline first, best-scoring day inside the window.
    for it in sorted(on_time, key=lambda i: (i["due_to"], i["due_from"], i["id"])):
        lo = max(_d(it["due_from"]), today)
        hi = _d(it["due_to"])
        window = [lo + timedelta(k) for k in range((hi - lo).days + 1)]
        ok = [d for d in window if fits(it, d)]
        if ok:
            def score(d):
                return (topics_on.get(d, {}).get(it["topic"], 0) * 1.0
                        + load.get(d, 0.0) / cap(d)
                        + 0.3 * _pref_rank(d, lo, hi, it.get("pref", "mid")))
            put(it, min(ok, key=lambda d: (score(d), d)))
            continue
        # No room in the window: slip to the first later day with room. A slightly
        # late review costs little; an overloaded day threatens the daily habit.
        day = hi + timedelta(1)
        while not fits(it, day) and day < today + timedelta(days):
            day += timedelta(1)
        put(it, day)

    # 3. New items from the queue: at most new_cap per day, only into spare room,
    #    keeping headroom for the reviews they will generate.
    queue = [state["items"][q] for q in state.get("queue", []) if q in state["items"]]
    day, qi = today, 0
    while qi < len(queue) and day < today + timedelta(days):
        released = 0
        while (qi < len(queue) and released < ncap(day)
               and fits(queue[qi], day, NEW_HEADROOM, new_limit(day))):
            put(queue[qi], day)
            qi += 1
            released += 1
        day += timedelta(1)

    items = state["items"]
    return {str(d): order_day(ids, items) for d, ids in sorted(placed.items())}


def order_day(ids: list, items: dict) -> list:
    """Interleave topics so no two consecutive items share a topic when avoidable."""
    by_topic: dict[str, list] = {}
    for i in ids:
        by_topic.setdefault(items[i]["topic"], []).append(i)
    out, prev = [], None
    while by_topic:
        choices = sorted(by_topic, key=lambda t: (-len(by_topic[t]), t))
        pick = next((t for t in choices if t != prev), choices[0])
        out.append(by_topic[pick].pop(0))
        if not by_topic[pick]:
            del by_topic[pick]
        prev = pick
    return out


def insert_mixed(rows: list, extra: dict) -> list:
    """Insert `extra` where it best breaks up runs of the same topic: between two
    neighbours that share a topic if there are any (closest to the middle), else
    the middle. Returns a new list."""
    if not rows:
        return [extra]
    mid = len(rows) / 2
    gaps = [k for k in range(1, len(rows)) if rows[k - 1]["topic"] == rows[k]["topic"]
            and extra["topic"] != rows[k]["topic"]]
    k = min(gaps, key=lambda k: (abs(k - mid), k)) if gaps else (len(rows) + 1) // 2
    return rows[:k] + [extra] + rows[k:]


# ---------------------------------------------------------------- store

class Store:
    FILES = {"items": "state.json", "topics": "topics.json", "queue": "queue.json",
             "costs": "costs.json"}

    CONFIG_DEFAULTS = {"base_budget": DEFAULT_BUDGET, "bonus_budget": 5.0, "bonus_rate": 0.5,
                       "bonus_queue_threshold": 8, "new_cap": DEFAULT_NEW_CAP, "horizon_days": 90,
                       # background knowledge: a fresh question on one of these topics
                       # every `background_every` days, mixed into the review
                       "background_topics": [], "background_every": 2}
    BONUS_ALPHA = 0.2

    def __init__(self, log_dir):
        self.dir = Path(log_dir)
        defaults = {"items": {}, "topics": {}, "queue": [], "costs": dict(DEFAULT_COSTS)}
        self.state = {}
        for key, name in self.FILES.items():
            p = self.dir / name
            self.state[key] = json.loads(p.read_text()) if p.exists() else defaults[key]
        p = self.dir / "config.json"
        self.config = dict(self.CONFIG_DEFAULTS) | (json.loads(p.read_text()) if p.exists() else {})
        p = self.dir / "schedule.json"
        self.schedule = json.loads(p.read_text()) if p.exists() else {}

    def save(self):
        knowledge_scores(self.state, self.config.get("background_asked"))
        self.dir.mkdir(parents=True, exist_ok=True)
        for key, name in self.FILES.items():
            (self.dir / name).write_text(json.dumps(self.state[key], indent=2, sort_keys=True) + "\n")
        (self.dir / "schedule.json").write_text(json.dumps(self.schedule, indent=2) + "\n")
        (self.dir / "config.json").write_text(json.dumps(self.config, indent=2, sort_keys=True) + "\n")

    # adaptive budget: future days are planned with the bonus you usually take
    def planning_budget(self):
        c = self.config
        return c["base_budget"] + c["bonus_rate"] * c["bonus_budget"]

    def record_bonus(self, accepted: bool):
        r = self.config["bonus_rate"]
        self.config["bonus_rate"] = round((1 - self.BONUS_ALPHA) * r + self.BONUS_ALPHA * float(accepted), 3)

    def bonus_offered(self):
        return len(self.state["queue"]) >= self.config["bonus_queue_threshold"]

    def add_item(self, iid, topic, today):
        if iid in self.state["items"]:
            raise ValueError(f"item {iid!r} already exists")
        self.state["items"][iid] = new_item_state(iid, topic, today)
        self.state["queue"].append(iid)

    def drop(self, iid):
        """Remove an item entirely (pruning). Its Markdown file is the caller's job."""
        del self.state["items"][iid]
        if iid in self.state["queue"]:
            self.state["queue"].remove(iid)
        self.schedule = {d: [i for i in ids if i != iid] for d, ids in self.schedule.items()}

    def queue_ages(self, today):
        return [{"item": q, "topic": self.state["items"][q]["topic"],
                 "waiting_days": (today - _d(self.state["items"][q]["added"])).days}
                for q in self.state["queue"]]

    def promote(self, iid):
        self.state["queue"].remove(iid)
        self.state["queue"].insert(0, iid)

    def _start(self, today):
        """Planning starts tomorrow once today's session has been ingested."""
        done = self.config.get("last_session") == str(today)
        return today + timedelta(1) if done else today

    # background knowledge questions
    def background_due(self, today) -> dict | None:
        """The background topic to ask about today, or None. Due every
        `background_every` days; the topic asked longest ago (never first) wins."""
        c = self.config
        topics = c.get("background_topics") or []
        if not topics:
            return None
        last = c.get("background_last") or {}
        if last:
            latest = max(_d(d) for d in last.values())
            if (today - latest).days < max(1, int(c.get("background_every", 2))):
                return None
        topic = min(topics, key=lambda t: (last.get(t, ""), topics.index(t)))
        return {"topic": topic, "stage": self.state["topics"].get(topic, {}).get("stage", "novice"),
                "minutes": self.state["costs"].get("1", DEFAULT_COSTS["1"])}

    def _ingest_background(self, r: dict, day: date):
        """A background question has no item yet. Record it; if it wasn't answered
        well, turn it into an item scheduled like a reviewed one, so it comes back."""
        topic = r["topic"]
        grade = canonical_grade(r["grade"])
        band = r.get("band", 1)
        self.config.setdefault("background_last", {})[topic] = str(day)
        self.config.setdefault("background_asked", []).append(
            {"date": str(day), "topic": topic, "item": r.get("item"), "grade": r["grade"]})
        if grade in ("miss", "hard") and r.get("item"):
            iid = r["item"]
            it = self.state["items"].get(iid) or new_item_state(iid, topic, day)
            new = apply_grade(it, grade, day)
            new["history"] = it["history"] + [{"date": str(day), "grade": r["grade"],
                                               "band": band, "qtype": r.get("qtype")}]
            self.state["items"][iid] = new

    def ingest(self, session: dict):
        day = _d(session["date"])
        self.config["last_session"] = max(self.config.get("last_session") or "", str(day))
        for r in session["results"]:
            if r.get("background"):
                self._ingest_background(r, day)
                continue
            it = self.state["items"][r["item"]]
            band = r.get("band", item_band(self.state, it))
            new = apply_grade(it, r["grade"], day)
            new["history"] = it["history"] + [{"date": str(day), "grade": r["grade"],
                                               "band": band, "qtype": r.get("qtype")}]
            self.state["items"][r["item"]] = new
            if r["item"] in self.state["queue"]:
                self.state["queue"].remove(r["item"])
            if r.get("minutes") is not None:
                k = str(band)
                c = self.state["costs"].get(k, DEFAULT_COSTS[k])
                self.state["costs"][k] = round((1 - COST_ALPHA) * c + COST_ALPHA * r["minutes"], 3)
        knowledge_scores(self.state, self.config.get("background_asked"))

    def replan(self, today, days=None, budget=None, new_cap=None):
        today = self._start(today)
        self.schedule = plan(self.state, today, days or self.config["horizon_days"],
                             budget if budget is not None else self.config["base_budget"],
                             new_cap if new_cap is not None else self.config["new_cap"],
                             today_budget=self.config["base_budget"],
                             new_budget=self.planning_budget())
        return self.schedule

    def today(self, today):
        """Today's items: `core` always fits the base budget; `bonus` is the optional
        extra block, offered only while the new-item queue is long."""
        c = self.config
        if self._start(today) != today:  # today's review is already done
            return {"core": [], "bonus": [], "background": None, "bonus_offered": False,
                    "queue": len(self.state["queue"]), "done_today": True}
        bonus = self.bonus_offered()
        full = plan(self.state, today, c["horizon_days"], c["base_budget"], c["new_cap"],
                    today_budget=c["base_budget"] + (c["bonus_budget"] if bonus else 0),
                    today_new_cap=c["new_cap"] * (2 if bonus else 1),
                    new_budget=self.planning_budget()).get(str(today), [])
        rows = []
        for iid in full:
            it = self.state["items"][iid]
            rows.append({"item": iid, "topic": it["topic"], "band": item_band(self.state, it),
                         "stage": topic_stage(self.state, it["topic"]),
                         "new": it["step"] == -1 and not it.get("last_review"),
                         "minutes": item_cost(self.state, it),
                         "misses": it["misses"], "file": f"items/{it['topic']}/{iid}.md"})
        core, extra, used = [], [], 0.0
        # Core gets the most urgent reviews first (window closing soonest); reviews with
        # slack and new items go to the bonus, so declining it costs no lateness.
        due = lambda r: self.state["items"][r["item"]]["due_to"] or "9999"
        for r in sorted(rows, key=lambda r: (r["new"], due(r))):
            if used + r["minutes"] <= c["base_budget"] + 1e-9 and (not r["new"] or
                    sum(x["new"] for x in core) < c["new_cap"]):
                core.append(r); used += r["minutes"]
            else:
                extra.append(r)
        items = self.state["items"]
        order = lambda rs: [next(r for r in rs if r["item"] == i)
                            for i in order_day([r["item"] for r in rs], items)]
        core = order(core)
        bg = self.background_due(today)
        if bg:  # one fresh question, placed where it best breaks up same-topic runs
            core = insert_mixed(core, {"item": None, "background": True, "topic": bg["topic"],
                                       "band": None, "stage": bg["stage"], "new": True,
                                       "minutes": bg["minutes"], "misses": 0, "file": None})
        return {"core": core, "bonus": order(extra) if bonus else [],
                "background": bg["topic"] if bg else None,
                "bonus_offered": bonus and bool(extra), "queue": len(self.state["queue"])}

    def forecast(self, today, days=30):
        lines = ["date        items  minutes"]
        for k in range(days):
            d = str(today + timedelta(k))
            ids = self.schedule.get(d, [])
            mins = sum(item_cost(self.state, self.state["items"][i]) for i in ids)
            lines.append(f"{d}  {len(ids):5d}  {mins:7.2f}")
        lines += ["", "topic             stage        score  next review"]
        nxt = {}
        for d, ids in sorted(self.schedule.items()):
            for i in ids:
                nxt.setdefault(self.state["items"][i]["topic"], d)
        for t in sorted({it["topic"] for it in self.state["items"].values()}):
            info = self.state["topics"].get(t, {"stage": "novice", "score": 0})
            lines.append(f"{t:17s} {info['stage']:12s} {info['score']:5.1f}  {nxt.get(t, '-')}")
        lines.append(f"\nqueued new items: {len(self.state['queue'])}")
        return "\n".join(lines)


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--log", default=argparse.SUPPRESS, help="learning-log folder (default: .)")
    common.add_argument("--today", default=argparse.SUPPRESS, help="YYYY-MM-DD (default: today)")
    ap.add_argument("--log", default=".")
    ap.add_argument("--today", default=str(date.today()))
    sub = ap.add_subparsers(dest="cmd", required=True)
    _add_parser = sub.add_parser
    sub.add_parser = lambda name, **kw: _add_parser(name, parents=[common], **kw)
    a = sub.add_parser("add"); a.add_argument("item"); a.add_argument("--topic", required=True)
    p = sub.add_parser("promote"); p.add_argument("item")
    i = sub.add_parser("ingest"); i.add_argument("session")
    pl = sub.add_parser("plan"); pl.add_argument("--days", type=int, default=None)
    pl.add_argument("--budget", type=float, default=None)
    pl.add_argument("--new-cap", type=int, default=None)
    sub.add_parser("today")
    o = sub.add_parser("observe", help="record work-time evidence about a topic")
    o.add_argument("topic"); o.add_argument("grade", choices=ALL_GRADES)
    o.add_argument("--band", type=int, default=1)
    sub.add_parser("topics", help="JSON of topic scores and stages")
    sz = sub.add_parser("size", help="set how many key ideas the whole topic has")
    sz.add_argument("topic"); sz.add_argument("n", type=int)
    dr = sub.add_parser("drop", help="remove an item (pruning)"); dr.add_argument("item")
    sub.add_parser("queue", help="JSON of queued items with waiting days")
    b = sub.add_parser("bonus"); b.add_argument("answer", choices=["accept", "decline"])
    f = sub.add_parser("forecast"); f.add_argument("--days", type=int, default=30)
    args = ap.parse_args(argv)

    today = _d(args.today)
    store = Store(args.log)
    if args.cmd == "add":
        store.add_item(args.item, args.topic, today)
        store.replan(today)
    elif args.cmd == "promote":
        store.promote(args.item)
        store.replan(today)
    elif args.cmd == "ingest":
        store.ingest(json.loads(Path(args.session).read_text()))
        store.replan(today)
    elif args.cmd == "plan":
        store.replan(today, args.days, args.budget, args.new_cap)
    elif args.cmd == "observe":
        update_topic(store.state["topics"], args.topic, args.grade, args.band)
    elif args.cmd == "drop":
        store.drop(args.item)
        store.replan(today)
    elif args.cmd == "queue":
        print(json.dumps(store.queue_ages(today), indent=2))
    elif args.cmd == "size":
        store.state["topics"].setdefault(args.topic, new_topic())["size"] = max(1, args.n)
    elif args.cmd == "topics":
        knowledge_scores(store.state, store.config.get("background_asked"))
        print(json.dumps({t: {"score": v["score"], "stage": v["stage"], "size": v["size"],
                              "ideas": sum(1 for i in store.state["items"].values() if i["topic"] == t)}
                          for t, v in sorted(store.state["topics"].items())}, indent=2))
    elif args.cmd == "bonus":
        store.record_bonus(args.answer == "accept")
        store.replan(today)
    elif args.cmd == "today":
        print(json.dumps(store.today(today), indent=2))
    elif args.cmd == "forecast":
        print(store.forecast(today, args.days))
    store.save()
    return 0


if __name__ == "__main__":
    sys.exit(main())
