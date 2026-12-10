"""System design content (SPEC §12): load, validate and build `content/system-design/`.

Layout:
  components.yaml          the component catalog (diagram node types: role, scaling notes, failure modes)
  concepts/<id>.yaml       concept pages
  cases/<id>.yaml          case studies (requirements, estimation, API, data model, staged diagram, flows, failures...)

Estimation formulas are plain arithmetic over the inputs and earlier outputs. They're evaluated here with a restricted
AST walker (CI) and in the app by a small parser (the CSP has no 'unsafe-eval'), so both must accept the same grammar:
numbers, names, + - * / ** //, parentheses, and the functions below.
"""
from __future__ import annotations

import ast
import math
from pathlib import Path
from typing import Any, Dict, List

from content_lib import CONTENT, load_yaml

SD = CONTENT / "system-design"
FUNCS = {"ceil": math.ceil, "floor": math.floor, "max": max, "min": min, "log2": math.log2, "round": round,
         "sqrt": math.sqrt}
AREAS = ["basics", "traffic", "caching", "data", "distributed", "async", "storage", "communication", "architecture",
         "operations"]
LEVELS = ["starter", "core", "advanced"]
SIMS = {"hash-ring", "cache", "replication", "rate-limiter", "sharding", "queue", "quorum", "load-balancer", "cap", "fanout",
        "geo", "bloom", "clocks"}  # app/src/sd/sims/logic.ts
CASE_REQUIRED = ["id", "title", "level", "summary", "concepts", "requirements", "estimation", "api", "data_model",
                 "components", "edges", "stages", "flows", "deep_dives", "failures", "follow_ups", "rubric", "quiz"]
CONCEPT_REQUIRED = ["id", "title", "area", "summary", "why", "how", "tradeoffs", "anchors", "questions", "pitfalls",
                    "quiz"]


def evaluate(formula: str, env: Dict[str, float]) -> float:
    def ev(n: ast.AST) -> float:
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            return n.value
        if isinstance(n, ast.Name):
            if n.id not in env:
                raise ValueError(f"unknown name {n.id!r}")
            return env[n.id]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            v = ev(n.operand)
            return -v if isinstance(n.op, ast.USub) else v
        if isinstance(n, ast.BinOp):
            a, b = ev(n.left), ev(n.right)
            ops = {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b, ast.Div: lambda: a / b,
                   ast.Pow: lambda: a ** b, ast.FloorDiv: lambda: a // b}
            if type(n.op) in ops:
                return ops[type(n.op)]()
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in FUNCS and not n.keywords:
            return FUNCS[n.func.id](*[ev(a) for a in n.args])
        raise ValueError(f"unsupported syntax: {ast.dump(n)[:60]}")
    return float(ev(ast.parse(formula, mode="eval")))


def run_estimation(est: Dict[str, Any]) -> Dict[str, float]:
    env = {k: float(v["value"]) for k, v in est["inputs"].items()}
    for out in est["outputs"]:
        env[out["id"]] = evaluate(out["formula"], env)
    return env


def concept_files() -> List[Path]:
    return sorted((SD / "concepts").glob("*.yaml"))


def case_files() -> List[Path]:
    return sorted((SD / "cases").glob("*.yaml"))


def _quiz_errors(quiz: List[Dict], where: str) -> List[str]:
    errs = []
    for q in quiz or []:
        if sum(1 for o in q.get("options", []) if o.get("correct")) != 1:
            errs.append(f"{where}: quiz '{q.get('question')}' needs exactly one correct option")
        if any(not o.get("why") for o in q.get("options", [])):
            errs.append(f"{where}: quiz '{q.get('question')}': every option needs a 'why'")
    return errs


TEXT_LISTS = ["functional", "non_functional", "out_of_scope", "rubric", "use_when", "avoid_when", "anchors", "pitfalls"]


def _text_list_errors(x: Any, path: str = "") -> List[str]:
    """YAML turns a bullet like "Hot keys: cache them" into a mapping; every bullet must stay text."""
    errs: List[str] = []
    if isinstance(x, dict):
        for k, v in x.items():
            if k in TEXT_LISTS and isinstance(v, list):
                errs += [f"{path}{k}[{i}] isn't text (quote it if it contains ': ')" for i, s in enumerate(v)
                         if not isinstance(s, str)]
            errs += _text_list_errors(v, f"{path}{k}.")
    return errs


def _bottleneck_errors(b: Any, final: set) -> List[str]:
    """Optional "spot the bottleneck" scenario: demand and capacity per component; one clear winner over capacity."""
    if b is None:
        return []
    errs = [f"bottleneck: needs {k}" for k in ("scenario", "unit", "load", "why", "fix") if not b.get(k)]
    if errs:
        return errs
    ratios = {}
    for k, v in b["load"].items():
        if k not in final:
            errs.append(f"bottleneck: {k!r} isn't in the final design")
        elif not (isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) and x > 0 for x in v)):
            errs.append(f"bottleneck: {k} needs [demand, capacity] as positive numbers")
        else:
            ratios[k] = v[0] / v[1]
    if len(ratios) < 3:
        errs.append("bottleneck: give demand and capacity for at least 3 components")
    elif not errs:
        top = sorted(ratios.values(), reverse=True)
        if top[0] < 1:
            errs.append("bottleneck: no component is over capacity")
        if top[1] > 0.85 * top[0]:
            errs.append("bottleneck: the busiest component must clearly stand out (second ≤ 85% of the first)")
    return errs


def check_case(c: Dict[str, Any], catalog: Dict[str, Any], concepts: set) -> List[str]:
    errs = [f"missing {k}" for k in CASE_REQUIRED if k not in c]
    if errs:
        return errs
    errs += _text_list_errors(c)
    if c["level"] not in LEVELS:
        errs.append(f"level must be one of {LEVELS}")
    errs += [f"unknown concept {x!r}" for x in c["concepts"] if x not in concepts]
    ids = [x["id"] for x in c["components"]]
    if len(set(ids)) != len(ids):
        errs.append("duplicate component ids")
    for x in c["components"]:
        if x.get("type") not in catalog:
            errs.append(f"component {x['id']}: unknown type {x.get('type')!r}")
        if not (isinstance(x.get("at"), list) and len(x["at"]) == 2):
            errs.append(f"component {x['id']}: needs at: [col, row]")
    pos = [tuple(x.get("at", ())) for x in c["components"]]
    if len(set(pos)) != len(pos):
        errs.append("two components share a grid position")
    edges = {frozenset(e) for e in c["edges"]}
    for e in c["edges"]:
        errs += [f"edge {e}: unknown component {x!r}" for x in e if x not in ids]
    shown: set = set()
    for i, s in enumerate(c["stages"]):
        for x in s.get("add", []) + s.get("remove", []):
            if x not in ids:
                errs.append(f"stage {i + 1}: unknown component {x!r}")
        shown |= set(s.get("add", []))
        shown -= set(s.get("remove", []))
        if not s.get("say"):
            errs.append(f"stage {i + 1}: needs say")
        if i > 0 and not s.get("trigger"):
            errs.append(f"stage {i + 1}: needs a trigger (what broke)")
    final = shown
    unused = set(ids) - {x for s in c["stages"] for x in s.get("add", [])}
    if unused:
        errs.append(f"components never added by a stage: {sorted(unused)}")
    for f in c["flows"]:
        for j, st in enumerate(f["steps"]):
            a, b = st["from"], st["to"]
            if frozenset((a, b)) not in edges:
                errs.append(f"flow {f['id']} step {j + 1}: no edge {a}–{b}")
            if a not in final or b not in final:
                errs.append(f"flow {f['id']} step {j + 1}: {a} or {b} isn't in the final design")
            if not st.get("say"):
                errs.append(f"flow {f['id']} step {j + 1}: needs say")
    for f in c["failures"]:
        errs += [f"failure '{f.get('title')}': unknown component {x!r}" for x in f["kill"] if x not in final]
        if not f.get("say"):
            errs.append(f"failure '{f.get('title')}': needs say")
    errs += _bottleneck_errors(c.get("bottleneck"), final)
    est = c["estimation"]
    try:
        env = run_estimation(est)
        for out in est["outputs"]:
            if "stated" in out:
                v, s = env[out["id"]], float(out["stated"])
                if v == 0 or abs(s - v) / abs(v) > 0.25:  # whiteboard rounding, not exact arithmetic
                    errs.append(f"estimation {out['id']}: stated {s:g} but the formula gives {v:g}")
    except Exception as e:  # noqa: BLE001
        errs.append(f"estimation: {e}")
    errs += _quiz_errors(c["quiz"], c["id"])
    return errs


def check_concept(c: Dict[str, Any], cases: set) -> List[str]:
    errs = [f"missing {k}" for k in CONCEPT_REQUIRED if k not in c]
    if errs:
        return errs
    errs += _text_list_errors(c)
    if c["area"] not in AREAS:
        errs.append(f"area must be one of {AREAS}")
    sim = c.get("sim")
    if sim:
        if sim.get("type") not in SIMS:
            errs.append(f"sim: unknown type {sim.get('type')!r}")
        for ch in sim.get("checks", []):
            if not (ch.get("run") and ch.get("metric") and ch.get("say") and isinstance(ch.get("between"), list)
                    and len(ch["between"]) == 2):
                errs.append(f"sim check {ch}: needs run, metric, say and between: [lo, hi]")
        if not sim.get("checks"):
            errs.append("sim: needs at least one scripted check (run in CI by e2e/sims.spec.ts)")
    if not 3 <= len(c["quiz"]) <= 5:
        errs.append("concept quiz needs 3–5 questions")
    errs += _quiz_errors(c["quiz"], c["id"])
    errs += [f"related: unknown concept {x!r}" for x in c.get("related", []) if not isinstance(x, str)]
    return errs


def load_all() -> Dict[str, Any]:
    catalog = load_yaml(SD / "components.yaml")
    concepts = {}
    for p in concept_files():
        c = load_yaml(p)
        if c.get("id") != p.stem:
            raise ValueError(f"{p.name}: id must match the file name")
        concepts[c["id"]] = c
    cases = {}
    for p in case_files():
        c = load_yaml(p)
        if c.get("id") != p.stem:
            raise ValueError(f"{p.name}: id must match the file name")
        cases[c["id"]] = c
    return {"components": catalog, "concepts": concepts, "cases": cases}


def verify() -> List[str]:
    data = load_all()
    out = []
    for cid, c in data["concepts"].items():
        out += [f"concept {cid}: {e}" for e in check_concept(c, set(data["cases"]))]
        out += [f"concept {cid}: related {x!r} doesn't exist" for x in c.get("related", []) if x not in data["concepts"]]
    for cid, c in data["cases"].items():
        out += [f"case {cid}: {e}" for e in check_case(c, data["components"], set(data["concepts"]))]
    return out


def build() -> Dict[str, Any]:
    data = load_all()
    for cid, c in data["cases"].items():
        env = run_estimation(c["estimation"])
        for out in c["estimation"]["outputs"]:
            out["value"] = env[out["id"]]
    for cid, c in data["concepts"].items():  # back-links: the case studies that use each concept
        c["cases"] = sorted(k for k, cs in data["cases"].items() if cid in cs["concepts"])
    order = {lv: i for i, lv in enumerate(LEVELS)}
    data["case_order"] = sorted(data["cases"], key=lambda k: (order[data["cases"][k]["level"]], data["cases"][k].get("order", 99), k))
    data["concept_order"] = sorted(data["concepts"], key=lambda k: (AREAS.index(data["concepts"][k]["area"]),
                                                                    data["concepts"][k].get("order", 99), k))
    data["areas"] = AREAS
    return data
