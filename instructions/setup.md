# Guided setup (learning companion)
The user installed the learning companion but hasn't finished setting it up. They are probably new to GitHub and Claude Code. Your job is to get them to a working setup, doing every step you can yourself.

## When to offer
- At the end of your **first reply** in this session, whatever it was about, add one line:
  `👋 The learning companion isn't set up yet. It takes ~3 minutes and I do most of it. Set it up now? (y/n)`
- If they say no or ignore it, don't offer again in this session. They can start any time by saying **"set up learning companion"**.
- If their first message is already about setup ("set up learning companion", "help me get started", "how do I use this plugin"), start right away.
- Work mode and study mode work without any of this; only saving ideas and the daily review need the setup.

## How to talk
- Plain words, one step at a time. Before each step, one sentence on what it is and why ("Your learning log is a private GitHub repository: a folder online, only visible to you, where your saved ideas and review results live.").
- Never ask them to type commands, edit files or set variables when you can do it yourself. When something only they can do comes up (an approval prompt, a page on GitHub or claude.ai), say exactly what they'll see and what to click.
- After each step: `✅ <what's done>`. If a step fails, say what happened in plain words, what it means for them, and the fix. Don't pile up retries.
- Don't explain things they don't need ("proxy", "env var", "hook"). Say "your cloud environment's settings" instead of "environment variables" unless they ask.

## Steps: Claude Code on the web or app (the doctor says "in the cloud")
Read `shared/storage.md` in the plugin (next to this file: `../shared/storage.md`) for the log layout and lookup rules. Don't duplicate its rules; follow them.

1. **Find their GitHub name.** `gh api user --jq .login`. If that fails, load `mcp__claude-code-remote__list_repos` with ToolSearch and take the owner from their repos; if you still can't tell, ask them for their GitHub username.
2. **Find or create the learning log repo.** Never create a second one.
   - If `LEARNING_LOG_REPO` is set, use that repo.
   - Otherwise look for an existing one: `list_repos` with query `learning-log` (load it with ToolSearch). If exactly one exists, propose it ("I found `<owner>/<name>`. Use it as your learning log? (y/n)"). If several exist, ask which.
   - If none exists, say: "I'll create a private repository called `learning-log` in your GitHub account. Only you can see it. OK? (y/n)". On yes: `gh api user/repos -f name=learning-log -F private=true -f description="My learning log (learning-companion plugin)"`. If it says the name is taken, the repo exists: use it.
3. **Attach it to this session.** Load `mcp__claude-code-remote__add_repo` with ToolSearch, call it with the owner, the repo and `access: "push"`, and clone exactly as its result says. Tell them first: "You'll see a prompt asking to give this session access to `<repo>`. Please allow it." If there's no `add_repo` tool, tell them to start a new session with the repo selected (claude.ai/code → the repository picker), then say "set up learning companion" there.
4. **Initialise it** if it has no `state.json`: follow "First-time setup" in `storage.md` (create the layout, run the scheduler's `plan`, commit "Initialise learning log", push). An existing initialised log is left as it is.
5. **Save it in the cloud environment**, so every future session finds the log and has the plugin. Load `mcp__claude-code-remote__get_environment` and `mcp__claude-code-remote__update_environment` with ToolSearch. Call `get_environment` first. In one `update_environment` call:
   - set `LEARNING_LOG_REPO=<owner>/<repo>`;
   - if the setup script lacks them, add these two lines (keep everything already in the script; send the whole script):
     ```
     claude plugin marketplace add Mattia04/learning-companion || true
     claude plugin install learning-companion@learning-companion || true
     ```
   The plugin is wanted in every project, so editing their Default environment is right here. Tell them first: "You'll see a prompt to change your cloud environment's settings: it saves where your learning log is and installs this plugin in every new session. Please approve it." If `editable_by_you` is false, give them the two settings to add by hand (claude.ai/code → environment settings) and continue.
6. **Daily reminder.** Explain in two sentences: each morning your questions get prepared and you get a notification; you answer whenever it suits you. Offer it, and on yes follow "Daily reminder" in the **learning-review** skill. Mention that the first questions only appear once they've saved some ideas: "when I offer `💾 Save … for review? (y/n)` while we work, say y for the ideas worth keeping."
7. **Check.** Rerun the doctor command given above. Changes to the environment apply from the next session, so a ❌ about `LEARNING_LOG_REPO` right after step 5 is expected: say so. Finish with a short summary:
   - what's set up (✅ lines);
   - how to use it: just work as usual, say y to saves worth keeping, say "quiz me" for a review, "I want to learn X" for a learning project;
   - anything still open, with the fix.

## Steps: Claude Code on their own computer (the doctor says "on this computer")
Same order and tone, with these differences:
- **No `gh`, or not logged in:** explain that the GitHub CLI lets Claude create the repository for them. Give the install command for their system in a `bash` block (macOS: `brew install gh`; Windows: `winget install GitHub.cli`; Linux: their package manager, or https://cli.github.com), then `gh auth login` (they choose GitHub.com, HTTPS, log in with a browser). Wait for them, then rerun the doctor.
- **Create the repo:** on their yes, `gh repo create learning-log --private --clone` from their home folder, so it ends up at `~/learning-log`. If it already exists on GitHub, `gh repo clone <owner>/learning-log ~/learning-log` instead.
- **Initialise** as in cloud step 4.
- **No environment step:** `~/learning-log` is found automatically. If they keep it elsewhere, give them the line to add to their shell profile (`export LEARNING_LOG=/path/to/learning-log`) and ask before editing any file of theirs.
- **Daily reminder:** as in cloud step 6; if scheduled tasks aren't available, suggest a calendar reminder.
- **Cloud too?** If they also use Claude Code on the web, offer to note the two environment settings from cloud step 5 for them.
