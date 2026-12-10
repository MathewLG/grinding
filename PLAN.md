# Implementation plan

The plan follows the roadmap in [SPEC.md §15](SPEC.md). Every milestone ends with a working, deployable app.
Status: ✅ done · 🚧 in progress · ⬜ not started

---

## Stack (decided)

| Concern | Choice | Why |
|---|---|---|
| App | Vite + React + TypeScript, Tailwind v4 | Fast builds, static output, little configuration |
| Editor | CodeMirror 6 (`@codemirror/lang-python`) | Light, good on mobile |
| Python runtime | Pyodide, self-hosted under `/pyodide/`, run in a Web Worker | Offline, no CDN, CSP-friendly |
| Storage | IndexedDB via Dexie | Local-first, survives reloads |
| Markdown | `marked` (the content is our own and trusted) | Small |
| Harness | Plain Python package `harness/`, the same code in CI (CPython) and the browser (Pyodide) | One source of truth |
| Content build | `scripts/build_content.py` → `app/src/generated/content.json` (committed) | Cloudflare Pages only needs `npm run build`; CI checks the generated file is up to date |
| Tests | pytest (harness), `verify_content.py` (content), Playwright (end-to-end smoke) | Each layer is checked |
| CI | GitHub Actions | |
| Hosting | Cloudflare Pages, root `app/`, build `npm run build`, output `dist` | Free and static |

## Key technical designs

**Problem files** (`content/problems/<id>/`): `problem.yaml` (metadata, statement, lesson, hints, tests, mistakes), `solution.py` (reference, `class Solution`), `brute.py`, `viz.py`, `gen.py`, `mutants/*.py`.

**Execution protocol** (main thread ↔ worker):
- `init`: load Pyodide and write the harness files into the virtual filesystem.
- `run {spec, code, mode}`: the worker posts a `progress {test}` message before each test, so a hang can be blamed on the right test. At the end it posts `result`.
- **Timeouts:** the main thread terminates and respawns the worker when a hang exceeds its budget.
- `viz {problem, input}`: returns frames for a custom input.

**Visualization frames:** each `viz.py` uses `v.array / v.map / v.set / v.stack` to register live objects. Each `v.step(at="code snippet", say=..., pointers=..., marks=..., vars=...)` call snapshots them. `at` is matched to a **unique line of `solution.py`** at build time, and the build fails otherwise, so line highlights can't drift from the code.

**Tests:**
- Expected outputs are computed by the reference solution at build time.
- Generated tests (`perf`) are produced at run time from `gen.py` with a fixed seed, so the bundle stays small.
- The perf budget is measured on the device: allowed time = max(ratio × the reference's time, floor).

---

## M0 — Skeleton (5 problems end to end) ✅
- ✅ Repo scaffolding: `.gitignore`, README, root scripts
- ✅ Harness: types (ListNode/TreeNode + (de)serialization), comparators, runner with per-test results, error → user line mapping, plain-English error templates, Viz API
- ✅ Content build: YAML + .py → JSON, expected outputs, prebuilt viz frames, line anchoring
- ✅ Content verification: reference passes, mutants caught by their tagged tests, brute slower than reference on perf input, viz answers == reference on examples + random inputs
- ✅ 5 problems: Contains Duplicate, Valid Anagram, Two Sum, Valid Palindrome, Valid Parentheses (+ 3 pattern pages)
- ✅ App shell: hash router, home (patterns → problems with status), problem page, desktop panes / mobile tabs, dark theme
- ✅ Pyodide worker + client with timeout/respawn and progress events
- ✅ Editor, run/submit, results panel (diff, errors, stdout, tags, matched common mistakes)
- ✅ Visualizer player: frames, Array/Map/Set/Stack primitives, code panel, variables, narration, controls, keyboard + swipe, input picker incl. custom input
- ✅ Local progress (Dexie): code autosave, status, attempts
- ✅ CI workflow: pytest, verify, generated-file check, build, Playwright smoke
- ✅ Deploy instructions for Cloudflare Workers (README) + `_headers`
- ✅ Sign in with GitHub and cross-device sync of progress, code and attempts (Worker + KV)

**Verification:** 14 harness tests, 5/5 problems verified (reference passes, brute force exceeds the perf budget by ≥3×, every mutant
caught by its tagged tests, viz matches the reference on 60 random inputs, scaffold and walkthrough consistent), and 9 Playwright
end-to-end tests (desktop + mobile) on the production build with CSP.

## M1 — Core loop ✅
- ✅ Support ladder (rungs 0–6) with gating of the lesson and visualizer; study mode ("open everything"); paste blocked at rung 6
- ✅ Pattern-guess prompt + approach quiz
- ✅ Lesson view (derivation structure), FAQ and follow-ups, debrief (optimal complexity, explain-it-back rubric, next problem)
- ✅ Side-by-side comparison of your code with the reference in the debrief
- ✅ Smallest failing input: search over small generated inputs (CI proves every mutant is exposed by one), shown with "Add as custom input"
- ✅ Perf timing measures only the solution call (not input copying)
- ✅ Read-count complexity check (`probe`): input lists count element reads, so O(log n) problems reject linear scans deterministically
- ✅ Growth-curve complexity check: after a too-slow perf test, time at n, 2n, 4n, 8n (n = perf size / 16), fit the exponent and plot it against O(n), O(n log n), O(n²)
- ✅ Grid primitive (`v.grid`, with optional 3×3 block lines)
- ✅ Linked-list primitive (`v.linked`): next arrows, back-links, cycles, several rows
- ✅ Tree primitive (`v.tree`)
- ✅ Trie primitive (`v.trie`): characters on nodes, word ends highlighted
- ✅ Recursion-tree primitive (`v.calls`): call nodes labelled with their state, solutions outlined, built as the search runs
- ✅ Heap primitive (`v.heap`): a heapq list drawn as its implicit tree, with an optional display mapping (e.g. negated max-heaps)
- ✅ Graph primitive (`v.graph`): nodes on a circle, directed arrows, node and edge marks, edge weights; graph-node inputs (`GraphNode`) for Clone Graph
- ✅ More primitives: window bracket (done in M3 with the remaining primitives)
- ✅ Class-design problems (`signature.design`): operation sequences (`ops`/`args`) or method pipelines (encode → decode)
- ✅ Content: the first 34 problems: every NeetCode 150 problem in Arrays & Hashing, Two Pointers, Sliding Window, Stack and Binary Search

## Content after M1
- ✅ Linked List: all 11, plus a pattern guide (45 problems in total)
- ✅ Trees: all 15, plus a pattern guide (60 problems in total). Problems can take a node of another input by value (`node_in`)
- ✅ Tries: all 3, plus a pattern guide (63 problems in total)
- ✅ Heap / Priority Queue: all 7, plus a pattern guide (70 problems in total)
- ✅ Backtracking: all 9, plus a pattern guide (79 problems in total)
- ✅ Graphs: all 13, plus a pattern guide (92 problems in total). Problems with several valid answers can ship a `checker.py`
- ✅ Advanced Graphs: all 6, plus a pattern guide (98 problems in total)
- ✅ 1-D Dynamic Programming: all 12, plus a pattern guide (110 problems in total)
- ✅ 2-D Dynamic Programming: all 11, plus a pattern guide (121 problems in total)
- ✅ Greedy: all 8, plus a pattern guide (129 problems in total)
- ✅ Intervals: all 6, plus a pattern guide (135 problems in total)
- ✅ Math & Geometry: all 8, plus a pattern guide (143 problems in total)
- ✅ Bit Manipulation: all 7, plus a pattern guide (150 problems in total): every NeetCode 150 problem is in

## M2 — Retention ✅
- ✅ FSRS scheduling per problem (ts-fsrs, whole days, fuzzed); the grade is suggested from rung, failed submits and time, and the debrief's self-rating replaces it
- ✅ Today: the 30-minute session (warm-up reviews capped at 4, one main problem: parked → retry → re-solve → in progress → new, a wrap-up flashcard), session clock and the overflow rule (park or climb after minute 25)
- ✅ Review formats: approach recall, Parsons puzzle, spot the bug (mutants shipped with the lines that differ from the reference), complexity quiz, pattern ID drill (per pattern from the heatmap), full re-solve
- ✅ Pattern mastery heatmap with pattern-ID accuracy
- ✅ Questions inbox ("I still don't get…" on the lesson and debrief), Markdown export, synced across devices
- ✅ Export/import includes questions; reviews are part of the synced attempts log
- ✅ Visual recall review format: watch the first half of a run, predict the rest (graded by accuracy)
- ✅ The weekly mix: Tuesdays and Fridays are system design days, Sunday is a light day (reviews only)

## M3 — Visual depth ✅
- ✅ Predict mode: the player stops before steps it can ask about (a pointer move: tap the cell; a new array/grid value, a pop, a
  changed variable: pick from four), derived from consecutive frames so every visualization gets it; scored per run
- ✅ Compare mode: brute force vs optimal on the same generated inputs as n doubles, timed on the device (`harness/race.py`), with a table and a log-log growth chart. Timings replaced operation counters: brute forces that lean on C built-ins run fewer Python lines and still lose.
- ✅ Visualizing the user's own code (`harness/trace.py`): `sys.settrace` snapshots each line; runtime types pick the
  primitive (array, grid, map, set, stack, heap, linked list, tree) and the AST turns `nums[i]`, `enumerate(nums)` and
  `range(len(nums))` indices into pointers. Generic narration says what changed. Opened from "Smallest failing input".
- ✅ Divergence finder: both versions' produced values (appends, cell/dict writes, set adds, helper returns, the answer)
  are compared in order; the player shows the first difference ("your code did `out[1] = -6` where the reference did
  `out[0] = -3`") with a jump to that step. On the smallest failing input it pinpoints all 374 non-design mutants.
- ✅ Remaining primitives: `v.dp` (DP table with arrows from the cells a value comes from; axis labels),
  `v.intervals` (bars on a number line with labelled sweep lines), `v.union_find` (parent array drawn as a forest),
  `v.bits` (binary rows, bit-column pointers, two's complement), and a window bracket with its size under array ranges.
  Adopted in climbing-stairs, house-robber, min-cost-climbing-stairs, coin-change, counting-bits, unique-paths, LCS,
  edit-distance, the five interval problems, both union-find problems and four bit problems. Predict mode asks about
  DP cells; the tracer draws lists named dp/memo/… as DP tables.

## M4 — Full core content ✅
- ✅ All NeetCode 150, in batches per pattern (see "Content after M1")

## M5 — System design foundations ✅
- ✅ Content pipeline: `content/system-design/` (components.yaml catalog, concepts/*.yaml, cases/*.yaml), built into a
  lazily loaded `sd.json` and verified by `verify_content.py` (`sd` alone checks only this): flows and failures use
  existing components and edges, every stage after the first says what broke, estimation formulas evaluate and the
  stated whiteboard numbers are within 25%, quizzes have one correct option with reasons, concept links resolve,
  bullets stay text.
- ✅ Architecture diagram (grid layout, shapes per component type, tap for role/scaling/failure), staged evolution with
  "what broke" banners, request-flow animation with accumulated latency (async hops dashed), failure injection.
- ✅ Estimation calculator: editable inputs, formulas shown, whiteboard rounding (same grammar as CI, no eval).
- ✅ Pages: System design tab on the home page (`#/design`), concept pages, case study pages (10 framework sections).
- ✅ Content: URL shortener case study; concepts: estimation, load balancing, caching, sharding, consistent hashing.
- ✅ Simulations (`app/src/sd/sims/`): consistent hashing (ring, virtual nodes, keys moved vs mod N), caching
  (LRU/LFU on skewed traffic, live hit ratio), replication lag (stale follower reads), rate limiters (token bucket,
  sliding and fixed windows), sharding (range vs hash, hot keys), queues (partitions, consumer group, lag). Concept
  YAML states scripted checks; `e2e/sims.spec.ts` runs them against the same logic in CI.
- ✅ Concepts added: replication, rate limiting, message queues (8 in total).
- ✅ SD in the review queue: concepts and case studies share the FSRS queue (progress ids `sd:concept:<id>`,
  `sd:case:<id>`), so export and sync need nothing new. "Finish and schedule" at the end of each page suggests a grade
  from first-try quiz answers (and the ticked rubric for case studies). Auto-graded drills: decision quiz, flashcard
  (interview questions / follow-ups), estimation (answer parsed with units, graded by how many times off), order the
  flow. Today adds due SD drills to the warm-up and, on design days, an SD main item in curriculum order (each case's
  concepts first). `#/design/practice` mixes drills without touching the schedule. "Spot the bottleneck" and
  "match" wait for M6's worksheet.
- ✅ 15 concepts (adds CDNs, choosing a database, indexes, consistency/CAP, unique IDs, object storage, API design) and
  5 case studies: URL shortener, paste bin, rate limiter, unique ID generator, distributed key-value store. Case
  components can override their catalog label (e.g. "Node 1").

## M6 — System design depth ✅
- ✅ Design worksheet (`#/design/worksheet/<case>`, desktop): 40-minute timer, the six framework sections as text
  saved to the device (and synced, via the code table), a diagram builder (pick a component, click a grid cell; click
  two components to connect), then a side-by-side comparison with the reference (requirements, estimates, API, data
  model, final diagram with "in both / only in the reference / only in yours", deep dives) and a rubric self-grade
  that feeds FSRS (format `worksheet`, rubric share stored on the attempt).
- ✅ Mock interview (`#/design/mock/<case>`): 45 minutes; the brief, then follow-ups and failures alternate as time
  passes (or on "Next question now"); written answers, model answers and the rubric at the end (format `mock`).
- ✅ SD heatmap on the System design tab: concept mastery per area (from FSRS stability) and per case study, with the
  best worksheet/mock rubric score.
- ✅ More auto-graded drills: "What happens if…" (pick a failure's outcome) and "Match the concept" (four summaries ↔
  concepts) join the rotation.
- ✅ Core case studies: news feed, chat, notification system, web crawler, typeahead, distributed cache, leaderboard
  (12 cases in total). New concepts: pushing updates to clients (polling/SSE/WebSockets), publish–subscribe and
  fan-out (17). New catalog types: connection servers, push provider.
- ✅ Advanced case studies, batch 1: video streaming, file sync, ride sharing, proximity search, ticket booking,
  payment system, distributed message queue (19 cases). New concepts: geospatial indexing, transactions and
  isolation, idempotency and delivery guarantees, logs and event streams (21).
- ✅ Advanced case studies, batch 2: metrics & monitoring, search engine, collaborative editing, top-K, ad-click
  aggregation, hotel reservation, stock exchange (26 cases). New concepts: inverted indexes, probabilistic
  structures, time-series storage, clocks and ordering (25).
- ✅ Remaining concept pages from SPEC §12.1 (44 concepts): client–server, DNS, HTTP/TLS, latency numbers, reverse
  proxies and API gateways, cache invalidation/stampedes/hot keys, quorums, consensus, retries/backpressure/DLQ/outbox,
  pagination and webhooks, monolith vs microservices, event-driven, CQRS/event sourcing, sagas, service discovery,
  observability, SLIs/SLOs, availability/failover/multi-region, security basics
- ✅ Remaining simulations: quorums (N/W/R), load balancing (round robin vs random vs least connections), CAP
  during a partition, feed fan-out (push/pull/hybrid), geospatial (fixed grid vs quadtree), Bloom filter, clocks
  (wall clock vs Lamport); 13 simulations, each with scripted checks in CI
- ✅ "Spot the bottleneck" drill: every case has a traffic scenario with demand and capacity per component; verify
  checks that exactly one component clearly saturates first. Joins the case drill rotation.

## M7 — Extended tier & polish ✅
- ✅ Installable PWA, offline: web manifest + icons; a service worker (emitted by the build with the list of built
  files) precaches the app and fetches Pyodide in the background, so coding works offline; /api/* always goes to the
  network; "Update ready: reload" in the top bar when a new deploy is waiting. Playwright checks offline loading.
- ✅ Coding mock interview (#/mock): pick a difficulty and 25 or 45 minutes; problems solved longest ago come first.
  No hints/lesson/visualizer and the pattern isn't named; write a plan, code, submit, answer the authored follow-ups,
  then a debrief (plan vs key insight and complexity, your code vs the reference, model answers, key-point checklist)
  and a grade that schedules the problem (format `mock`).
- ✅ Stats (#/stats): streak, days practised, solved, share solved without hints; 12-week activity; accuracy (submits,
  first-try unaided solves, review recall) for 30 days and all time; mistake journal (failing edge-case tags, now
  stored on attempts, plus recently matched known mistakes); per-pattern solved/mastery/acceptance. Per-list
  progress stays on Home.
- ✅ Accessibility pass: axe-core (WCAG 2.1 A/AA) runs in Playwright on 16 pages and fails on serious or critical
  issues. Fixed: faint text contrast (#848d97), heatmap/diagram names matching their visible text, the diagram as a
  group of buttons, the resize separator's value, the help meter's role. Known exceptions inside the code editor.
- ✅ Extended tier: 95 problems listed in seed-list.yaml under each pattern's `extended` (Top Interview 150 and
  NeetCode 250 additions). They open per pattern once 60% of its core problems are solved (Home card, pattern page),
  and the daily session offers them when the core path has nothing new. Authored in batches:
  - ✅ Batch 1 (Arrays & Hashing): majority element, isomorphic strings, word pattern, ransom note, longest common
    prefix, summary ranges
  - ✅ Batch 2 (Two Pointers, complete): is subsequence, valid palindrome II, merge sorted array, merge strings
    alternately, boats to save people, 4Sum
  - ✅ Batch 3 (Arrays & Hashing, complete): sort colors, subarray sum equals k, insert delete getrandom O(1),
    rotate array, first missing positive
  - ✅ Batch 4 (Sliding Window, complete): contains duplicate II, minimum size subarray sum, find all anagrams,
    fruit into baskets, max consecutive ones III
  - ✅ Batch 5 (Stack, complete): baseball game, simplify path, asteroid collision, decode string, remove K digits,
    basic calculator
  - ✅ Batch 6 (Binary Search, complete): search insert position, sqrt(x), first and last position, find peak
    element, capacity to ship packages, split array largest sum
  - ✅ Batch 7 (Linked List, complete): remove duplicates I and II, swap nodes in pairs, rotate list, partition
    list, reverse linked list II
  - ✅ Batch 8 (Trees, complete): symmetric tree, path sum, average of levels, minimum difference in BST, sum
    root-to-leaf numbers, flatten to linked list, BST iterator (design problems can now take a tree in the
    constructor), count complete tree nodes
  - ✅ Batch 9 (Tries + Heap, complete): replace words, longest word in dictionary, find K pairs with smallest
    sums, reorganize string, longest happy string, IPO
  - ✅ Batch 10 (Backtracking, complete): sum of all subset XOR totals, combinations, permutations II,
    N-Queens II
  - ✅ Batch 11 (Graphs, complete): island perimeter, find the town judge, snakes and ladders, minimum genetic
    mutation, evaluate division
  - ✅ Batch 12 (Advanced Graphs, complete): path with maximum probability, path with minimum effort, find the
    city with the smallest number of neighbours at a threshold distance
  - ✅ Batch 13 (1-D DP, complete): N-th Tribonacci number, Pascal's triangle, perfect squares, combination sum IV,
    delete and earn
  - ✅ Batch 14 (2-D DP, complete): triangle, minimum path sum, unique paths II, maximal square, ones and zeroes,
    last stone weight II
  - ✅ Batch 15 (Greedy, complete): lemonade change, assign cookies, best time to buy and sell stock II, H-index,
    candy
  - ✅ Batch 16 (Intervals + Bit Manipulation, complete): minimum arrows to burst balloons, remove covered
    intervals, add binary, single number II, bitwise AND of numbers range
  - ✅ Batch 17 (Math & Geometry, complete): palindrome number, Excel sheet column title, Roman to integer,
    integer to Roman, factorial trailing zeroes, zigzag conversion, Game of Life, max points on a line.
    **The extended tier is complete (all 95 problems).**
- (Gist sync is superseded: GitHub sign-in sync through the Worker already exists.)
