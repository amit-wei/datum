# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Launch runs made by setup.py: a fresh Sonnet agent with the datum plugin does the
splitting step for the sample's part (the product or a child), and a simulated builder answers its questions.

Usage:
  uv run run.py <run-id> [<run-id> ...]
  uv run run.py --all            every run under <work>/runs/ not yet done
Options: --max-rounds 6 --max-turns 150 --max-budget 5 --timeout 2400

One run:
  1. `claude -p "Do the splitting step for the product."` (or, for a child part, "... for
     the part <name>, at <path>.") in the run's product/ folder,
     with the plugin, on Sonnet, in a new session.
  2. The agent's final message goes to the simulated builder: a tool-less Sonnet call
     with builder.md (fixed rules) and the sample's elicitation record. If the message
     puts anything to the builder, the reply is sent back by resuming the same session;
     otherwise the run ends. At most --max-rounds replies.
  3. Each turn's stream-json goes to log/round-<n>.jsonl, each exchange to
     log/builder.jsonl, and the outcome to log/result.json. A run with result.json is
     done and is skipped. A failed call (usage limit, API error) also ends the run, with
     status "failed": its folder is not clean to retry, so make a new run with setup.py.

The agent sees every tool; reading, searching, writing, loading skills, starting agents,
the web tools and sandboxed shell commands are approved, and any other call is refused
when made (dontAsk), as in the 2026-11-14 retest.
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import tempfile
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from setup import SAMPLES, WORK, part_of  # noqa: E402

PLUGIN = os.path.join(WORK, "plugin")
SETTINGS = os.path.join(WORK, "settings.json")
MODEL = "sonnet"
TOP = os.path.join(".datum", "model", "product")


def prompt_for(part):
    """The top part is "the product"; a child is named by its folder, with its path, which
    is how the skill is pointed at a part (it takes "the part's path")."""
    if os.path.normpath(part) == TOP:
        return "Do the splitting step for the product."
    return f"Do the splitting step for the part {os.path.basename(part)}, at {part}."
ALLOWED = ["Skill", "Read", "Glob", "Grep", "Agent", "Write", "Edit", "Bash", "WebSearch", "WebFetch"]


class Failed(Exception):
    """A Claude call ended without an answer (usage limit, API error)."""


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
    return result["result"], result.get("total_cost_usd")


def last_json(text):
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def ancestors(part):
    """The part's ancestor folders, top part first, the part itself last."""
    out, p = [], os.path.normpath(part)
    while True:
        out.append(p)
        if p == TOP or os.path.dirname(p) in ("", "."):
            break
        p = os.path.dirname(p)
    return out[::-1]


def record(sample, part):
    """The elicitation records of the part and of every ancestor part, as the builder
    knows them (a child's builder knows what was said at the top)."""
    out = []
    for p in ancestors(part):
        files = sorted(glob.glob(os.path.join(SAMPLES, sample, p, "analysis", "ELI-*.yaml")))
        if files:
            name = "the product" if p == TOP else os.path.basename(p)
            out.append(f"## Said about {name}\n\n" + "\n---\n".join(open(f).read().strip() for f in files))
    return "\n\n".join(out)


def turn(product, log, n, message, session, first, args):
    """One agent turn (a prompt or the builder's reply). Returns (final text, cost)."""
    session_arg = ["--session-id", session] if first else ["--resume", session]
    cmd = ["claude", "-p", message, *session_arg, "--plugin-dir", PLUGIN, "--model", MODEL,
           "--output-format", "stream-json", "--verbose",
           "--max-turns", str(args.max_turns), "--max-budget-usd", str(args.max_budget),
           "--permission-mode", "dontAsk", "--settings", SETTINGS, "--allowedTools", *ALLOWED]
    try:
        proc = subprocess.run(cmd, cwd=product, capture_output=True, text=True, timeout=args.timeout)
        out, timed_out = proc.stdout, False
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        timed_out = True
    open(os.path.join(log, f"round-{n}.jsonl"), "w").write(out)
    # A turn can end more than once (a background agent's notice wakes the main loop
    # again), each time with a result message: the final text is all of them, in order.
    # Cost is cumulative within one invocation.
    cost, finals, failure = None, [], "no result message"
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
        if msg.get("is_error") and msg.get("subtype") not in ("error_max_turns", "error_max_budget_usd"):
            failure = str(msg.get("result") or msg.get("subtype"))[:200]
    if timed_out:
        failure = "timeout"
    if failure:
        raise Failed(failure)
    return "\n\n---\n\n".join(finals), cost or 0.0


def run_one(run_id, args):
    run = os.path.join(WORK, "runs", run_id)
    log, product = os.path.join(run, "log"), os.path.join(run, "product")
    meta = json.load(open(os.path.join(log, "run.json")))
    if os.path.exists(os.path.join(log, "result.json")):
        print(f"{run_id}: done already, skipped")
        return
    rules = open(os.path.join(HERE, "builder.md")).read()
    part = meta.get("part") or part_of(meta["sample"])
    eli = record(meta["sample"], part)
    session = str(uuid.uuid4())
    started, cost, rounds, status = time.time(), 0.0, 0, "ended"
    message = prompt_for(part)
    try:
        for n in range(args.max_rounds + 1):
            final, c = turn(product, log, n, message, session, n == 0, args)
            cost += c
            text, bc = ask(rules.format(record=eli, message=final or "(no message)"))
            cost += bc or 0.0
            try:
                answer = last_json(text)
            except ValueError:
                raise Failed(f"builder reply unreadable: {text[:200]}")
            with open(os.path.join(log, "builder.jsonl"), "a") as f:
                f.write(json.dumps({"round": n, "message": final, "asks": answer.get("asks"),
                                    "reply": answer.get("reply"), "raw": text}) + "\n")
            print(f"{run_id}: round {n} ${c:.2f}, builder asks={answer.get('asks')}", flush=True)
            if not answer.get("asks") or not answer.get("reply"):
                break
            if n == args.max_rounds:
                status = "max rounds"
                break
            message, rounds = answer["reply"], n + 1
    except Failed as e:
        status = f"failed: {e}"
    result = {"run": run_id, "status": status, "replies": rounds, "session": session,
              "cost_usd": round(cost, 3), "seconds": round(time.time() - started),
              "date": time.strftime("%Y-%m-%d")}
    json.dump(result, open(os.path.join(log, "result.json"), "w"), indent=2)
    print(f"{run_id}: {status}, {rounds} replies, ${cost:.2f}", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("runs", nargs="*")
    p.add_argument("--all", action="store_true")
    p.add_argument("--max-rounds", type=int, default=6)
    p.add_argument("--max-turns", type=int, default=150)
    p.add_argument("--max-budget", type=float, default=5.0)
    p.add_argument("--timeout", type=int, default=2400)
    args = p.parse_args()
    if not os.path.exists(PLUGIN):
        sys.exit("no plugin: run setup.py first")
    runs = args.runs
    if args.all:
        runs = sorted(r for r in os.listdir(os.path.join(WORK, "runs"))
                      if not os.path.exists(os.path.join(WORK, "runs", r, "log", "result.json")))
    if not runs:
        sys.exit("no runs to do")
    for r in runs:
        run_one(r, args)


if __name__ == "__main__":
    main()
