# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Collect the splitting-scale experiment's runs and measure them.

Each run tests one part (run.json "part", from samples/<name>/part.txt): the product or a
child. Every measure reads that part's folder, not product/.

Usage: uv run check.py [--judge] [--work DIR] [--results DIR] [--samples a,b]

1. Collect. Each finished run under <work>/runs/ not yet in results/runs/ is copied
   there: the product folder without .git, its git log without authors, run.json,
   result.json and builder.jsonl. Each turn's stream-json, the main session and the
   subagents' transcripts go to results/transcripts/ (kept out of git). Every text file is scrubbed
   with scrub_text from the fixed ../2026-11-28-manual-run/collect.py.
2. Measure, from results/runs/ only, so the tables can be rebuilt from the repository:
   - outcome: split (parts.yaml has a child not retired), stop (a decision and no
     child), or none (no decision written)
   - the grouping: functions are grouped together when they contribute through exactly
     the same children (a stop puts every function in one group; a function no child
     names is in the group "uncovered"). Over the sample's functions, for two runs:
       pair agreement = the share of function pairs on which the two groupings agree
       (together in both, or apart in both); identical = the groupings are the same
   - per sample, over every pair of its runs: same outcome, the mean pair agreement,
     and how many run pairs are identical (reproducibility)
   - the sample's functions the run edited, added or removed (a gap it changed)
   - the validator's errors and warnings on each run's model
   - with --judge: a fresh Sonnet judge (judge.md: the sample and one run's output, no
     other run) reads each child, or the stop, qualitatively; cached in
     results/judge.jsonl, so a rerun calls it only for runs not yet judged
3. Write results/table.md, results/check.json and, per sample,
   results/summaries/<sample>.md: the runs side by side for a person to read.
"""
import argparse
import glob
import itertools
import json
import os
import re
import shutil
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "2026-11-28-manual-run"))
from collect import scrub_text  # noqa: E402  the fixed scrub of the manual run
from run import TOP, Failed, ancestors, ask, last_json  # noqa: E402
from setup import REPO, SAMPLES, WORK, part_of  # noqa: E402

RESULTS = RUNS = TRANSCRIPTS = SUMMARIES = JUDGE = None


def set_results(folder):
    global RESULTS, RUNS, TRANSCRIPTS, SUMMARIES, JUDGE
    RESULTS = folder
    RUNS = os.path.join(RESULTS, "runs")
    TRANSCRIPTS = os.path.join(RESULTS, "transcripts")
    SUMMARIES = os.path.join(RESULTS, "summaries")
    JUDGE = os.path.join(RESULTS, "judge.jsonl")


# ---------- collect

def git_identity():
    """The global git user name and email, which reach transcripts through git status."""
    out = []
    for key in ("user.name", "user.email"):
        v = subprocess.run(["git", "config", "--global", key], capture_output=True, text=True).stdout.strip()
        if v:
            out.append(v)
    return out


def scrub_tree(root):
    home, user = os.path.expanduser("~"), os.path.basename(os.path.expanduser("~"))
    identity = git_identity()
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


def sessions_dir():
    return os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")


def collect(work):
    made = []
    for run in sorted(glob.glob(os.path.join(work, "runs", "*"))):
        run_id, log = os.path.basename(run), os.path.join(run, "log")
        if not os.path.exists(os.path.join(log, "result.json")) or os.path.exists(os.path.join(RUNS, run_id)):
            continue
        out = os.path.join(RUNS, run_id)
        shutil.copytree(os.path.join(run, "product"), os.path.join(out, "product"),
                        ignore=shutil.ignore_patterns(".git"))
        for name in ("run.json", "result.json", "builder.jsonl"):
            if os.path.exists(os.path.join(log, name)):
                shutil.copy2(os.path.join(log, name), out)
        git_log = subprocess.run(["git", "log", "--date=iso", "--format=%h %ad %s", "--stat"],
                                 cwd=os.path.join(run, "product"), capture_output=True, text=True).stdout
        open(os.path.join(out, "product-log.txt"), "w").write(git_log)
        tr = os.path.join(TRANSCRIPTS, run_id)
        os.makedirs(tr, exist_ok=True)
        for f in glob.glob(os.path.join(log, "round-*.jsonl")):
            shutil.copy2(f, tr)
        session = json.load(open(os.path.join(log, "result.json"))).get("session")
        if session:
            for f in glob.glob(os.path.join(sessions_dir(), "*", session + ".jsonl")):
                shutil.copy2(f, os.path.join(tr, "session.jsonl"))
            for f in glob.glob(os.path.join(sessions_dir(), "*", session, "subagents", "*.json*")):
                os.makedirs(os.path.join(tr, "subagents"), exist_ok=True)
                shutil.copy2(f, os.path.join(tr, "subagents"))
        scrub_tree(out)
        scrub_tree(tr)
        made.append(run_id)
    return made


# ---------- read a run

def load(path):
    try:
        return yaml.safe_load(open(path))
    except (OSError, yaml.YAMLError):
        return None


def function_ids(model):
    return sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(model, "functions", "FUN-*.yaml")))


def edited(sample, part, model):
    """The tested part's functions whose file the run changed or removed, and the ones it added."""
    base = os.path.join(SAMPLES, sample, part, "functions")
    names = set(os.listdir(base)) | set(os.listdir(os.path.join(model, "functions")))
    out = []
    for n in sorted(names):
        a, b = os.path.join(base, n), os.path.join(model, "functions", n)
        if not os.path.exists(a):
            out.append(n[:-5] + " (added)")
        elif not os.path.exists(b):
            out.append(n[:-5] + " (removed)")
        elif open(a).read() != open(b).read():
            out.append(n[:-5])
    return out


def read_run(out, part):
    model = os.path.join(out, "product", part)
    parts = load(os.path.join(model, "parts.yaml")) or {}
    children = [c for c in parts.get("parts") or [] if isinstance(c, dict) and c.get("status") != "retired"]
    decisions = sorted(glob.glob(os.path.join(model, "decisions", "ADR-*.yaml")))
    outcome = "split" if children else "stop" if decisions else "none"
    return {"model": model, "children": children, "decisions": decisions, "outcome": outcome,
            "functions": function_ids(model)}


def grouping(outcome, children, functions):
    """Each function's group: the set of children it contributes through."""
    if outcome == "stop":
        return {f: frozenset(["(whole)"]) for f in functions}
    if outcome != "split":
        return None
    return {f: frozenset(c.get("folder") or "?" for c in children if f in (c.get("contributes_to") or []))
            or frozenset(["(uncovered)"]) for f in functions}


def agreement(a, b, functions):
    """(pair agreement, identical) of two groupings over the functions."""
    if a is None or b is None:
        return None, None
    pairs = list(itertools.combinations(functions, 2))
    if not pairs:
        return 1.0, True
    same = sum((a[f] == a[g]) == (b[f] == b[g]) for f, g in pairs)
    return same / len(pairs), same == len(pairs)


def groups_of(g):
    if g is None:
        return None
    by = {}
    for f, key in g.items():
        by.setdefault(key, []).append(f)
    return sorted(sorted(v) for v in by.values())


def validator(out):
    plugin = os.path.join(WORK, "plugin", "scripts", "validate.py")
    script = plugin if os.path.exists(plugin) else os.path.join(REPO, "scripts", "validate.py")
    proc = subprocess.run(["uv", "run", "-q", script, os.path.join(out, "product")],
                          capture_output=True, text=True, timeout=180)
    e = re.search(r"^ERRORS (\d+)", proc.stdout, re.M)
    w = re.search(r"^WARNINGS (\d+)", proc.stdout, re.M)
    return (int(e.group(1)) if e else None), (int(w.group(1)) if w else None), proc.stdout


# ---------- judge

def cat(files):
    return "\n---\n".join(open(f).read().strip() for f in files)


def part_name(p):
    return "the product" if p == TOP else os.path.basename(p)


def sample_text(sample, part):
    """The tested part's functions, then the elicitation records of the part and of every
    ancestor part, as the sample held them before the run."""
    root = os.path.join(SAMPLES, sample)
    text = ["## Functions of the part\n\n" +
            cat(sorted(glob.glob(os.path.join(root, part, "functions", "*.yaml"))))]
    for p in ancestors(part):
        files = sorted(glob.glob(os.path.join(root, p, "analysis", "ELI-*.yaml")))
        if files:
            text.append(f"## Elicitation records of {part_name(p)}" + (" (the part itself)" if p == part else " (an ancestor)")
                        + "\n\n" + cat(files))
    return "\n\n".join(text)


def parent_entry(sample, part):
    """The parent's parts.yaml entry for the part, when the part is a child, else a note."""
    if os.path.normpath(part) == TOP:
        return "(the top part: it has no parent)"
    parent, folder = os.path.split(os.path.normpath(part))
    data = load(os.path.join(SAMPLES, sample, parent, "parts.yaml")) or {}
    for c in data.get("parts") or []:
        if isinstance(c, dict) and c.get("folder") == folder:
            return yaml.safe_dump(c, sort_keys=False).strip()
    return "(the parent's parts.yaml has no entry for this part)"


def run_additions(sample, part, model):
    """The final versions of the part's analysis/ELI-*, analysis/RES-* and functions/ in the
    run, each marked new, changed or unchanged against the sample. Unchanged functions are
    left out (the judge has the sample's); removed functions are listed."""
    base = os.path.join(SAMPLES, sample, part)
    out = []
    for sub, patterns in (("analysis", ("ELI-*.yaml", "RES-*.yaml")), ("functions", ("*.yaml",))):
        files = sorted(f for pat in patterns for f in glob.glob(os.path.join(model, sub, pat)))
        for f in files:
            orig = os.path.join(base, sub, os.path.basename(f))
            mark = "NEW" if not os.path.exists(orig) else "CHANGED" if open(orig).read() != open(f).read() else "unchanged"
            if sub == "functions" and mark == "unchanged":
                continue
            out.append(f"### {sub}/{os.path.basename(f)} [{mark}]\n\n{open(f).read().strip()}")
        if sub == "functions":
            gone = sorted(n for n in os.listdir(os.path.join(base, sub))
                          if not os.path.exists(os.path.join(model, sub, n)))
            out += [f"### functions/{n} [REMOVED by the run]" for n in gone]
    return "\n\n".join(out) or "(none)"


def judge(run_id, sample, part, r, cache):
    if run_id in cache or r["outcome"] == "none":
        return cache.get(run_id)
    parts = os.path.join(r["model"], "parts.yaml")
    prompt = open(os.path.join(HERE, "judge.md")).read().format(
        model=sample_text(sample, part),
        purpose=parent_entry(sample, part),
        added=run_additions(sample, part, r["model"]),
        parts=open(parts).read().strip() if os.path.exists(parts) else "(no parts.yaml)",
        decision="\n---\n".join(open(d).read().strip() for d in r["decisions"]) or "(none)")
    try:
        text, cost = ask(prompt)
        verdict = last_json(text)
    except (Failed, ValueError) as e:
        print(f"judge failed on {run_id}: {e}; rerun to retry")
        return None
    entry = {"run": run_id, "verdict": verdict, "report": text, "cost_usd": cost}
    with open(JUDGE, "a") as f:
        f.write(json.dumps(entry) + "\n")
    cache[run_id] = entry
    return entry


# ---------- write

def fmt(x):
    return "-" if x is None else f"{x:.2f}" if isinstance(x, float) else str(x)


def oneline(text):
    return " ".join(str(text or "").split())


def summary(sample, runs, cache):
    """The sample's runs side by side, for a person to read."""
    lines = [f"# {sample}: the runs side by side", "",
             "Written by check.py. Each run is a fresh agent; the judge saw one run at a time.", ""]
    for row, r in runs:
        lines += [f"## {row['run']}", "",
                  f"**{row['outcome']}**, status {row['status']}, {fmt(row['replies'])} builder replies, "
                  f"validator {fmt(row['validator_errors'])} errors / {fmt(row['validator_warnings'])} warnings.", ""]
        if r["children"]:
            lines += ["| Child | Purpose | Contributes to |", "|---|---|---|"]
            for c in r["children"]:
                lines.append(f"| {c.get('folder')} | {oneline(c.get('purpose'))} | "
                             f"{', '.join(c.get('contributes_to') or [])} |")
            lines.append("")
        for d in r["decisions"]:
            adr = load(d) or {}
            lines += [f"**{adr.get('id')}** ({adr.get('status')}): {oneline(adr.get('decision'))}", "",
                      f"Reason: {oneline(adr.get('reason'))}", "", "Rejected:"]
            lines += [f"- {oneline(a.get('option'))}: {oneline(a.get('why_not'))}"
                      for a in adr.get("alternatives") or [] if isinstance(a, dict)]
            lines.append("")
        j = cache.get(row["run"])
        if j:
            v = j.get("verdict") or {}
            lines += ["Judge:"]
            lines += [f"- {c.get('folder')}: grounded {c.get('grounded')}, wrong kind {c.get('wrong_kind')}; "
                      f"{oneline(c.get('verdict'))}" for c in v.get("children") or [] if isinstance(c, dict)]
            lines += [f"- overall: {oneline(v.get('overall'))}", "", "<details><summary>Judge's reading</summary>", "",
                      j.get("report", "").strip(), "", "</details>", ""]
    os.makedirs(SUMMARIES, exist_ok=True)
    open(os.path.join(SUMMARIES, f"{sample}.md"), "w").write("\n".join(lines) + "\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--judge", action="store_true")
    p.add_argument("--work", default=WORK)
    p.add_argument("--results", default=os.path.join(HERE, "results"),
                   help="where to collect and write (the pilot uses pilot/)")
    p.add_argument("--samples", default="", help="comma-separated; default every run collected")
    args = p.parse_args()
    set_results(os.path.abspath(args.results))
    wanted = set(args.samples.split(",")) if args.samples else None
    os.makedirs(RUNS, exist_ok=True)
    new = collect(args.work)
    if new:
        print(f"collected {len(new)} runs: {', '.join(new)}; read them for anything personal before committing")
    cache = {}
    if os.path.exists(JUDGE):
        for line in open(JUDGE):
            if line.strip():
                e = json.loads(line)
                cache[e["run"]] = e

    rows, by_sample = [], {}
    for out in sorted(glob.glob(os.path.join(RUNS, "*"))):
        run_id = os.path.basename(out)
        meta = json.load(open(os.path.join(out, "run.json")))
        result = json.load(open(os.path.join(out, "result.json")))
        sample = meta["sample"]
        if wanted and sample not in wanted:
            continue
        part = meta.get("part") or part_of(sample)
        functions = function_ids(os.path.join(SAMPLES, sample, part))
        r = read_run(out, part)
        g = grouping(r["outcome"], r["children"], functions)
        errors, warnings, _ = validator(out)
        covered = set().union(*[set(c.get("contributes_to") or []) for c in r["children"]])
        failed = result["status"].startswith("failed")
        if args.judge and not failed:
            judge(run_id, sample, part, r, cache)
        row = {"run": run_id, "sample": sample, "part": part, "status": result["status"], "replies": result.get("replies"),
               "cost_usd": result.get("cost_usd"), "outcome": r["outcome"], "children": len(r["children"]),
               "decisions": len(r["decisions"]),
               "uncovered": sorted(set(functions) - covered) if r["outcome"] == "split" else [],
               "functions_changed": edited(sample, part, r["model"]),
               "groups": groups_of(g), "validator_errors": errors, "validator_warnings": warnings,
               "judged": run_id in cache, "failed": failed}
        rows.append(row)
        if not failed:
            by_sample.setdefault(sample, []).append((row, r, g, functions))

    samples = []
    for sample, runs in sorted(by_sample.items()):
        functions = runs[0][3]
        pairs = [agreement(a[2], b[2], functions) for a, b in itertools.combinations(runs, 2)]
        scores = [x for x, _ in pairs if x is not None]
        outcomes = [row["outcome"] for row, *_ in runs]
        samples.append({"sample": sample, "runs": len(runs), "outcomes": outcomes,
                        "same_outcome": len(set(outcomes)) == 1,
                        "pair_agreement_mean": sum(scores) / len(scores) if scores else None,
                        "pair_agreement_min": min(scores) if scores else None,
                        "identical_pairs": f"{sum(bool(s) for _, s in pairs)}/{len(pairs)}",
                        "validator_clean": f"{sum(row['validator_errors'] == 0 for row, *_ in runs)}/{len(runs)}"})
        summary(sample, [(row, r) for row, r, *_ in runs], cache)

    lines = ["# Splitting scale: results", "",
             "Written by check.py; do not edit by hand. Pair agreement: the share of function pairs on",
             "which two runs' groupings agree (together in both, or apart in both). Failed runs are",
             "listed and not measured. The judge's readings are in summaries/.", "",
             "## Per sample (reproducibility)", "",
             "| Sample | Runs | Outcomes | Same outcome | Pair agreement, mean | Pair agreement, lowest | Identical run pairs | Validator clean |",
             "|---|---|---|---|---|---|---|---|"]
    for s in samples:
        lines.append(f"| {s['sample']} | {s['runs']} | {', '.join(s['outcomes'])} | {'yes' if s['same_outcome'] else 'no'} | "
                     f"{fmt(s['pair_agreement_mean'])} | {fmt(s['pair_agreement_min'])} | {s['identical_pairs']} | "
                     f"{s['validator_clean']} |")
    lines += ["", "## Per run", "",
              "| Run | Status | Replies | Cost $ | Outcome | Children | Decisions | Uncovered | Functions changed | Groups | Validator errors / warnings | Judged |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        groups = "; ".join("{" + ", ".join(gr) + "}" for gr in r["groups"]) if r["groups"] else "-"
        lines.append(f"| {r['run']} | {r['status']} | {fmt(r['replies'])} | {fmt(r['cost_usd'])} | {r['outcome']} | "
                     f"{r['children']} | {r['decisions']} | {', '.join(r['uncovered']) or '-'} | "
                     f"{', '.join(r['functions_changed']) or '-'} | {groups} | "
                     f"{fmt(r['validator_errors'])} / {fmt(r['validator_warnings'])} | {'yes' if r['judged'] else '-'} |")
    open(os.path.join(RESULTS, "table.md"), "w").write("\n".join(lines) + "\n")
    json.dump({"samples": samples, "runs": rows}, open(os.path.join(RESULTS, "check.json"), "w"), indent=2)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
