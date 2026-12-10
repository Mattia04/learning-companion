# Guided first-time setup

## Intent
New users who don't know GitHub or Claude Code well install the plugin with the two `/plugin` commands, and then get stuck on the manual steps in the README (private log repo, env var, setup script, daily reminder). Setup should come to them: the first session after install notices that setup isn't done and offers a guided walkthrough, in plain words, where Claude does every step it can and the user only approves prompts.

Success: a newcomer ends with a working, reachable learning log, the environment configured so every future session finds it, and the daily reminder on, without reading the README.

## Goals
- Activates by itself after install (no command to remember), until setup is done.
- Cloud sessions (Claude Code on the web / app) are the main path; Claude creates and attaches the repo and configures the environment through approval prompts.
- Safe to rerun: checks real state, reuses an existing log repo, never creates a duplicate.
- Plain-language, one step at a time, each step ending in ✅ or a clear "what's left".

## Non-goals
- No new skill in the plugin.
- No support for claude.ai chat beyond pointing to Claude Code (it can't reach a private repo, and plugin hooks don't run there).

## Anti-goals
- Nagging: the offer is one line, and "not now" silences it for the session.
- Doing outward actions without approval: repo creation, attaching, environment edits all go through the user's yes or the tool's own approval prompt.

## Constraints (verified)
- Claude Code has no install-time hook; `Setup` only fires with `--init`/`--maintenance`. The `SessionStart` hook is the earliest point, so "first install" means "first session after install".
- `CLAUDE_PLUGIN_DATA` lives inside the container, which cloud sessions discard, so a "setup done" marker would be forgotten. The check uses real state instead.
- In cloud sessions `CLAUDE_CODE_REMOTE=true`; only `gh api user/repos -F private=true` can create a repo, and the new repo must be attached with `add_repo` before use.

## Approaches
1. **Skill + check script**: a `learning-setup` skill, plus a read-only doctor. Reliable checks, friendly guide, but adds a skill.
2. **Skill only**: checks drift from run to run; duplicate repos or half-initialised logs are the risk.
3. **Standalone `setup.sh`**: newcomers on the web have no terminal, and a script can't request repo access or edit the environment.

**Picked:** approach 1's shape, without a new skill (user's choice): the `SessionStart` hook runs the doctor and, when setup is needed, injects a guided-setup instruction file.

## Design
- **`scripts/doctor.sh`**: read-only, local, fast (no network). Prints ✅/❌ lines and a final `STATUS: ready` or `STATUS: needs-setup`; exit 0 for ready, 1 for needs-setup. Checks:
  - session kind (cloud / local);
  - a log configured (`LEARNING_LOG` or `LEARNING_LOG_REPO`);
  - a log checkout found (same lookup as `shared/storage.md`), and if found, that it's initialised (`state.json`);
  - local only: `git` and `gh` available, `gh` logged in.
  Needs setup when no log is configured and none is found, or a found log isn't initialised.
- **`hooks/session-start.sh`**: still prints `instructions/always-on.md`; then runs the doctor and, on needs-setup, prints the doctor output, the doctor's absolute path, and `instructions/setup.md`.
- **`instructions/setup.md`**: the walkthrough. One-line offer in the first reply; on yes: find/create the private repo, attach it, initialise and push the layout, save `LEARNING_LOG_REPO` and the plugin install lines to the cloud environment, offer the daily reminder (reuses learning-review's section), rerun the doctor. Terminal fallback: `gh` install/login, `gh repo create`, `LEARNING_LOG` line for their shell profile. "Set up learning companion" starts it any time.
- **Links**: `shared/storage.md` and learning-review step 0 point to the guided setup instead of the bare "create an empty private repo" line. README "Get the most out of it" shrinks to: install, then say yes to setup.
- **Version** 0.3.0.

## Left to the builder
- Exact wording of the walkthrough.
- Whether a freshly installed plugin's hook fires without a new session (undocumented); README says to start a new session after installing.
- The cloud environment is the user's Default in most cases: the plugin is wanted in every project, so editing the Default is right here.
