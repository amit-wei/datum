# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Set up the splitting-scale experiment's runs outside the repository.

Makes <work>/ (default ~/.cache/datum-experiments/2026-11-30-splitting-scale, or
$DATUM_TEST_WORK) with:
  plugin/         the datum plugin, built from this repository's current skills, agents,
                  scripts and schemas (as the 2026-11-28 manual run built it)
  settings.json   Claude Code settings for the runs: sandboxed Bash (lesson 22: a file,
                  not a JSON string)
  runs/<run>/     one folder per run, never reused:
    product/      a git repository: the sample's model in .datum/model/product/, the
                  one-line CLAUDE.md, functional analysis closed at the fixture commit.
                  The agent starts here.
    log/          the rig's own files (run.json, transcripts, the builder's replies),
                  beside product/ so the agent never meets them in its folder
Only samples/<name>/.datum/ is copied. Its steps.yaml closes functional analysis at
whatever placeholder the sample holds; setup.py sets it to the fixture's commit.

Each sample tests one part: samples/<name>/part.txt holds its folder relative to the sample
root (default .datum/model/product). A child part has its parent's model beside it.

Usage: uv run setup.py [--samples a,b] [--repeats 1]
Prints the runs made and how to launch them.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SAMPLES = os.path.join(HERE, "samples")
# Outside any repository (lesson 18): inside this one, an agent loads the repo's
# CLAUDE.md and AGENTS.md and can read the samples and this rig.
WORK = os.environ.get("DATUM_TEST_WORK") or os.path.expanduser(
    "~/.cache/datum-experiments/2026-11-30-splitting-scale")
DEFAULT_PART = os.path.join(".datum", "model", "product")


def part_of(sample):
    """The tested part's folder, relative to the sample root: samples/<name>/part.txt,
    else the top part."""
    f = os.path.join(SAMPLES, sample, "part.txt")
    if os.path.exists(f):
        return os.path.normpath(open(f).read().strip()) or DEFAULT_PART
    return DEFAULT_PART


def is_sample(name):
    return os.path.isdir(os.path.join(SAMPLES, name, part_of(name)))
CLAUDE_MD = ("This project is built with datum. Load the `datum` skill before answering any "
             "question about this product or doing any work in it.\n")
# Any shell command, inside Claude Code's sandbox: writes stay in the run's folder, plus
# uv's cache so the validator can run (as in the 2026-11-14 retest).
SETTINGS = {"sandbox": {"enabled": True, "autoAllowBashIfSandboxed": True,
                        "allowUnsandboxedCommands": False,
                        "filesystem": {"allowWrite": ["~/.cache/uv"]}}}


def git(cwd, *args):
    # A neutral identity, so commits made in a run carry nothing personal.
    return subprocess.run(["git", "-c", "user.name=builder", "-c", "user.email=builder@example.invalid",
                           *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def build_plugin(out, commit):
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, ".claude-plugin"))
    json.dump({"name": "datum", "version": f"0.0.0-splitting-scale+{commit}",
               "description": "datum, built for the splitting-scale experiment"},
              open(os.path.join(out, ".claude-plugin", "plugin.json"), "w"), indent=2)
    shutil.copytree(os.path.join(REPO, "skills", "in-progress"), os.path.join(out, "skills"))
    for folder in ("agents", "scripts", "schemas"):
        shutil.copytree(os.path.join(REPO, folder), os.path.join(out, folder),
                        ignore=shutil.ignore_patterns("__pycache__"))
    return sorted(os.listdir(os.path.join(out, "skills"))), sorted(os.listdir(os.path.join(out, "agents")))


def make_run(sample, repeat, commit):
    run_id = f"{sample}-r{repeat}-{uuid.uuid4().hex[:6]}"
    run = os.path.join(WORK, "runs", run_id)
    product = os.path.join(run, "product")
    model = os.path.join(product, part_of(sample))
    shutil.copytree(os.path.join(SAMPLES, sample, ".datum"), os.path.join(product, ".datum"))
    open(os.path.join(product, "CLAUDE.md"), "w").write(CLAUDE_MD)
    git(product, "init", "-q", "-b", "main")
    # Claude Code shows the repository's git user in its system prompt: keep it neutral.
    git(product, "config", "user.name", "builder")
    git(product, "config", "user.email", "builder@example.invalid")
    git(product, "add", "-A")
    git(product, "commit", "-q", "-m", "functional analysis of the product")
    head = git(product, "rev-parse", "--short", "HEAD")
    steps = os.path.join(model, "steps.yaml")
    text = open(steps).read()
    # A sample's steps.yaml closes only functional analysis, flow or block style.
    fixed, n = re.subn(r'(closed_at:[ \t]*)("[^"\n]*"|\'[^\'\n]*\'|[^\s,}]+)', rf'\g<1>"{head}"', text)
    if n != 1 or "functional-analysis" not in text:
        sys.exit(f"{sample}: steps.yaml must close functional analysis, and only that")
    open(steps, "w").write(fixed)
    git(product, "add", "-A")
    git(product, "commit", "-q", "-m", "close functional analysis")
    os.makedirs(os.path.join(run, "log"))
    json.dump({"run": run_id, "sample": sample, "repeat": repeat, "datum": commit,
               "part": part_of(sample),
               "base": git(product, "rev-parse", "HEAD")},
              open(os.path.join(run, "log", "run.json"), "w"), indent=2)
    return run_id


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--samples", default="", help="comma-separated; default every sample but pilot-*")
    p.add_argument("--repeats", type=int, default=1)
    args = p.parse_args()
    # pilot-* samples are for piloting the rig and run only when named.
    names = sorted(d for d in os.listdir(SAMPLES) if is_sample(d) and not d.startswith("pilot-"))
    if args.samples:
        wanted = args.samples.split(",")
        missing = [s for s in wanted if not is_sample(s)]
        if missing:
            sys.exit(f"no such sample: {', '.join(missing)}")
        names = wanted
    if not names:
        sys.exit("no samples to run")
    if git(REPO, "status", "--porcelain", "--", "skills", "agents", "scripts", "schemas"):
        print("warning: the plugin's folders have uncommitted changes; the plugin includes them.")
    commit = git(REPO, "rev-parse", "--short", "HEAD")
    os.makedirs(os.path.join(WORK, "runs"), exist_ok=True)
    skills, agents = build_plugin(os.path.join(WORK, "plugin"), commit)
    json.dump(SETTINGS, open(os.path.join(WORK, "settings.json"), "w"), indent=2)
    made = [make_run(s, k, commit) for s in names for k in range(1, args.repeats + 1)]

    print(f"work folder: {WORK} (datum {commit})")
    print("skills:", ", ".join(skills))
    print("agents:", ", ".join(agents))
    print(f"\n{len(made)} runs made:")
    for r in made:
        print(f"  {r}")
    env = f"DATUM_TEST_WORK={WORK} " if os.environ.get("DATUM_TEST_WORK") else ""
    print("\nLaunch every run not yet done, one at a time (each a fresh agent on Sonnet,")
    print("answered by the simulated builder):\n")
    print(f"  {env}uv run {os.path.join(HERE, 'run.py')} --all")
    print("\nor one run:\n")
    print(f"  {env}uv run {os.path.join(HERE, 'run.py')} {made[0]}")
    print(f"\nThen: {env}uv run {os.path.join(HERE, 'check.py')} --judge")


if __name__ == "__main__":
    main()
