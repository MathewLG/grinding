#!/usr/bin/env python3
"""Build app/src/generated/content.json from content/ (YAML + Python files).

Usage: python3 scripts/build_content.py [--check]
  --check  fail if the generated file is out of date (used in CI)
"""
from __future__ import annotations

import difflib
import random
import sys
from pathlib import Path

import sd_lib
from content_lib import (CONTENT, ROOT, build_spec, build_viz, dump_json, load_problem, load_yaml,
                         mutant_signature, problem_dirs, read, render_lesson)

OUT = ROOT / "app" / "src" / "generated" / "content.json"
SD_OUT = ROOT / "app" / "src" / "generated" / "sd.json"  # system design: loaded lazily by its own pages
HARNESS_FILES = sorted(p.name for p in (ROOT / "harness").glob("*.py"))
PASSTHROUGH = ["id", "title", "difficulty", "pattern", "subpattern", "lists", "leetcode_url", "statement",
               "examples", "constraints", "recognition", "pattern_quiz", "approach_quiz", "hints", "pseudocode",
               "scaffold", "walkthrough", "complexity", "faq", "follow_ups", "key_points"]


def build_problem(d: Path) -> dict:
    meta = load_problem(d)
    random.seed(meta["id"])  # design problems may call random (e.g. getRandom): keep the output deterministic
    spec = build_spec(meta)
    files = meta["_files"]
    problem = {k: meta[k] for k in PASSTHROUGH if k in meta}
    problem["signature"] = meta["signature"]
    problem["lesson"] = render_lesson(meta)
    problem["solution"] = files["solution"]
    problem["brute"] = files.get("brute")
    problem["viz_code"] = files.get("viz")
    problem["viz"] = build_viz(meta, spec)
    problem["spec"] = spec
    problem["mistakes"] = []
    for m in meta.get("common_mistakes", []):
        sig = mutant_signature(spec, m["code"])
        problem["mistakes"].append({"id": m["id"], "tags": m["tags"], "message": m["message"],
                                    "fix_hint": m.get("fix_hint", ""), "failed": sig["failed"],
                                    "code": m["code"], "bug_lines": bug_lines(files["solution"], m["code"])})
    problem["starter"] = starter_code(meta)
    return problem


def _norm(line: str) -> str:
    return line.split("  #")[0].strip()


def bug_lines(solution: str, mutant: str) -> list[int]:
    """1-based lines of the mutant that differ from the reference (comments and spacing ignored), for the
    'spot the bug' review. A deleted line marks its neighbours in the mutant."""
    a = [_norm(x) for x in solution.splitlines()]
    b = [_norm(x) for x in mutant.splitlines()]
    out: set[int] = set()
    for tag, _i1, _i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ("replace", "insert"):
            out.update(j for j in range(j1, j2) if b[j])
        elif tag == "delete":
            out.update(j for j in (j1 - 1, j1) if 0 <= j < len(b) and b[j])
    return sorted(j + 1 for j in out)


def starter_code(meta: dict) -> str:
    sig = meta["signature"]
    if sig.get("design"):
        out = [f"class {sig['design']}:"]
        for m in sig["methods"]:
            params = "".join(f", {p['name']}: {p['type']}" for p in m.get("params", []))
            ret = f" -> {m['returns']}" if m.get("returns") else ""
            out += [f"    def {m['name']}(self{params}){ret}:", "        pass", ""]
        return "\n".join(out).rstrip() + "\n"
    params = ", ".join(f"{p['name']}: {p['type']}" for p in sig["params"] if not p.get("input_only"))
    ret = f" -> {sig['returns']}" if sig.get("returns") else ""
    # GraphNode is the harness's name for the graph flavour of `Node`; solutions just call it Node.
    params, ret = params.replace("GraphNode", "Node"), ret.replace("GraphNode", "Node")
    return f"class Solution:\n    def {sig['fn']}(self, {params}){ret}:\n        pass\n"


def build() -> str:
    seed = load_yaml(CONTENT / "seed-list.yaml")
    patterns = []
    for p in seed["patterns"]:
        page = CONTENT / "patterns" / f"{p['id']}.yaml"
        patterns.append({**p, **(load_yaml(page) if page.exists() else {}), "authored": page.exists()})
    problems = {d.name: build_problem(d) for d in problem_dirs()}
    seeded = {pr["id"] for p in seed["patterns"] for pr in p["problems"] + p.get("extended", [])}
    unknown = set(problems) - seeded
    if unknown:
        raise SystemExit(f"Problems missing from seed-list.yaml: {sorted(unknown)}")
    harness = {name: read(ROOT / "harness" / name) for name in HARNESS_FILES}
    return dump_json({"version": 1, "patterns": patterns, "problems": problems, "harness": harness}) + "\n"


def main() -> None:
    outputs = {OUT: build(), SD_OUT: dump_json(sd_lib.build()) + "\n"}
    if "--check" in sys.argv:
        for path, content in outputs.items():
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"{path.name} is out of date: run `python3 scripts/build_content.py` and commit it.")
        print("content.json and sd.json are up to date")
        return
    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path.relative_to(ROOT)} ({len(content) // 1024} KB)")


if __name__ == "__main__":
    main()
