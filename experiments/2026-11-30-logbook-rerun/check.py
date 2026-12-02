# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Collect the logbook rerun's runs, measure each part and set them beside #66.

Usage: uv run check.py [--judge] [--work DIR] [--results DIR]

1. Collect. Each run under <work>/runs/ with a result.json is copied to
   results/runs/<run>/ (the product without .git, its git log without authors, run.json,
   result.json, phases.jsonl, builder.jsonl), replacing an earlier copy, so a continued
   run can be collected again. Turns, the sessions and the subagents' transcripts go to
   results/transcripts/ (kept out of git). Every text file is scrubbed as in the
   splitting-scale rig, and the session IDs in builder.jsonl become session-1,
   session-2, ... in order of first use.
2. Measure, from results/runs/ only: for each part in the tree, its steps closed, the
   split or stop, its children, and its counts of functions, scenarios, losses, hazards
   and records; the validator on the whole model; the same counts for the #66 model.
3. With --judge: a Sonnet judge (judge.md) reads one part at a time, for each part that
   closed splitting. Cached in results/judge.jsonl under the hash of its prompt.
4. Write results/table.md and results/check.json.
"""
import argparse
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
EXPERIMENTS = os.path.dirname(HERE)
sys.path.insert(0, HERE)
# The splitting-scale checker's scrub; its folder also has run.py and setup.py, so it is
# added after this one.
sys.path.append(os.path.join(EXPERIMENTS, "2026-11-30-splitting-scale"))
sys.path.append(os.path.join(EXPERIMENTS, "2026-11-28-manual-run"))
from run import TOP, Failed, ask, children_of, last_json, load, name_of  # noqa: E402
from setup import REPO, WORK  # noqa: E402

BASELINE = os.path.join(EXPERIMENTS, "2026-11-28-manual-run", "results", "product")
KINDS = {"functions": "functions/FUN-*", "scenarios": "analysis/SCN-*", "losses": "analysis/LOS-*",
         "hazards": "analysis/HAZ-*", "elicitation": "analysis/ELI-*", "research": "analysis/RES-*",
         "spikes": "analysis/SPK-*", "requirements": "requirements/REQ-*"}


def scrubber():
    """scrub_tree from the splitting-scale checker, loaded by path: it imports names from
    its own run.py and setup.py, which this folder's modules would shadow."""
    from collect import scrub_text

    identity = []
    for key in ("user.name", "user.email"):
        v = subprocess.run(["git", "config", "--global", key], capture_output=True, text=True).stdout.strip()
        if v:
            identity.append(v)
    home, user = os.path.expanduser("~"), os.path.basename(os.path.expanduser("~"))

    def scrub_tree(root):
        for folder, _, files in os.walk(root):
            for name in files:
                path = os.path.join(folder, name)
                try:
                    text = open(path, encoding="utf-8").read()
                except (UnicodeDecodeError, OSError):
                    continue
                for v in identity:
                    text = text.replace(v, "user")
                open(path, "w", encoding="utf-8").write(scrub_text(text, home, user))
    return scrub_tree


def collect(work, results):
    scrub_tree, made = scrubber(), []
    sessions = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
    for run in sorted(glob.glob(os.path.join(work, "runs", "*"))):
        run_id, log = os.path.basename(run), os.path.join(run, "log")
        if not os.path.exists(os.path.join(log, "result.json")):
            continue
        out = os.path.join(results, "runs", run_id)
        tr = os.path.join(results, "transcripts", run_id)
        for d in (out, tr):
            shutil.rmtree(d, ignore_errors=True)
        shutil.copytree(os.path.join(run, "product"), os.path.join(out, "product"),
                        ignore=shutil.ignore_patterns(".git"))
        for name in ("run.json", "result.json", "phases.jsonl", "builder.jsonl"):
            if os.path.exists(os.path.join(log, name)):
                shutil.copy2(os.path.join(log, name), out)
        git_log = subprocess.run(["git", "log", "--date=iso", "--format=%h %ad %s", "--stat"],
                                 cwd=os.path.join(run, "product"), capture_output=True, text=True).stdout
        open(os.path.join(out, "product-log.txt"), "w").write(git_log)
        os.makedirs(tr, exist_ok=True)
        if os.path.isdir(os.path.join(log, "turns")):
            shutil.copytree(os.path.join(log, "turns"), os.path.join(tr, "turns"))
        ids = []
        if os.path.exists(os.path.join(log, "builder.jsonl")):
            for x in open(os.path.join(log, "builder.jsonl")):
                sid = json.loads(x)["session_id"] if x.strip() else None
                if sid and sid not in ids:
                    ids.append(sid)
            text = open(os.path.join(out, "builder.jsonl")).read()
            for n, sid in enumerate(ids, 1):
                text = text.replace(sid, f"session-{n}")
            open(os.path.join(out, "builder.jsonl"), "w").write(text)
        for sid in ids:
            for f in glob.glob(os.path.join(sessions, "*", sid + ".jsonl")):
                shutil.copy2(f, tr)
            for f in glob.glob(os.path.join(sessions, "*", sid, "subagents", "*.json*")):
                os.makedirs(os.path.join(tr, "subagents"), exist_ok=True)
                shutil.copy2(f, os.path.join(tr, "subagents"))
        scrub_tree(out)
        scrub_tree(tr)
        made.append(run_id)
    return made


def tree(product, part=TOP, depth=0):
    """(part, depth) for the part and every child with a folder, depth first."""
    yield part, depth
    for child in children_of(product, part):
        yield from tree(product, child, depth + 1)


def measure(product, part, depth):
    model = os.path.join(product, part)
    row = {"part": name_of(part), "path": part, "depth": depth}
    for kind, pattern in KINDS.items():
        row[kind] = len(glob.glob(os.path.join(model, pattern + ".yaml")))
    row["steps_closed"] = sorted(load(os.path.join(model, "steps.yaml")))
    row["children"] = [os.path.basename(c) for c in children_of(product, part)]
    row["outcome"] = ("split" if row["children"] else "stop") if "splitting" in row["steps_closed"] else "-"
    return row


def validator(product):
    proc = subprocess.run(["uv", "run", "-q", os.path.join(REPO, "scripts", "validate.py"), product],
                          capture_output=True, text=True, timeout=180)
    return [x for x in proc.stdout.splitlines() if x.startswith(("ERRORS", "WARNINGS"))]


def cat(files):
    return "\n---\n".join(open(f).read().strip() for f in sorted(files))


def judge_prompt(product, part):
    model = os.path.join(product, part)
    chain = [os.path.normpath(part)]
    while chain[0] != os.path.normpath(TOP):
        chain.insert(0, os.path.dirname(chain[0]))
    elicitation = "\n\n".join(
        f"## {name_of(p)}\n\n" + (cat(glob.glob(os.path.join(product, p, "analysis", "ELI-*.yaml"))) or "(none)")
        for p in chain)
    parent = "(the top part: it has no parent)"
    if len(chain) > 1:
        for c in load(os.path.join(product, chain[-2], "parts.yaml")).get("parts") or []:
            if c.get("folder") == os.path.basename(part):
                parent = yaml.safe_dump(c, sort_keys=False).strip()
    research = "\n".join(
        yaml.safe_dump({k: v for k, v in load(f).items() if k in ("id", "title", "question", "findings")},
                       sort_keys=False)
        for f in sorted(glob.glob(os.path.join(model, "analysis", "RES-*.yaml"))))
    parts = os.path.join(model, "parts.yaml")
    return open(os.path.join(HERE, "judge.md")).read().format(
        functions=cat(glob.glob(os.path.join(model, "functions", "FUN-*.yaml"))),
        elicitation=elicitation, parent=parent,
        parts=open(parts).read().strip() if os.path.exists(parts) else "(no parts.yaml)",
        decision=cat(glob.glob(os.path.join(model, "decisions", "ADR-*.yaml"))) or "(none)",
        research=research or "(none)")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--judge", action="store_true")
    p.add_argument("--work", default=WORK)
    p.add_argument("--results", default=os.path.join(HERE, "results"))
    args = p.parse_args()
    results = os.path.abspath(args.results)
    os.makedirs(os.path.join(results, "runs"), exist_ok=True)
    new = collect(args.work, results)
    if new:
        print(f"collected: {', '.join(new)}; read them for anything personal before committing")

    judged_file = os.path.join(results, "judge.jsonl")
    cache = {}
    if os.path.exists(judged_file):
        cache = {e["key"]: e for e in (json.loads(x) for x in open(judged_file) if x.strip())}

    models = [("#66 (to the end of requirements)", BASELINE, None)]
    models += [(os.path.basename(d), os.path.join(d, "product"), d)
               for d in sorted(glob.glob(os.path.join(results, "runs", "*")))]
    lines = ["# Logbook rerun: results", "", "Written by check.py; do not edit by hand."]
    out = []
    for label, product, run in models:
        rows = [measure(product, part, depth) for part, depth in tree(product)]
        entry = {"model": label, "parts": rows}
        lines += ["", f"## {label}", ""]
        if run:
            result = json.load(open(os.path.join(run, "result.json")))
            entry.update(status=result["status"], cost_usd=result["cost_usd"], validator=validator(product))
            lines += [f"Status: {result['status']}. Cost: ${result['cost_usd']:.2f}. "
                      f"Validator: {', '.join(entry['validator']) or 'no output'}.", ""]
        lines += ["| Part | Depth | Steps closed | Outcome | Children | " + " | ".join(KINDS) + " |",
                  "|---" * (5 + len(KINDS)) + "|"]
        for r in rows:
            lines.append(f"| {r['part']} | {r['depth']} | {', '.join(r['steps_closed']) or '-'} | {r['outcome']} | "
                         f"{', '.join(r['children']) or '-'} | " + " | ".join(str(r[k]) for k in KINDS) + " |")
        if run:
            for r in rows:
                if r["outcome"] == "-":
                    continue
                prompt = judge_prompt(product, r["path"])
                key = hashlib.sha256(prompt.encode()).hexdigest()[:16]
                if args.judge and key not in cache:
                    try:
                        text, cost = ask(prompt)
                        cache[key] = {"key": key, "run": label, "part": r["part"], "verdict": last_json(text),
                                      "report": text, "cost_usd": cost}
                        with open(judged_file, "a") as f:
                            f.write(json.dumps(cache[key]) + "\n")
                    except (Failed, ValueError) as e:
                        print(f"judge failed on {label} {r['part']}: {e}; rerun to retry")
                if key in cache:
                    v = cache[key]["verdict"]
                    r["judge"] = v
                    lines += ["", f"Judge, {r['part']}: level {v.get('level')}, stop rule {v.get('stop_rule')}. "
                                  f"{v.get('overall')}"]
        out.append(entry)

    open(os.path.join(results, "table.md"), "w").write("\n".join(lines) + "\n")
    json.dump(out, open(os.path.join(results, "check.json"), "w"), indent=2)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
