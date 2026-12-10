# Guided Setup Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The first session after installing the plugin notices setup isn't done and offers a guided, plain-language walkthrough.

**Architecture:** A read-only `scripts/doctor.sh` reports state; `hooks/session-start.sh` runs it and, on needs-setup, injects `instructions/setup.md` into context. No new skill.

**Tech Stack:** bash (doctor, hook), Markdown (instructions), pytest (doctor tests, like `scheduler/`).

**Spec:** `docs/superpowers/specs/2026-12-10-guided-setup-design.md`

## Global Constraints
- Doctor: no network, read-only, exit 0 = `STATUS: ready`, exit 1 = `STATUS: needs-setup`.
- Hook must never fail the session: any doctor error → treat as ready (print nothing extra).
- Cloud detection: `CLAUDE_CODE_REMOTE=true`.
- Log lookup mirrors `shared/storage.md` steps 1–3: `$LEARNING_LOG`; `learning-log` in cwd, its parent, `~`; a directory whose name contains `learning-log` beside cwd.
- Version 0.3.0 in `.claude-plugin/plugin.json`.

## Review Focus
- `LEARNING_LOG` set to a path that doesn't exist → ❌ with that path named, needs-setup.
- Log checkout present but empty (fresh clone, no `state.json`) → needs-setup ("not initialised").
- `LEARNING_LOG_REPO` set in cloud, no checkout yet → ready (self-attach happens lazily).
- `gh` missing locally → ❌ line, but not a needs-setup trigger if the log is already set up.
- Hook run with no `CLAUDE_PLUGIN_ROOT` → still finds its own files.

---

### Task 1: doctor.sh

**Files:**
- Create: `scripts/doctor.sh`
- Test: `scripts/test_doctor.py`

**Interfaces:**
- Produces: `bash scripts/doctor.sh` → stdout lines starting `✅ ` / `❌ ` / `ℹ️ `, last line `STATUS: ready|needs-setup`; exit 0/1.

- [ ] Step 1: Tests (run doctor via subprocess with a temp `HOME`, temp cwd, controlled env):
  - `test_nothing_configured_needs_setup`: no env vars → exit 1, `STATUS: needs-setup`.
  - `test_repo_configured_cloud_is_ready`: `LEARNING_LOG_REPO=me/learning-log`, `CLAUDE_CODE_REMOTE=true` → exit 0.
  - `test_initialised_checkout_in_home_is_ready`: `~/learning-log/state.json` exists → exit 0.
  - `test_uninitialised_checkout_needs_setup`: `~/learning-log/` exists without `state.json` → exit 1, output contains `not initialised`.
  - `test_missing_learning_log_path_needs_setup`: `LEARNING_LOG=/nope` → exit 1, output contains `/nope`.
  - `test_sibling_checkout_found`: cwd `/x/proj`, `/x/my-learning-log/state.json` → exit 0.
- [ ] Step 2: Run `python3 -m pytest scripts -q` → fails (no script).
- [ ] Step 3: Implement `scripts/doctor.sh`.
- [ ] Step 4: Tests pass.
- [ ] Step 5: Commit.

### Task 2: hook + setup instructions

**Files:**
- Modify: `hooks/session-start.sh`
- Create: `instructions/setup.md`
- Test: `scripts/test_doctor.py` (hook tests)

**Interfaces:**
- Consumes: doctor exit code and output.
- Produces: hook stdout = always-on.md, then (needs-setup only) a `# Learning companion: setup needed` block with doctor output, doctor path, and setup.md.

- [ ] Step 1: Tests: `test_hook_ready_prints_only_always_on` (no `setup needed`), `test_hook_needs_setup_injects_guide` (contains `setup needed` and the doctor's absolute path).
- [ ] Step 2: Fail, implement, pass.
- [ ] Step 3: Write `instructions/setup.md` (cloud walkthrough, terminal fallback, "not now", rerun).
- [ ] Step 4: Commit.

### Task 3: links, README, version
- [ ] `shared/storage.md` "If there's still no log" and learning-review step 0 → point to guided setup ("set up learning companion").
- [ ] README: Install section notes "start a new session, then say yes to setup"; "Get the most out of it" steps 1–3 replaced by the guided setup; tests line mentions `scripts`.
- [ ] Bump to 0.3.0; run all tests; commit; push.
