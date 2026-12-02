# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6", "jsonschema>=4.18"]
# ///
"""Check a datum model: each file against its schema, then the rules across files.

Run from the builder's repo: uv run validate.py [repo root]
Prints errors and warnings; exits 1 when there is an error. Clean means no errors.
"""
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry
from referencing.jsonschema import DRAFT202012

ROOT = Path(".datum/model")
SCHEMAS = Path(__file__).resolve().parent.parent / "schemas"
ID = r"[A-Z]{3}-[0-9A-HJKMNP-TV-Z]{4}"
LINK = re.compile(rf"^({ID})(?:#([1-9][0-9]*))?$")
BY_PREFIX = {
    "FUN": "function", "SCN": "scenario", "ELI": "elicitation", "LOS": "loss", "HAZ": "hazard",
    "REQ": "requirement", "PRF": "proof", "ADR": "decision", "IFC": "interface", "EXT": "external",
}
UNCHECKED = {"SPK", "RES"}  # no schema yet: their step brings one; their IDs still resolve


class Loader(yaml.SafeLoader):
    """Safe YAML that keeps dates as text, so a schema checks them as strings."""


Loader.yaml_implicit_resolvers = {
    k: [r for r in v if r[0] != "tag:yaml.org,2002:timestamp"]
    for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def load_schemas():
    docs = {p.name: yaml.load(p.read_text(), Loader) for p in SCHEMAS.glob("*.yaml")}
    registry = Registry().with_resources(
        (name, DRAFT202012.create_resource(doc)) for name, doc in docs.items()
    )
    return {name[:-5]: Draft202012Validator(doc, registry=registry) for name, doc in docs.items()}


def bool_keys(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if isinstance(k, bool):
                yield k
            yield from bool_keys(v)
    elif isinstance(x, list):
        for i in x:
            yield from bool_keys(i)


def links(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k != "id":
                yield from links(v)
    elif isinstance(x, list):
        for i in x:
            yield from links(i)
    elif isinstance(x, str) and LINK.match(x):
        yield x


def part_of(f):
    """The part folder a file belongs to: the folder above its type folder."""
    return f.parent.parent


def home(f):
    """The part an artifact belongs to; a part entry belongs to the part whose parts.yaml holds it."""
    return f.parent if f.name in ("parts.yaml", "steps.yaml") else part_of(f)


def main():
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    model = repo / ROOT
    if not model.is_dir():
        print(f"no model: {model} does not exist")
        return 1
    validators = load_schemas()
    errs, warns, arts, steps = [], [], {}, []

    def rel(f):
        return f.relative_to(repo).as_posix()

    for f in sorted(model.rglob("*")):
        if not f.is_file():
            continue
        if f.suffix != ".yaml":
            warns.append(f"{rel(f)}: not a model file (only .yaml belongs in the model)")
            continue
        try:
            d = yaml.load(f.read_text(), Loader)
        except yaml.YAMLError as e:
            errs.append(f"{rel(f)}: not valid YAML: {str(e).splitlines()[0]}")
            continue
        for k in bool_keys(d):
            errs.append(f"{rel(f)}: key read as boolean {k} (quote it, or avoid on/off/yes/no)")
        if f.name == "steps.yaml":
            kind = "steps"
        elif f.name == "parts.yaml":
            kind = "parts"
        else:
            prefix = f.stem[:3]
            kind = "unchecked" if prefix in UNCHECKED else BY_PREFIX.get(prefix)
            if kind is None:
                warns.append(f"{rel(f)}: no schema for this file yet, not checked")
                continue
        for e in validators[kind].iter_errors(d) if kind in validators else []:
            where = "/".join(str(p) for p in e.absolute_path)
            msg = e.message
            if e.validator == "anyOf" and not where and kind == "requirement":
                msg = "no reason to exist: needs of, parent, answers or source"
            errs.append(f"{rel(f)}: {where + ': ' if where else ''}{msg}")
        if not isinstance(d, dict):
            continue
        if kind == "steps":
            steps.append((d, f))
            continue
        if kind == "parts":  # each entry is an artifact with its own ID
            entries = [x for x in d.get("parts") or [] if isinstance(x, dict)]
            folders = [x.get("folder") for x in entries]
            for x in {x for x in folders if folders.count(x) > 1}:
                errs.append(f"{rel(f)}: folder {x} named twice")
            for x in entries:
                if isinstance(x.get("id"), str):
                    if x["id"] in arts:
                        errs.append(f"{rel(f)}: id {x['id']} also used by {rel(arts[x['id']][1])}")
                    else:
                        arts[x["id"]] = (x, f)
            continue
        if d.get("id") != f.stem:
            errs.append(f"{rel(f)}: file name is not the id ({d.get('id')})")
            continue
        if d["id"] in arts:
            errs.append(f"{rel(f)}: id also used by {rel(arts[d['id']][1])}")
            continue
        arts[d["id"]] = (d, f)

    # Numbered entries and steps: unique, because links name them by number.
    numbers = {}
    for i, (d, f) in arts.items():
        items = d.get("entries") if i.startswith("ELI") else d.get("steps") if i.startswith("SCN") else None
        if not isinstance(items, list):
            continue
        ns = [x.get("n") for x in items if isinstance(x, dict)]
        for n in {n for n in ns if ns.count(n) > 1}:
            errs.append(f"{rel(f)}: number {n} used twice")
        numbers[i] = {x.get("n"): x for x in items if isinstance(x, dict)}

    # Every link resolves, and a #n names an entry or step that exists.
    for i, (d, f) in arts.items():
        for link in links(d):
            target, n = LINK.match(link).groups()
            if target not in arts:
                errs.append(f"{rel(f)}: {link} does not exist")
            elif n and int(n) not in numbers.get(target, {}):
                errs.append(f"{rel(f)}: {link}: {target} has no number {n}")

    # Rules by type, the same at every level. Level- and step-specific rules (a product
    # function serves a scenario, every need is covered) are gate checks, not these.
    def same_part(f, link, kind):
        if link in arts and part_of(arts[link][1]) != part_of(f):
            errs.append(f"{rel(f)}: {link} is not a {kind} of this part")

    # A part's own ID is its entry in its parent's parts.yaml; the top part has none.
    part_id = {
        home(f) / x["folder"]: i
        for i, (x, f) in arts.items()
        if i.startswith("PRT") and isinstance(x.get("folder"), str)
    }

    for i, (d, f) in arts.items():
        if i.startswith("FUN"):
            p = d.get("parent")
            if p in arts and part_of(arts[p][1]) != part_of(f).parent:
                errs.append(f"{rel(f)}: parent {p} is not a function of the parent part")
            # A flow between two functions is written at both ends.
            for x in d.get("inputs") or []:
                src = x.get("from") if isinstance(x, dict) else None
                if isinstance(src, str) and src.startswith("FUN-") and src in arts:
                    same_part(f, src, "function")
                    outs = arts[src][0].get("outputs") or []
                    if not any(i in (o.get("to") or []) for o in outs if isinstance(o, dict)):
                        errs.append(f"{rel(f)}: input from {src}, which has no output to {i}")
            for x in d.get("outputs") or []:
                for dst in (x.get("to") or []) if isinstance(x, dict) else []:
                    if isinstance(dst, str) and dst.startswith("FUN-") and dst in arts:
                        same_part(f, dst, "function")
                        ins = arts[dst][0].get("inputs") or []
                        if not any(o.get("from") == i for o in ins if isinstance(o, dict)):
                            errs.append(f"{rel(f)}: output to {dst}, which has no input from {i}")
        elif i.startswith("REQ"):
            of = d.get("of")
            if isinstance(of, str) and of.startswith("FUN-"):
                same_part(f, of, "function")
            elif of in arts and part_of(arts[of][1]) != part_of(f):
                # The child writes its own side of an interface its parent defined.
                if part_of(arts[of][1]) != part_of(f).parent:
                    errs.append(f"{rel(f)}: {of} is not an interface of this part or the part above")
                elif part_id.get(part_of(f)) not in (arts[of][0].get("between") or []):
                    errs.append(f"{rel(f)}: {of} does not name this part")
            p = d.get("parent")
            if p in arts and part_of(arts[p][1]) not in (part_of(f), part_of(f).parent):
                errs.append(f"{rel(f)}: parent {p} is not a requirement of this part or the part above")
            for h in d.get("answers") or []:
                same_part(f, h, "hazard")
            text = d.get("statement")
            if isinstance(text, str):
                n = text.count("{measure}")
                if "measure" in d and n != 1:
                    errs.append(f"{rel(f)}: statement must hold {{measure}} exactly once (found {n})")
                elif "measure" not in d and n:
                    errs.append(f"{rel(f)}: statement holds {{measure}} but there is no measure")
                if len(re.findall(r"\bshall\b", text, re.I)) > 1:
                    warns.append(f"{rel(f)}: more than one 'shall': usually two requirements")
            if d.get("pattern") == "none":
                warns.append(f"{rel(f)}: pattern none: check whether an EARS pattern fits")
        elif i.startswith("PRF"):
            same_part(f, d.get("covers"), "requirement")
        elif i.startswith("IFC"):
            ends = d.get("between") if isinstance(d.get("between"), list) else []
            for x in d.get("items") or []:
                src = x.get("from") if isinstance(x, dict) else None
                if isinstance(src, str) and src not in ends:
                    errs.append(f"{rel(f)}: item from {src}, which is not one of its ends")
            for x in ends:
                # An external is defined in this part or a part above it.
                if isinstance(x, str) and x.startswith("EXT-") and x in arts:
                    if part_of(arts[x][1]) not in (part_of(f), *part_of(f).parents):
                        errs.append(f"{rel(f)}: {x} is not an external of this part or a part above")
            p = d.get("parent")
            if p in arts and part_of(arts[p][1]) != part_of(f).parent:
                errs.append(f"{rel(f)}: parent {p} is not an interface of the part above")
        elif i.startswith("PRT"):
            for x in d.get("contributes_to") or []:
                if x in arts and home(arts[x][1]) != home(f):
                    errs.append(f"{rel(f)}: {i}: {x} is not a function of this part")
        elif i.startswith("ADR"):
            # Drivers, parts, evidence and the superseded decision all belong to this part.
            for x in links({k: d.get(k) for k in ("drivers", "parts", "evidence", "supersedes")}):
                t = LINK.match(x).group(1)
                if t in arts and home(arts[t][1]) != home(f):
                    errs.append(f"{rel(f)}: {x} is not in this part")

    # A requirement's parents end somewhere: following parent never returns to it.
    for i, (d, f) in sorted(arts.items()):
        if not i.startswith("REQ"):
            continue
        seen, p = {i}, d.get("parent")
        while p in arts and p not in seen:
            seen.add(p)
            p = arts[p][0].get("parent")
        if p == i:
            errs.append(f"{rel(f)}: parent loops back to {i}")

    # Decisions: one new entry replaces one old one.
    replaced = {}
    for i, (d, f) in sorted(arts.items()):
        if i.startswith("ADR") and isinstance(d.get("supersedes"), str):
            s = d["supersedes"]
            if s in replaced:
                errs.append(f"{rel(f)}: {s} is already superseded by {replaced[s]}")
            replaced[s] = i
    # A proposal replaces nothing until the builder agrees it.
    in_force = {s: i for s, i in replaced.items() if arts[i][0].get("status") == "agreed"}
    # A closed splitting step names the part's current decision to split or stop.
    for d, f in steps:
        s = (d.get("splitting") or {}).get("decision") if isinstance(d.get("splitting"), dict) else None
        if not isinstance(s, str):
            continue
        if s not in arts:
            errs.append(f"{rel(f)}: splitting: {s} does not exist")
        elif home(arts[s][1]) != home(f):
            errs.append(f"{rel(f)}: splitting: {s} is not a decision of this part")
        elif s in in_force:
            errs.append(f"{rel(f)}: splitting: {s} is superseded by {in_force[s]}; name the current decision")

    print(f"ERRORS {len(errs)}")
    for e in errs:
        print(f"  {e}")
    print(f"WARNINGS {len(warns)}")
    for w in warns:
        print(f"  {w}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
