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

## Deploy (Cloudflare Workers, free)

`app/wrangler.jsonc` serves the static build plus a tiny sync API (`app/worker/index.ts`, only `/api/*` runs code).

1. **Workers & Pages → Create → Import a repository**, pick this repository. Build command `npm run build`,
   deploy command `npx wrangler deploy`, path `app`. Every push to `main` redeploys. The first deploy creates the
   KV namespace that stores synced progress.

### Sign in with GitHub and cross-device sync (optional, ~3 minutes, free, no card)

You sign in with your GitHub account; only the usernames in `ALLOWED_GITHUB_USERS` (`app/wrangler.jsonc`) get in.
The Worker keeps a session in an HttpOnly cookie for 90 days and stores one JSON document per user in KV.
Without these steps the app still works, with progress kept only in the browser.

1. **Register a GitHub OAuth app:** github.com → Settings → Developer settings → OAuth Apps → **New OAuth App**.
   - Application name: `Grinding`
   - Homepage URL: your site, e.g. `https://grinding.<you>.workers.dev`
   - Authorization callback URL: the same site + `/api/callback`, e.g. `https://grinding.<you>.workers.dev/api/callback`

   Register, copy the **Client ID**, then **Generate a new client secret** and copy it.
2. **Client ID:** put it in `app/wrangler.jsonc` under `vars.GITHUB_CLIENT_ID` (it's public: it appears in the
   sign-in URL anyway).
3. **Client secret:** Cloudflare → Workers & Pages → `grinding` → Settings → **Variables and Secrets** (the Worker's
   runtime variables, *not* the build variables) → Add → type **Secret**, name `GITHUB_CLIENT_SECRET`.
   Or from a terminal: `cd app && npx wrangler secret put GITHUB_CLIENT_SECRET`.
4. Open the site → **Settings → Sign in with GitHub**. Do this once on each device. If sync is still off, Settings
   names the missing setting.

Sync is offline-first: the app reads and writes IndexedDB, and uploads/merges with your account a few seconds after
changes, when the tab regains focus, and when you come back online. Per problem, the newest change wins; attempts
from all devices are combined. "Delete everything" in Settings deletes both the local and the account copy. Sign-in only reads your public
GitHub profile (no repository access).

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
