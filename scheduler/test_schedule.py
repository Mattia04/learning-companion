"""Tests for the learning-companion scheduler."""
from datetime import date, timedelta
import json
import random
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import schedule as S  # noqa: E402

D0 = date(2027, 1, 1)


def new_item(iid, topic="t", step=-1, level=0):
    return S.new_item_state(iid, topic, added=D0) | {"step": step, "level": level}


# ---------- apply_grade: window ladder ----------

def test_good_on_new_item_gives_one_day_window():
    it = S.apply_grade(new_item("a"), "good", D0)
    assert (it["due_from"], it["due_to"]) == (str(D0 + timedelta(1)), str(D0 + timedelta(1)))
    assert it["step"] == 0


def test_successive_goods_follow_flexible_ladder():
    it = new_item("a")
    day = D0
    expected = [(1, 1), (2, 4), (5, 9), (15, 27), (40, 70), (90, 150), (90, 150)]
    for lo, hi in expected:
        it = S.apply_grade(it, "good", day)
        assert date.fromisoformat(it["due_from"]) == day + timedelta(lo)
        assert date.fromisoformat(it["due_to"]) == day + timedelta(hi)
        day = date.fromisoformat(it["due_from"])


def test_miss_gives_3_to_10_day_window_and_steps_down():
    it = new_item("a", step=3, level=2)
    it = S.apply_grade(it, "miss", D0)
    assert it["due_from"] == str(D0 + timedelta(3))
    assert it["due_to"] == str(D0 + timedelta(10))
    assert it["step"] == 2
    assert it["level"] == 1
    assert it["misses"] == 1


def test_hard_keeps_step_and_prefers_early():
    it = S.apply_grade(new_item("a", step=2), "hard", D0)
    assert it["step"] == 2
    assert it["pref"] == "early"
    assert it["due_from"] == str(D0 + timedelta(5))


def test_easy_advances_and_prefers_late():
    it = S.apply_grade(new_item("a", step=1), "easy", D0)
    assert it["step"] == 2
    assert it["pref"] == "late"


def test_question_level_climbs_after_two_successes_and_caps():
    it = new_item("a")
    it = S.apply_grade(it, "good", D0)
    assert it["level"] == 0
    it = S.apply_grade(it, "good", D0)
    assert it["level"] == 1
    for _ in range(10):
        it = S.apply_grade(it, "easy", D0)
    assert it["level"] == S.MAX_LEVEL


def test_invalid_grade_rejected():
    with pytest.raises(ValueError):
        S.apply_grade(new_item("a"), "great", D0)


# ---------- topic levels ----------

def test_observe_moves_work_level_and_stage_but_not_knowledge():
    topics = {}
    S.update_topic(topics, "ode", "good", band=1)
    assert topics["ode"]["work_level"] > 0 and topics["ode"]["score"] == 0
    before = topics["ode"]["work_level"]
    S.update_topic(topics, "ode", "miss", band=1)
    assert topics["ode"]["work_level"] < before
    for _ in range(100):
        S.update_topic(topics, "ode", "easy", band=2)
    assert topics["ode"]["work_level"] <= 100
    assert topics["ode"]["stage"] == "expert"
    assert topics["ode"]["score"] == 0


def test_knowledge_is_coverage_times_proven_retention():
    st = {"items": {f"i{k}": new_item("i%d" % k, "law", step=1) for k in range(6)}, "topics": {}}
    S.knowledge_scores(st)
    t = st["topics"]["law"]
    # 6 ideas remembered over a few days, out of a 40-idea subject: well under 10
    assert t["score"] == round(100 * 6 * S.MASTERY[1] / S.DEFAULT_TOPIC_SIZE, 1)
    assert t["score"] < 10 and t["stage"] == "novice"
    st["topics"]["law"]["size"] = 6
    for it in st["items"].values():
        it["step"] = 5
    S.knowledge_scores(st)
    assert st["topics"]["law"]["score"] == 100.0


def test_one_great_session_moves_knowledge_little(tmp_path):
    """The 2026-12-13 case: a few good/easy answers took the old score from 28 to 48."""
    st = S.Store(tmp_path)
    for k in range(6):
        st.add_item(f"law-{k}", "law", D0)
    day = D0
    for _ in range(3):
        st.ingest({"date": str(day), "results": [
            {"item": f"law-{k}", "band": 1, "grade": "perfect"} for k in range(6)]})
        before = st.state["topics"]["law"]["score"]
        day += timedelta(1)
    st.ingest({"date": str(day), "results": [
        {"item": f"law-{k}", "band": 1, "grade": "perfect"} for k in range(6)]})
    assert st.state["topics"]["law"]["score"] - before < 6
    assert st.state["topics"]["law"]["score"] < 15


def test_stage_thresholds():
    assert S.stage_of(0) == "novice"
    assert S.stage_of(24.9) == "novice"
    assert S.stage_of(25) == "developing"
    assert S.stage_of(50) == "proficient"
    assert S.stage_of(75) == "expert"


def test_effective_band_respects_stage():
    # the item level sets the band; experts skip the easiest
    assert S.effective_band(2, "novice") == 2
    assert S.effective_band(0, "expert") == 1
    assert S.effective_band(1, "developing") == 1


# ---------- planner ----------

def _state(items, queue=()):
    return {"items": {i["id"]: i for i in items}, "queue": list(queue),
            "costs": dict(S.DEFAULT_COSTS), "topics": {}}


def _due(iid, topic, lo, hi, level=0, step=2):
    it = new_item(iid, topic, step=step, level=level)
    it["due_from"], it["due_to"] = str(D0 + timedelta(lo)), str(D0 + timedelta(hi))
    return it


def _flat(sched):
    return {iid: d for d, ids in sched.items() for iid in ids}


def test_every_item_scheduled_inside_its_window():
    items = [_due(f"i{k}", f"t{k % 3}", 2, 6) for k in range(6)]
    sched = S.plan(_state(items), D0, days=30)
    placed = _flat(sched)
    for it in items:
        d = date.fromisoformat(placed[it["id"]])
        assert date.fromisoformat(it["due_from"]) <= d <= date.fromisoformat(it["due_to"])


def test_no_day_over_budget_when_feasible():
    # 20 band-0 items (0.75 min each) in a 10-day window: 15 min over 10 days fits 5/day
    items = [_due(f"i{k}", f"t{k % 4}", 1, 10) for k in range(20)]
    st = _state(items)
    sched = S.plan(st, D0, days=30, budget=5.0)
    for d, ids in sched.items():
        load = sum(S.item_cost(st, st["items"][i]) for i in ids)
        assert load <= 5.0 + 1e-9, (d, load)


def test_load_is_spread_not_stacked_on_first_day():
    items = [_due(f"i{k}", f"t{k % 4}", 1, 10) for k in range(10)]
    sched = S.plan(_state(items), D0, days=30)
    assert max(len(v) for v in sched.values()) <= 3


def test_new_items_capped_per_day_and_rest_wait():
    queue = [f"n{k}" for k in range(5)]
    items = [new_item(i, f"t{k}") for k, i in enumerate(queue)]
    st = _state(items, queue)
    sched = S.plan(st, D0, days=10, new_cap=2)
    per_day = {}
    for d, ids in sched.items():
        per_day[d] = sum(1 for i in ids if i in queue)
    assert max(per_day.values()) <= 2
    assert per_day.get(str(D0), 0) == 2
    assert sum(per_day.values()) == 5


def test_same_topic_spread_across_days():
    items = [_due(f"i{k}", "same", 1, 6) for k in range(3)]
    items += [_due(f"o{k}", f"other{k}", 1, 6) for k in range(3)]
    sched = S.plan(_state(items), D0, days=30)
    for ids in sched.values():
        assert sum(1 for i in ids if i.startswith("i")) <= 1


def test_overdue_items_spread_without_pileup():
    # 5-day gap: 30 band-1 items (1.5 min) all overdue -> ~3/day, not 30 today
    items = [_due(f"i{k}", f"t{k % 5}", -10, -5, level=1) for k in range(30)]
    st = _state(items)
    sched = S.plan(st, D0, days=60, budget=5.0)
    for d, ids in sched.items():
        assert date.fromisoformat(d) >= D0
        load = sum(S.item_cost(st, st["items"][i]) for i in ids)
        assert load <= 5.0 + 1e-9


def test_full_window_slips_later_instead_of_overloading():
    # day 0 and day 1 full of overdue work; an on-time item due day 0-1 must slip, not overload
    items = [_due(f"o{k}", f"t{k}", -6, -5, level=1) for k in range(6)]  # 9 min overdue
    items.append(_due("tight", "z", 0, 1, level=1))
    st = _state(items)
    sched = S.plan(st, D0, days=30, budget=5.0)
    for d, ids in sched.items():
        assert sum(S.item_cost(st, st["items"][i]) for i in ids) <= 5.0 + 1e-9, d
    assert "tight" in _flat(sched)


def test_simulation_with_a_five_day_gap_stays_within_budget():
    sys.path.insert(0, str(Path(__file__).parent))
    import simulate
    rows, _ = simulate.run(days=120, per_day=2, seed=3, skip=range(40, 45))
    assert max(r[2] for r in rows) <= 5.0 + 1e-9


def test_overdue_priority_most_overdue_relative_to_interval_first():
    a = _due("long", "x", -3, -2, step=5)    # interval ~150 days, slightly late
    b = _due("short", "y", -3, -2, step=0)   # interval 1 day, very late relative
    a["last_review"] = str(D0 - timedelta(150))
    b["last_review"] = str(D0 - timedelta(4))
    st = _state([a, b])
    st["costs"] = {"0": 4.0, "1": 4.0, "2": 4.0}  # only one fits per day
    sched = S.plan(st, D0, days=10, budget=5.0)
    assert sched[str(D0)] == ["short"]


# ---------- ordering within a day ----------

def test_order_day_avoids_back_to_back_topics():
    items = {"a1": {"topic": "a"}, "a2": {"topic": "a"}, "a3": {"topic": "a"},
             "b1": {"topic": "b"}, "b2": {"topic": "b"}, "c1": {"topic": "c"}}
    order = S.order_day(list(items), items)
    topics = [items[i]["topic"] for i in order]
    assert all(x != y for x, y in zip(topics, topics[1:]))
    assert sorted(order) == sorted(items)


# ---------- ingest ----------

def test_ingest_updates_items_topics_costs_and_queue(tmp_path):
    store = S.Store(tmp_path)
    store.add_item("n1", "ode", today=D0)
    assert store.state["queue"] == ["n1"]
    session = {"date": str(D0), "results": [
        {"item": "n1", "band": 0, "grade": "good", "minutes": 2.0}]}
    store.ingest(session)
    it = store.state["items"]["n1"]
    assert it["step"] == 0 and it["last_review"] == str(D0)
    assert "n1" not in store.state["queue"]
    assert store.state["topics"]["ode"]["score"] > 0
    assert store.state["costs"]["0"] > S.DEFAULT_COSTS["0"]  # learned from 2.0 min
    assert len(it["history"]) == 1


def test_store_roundtrip(tmp_path):
    store = S.Store(tmp_path)
    store.add_item("n1", "ode", today=D0)
    store.save()
    again = S.Store(tmp_path)
    assert again.state["items"]["n1"]["topic"] == "ode"
    assert (tmp_path / "topics.json").exists()
    assert (tmp_path / "queue.json").exists()


def test_today_lists_items_with_band_and_stage(tmp_path):
    store = S.Store(tmp_path)
    store.add_item("n1", "ode", today=D0)
    store.add_item("n2", "git", today=D0)
    store.replan(D0)
    out = store.today(D0)["core"]
    assert {r["item"] for r in out} == {"n1", "n2"}
    assert all({"topic", "band", "stage", "new"} <= set(r) for r in out)


# ---------- adaptive budget ----------

def _store_with_queue(tmp_path, n):
    store = S.Store(tmp_path)
    for k in range(n):
        store.add_item(f"n{k}", f"t{k % 4}", today=D0)
    return store


def test_no_bonus_when_queue_short(tmp_path):
    store = _store_with_queue(tmp_path, 3)
    store.replan(D0)
    assert store.today(D0)["bonus"] == []


def test_bonus_offered_when_queue_long_and_core_fits_base(tmp_path):
    store = _store_with_queue(tmp_path, 20)
    store.replan(D0)
    out = store.today(D0)
    core_min = sum(r["minutes"] for r in out["core"])
    bonus_min = sum(r["minutes"] for r in out["bonus"])
    assert core_min <= store.config["base_budget"] + 1e-9
    assert 0 < bonus_min <= store.config["bonus_budget"] + 1e-9
    core_ids = {r["item"] for r in out["core"]}
    assert not core_ids & {r["item"] for r in out["bonus"]}


def test_bonus_answers_move_acceptance_rate(tmp_path):
    store = _store_with_queue(tmp_path, 1)
    r0 = store.config["bonus_rate"]
    store.record_bonus(True)
    assert store.config["bonus_rate"] > r0
    store.record_bonus(False)
    store.record_bonus(False)
    assert store.config["bonus_rate"] < r0


def test_future_capacity_uses_expected_bonus(tmp_path):
    store = _store_with_queue(tmp_path, 1)
    store.config["bonus_rate"] = 0.0
    assert store.planning_budget() == store.config["base_budget"]
    store.config["bonus_rate"] = 0.5
    assert store.planning_budget() == store.config["base_budget"] + 0.5 * store.config["bonus_budget"]


def test_config_persists(tmp_path):
    store = _store_with_queue(tmp_path, 1)
    store.record_bonus(True)
    store.save()
    assert S.Store(tmp_path).config["bonus_rate"] == store.config["bonus_rate"]


def test_promote_moves_queue_item_to_front(tmp_path):
    store = S.Store(tmp_path)
    for i in ("a", "b", "c"):
        store.add_item(i, "t", today=D0)
    store.promote("c")
    assert store.state["queue"][0] == "c"


# ---------- CLI ----------

def test_cli_add_plan_today(tmp_path):
    py = [sys.executable, str(Path(__file__).parent / "schedule.py"), "--log", str(tmp_path)]
    subprocess.run(py + ["add", "x1", "--topic", "ode", "--today", str(D0)], check=True)
    subprocess.run(py + ["plan", "--today", str(D0)], check=True)
    out = subprocess.run(py + ["today", "--today", str(D0)], check=True,
                         capture_output=True, text=True).stdout
    assert json.loads(out)["core"][0]["item"] == "x1"
    subprocess.run(py + ["bonus", "accept", "--today", str(D0)], check=True)
    fc = subprocess.run(py + ["forecast", "--today", str(D0), "--days", "7"], check=True,
                        capture_output=True, text=True).stdout
    assert "ode" in fc


# ---------- long-run simulation ----------

def test_simulation_180_days_load_stays_within_budget():
    rng = random.Random(1)
    st = {"items": {}, "queue": [], "costs": dict(S.DEFAULT_COSTS), "topics": {}}
    topics = ["ode", "mc", "git", "linalg", "quantum", "cpp"]
    over = 0
    k = 0
    for day in range(180):
        today = D0 + timedelta(day)
        for _ in range(2):  # 2 captured items per day
            iid = f"i{k}"
            k += 1
            st["items"][iid] = S.new_item_state(iid, rng.choice(topics), added=today)
            st["queue"].append(iid)
        sched = S.plan(st, today, days=30)
        todays = sched.get(str(today), [])
        load = sum(S.item_cost(st, st["items"][i]) for i in todays)
        over += load > 5.0 + 1e-9
        for iid in todays:
            g = rng.choices(["miss", "hard", "good", "easy"], [15, 20, 50, 15])[0]
            st["items"][iid] = S.apply_grade(st["items"][iid], g, today)
            if iid in st["queue"]:
                st["queue"].remove(iid)
    assert over == 0


def test_adaptive_budget_keeps_reviews_on_time_when_bonus_sometimes_declined():
    import simulate
    r = simulate.run_adaptive(0.5)
    assert r["core_max"] <= 5.0 + 1e-9
    assert r["late"] / r["reviews"] < 0.10


def test_cli_observe_updates_topic_and_topics_lists_it(tmp_path):
    py = [sys.executable, str(Path(__file__).parent / "schedule.py"), "--log", str(tmp_path)]
    subprocess.run(py + ["observe", "monte-carlo", "good", "--today", str(D0)], check=True)
    out = json.loads(subprocess.run(py + ["topics"], check=True, capture_output=True,
                                    text=True).stdout)
    assert out["monte-carlo"]["score"] == 0  # work evidence isn't knowledge
    assert out["monte-carlo"]["stage"] == "novice"


def test_drop_removes_item_from_state_queue_and_schedule(tmp_path):
    store = S.Store(tmp_path)
    store.add_item("a", "t", today=D0)
    store.add_item("b", "t", today=D0)
    store.replan(D0)
    store.drop("a")
    store.replan(D0)
    assert "a" not in store.state["items"] and "a" not in store.state["queue"]
    assert all("a" not in ids for ids in store.schedule.values())


def test_queue_age_reports_waiting_days(tmp_path):
    store = S.Store(tmp_path)
    store.add_item("old", "t", today=D0)
    later = D0 + timedelta(70)
    store.add_item("new", "t", today=later)
    ages = store.queue_ages(later)
    assert ages == [{"item": "old", "topic": "t", "waiting_days": 70},
                    {"item": "new", "topic": "t", "waiting_days": 0}]


def test_after_todays_review_nothing_more_is_scheduled_today(tmp_path):
    store = S.Store(tmp_path)
    for i in ("a", "b", "c"):
        store.add_item(i, i, today=D0)
    store.replan(D0)
    done = store.today(D0)["core"]
    assert len(done) == 2  # new-item cap
    store.ingest({"date": str(D0), "results": [
        {"item": r["item"], "band": 0, "grade": "good"} for r in done]})
    store.replan(D0)
    assert store.schedule.get(str(D0), []) == []
    assert store.today(D0)["core"] == []
    assert "c" in store.schedule[str(D0 + timedelta(1))]


# ---------- learner-facing grade scale ----------

@pytest.mark.parametrize("label,grade", [("perfect", "easy"), ("correct", "good"),
                                         ("imprecise", "hard"), ("partial", "hard"),
                                         ("wrong", "miss")])
def test_five_level_scale_maps_to_scheduling_grades(label, grade):
    assert S.canonical_grade(label) == grade
    a = S.apply_grade(new_item("a", step=2), label, D0)
    b = S.apply_grade(new_item("a", step=2), grade, D0)
    assert a == b


def test_unknown_grade_is_rejected():
    with pytest.raises(ValueError):
        S.canonical_grade("so-so")


def test_ingest_accepts_new_labels_and_keeps_them_in_history(tmp_path):
    st = S.Store(tmp_path)
    st.add_item("a", "t", D0)
    st.ingest({"date": str(D0), "results": [{"item": "a", "band": 0, "grade": "partial"}]})
    it = st.state["items"]["a"]
    assert it["history"][-1]["grade"] == "partial"
    assert it["pref"] == "early"  # partial schedules like hard


# ---------- background knowledge questions ----------

def bg_store(tmp_path, every=2):
    st = S.Store(tmp_path)
    st.config["background_topics"] = ["cpp", "python", "fisica-meccanica"]
    st.config["background_every"] = every
    for k in range(3):
        st.add_item(f"law-{k}", "law", D0)
    st.replan(D0)
    return st


def test_background_question_is_mixed_between_same_topic_items(tmp_path):
    st = bg_store(tmp_path)
    out = st.today(D0)
    assert out["background"] == "cpp"
    topics = [r["topic"] for r in out["core"]]
    assert "cpp" in topics and topics[0] == "law" and topics[-1] == "law"
    bg = next(r for r in out["core"] if r.get("background"))
    assert bg["item"] is None


def test_no_background_without_topics(tmp_path):
    st = S.Store(tmp_path)
    st.add_item("a", "t", D0)
    assert st.today(D0)["background"] is None


def test_background_rotates_topics_and_respects_interval(tmp_path):
    st = bg_store(tmp_path, every=2)
    st.ingest({"date": str(D0), "results": [
        {"background": True, "topic": "cpp", "item": "cpp-raii", "grade": "correct"}]})
    assert st.background_due(D0 + timedelta(1)) is None
    assert st.background_due(D0 + timedelta(2))["topic"] == "python"
    assert "cpp-raii" not in st.state["items"]  # answered well: no item created
    assert st.state["topics"]["cpp"]["score"] == round(100 * S.BACKGROUND_KNOWN / S.DEFAULT_TOPIC_SIZE, 1)


def test_poorly_answered_background_question_becomes_a_scheduled_item(tmp_path):
    st = bg_store(tmp_path)
    st.ingest({"date": str(D0), "results": [
        {"background": True, "topic": "cpp", "item": "cpp-move-semantics", "band": 1,
         "qtype": "explain-why", "grade": "wrong"}]})
    it = st.state["items"]["cpp-move-semantics"]
    assert it["topic"] == "cpp" and it["misses"] == 1
    assert it["due_from"] == str(D0 + timedelta(3))
    assert "cpp-move-semantics" not in st.state["queue"]
    st.replan(D0)
    assert any("cpp-move-semantics" in ids for ids in st.schedule.values())


def test_insert_mixed_prefers_gap_between_same_topic_neighbours():
    rows = [{"topic": "a"}, {"topic": "b"}, {"topic": "c"}, {"topic": "c"}]
    out = S.insert_mixed(rows, {"topic": "x"})
    assert [r["topic"] for r in out] == ["a", "b", "c", "x", "c"]


def test_cli_size_sets_topic_size(tmp_path):
    py = [sys.executable, str(Path(S.__file__)), "--log", str(tmp_path)]
    subprocess.run(py + ["add", "law-a", "--topic", "law", "--today", str(D0)], check=True)
    subprocess.run(py + ["size", "law", "10", "--today", str(D0)], check=True)
    out = json.loads(subprocess.run(py + ["topics"], check=True, capture_output=True, text=True).stdout)
    assert out["law"]["size"] == 10 and out["law"]["ideas"] == 1
