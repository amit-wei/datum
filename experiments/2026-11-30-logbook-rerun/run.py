# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Launch a logbook rerun made by setup.py: from an empty product, a Sonnet agent with the
datum plugin does functional analysis and splitting for the product, then for each child
part, depth first, and a simulated builder answers it from the owner's #66 answers.

Usage:
  uv run run.py <run-id>                 launch, or continue a run that stopped
  uv run run.py --dry-run <run-id>       build the plugin, print the plan, no model call
Options (defaults in brackets):
  --max-depth 2        parts deeper than this are not run (the product is 0)
  --parts a,b          only these children of the product (default: all, in parts.yaml order)
  --budget 80          dollars for the whole run, over every invocation; checked before
                       each turn and each builder call
  --phase-budget 25    dollars for one step of one part (all its sessions); also passed
                       to claude as --max-budget-usd
  --max-rounds 15      builder replies per session
  --max-sessions 2     sessions per step before the step counts as stalled
  --max-turns 200      agent turns per claude invocation
  --timeout 3600       seconds per claude invocation

A run is a list of phases, one per (part, step): the product's functional analysis, the
product's splitting, then, for each child in parts.yaml (depth first), its functional
analysis and its splitting, and so on down to --max-depth. A phase:
  1. If the step is closed in the part's steps.yaml and not stale, it is skipped (done in
     an earlier phase or an earlier invocation). Stale follows the router's rule: a file
     the step or an earlier step of the part produces changed after the step's
     closed_at, or the part's files link to an ID whose file changed after it.
  2. A new session (`claude -p`, the plugin built at launch, Sonnet) gets the phase's
     prompt: the #66 opening line for the product's functional analysis, "continue with
     datum" for the product's splitting (the router picks the step, as in #66), and
     "Do the functional analysis / splitting step for the part <name>, at <path>." for a
     child (the router's order puts a child after the product's requirements, synthesis
     and increment; the run goes there early on purpose, see README).
  3. The agent's final message goes to the simulated builder (builder.md + record.yaml,
     a tool-less Sonnet call). If it puts anything to the builder, the reply resumes the
     same session; otherwise the session ends.
  4. The phase ends when the step is closed and not stale and the session has ended. A
     session that ends with the step still open is followed by a fresh session with a
     continue prompt (lesson from #66: the next session picks up from the files), up to
     --max-sessions. A step still open then is "stalled": the branch below that part is
     not run; its siblings still are.
Stops: the run budget (the whole run stops), the phase budget, --max-rounds and
--max-sessions (the phase stops), --max-turns and --timeout (per invocation).

A failed call (usage limit, API error, timeout) stops the run with status "failed". Run
the same command again to continue: closed steps that are not stale are skipped, and an
open or stale step starts a fresh session with its continue prompt. Spending carries over
(result.json). A run that left parts out (--max-depth, --parts) is "paused" and one that
is "out of budget" can be continued the same way, with a higher cap. `--max-depth 0` runs the product alone.

Cost: `total_cost_usd` in a resumed session is the session's running total, not the
turn's (the 2026-11-29 and 2026-11-30 rigs summed it per turn and so overcounted). Here
a session's cost is its last reported total; the run's is the sum over sessions plus the
builder's calls.

Logs, in the run's log/: run.json (datum commit, options), phases.jsonl (one line per
phase), builder.jsonl (every exchange, with the part's steps.yaml after the turn),
turns/<phase>-s<session>-r<round>.jsonl (each turn's stream-json), result.json.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import uuid

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from setup import REPO, WORK, build_plugin, datum_state  # noqa: E402

SETTINGS = os.path.join(WORK, "settings.json")
MODEL = "sonnet"
TOP = os.path.join(".datum", "model", "product")
ALLOWED = ["Skill", "Read", "Glob", "Grep", "Agent", "Write", "Edit", "Bash", "WebSearch", "WebFetch"]
# The #66 run's first message, verbatim: the datum command and the owner's opening line.
FIRST_PROMPT = ("/datum:datum I want to make a flight logbook app for light aircraft and glider pilot, "
                "im not much of a pilot myself but i have pilot friends that are dissatisfied with paper "
                "solutions and existing solutions, saying they're too clunky.")
STEPS = ("functional-analysis", "splitting")
# What each step produces, as paths inside its part's folder (the router's map).
PRODUCES = {
    "functional-analysis": ("functions/", "externals/", "analysis/SCN-", "analysis/LOS-", "analysis/HAZ-"),
    "splitting": ("parts.yaml", "decisions/"),
}
TYPE_DIRS = ("functions", "requirements", "proofs", "interfaces", "externals", "decisions", "analysis")
ID = re.compile(r"^[A-Z]{3}-[0-9A-HJKMNP-TV-Z]{4}$")


class Failed(Exception):
    """A Claude call ended without an answer (usage limit, API error, timeout)."""


class OutOfBudget(Exception):
    """The run's budget is spent."""


def ask(prompt, model=MODEL, timeout=600):
    """One tool-less Claude call, away from any project's CLAUDE.md. Returns (text, cost)."""
    proc = subprocess.run(["claude", "-p", "--model", model, "--output-format", "json",
                           "--no-session-persistence", "--permission-mode", "dontAsk",
                           "--allowedTools", "", "--max-turns", "2"],
                          input=prompt, capture_output=True, text=True, timeout=timeout,
                          cwd=tempfile.gettempdir())
    try:
        result = json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise Failed((proc.stdout or proc.stderr or "no output").strip()[:300])
    if result.get("is_error") or not isinstance(result.get("result"), str):
        raise Failed(str(result.get("result") or result.get("subtype"))[:300])
    return result["result"], result.get("total_cost_usd") or 0.0


def last_json(text):
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


# ---------- the owner's record

def load_record():
    data = yaml.safe_load(open(os.path.join(HERE, "record.yaml")))
    entries = data["entries"]
    ids = [e["id"] for e in entries]
    if len(ids) != len(set(ids)):
        sys.exit("record.yaml: duplicate entry ids")
    return entries


def record_text(entries):
    """The record as the builder reads it: id, asked, said, accepted. `from` is left out."""
    out = []
    for e in entries:
        head = e["id"] + (" (accepted)" if e.get("accepted") else "")
        out.append(f"{head}\n  asked: {e['asked']}\n  said: {e['said']}")
    return "\n\n".join(out)


# ---------- the model on disk

def load(path):
    try:
        return yaml.safe_load(open(path)) or {}
    except (OSError, yaml.YAMLError):
        return {}


def steps_of(product, part):
    return load(os.path.join(product, part, "steps.yaml"))


def done(product, part, step):
    """The step is closed and not stale, by the router's rule."""
    closed = steps_of(product, part).get(step)
    commit = closed.get("closed_at") if isinstance(closed, dict) else None
    if not commit:
        return False
    proc = subprocess.run(["git", "diff", "--name-only", str(commit), "--", ".datum/model/"],
                          cwd=product, capture_output=True, text=True)
    if proc.returncode:
        return False
    changed = proc.stdout.split()
    home = os.path.normpath(part) + "/"
    own = [c[len(home):] for c in changed if c.startswith(home)]
    # A file this step or an earlier step of the part produces changed after closing.
    for s in STEPS[:STEPS.index(step) + 1]:
        if any(c.startswith(PRODUCES[s]) for c in own):
            return False
    # The part's own files link to an ID whose file changed after closing.
    ids = {os.path.splitext(os.path.basename(c))[0] for c in changed if not c.startswith(home)}
    ids = {i for i in ids if ID.match(i)}
    files = [os.path.join(product, part, "parts.yaml")]
    for d in TYPE_DIRS:
        files += glob.glob(os.path.join(product, part, d, "*.yaml"))
    for f in files:
        try:
            text = open(f).read()
        except OSError:
            continue
        if any(i in text for i in ids):
            return False
    return True


def children_of(product, part):
    """Child folders (relative to product/) of a part, in parts.yaml order, retired left out."""
    data = load(os.path.join(product, part, "parts.yaml"))
    return [os.path.join(part, c["folder"]) for c in data.get("parts") or []
            if isinstance(c, dict) and c.get("folder") and c.get("status") != "retired"]


def name_of(part):
    return "the product" if os.path.normpath(part) == TOP else os.path.basename(part)


def prompt_for(part, step, session_index):
    if os.path.normpath(part) == TOP:
        if step == "functional-analysis":
            return FIRST_PROMPT if session_index == 0 else "continue with datum"
        # The router picks the step, as the #66 builder's "continue with datum" did; a
        # second session names it, so a router detour does not stall the run.
        return "continue with datum" if session_index == 0 else "Do the splitting step for the product."
    what = "the functional analysis" if step == "functional-analysis" else "the splitting step"
    return f"Do {what} for the part {name_of(part)}, at {part}."


# ---------- one agent turn

def turn(ctx, phase_id, s, n, message, session, first):
    """One agent turn. Returns (final text, the session's running cost, stop subtype)."""
    session_arg = ["--session-id", session] if first else ["--resume", session]
    cmd = ["claude", "-p", message, *session_arg, "--plugin-dir", ctx["plugin"], "--model", MODEL,
           "--output-format", "stream-json", "--verbose",
           "--max-turns", str(ctx["args"].max_turns), "--max-budget-usd", str(ctx["args"].phase_budget),
           "--permission-mode", "dontAsk", "--settings", SETTINGS, "--allowedTools", *ALLOWED]
    try:
        proc = subprocess.run(cmd, cwd=ctx["product"], capture_output=True, text=True,
                              timeout=ctx["args"].timeout)
        out, timed_out = proc.stdout, False
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        timed_out = True
    os.makedirs(os.path.join(ctx["log"], "turns"), exist_ok=True)
    open(os.path.join(ctx["log"], "turns", f"{phase_id}-s{s}-r{n}.jsonl"), "w").write(out)
    # A turn can end more than once (a background agent's notice wakes the main loop
    # again), each time with a result message: the final text is all of them, in order.
    cost, finals, failure, stop = None, [], "no result message", None
    for line in out.splitlines():
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(msg, dict) or msg.get("type") != "result":
            continue
        cost = msg.get("total_cost_usd")
        if isinstance(msg.get("result"), str) and msg["result"]:
            finals.append(msg["result"])
        failure = None
        # Hitting the turn or budget cap still leaves a valid turn; an API error does not.
        if msg.get("subtype") in ("error_max_turns", "error_max_budget_usd"):
            stop = msg["subtype"]
        elif msg.get("is_error"):
            failure = str(msg.get("result") or msg.get("subtype"))[:200]
    if timed_out:
        failure = "timeout"
    if failure:
        raise Failed(failure)
    return "\n\n---\n\n".join(finals), cost or 0.0, stop


# ---------- one phase: one step of one part

def spend(ctx, amount):
    ctx["spent"] += amount


def check_budget(ctx):
    if ctx["spent"] >= ctx["args"].budget:
        raise OutOfBudget()


def run_phase(ctx, part, step, depth):
    args, product = ctx["args"], ctx["product"]
    phase_id = f"i{ctx['invocation']}-{len(ctx['phases']):02d}-{step}-{name_of(part).replace(' ', '-')}"
    entry = {"phase": phase_id, "part": part, "step": step, "depth": depth, "sessions": 0,
             "replies": 0, "cost_usd": 0.0, "stops": []}
    ctx["phases"].append(entry)
    if done(product, part, step):
        entry["status"] = "skipped: closed already"
        return True
    rules = open(os.path.join(HERE, "builder.md")).read()
    phase_cost = 0.0
    try:
        for s in range(args.max_sessions):
            entry["sessions"] = s + 1
            session, session_cost = str(uuid.uuid4()), 0.0
            message = prompt_for(part, step, s)
            for n in range(args.max_rounds + 1):
                check_budget(ctx)
                final, cost_now, stop = turn(ctx, phase_id, s, n, message, session, n == 0)
                spend(ctx, cost_now - session_cost)
                phase_cost += cost_now - session_cost
                session_cost = cost_now
                if stop:
                    entry["stops"].append(f"s{s} r{n}: {stop}")
                check_budget(ctx)
                text, bc = ask(rules.format(record=ctx["record"], message=final or "(no message)"))
                spend(ctx, bc)
                phase_cost += bc
                try:
                    answer = last_json(text)
                except ValueError:
                    raise Failed(f"builder reply unreadable: {text[:200]}")
                with open(os.path.join(ctx["log"], "builder.jsonl"), "a") as f:
                    f.write(json.dumps({"phase": phase_id, "part": part, "step": step, "session": s,
                                        "round": n, "session_id": session, "message": final,
                                        "asks": answer.get("asks"), "reply": answer.get("reply"),
                                        "sources": answer.get("sources"), "raw": text,
                                        "steps_after": steps_of(product, part),
                                        "session_cost_usd": round(session_cost, 4)}) + "\n")
                print(f"{phase_id} s{s} r{n}: session ${session_cost:.2f}, run ${ctx['spent']:.2f}, "
                      f"builder asks={answer.get('asks')}", flush=True)
                if not answer.get("asks") or not answer.get("reply"):
                    break
                if phase_cost >= args.phase_budget:
                    entry["stops"].append(f"s{s} r{n}: phase budget")
                    break
                if n == args.max_rounds:
                    entry["stops"].append(f"s{s}: max rounds")
                    break
                message = answer["reply"]
                entry["replies"] += 1
            if done(product, part, step):
                entry["status"] = "closed"
                return True
            if phase_cost >= args.phase_budget:
                break
        entry["status"] = "stalled: step not closed"
        return False
    finally:
        entry["cost_usd"] = round(phase_cost, 3)
        entry.setdefault("status", "interrupted")
        with open(os.path.join(ctx["log"], "phases.jsonl"), "a") as f:
            f.write(json.dumps(entry) + "\n")


def walk(ctx, part, depth):
    """Functional analysis and splitting of a part, then of each child, depth first."""
    for step in STEPS:
        if not run_phase(ctx, part, step, depth):
            return
    kids = children_of(ctx["product"], part)
    if depth == 0 and ctx["args"].parts:
        wanted = ctx["args"].parts.split(",")
        kids = [k for k in kids if os.path.basename(k) in wanted]
    if kids and depth >= ctx["args"].max_depth:
        ctx["phases"].append({"phase": f"depth cap below {part}", "part": part, "status": "children not run",
                              "children": kids})
        return
    for k in kids:
        walk(ctx, k, depth + 1)


# ---------- main

def plan(args):
    return [
        f"product functional analysis: \"{prompt_for(TOP, 'functional-analysis', 0)}\"",
        f"product splitting: \"{prompt_for(TOP, 'splitting', 0)}\" "
        f"(a second session: \"{prompt_for(TOP, 'splitting', 1)}\")",
        f"each child <c> of the product{' in ' + args.parts if args.parts else ''}, depth first, down to depth "
        f"{args.max_depth}: \"{prompt_for(os.path.join(TOP, '<c>'), 'functional-analysis', 0)}\", then "
        f"\"{prompt_for(os.path.join(TOP, '<c>'), 'splitting', 0)}\"",
    ]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("run")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--max-depth", type=int, default=2)
    p.add_argument("--parts", default="")
    p.add_argument("--budget", type=float, default=80.0)
    p.add_argument("--phase-budget", type=float, default=25.0)
    p.add_argument("--max-rounds", type=int, default=15)
    p.add_argument("--max-sessions", type=int, default=2)
    p.add_argument("--max-turns", type=int, default=200)
    p.add_argument("--timeout", type=int, default=3600)
    args = p.parse_args()

    run = os.path.join(WORK, "runs", args.run)
    log, product = os.path.join(run, "log"), os.path.join(run, "product")
    if not os.path.exists(os.path.join(log, "run.json")):
        sys.exit(f"no run {args.run} under {WORK}/runs: run setup.py first")
    meta = json.load(open(os.path.join(log, "run.json")))
    previous = {}
    if os.path.exists(os.path.join(log, "result.json")):
        previous = json.load(open(os.path.join(log, "result.json")))
        if previous.get("status") == "done" and not args.dry_run:
            sys.exit(f"{args.run}: done already; make a new run with setup.py")

    entries = load_record()
    commit, dirty = datum_state()
    plugin = os.path.join(run, "plugin")
    skills, agents = build_plugin(plugin, commit + ("-dirty" if dirty else ""))
    ctx = {"args": args, "log": log, "product": product, "plugin": plugin, "phases": [],
           "record": record_text(entries), "spent": previous.get("cost_usd", 0.0),
           "invocation": previous.get("invocations", 0) + 1}

    if args.dry_run:
        prompt = open(os.path.join(HERE, "builder.md")).read().format(
            record=ctx["record"], message="(the agent's message would go here)")
        print(f"run {args.run}: plugin built at {plugin} from datum {commit}"
              f"{' with uncommitted skill changes' if dirty else ''}")
        print("skills:", ", ".join(skills))
        print("agents:", ", ".join(agents))
        print(f"record: {len(entries)} entries, {sum(bool(e.get('accepted')) for e in entries)} accepted proposals; "
              f"builder prompt {len(prompt)} characters")
        print("plan:")
        for line in plan(args):
            print("  -", line)
        print(f"caps: run ${args.budget:.0f}, phase ${args.phase_budget:.0f}, {args.max_rounds} replies a session, "
              f"{args.max_sessions} sessions a step, {args.max_turns} turns and {args.timeout} s an invocation")
        print("first call:", " ".join(["claude", "-p", repr(FIRST_PROMPT[:40] + "..."), "--session-id", "<uuid>",
                                       "--plugin-dir", plugin, "--model", MODEL, "--output-format stream-json",
                                       "--max-turns", str(args.max_turns), "--max-budget-usd", str(args.phase_budget),
                                       "--permission-mode dontAsk --settings", SETTINGS, "--allowedTools", *ALLOWED]))
        print(f"in: {product} (exists: {os.path.isdir(os.path.join(product, '.git'))}); no model was called")
        return

    meta.setdefault("invocations", []).append({"datum": commit, "dirty": dirty, "started": time.strftime("%Y-%m-%d %H:%M"),
                                               "options": vars(args)})
    json.dump(meta, open(os.path.join(log, "run.json"), "w"), indent=2)
    started, status = time.time(), "done"
    try:
        walk(ctx, TOP, 0)
        if any(str(ph.get("status", "")).startswith("stalled") for ph in ctx["phases"]):
            status = "done, with a stalled step"
        elif any(ph.get("status") == "children not run" for ph in ctx["phases"]) or args.parts:
            status = "paused: some parts not run"
    except OutOfBudget:
        status = "out of budget"
    except Failed as e:
        status = f"failed: {e}"
    result = {"run": args.run, "status": status, "cost_usd": round(ctx["spent"], 3),
              "seconds": round(time.time() - started) + previous.get("seconds", 0),
              "invocations": previous.get("invocations", 0) + 1, "date": time.strftime("%Y-%m-%d"),
              "phases_this_invocation": ctx["phases"]}
    json.dump(result, open(os.path.join(log, "result.json"), "w"), indent=2)
    print(f"{args.run}: {status}, ${ctx['spent']:.2f}", flush=True)


if __name__ == "__main__":
    main()
