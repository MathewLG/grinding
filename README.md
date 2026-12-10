# Grinding

A personal web app to **learn** and **stay sharp** on coding interview patterns (the NeetCode 150, which contains the Blind 75) and,
later, system design. Desktop first, with a mobile layout built for practising away from the keyboard.

- **No AI at runtime, no backend, no account.** All guidance (lessons, hints, visualizations, mistake explanations) is written ahead
  of time, checked by CI, and shipped as static files.
- **Python runs in your browser** through [Pyodide](https://pyodide.org), which is self-hosted, so the app works offline.
- **Progress stays in this browser** (IndexedDB). Use Settings → Export / Import to move between devices.

See [SPEC.md](SPEC.md) for the product spec and [PLAN.md](PLAN.md) for the implementation plan and status.

## What works today (M0)

- 5 problems end to end: Contains Duplicate, Valid Anagram, Two Sum, Valid Palindrome, Valid Parentheses. The full NeetCode 150
  curriculum is listed, with problems not yet written marked "planned".
- A code editor, **Run** (the visible tests plus your custom input) and **Submit** (all tests, including hidden edge cases and a
  performance test measured on your own device).
- Failure diagnosis: the failing input, expected vs actual output, runtime errors mapped to *your* line with a plain-English
  explanation, timeouts with recovery, and **"likely cause"** messages matched against known mistakes.
- A support ladder (nudge → pattern → pseudocode → scaffold → walkthrough → solution), which gates the lesson and visualizer.
- A step-by-step **visualizer**: arrays with pointers, hash maps, sets and stacks, the current code line, variables and narration.
  It plays, steps, scrubs, swipes, and runs on your own input.
- Lessons written as a derivation (intuition → brute force → bottleneck → insight → optimal → invariant → complexity → edge cases),
  plus an FAQ and follow-ups.
- Pattern pages, the pattern-recognition quiz, the approach quiz, and an "explain it back" debrief.

## Develop

```bash
# Python side (harness + content tooling)
pip install -r requirements-dev.txt
python -m pytest -q tests                 # harness unit tests
python scripts/verify_content.py          # verify every problem
python scripts/build_content.py           # regenerate app/src/generated/content.json (commit it)

# App
cd app
npm install
npm run dev                               # http://localhost:5173
npm run build && npm run test:e2e         # production build + Playwright end-to-end tests
```

## Deploy (Cloudflare Pages, free)

1. In the Cloudflare dashboard: **Workers & Pages → Create → Pages → Connect to Git**, then pick this repository.
2. Build settings:
   - **Root directory:** `app`
   - **Build command:** `npm run build`
   - **Build output directory:** `dist`
   - Environment variable `NODE_VERSION` = `22`
3. Save and deploy. Every push to the production branch redeploys.

The generated `content.json` is committed, so the build needs only Node and no Python.
`app/public/_headers` sets security and caching headers; the page also carries a strict Content-Security-Policy (no third-party origins).

## Repository layout

```
harness/            Python harness, shared by CI (CPython) and the browser (Pyodide)
content/
  seed-list.yaml    the NeetCode 150 in curriculum order (Blind 75 tagged)
  patterns/*.yaml   pattern pages
  problems/<id>/    problem.yaml, solution.py, brute.py, viz.py, gen.py, mutants/*.py
scripts/            build_content.py, verify_content.py
tests/              pytest for the harness and the verifier
app/                React + TypeScript + Vite app (CodeMirror, Pyodide worker, visualizer)
```

Adding a problem: see [CLAUDE.md](CLAUDE.md).
