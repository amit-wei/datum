# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Set up the logbook rerun outside the repository.

Makes <work>/ (default ~/.cache/datum-experiments/2026-11-30-logbook-rerun, or
$DATUM_TEST_WORK) with:
  settings.json   Claude Code settings for the runs: sandboxed Bash (lesson 22: a file,
                  not a JSON string), as in the splitting rigs
  runs/<run>/     one folder per run, never reused:
    product/      an empty git repository with a neutral identity and no CLAUDE.md, as
                  the #66 run began. The agent starts here.
    log/          the rig's own files (run.json, each turn's stream-json, the builder's
                  replies, phases.jsonl), beside product/ so the agent never meets them
    plugin/       not made here: run.py builds it from the repository when the run
                  starts, so it carries the skills as they are at that moment

Usage: uv run setup.py [--repeats 1]
"""
import argparse
import json
import os
import shutil
import subprocess
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
# Outside any repository (lesson 18): inside this one, an agent loads the repo's
# CLAUDE.md and AGENTS.md and could read this rig and the owner's record.
WORK = os.environ.get("DATUM_TEST_WORK") or os.path.expanduser(
    "~/.cache/datum-experiments/2026-11-30-logbook-rerun")
# Any shell command, inside Claude Code's sandbox: writes stay in the run's folder, plus
# uv's cache so the validator can run (as in the 2026-11-14 retest).
SETTINGS = {"sandbox": {"enabled": True, "autoAllowBashIfSandboxed": True,
                        "allowUnsandboxedCommands": False,
                        "filesystem": {"allowWrite": ["~/.cache/uv"]}}}


def git(cwd, *args):
    # A neutral identity, so commits made in a run carry nothing personal.
    return subprocess.run(["git", "-c", "user.name=builder", "-c", "user.email=builder@example.invalid",
                           *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def build_plugin(out, label):
    """The datum plugin from the repository's current skills, agents, scripts and schemas
    (uncommitted changes included), as the 2026-11-28 manual run built it."""
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, ".claude-plugin"))
    json.dump({"name": "datum", "version": f"0.0.0-logbook-rerun+{label}",
               "description": "datum, built for the logbook rerun"},
              open(os.path.join(out, ".claude-plugin", "plugin.json"), "w"), indent=2)
    shutil.copytree(os.path.join(REPO, "skills", "in-progress"), os.path.join(out, "skills"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    for folder in ("agents", "scripts", "schemas"):
        shutil.copytree(os.path.join(REPO, folder), os.path.join(out, folder),
                        ignore=shutil.ignore_patterns("__pycache__"))
    return sorted(os.listdir(os.path.join(out, "skills"))), sorted(os.listdir(os.path.join(out, "agents")))


def datum_state():
    """The repository's commit and whether the plugin's folders have uncommitted changes."""
    commit = git(REPO, "rev-parse", "--short", "HEAD")
    dirty = bool(git(REPO, "status", "--porcelain", "--", "skills", "agents", "scripts", "schemas"))
    return commit, dirty


def make_run(repeat):
    run_id = f"logbook-r{repeat}-{uuid.uuid4().hex[:6]}"
    run = os.path.join(WORK, "runs", run_id)
    product = os.path.join(run, "product")
    os.makedirs(product)
    git(product, "init", "-q", "-b", "main")
    # Claude Code shows the repository's git user in its system prompt: keep it neutral.
    git(product, "config", "user.name", "builder")
    git(product, "config", "user.email", "builder@example.invalid")
    os.makedirs(os.path.join(run, "log"))
    json.dump({"run": run_id, "repeat": repeat, "made": "setup.py"},
              open(os.path.join(run, "log", "run.json"), "w"), indent=2)
    return run_id


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repeats", type=int, default=1)
    args = p.parse_args()
    os.makedirs(os.path.join(WORK, "runs"), exist_ok=True)
    json.dump(SETTINGS, open(os.path.join(WORK, "settings.json"), "w"), indent=2)
    made = [make_run(k) for k in range(1, args.repeats + 1)]
    commit, dirty = datum_state()

    print(f"work folder: {WORK} (datum now at {commit}{', with uncommitted skill changes' if dirty else ''})")
    print("The plugin is built when each run starts, from the repository as it is then.")
    print(f"\n{len(made)} runs made:")
    for r in made:
        print(f"  {r}")
    env = f"DATUM_TEST_WORK={WORK} " if os.environ.get("DATUM_TEST_WORK") else ""
    print("\nCheck what a run would do, with no model call:\n")
    print(f"  {env}uv run {os.path.join(HERE, 'run.py')} --dry-run {made[0]}")
    print("\nLaunch it (a fresh Sonnet agent per step, answered by the simulated builder):\n")
    print(f"  {env}uv run {os.path.join(HERE, 'run.py')} {made[0]}")
    print(f"\nThen: {env}uv run {os.path.join(HERE, 'check.py')} --judge")


if __name__ == "__main__":
    main()
