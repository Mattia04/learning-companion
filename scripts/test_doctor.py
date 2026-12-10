"""Tests for scripts/doctor.sh and the SessionStart hook's setup injection.

Each test runs the scripts with a temporary HOME and working directory and a
controlled environment, so the machine's own learning log never leaks in.
"""
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DOCTOR = ROOT / "scripts" / "doctor.sh"
HOOK = ROOT / "hooks" / "session-start.sh"


@pytest.fixture
def sandbox(tmp_path):
    home = tmp_path / "home"
    work = tmp_path / "work" / "proj"
    home.mkdir()
    work.mkdir(parents=True)
    return {"home": home, "work": work, "root": tmp_path}


def run(script, sandbox, **env_extra):
    env = {"PATH": os.environ["PATH"], "HOME": str(sandbox["home"])}
    env.update(env_extra)
    return subprocess.run(
        ["bash", str(script)], cwd=sandbox["work"], env=env,
        capture_output=True, text=True,
    )


def test_nothing_configured_needs_setup(sandbox):
    r = run(DOCTOR, sandbox)
    assert r.returncode == 1
    assert r.stdout.strip().splitlines()[-1] == "STATUS: needs-setup"


def test_repo_configured_cloud_is_ready(sandbox):
    r = run(DOCTOR, sandbox, LEARNING_LOG_REPO="me/learning-log", CLAUDE_CODE_REMOTE="true")
    assert r.returncode == 0, r.stdout
    assert r.stdout.strip().splitlines()[-1] == "STATUS: ready"


def test_initialised_checkout_in_home_is_ready(sandbox):
    log = sandbox["home"] / "learning-log"
    log.mkdir()
    (log / "state.json").write_text("{}")
    r = run(DOCTOR, sandbox)
    assert r.returncode == 0, r.stdout


def test_uninitialised_checkout_needs_setup(sandbox):
    (sandbox["home"] / "learning-log").mkdir()
    r = run(DOCTOR, sandbox)
    assert r.returncode == 1
    assert "not initialised" in r.stdout


def test_missing_learning_log_path_needs_setup(sandbox):
    r = run(DOCTOR, sandbox, LEARNING_LOG="/nope")
    assert r.returncode == 1
    assert "/nope" in r.stdout


def test_sibling_checkout_found(sandbox):
    log = sandbox["work"].parent / "my-learning-log"
    log.mkdir()
    (log / "state.json").write_text("{}")
    r = run(DOCTOR, sandbox)
    assert r.returncode == 0, r.stdout
    assert "my-learning-log" in r.stdout


def test_missing_gh_locally_does_not_block_ready_log(sandbox):
    log = sandbox["home"] / "learning-log"
    log.mkdir()
    (log / "state.json").write_text("{}")
    r = run(DOCTOR, sandbox, PATH="/usr/bin:/bin")  # no gh in these dirs here
    assert r.returncode == 0, r.stdout


def test_hook_ready_prints_only_always_on(sandbox):
    r = run(HOOK, sandbox, LEARNING_LOG_REPO="me/learning-log", CLAUDE_CODE_REMOTE="true")
    assert r.returncode == 0
    assert "Learning companion (always on)" in r.stdout
    assert "setup needed" not in r.stdout


def test_hook_needs_setup_injects_guide(sandbox):
    r = run(HOOK, sandbox)
    assert r.returncode == 0
    assert "Learning companion (always on)" in r.stdout
    assert "setup needed" in r.stdout
    assert str(DOCTOR) in r.stdout
    assert "Guided setup" in r.stdout
