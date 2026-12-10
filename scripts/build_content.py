#!/usr/bin/env python3
"""Build app/src/generated/content.json from content/ (YAML + Python files).

Usage: python3 scripts/build_content.py [--check]
  --check  fail if the generated file is out of date (used in CI)
"""
from __future__ import annotations

import sys
from pathlib import Path

from content_lib import (CONTENT, ROOT, build_spec, build_viz, dump_json, load_problem, load_yaml,
                         mutant_signature, problem_dirs, read, render_lesson)

OUT = ROOT / "app" / "src" / "generated" / "content.json"
HARNESS_FILES = ["__init__.py", "structures.py", "compare.py", "errors.py", "runner.py", "viz.py"]
PASSTHROUGH = ["id", "title", "difficulty", "pattern", "subpattern", "lists", "leetcode_url", "statement",
               "examples", "constraints", "recognition", "pattern_quiz", "approach_quiz", "hints", "pseudocode",
               "scaffold", "walkthrough", "complexity", "faq", "follow_ups", "key_points"]


def build_problem(d: Path) -> dict:
    meta = load_problem(d)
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
                                    "fix_hint": m.get("fix_hint", ""), "failed": sig["failed"]})
    problem["starter"] = starter_code(meta)
    return problem


def starter_code(meta: dict) -> str:
    sig = meta["signature"]
    if sig.get("design"):
        out = [f"class {sig['design']}:"]
        for m in sig["methods"]:
            params = "".join(f", {p['name']}: {p['type']}" for p in m.get("params", []))
            ret = f" -> {m['returns']}" if m.get("returns") else ""
            out += [f"    def {m['name']}(self{params}){ret}:", "        pass", ""]
        return "\n".join(out).rstrip() + "\n"
    params = ", ".join(f"{p['name']}: {p['type']}" for p in sig["params"])
    ret = f" -> {sig['returns']}" if sig.get("returns") else ""
    return f"class Solution:\n    def {sig['fn']}(self, {params}){ret}:\n        pass\n"


def build() -> str:
    seed = load_yaml(CONTENT / "seed-list.yaml")
    patterns = []
    for p in seed["patterns"]:
        page = CONTENT / "patterns" / f"{p['id']}.yaml"
        patterns.append({**p, **(load_yaml(page) if page.exists() else {}), "authored": page.exists()})
    problems = {d.name: build_problem(d) for d in problem_dirs()}
    seeded = {pr["id"] for p in seed["patterns"] for pr in p["problems"]}
    unknown = set(problems) - seeded
    if unknown:
        raise SystemExit(f"Problems missing from seed-list.yaml: {sorted(unknown)}")
    harness = {name: read(ROOT / "harness" / name) for name in HARNESS_FILES}
    return dump_json({"version": 1, "patterns": patterns, "problems": problems, "harness": harness}) + "\n"


def main() -> None:
    content = build()
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != content:
            raise SystemExit("content.json is out of date: run `python3 scripts/build_content.py` and commit it.")
        print("content.json is up to date")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(content, encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} ({len(content) // 1024} KB)")


if __name__ == "__main__":
    main()
