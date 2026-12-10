"""Shared helpers for building and verifying content (runs under CPython)."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
sys.path.insert(0, str(ROOT))

from harness import runner  # noqa: E402
from harness.viz import run_viz  # noqa: E402

REQUIRED = ["id", "title", "difficulty", "pattern", "statement", "examples", "constraints", "signature",
            "recognition", "lesson", "hints", "tests", "complexity", "key_points"]
LESSON_KEYS = ["intuition", "brute_force", "bottleneck", "key_insight", "optimal", "invariant", "complexity",
               "edge_cases"]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_yaml(path: Path) -> Any:
    return yaml.safe_load(read(path))


def problem_dirs() -> List[Path]:
    return sorted(p for p in (CONTENT / "problems").iterdir() if (p / "problem.yaml").exists())


def load_problem(d: Path) -> Dict[str, Any]:
    meta = load_yaml(d / "problem.yaml")
    missing = [k for k in REQUIRED if k not in meta]
    if missing:
        raise ValueError(f"{d.name}: missing fields {missing}")
    if meta["id"] != d.name:
        raise ValueError(f"{d.name}: id {meta['id']!r} must match the folder name")
    files = {"solution": read(d / "solution.py")}
    for name in ("brute", "viz", "gen", "checker"):
        f = d / f"{name}.py"
        if f.exists():
            files[name] = read(f)
    for m in meta.get("common_mistakes", []):
        m["code"] = read(d / m["file"])
    meta["_files"] = files
    return meta


DESIGN_PARAMS = [{"name": "ops", "type": "List[str]"}, {"name": "args", "type": "List[list]"}]


def signature_params(sig: Dict[str, Any]) -> List[Dict[str, str]]:
    if sig.get("design") and not sig.get("pipeline"):
        return DESIGN_PARAMS
    return sig["params"]


def build_spec(meta: Dict[str, Any], compute_expected: bool = True) -> Dict[str, Any]:
    sig = meta["signature"]
    files = meta["_files"]
    spec: Dict[str, Any] = {
        "fn": sig.get("fn") or sig.get("design"), "params": signature_params(sig), "returns": sig.get("returns"),
        "compare": sig.get("compare", "exact"), "reference": files["solution"],
        "perf": meta.get("perf", {}), "tests": [],
    }
    if sig.get("design"):
        spec["design"] = {"class": sig["design"]}
        init = next((m for m in sig.get("methods", []) if m.get("name") == "__init__"), None)
        if init and any(prm.get("type") for prm in init.get("params", [])):
            # constructor arguments that need building (e.g. a TreeNode from its level-order list)
            spec["design"]["init_types"] = [prm.get("type", "any") for prm in init["params"]]
        if sig.get("pipeline"):
            spec["design"]["pipeline"] = sig["pipeline"]
    if sig.get("mutates"):
        spec["mutates"] = sig["mutates"]
    if "gen" in files:
        spec["generator"] = files["gen"]
    if "checker" in files:
        spec["checker"] = files["checker"]
    if meta.get("probe"):
        spec["probe"] = meta["probe"]
    if meta.get("small_inputs"):
        spec["small_inputs"] = meta["small_inputs"]
    ref = runner.load_entry(spec, files["solution"], "<reference>")
    for i, t in enumerate(meta["tests"]):
        test = {"id": f"t{i + 1}", "tags": t.get("tags", []), "visible": bool(t.get("visible"))}
        if "generated" in t:
            if "generator" not in spec:
                raise ValueError(f"{meta['id']}: generated test needs gen.py")
            test["generated"] = t["generated"]
        else:
            test["input"] = t["input"]
            if compute_expected:
                test["expected"] = runner.call(ref, spec, t["input"])
        spec["tests"].append(test)
    return spec


def fenced(code: str) -> str:
    return "```python\n" + code.rstrip() + "\n```"


def render_lesson(meta: Dict[str, Any]) -> Dict[str, str]:
    files = meta["_files"]
    out = {}
    for key in LESSON_KEYS:
        text = meta["lesson"].get(key, "")
        text = text.replace("{{solution}}", fenced(files["solution"]))
        if "brute" in files:
            text = text.replace("{{brute}}", fenced(files["brute"]))
        if "{{" in text:
            raise ValueError(f"{meta['id']}: unknown placeholder in lesson.{key}")
        out[key] = text
    return out


def viz_inputs(meta: Dict[str, Any]) -> List[Dict[str, Any]]:
    items = list(meta.get("viz_inputs") or [])
    if not items:
        items = [{"label": f"Example {i + 1}", "input": ex["input"]} for i, ex in enumerate(meta["examples"])]
    return items


def build_viz(meta: Dict[str, Any], spec: Dict[str, Any]) -> List[Dict[str, Any]]:
    files = meta["_files"]
    if "viz" not in files:
        return []
    ref = runner.load_entry(spec, files["solution"], "<reference>")
    out = []
    for item in viz_inputs(meta):
        res = run_viz(files["viz"], files["solution"], spec["params"], item["input"], spec.get("returns"))
        expected = runner.call(ref, spec, item["input"])
        if not runner.outputs_equal(spec, item["input"], expected, res["result"]):
            raise ValueError(f"{meta['id']}: viz result {res['result']} != reference {expected} for {item['label']}")
        out.append({"label": item["label"], "input": item["input"], "frames": res["frames"], "result": res["result"]})
    return out


def mutant_signature(spec: Dict[str, Any], code: str) -> Dict[str, Any]:
    """Which correctness tests a buggy solution fails (perf tests excluded)."""
    light = dict(spec, tests=[t for t in spec["tests"] if "perf" not in t["tags"]])
    res = runner.run_suite(light, code, "submit")
    return {"failed": [t["id"] for t in res["tests"] if not t["passed"]], "status": res["status"],
            "failed_tags": res["failed_tags"]}


def dump_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=False)
