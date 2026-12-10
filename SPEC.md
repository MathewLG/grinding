# Grinding — Product & Technical Spec (v0.4)

> A personal web app to **learn** and **stay sharp** on the two halves of technical interviews:
> **coding patterns** (the NeetCode 150, which contains the Blind 75, plus extended problems) and **system design** (§12).
> Desktop-first coding, with a mobile version built for practice away from the keyboard.
> **All guidance is written ahead of time and shipped with the app.** There are no AI calls at runtime, no API key, no usage costs and no backend.

---

## 1. Goals, non-goals, principles

### Goals
1. **Teach patterns, not answers.** Every problem is a vehicle for one or two reusable patterns: *why* the pattern fits, and *when* to reach for it again.
2. **See the algorithm work.** Every problem has step-by-step **visualizations** of the data structures as the solution runs, alongside clear written explanations (§6).
3. **Real practice loop.** Read → plan → code → run → understand the failure → fix → review later.
4. **Never leave you stuck.** A graduated support ladder takes you from a nudge to a full guided build-up. Then the problem comes back later so you solve it **unaided**.
5. **Retention** through spaced repetition, in a **30-minute daily session**.
6. **System design is a full track** (§12), with interactive architecture diagrams, simulations of the core concepts and staged case studies.
7. **Desktop and mobile both work well.** Desktop is the full coding experience. Mobile is designed around what a phone is good at.

### Non-goals
- AI at runtime (an explicit decision, see §11). Multiple users, accounts, social features.
- Languages other than Python.
- Copying LeetCode content. Statements are written in our own words and link to the original.

### Principles
- **Precomputed, verified, offline.** Everything you read was written in Claude Code sessions, committed to the repo, and **checked automatically** (solutions pass, mistake detectors fire, visualizations replay correctly). The app works fully offline.
- **Deterministic feedback beats vague feedback.** Failures are explained by facts the app can prove: the exact failing input, the smallest input that breaks your code, and the step where your run diverges from the reference.
- **Active over passive.** Visualizations pause and ask you to predict. Explanations end with a check.

---

## 2. Content scope

### 2.1 Problem set (in tiers)

| Tier | List | Size | Notes |
|---|---|---|---|
| **Core** | **NeetCode 150** | 150 | Includes all of the **Blind 75** (tagged `blind75`). This is the main path, in pattern order. |
| **Extended** | NeetCode 250 additions + LeetCode Top Interview 150 problems not already covered | ~100–150 | Extra practice per pattern; unlocked per pattern once you reach a mastery threshold on its core problems. |
| **Stretch** | Hand-picked harder variants | open-ended | Added over time, often from questions inbox topics. |

- Every problem is tagged with every list it belongs to (`blind75`, `neet150`, `neet250`, `top150`). You can filter by any list or follow one exclusively. The home screen shows progress per list (for example "Blind 75: 41/75").
- The core tier is authored first. The roadmap and pacing figures below refer to the core 150.

### 2.2 Pattern taxonomy

| # | Pattern group | Sub-patterns taught (examples) |
|---|---|---|
| 1 | Arrays & Hashing | frequency map, complement lookup, prefix sums, bucket sort, encoding |
| 2 | Two Pointers | opposite ends, fast/slow, partition |
| 3 | Sliding Window | fixed window, variable window + shrink condition, window with a counter map |
| 4 | Stack | matching brackets, monotonic stack, stack as an evaluator |
| 5 | Binary Search | on an index, on the answer space, rotated arrays, lower/upper bound |
| 6 | Linked List | dummy head, reversal, fast/slow cycle, merge |
| 7 | Trees | DFS (pre/in/post), BFS level order, return-a-tuple DFS, BST invariants |
| 8 | Tries | insert/search, trie + DFS on a grid |
| 9 | Heap / Priority Queue | top-K, two heaps (median), k-way merge, scheduling |
| 10 | Backtracking | subsets, permutations, combinations, choose/explore/unchoose, pruning |
| 11 | Graphs | grid DFS/BFS, multi-source BFS, topological sort, union-find, cycle detection |
| 12 | Advanced Graphs | Dijkstra, Prim/Kruskal, Bellman-Ford |
| 13 | 1-D DP | climbing stairs family, house robber family, LIS, partition |
| 14 | 2-D DP | grid paths, LCS / edit distance, knapsack, interval DP |
| 15 | Greedy | local choice + exchange argument, Kadane, jump game |
| 16 | Intervals | sort + merge, sweep line, meeting rooms |
| 17 | Math & Geometry | matrix rotation/spiral, modular arithmetic |
| 18 | Bit Manipulation | XOR tricks, masks, counting bits |

Inside each pattern, problems are ordered from **canonical** (the purest example) to **disguised** (the pattern is hidden).

---

## 3. Content model

### 3.1 Pattern Page
- **The idea** in 2–3 sentences, plus an **animated template visualization** (a generic two-pointer sweep, window grow/shrink, recursion tree).
- **Recognition signals:** for example, "sorted + pair/target → two pointers" and "contiguous subarray + condition → sliding window".
- **Annotated Python template.**
- **Complexity, and why.**
- **Pitfalls.**
- **How it relates to other patterns:** "a sliding window is two pointers that both move in one direction".
- **Problems ladder** with your mastery shown on each.

### 3.2 Problem record (`content/problems/<id>/problem.yaml` + Python files)

```yaml
id: two-sum
title: Two Sum
difficulty: easy
patterns: [arrays-hashing/complement-map]
lists: [blind75, top150, neet150]
leetcode_url: https://leetcode.com/problems/two-sum/
statement_md: ...              # our own wording
examples: [...]
constraints: [...]
signature:
  name: twoSum
  params: [{name: nums, type: "List[int]"}, {name: target, type: int}]
  returns: "List[int]"
  compare: unordered           # exact | unordered | float(1e-5) | checker
generator: gen.py              # random valid inputs (shrinking + perf tests)

# ---- learning content (§5) ----
recognition: "Need a pair that sums to a target → for each x, have I already seen target - x?"
approach_quiz: [...]           # multiple-choice plan check with feedback per option
explanation:                   # the main lesson (structure in §5.1)
  intuition_md: ...
  brute_force_md: ...
  bottleneck_md: ...
  key_insight_md: ...
  optimal_md: ...
  invariant_md: ...
  complexity_md: ...
  edge_cases_md: ...
hints: [h1, h2, h3]            # ladder rungs 1–3
pseudocode_md: ...             # rung 3
scaffold_py: ...               # rung 4, with ___ blanks
walkthrough: [...]             # rung 5, step-by-step build-up
solutions:
  - {name: brute force, file: brute.py, time: "O(n^2)", space: "O(1)"}
  - {name: hash map, file: solution.py, time: "O(n)", space: "O(n)", optimal: true}
viz: viz.py                    # visualization script (§6.3)
faq: [{q: "Why a dict and not a set?", a: ...}, ...]
follow_ups: [{q: "What if the array is sorted?", a: ..., links: [two-sum-ii]}]
key_points: [...]              # self-check rubric for "explain it back"

# ---- testing & diagnostics (§7) ----
tests:
  - {input: ..., expected: ..., tags: [basic], visible: true}
  - {input: ..., tags: [duplicates]}
  - {input: ..., tags: [negatives]}
  - {generated: {n: 100000}, tags: [perf]}
common_mistakes:
  - id: self-match
    tags: [duplicates]
    mutant: mutants/self_match.py   # buggy solution; CI proves the tagged tests catch it
    message_md: "You may be inserting into the map before checking..."
    fix_hint_md: ...

# ---- review material (§9) ----
parsons: auto                  # built from the optimal solution
spot_the_bug: [self-match]     # reuses common_mistakes mutants
flashcards: [...]
```

### 3.3 Per-user state (IndexedDB)
- `ProblemProgress`: status, mastery 0–5, attempts, highest rung used, review schedule (FSRS), last code.
- `PatternProgress`: aggregated mastery, plus pattern-recognition accuracy.
- `Attempt`: code, results per test, duration, rungs used.
- `Notes`, and a `QuestionsInbox` (§11.2).

---

## 4. The learning loop (one problem)

```
 1 Read & identify → 2 Plan → 3 Code → 4 Run & diagnose → 5 Debrief → 6 Review (spaced)
        └──────────── support ladder (§8) available at every step ────────────┘
        └──────────── visualizer (§6) available at every step, gated by rung ──┘
```

1. **Read & identify:** the statement, examples and constraints. **Guess the pattern** from 3–4 choices before the tag is revealed. A wrong guess shows why that pattern doesn't fit (precomputed for every option).
2. **Plan:** an **approach quiz**: pick the data structure, the strategy and the expected complexity. Every option has precomputed feedback, for example "Sorting works but costs O(n log n) and loses the original indices, which the answer needs". There's also an optional free-text box for your own plan. It's saved, and you compare it later with the explanation.
3. **Code:** the editor with a Python stub, the visible tests and a custom-input box. **Guided mode** shows the walkthrough steps beside the editor, one at a time.
4. **Run & diagnose:** see §7.
5. **Debrief** (after an accepted solution):
   - your complexity vs optimal, both measured and stated
   - your code side by side with the reference
   - the **full explanation and visualization** unlock if you hadn't opened them yet
   - **"Explain it back":** write the solution in your own words, then tick it against the `key_points` rubric
   - the FAQ and follow-ups
   - a self-rating, which feeds the scheduler
6. **Review:** see §9.

---

## 5. Written explanations

### 5.1 The structure of every problem's lesson
The explanation is written as a **derivation**: how you would discover the solution, not just what it is.

1. **Intuition:** the problem in plain words, often with an analogy.
2. **Brute force:** the obvious solution, and why it's correct.
3. **Bottleneck:** what exactly is wasted (for example, "we re-scan the array to find the complement").
4. **Key insight:** the one idea that removes the bottleneck. It's tied explicitly to the pattern.
5. **Optimal solution:** the code, built up line by line, linked to the visualization.
6. **Why it works:** the **invariant** or correctness argument (for example, "after processing index i, `seen` contains exactly the values from nums[0..i-1]").
7. **Complexity:** the derivation, not just the result.
8. **Edge cases:** each one linked to a visualization input showing it.
9. **Common mistakes:** the same entries the diagnostics use.
10. **FAQ:** anticipated "but why not…?" questions.
11. **Follow-ups and variants:** interview-style twists with short answers, linked to related problems.
12. **Connections:** "Same pattern as X. Different from Y because…".

### 5.2 Style guide (applies to all content)
- Short paragraphs. Use concrete numbers from the example, not abstract hand-waving.
- Define every term the first time it's used. Use consistent names across problems (`l`, `r`, `seen`, `dummy`).
- Every claim about complexity or correctness gets a one-line justification.
- Code in explanations matches the reference solution exactly (CI checks this).
- Each section is skimmable on mobile, with a 1-sentence summary bolded at the top.

---

## 6. Visualizations (first-class feature)

### 6.1 What you see
A **step-by-step player** that shows the algorithm running on a concrete input:
- **Data-structure canvas:** the arrays, maps, stacks, trees and so on, animated as they change.
- **Code panel:** the reference solution with the **current line highlighted**.
- **Variables panel:** current values of the local variables.
- **Narration:** 1–2 sentences per step explaining *why* this step happens, not just what it does ("`target - 7 = 2`, and 2 is already in `seen` at index 0, so we're done").
- **Controls:** play/pause, step ←/→, scrub the timeline, speed, restart. On desktop: `Space`, `←` and `→`. On mobile: swipe.
- **Input picker:** the examples, plus the **edge-case inputs** (duplicates, empty input, negatives), plus **your own input**. Frames for a custom input are generated live in the browser (§6.3).

### 6.2 Visualization modes
- **Watch:** plain playback.
- **Predict:** the player pauses at key steps and asks you, for example "Where does `r` go next?" (tap a cell), "Which node is popped?" or "What value goes in dp[3][4]?". This makes watching active and is scored lightly.
- **Compare:** brute force vs optimal, **side by side on the same input** with **operation counters**. You *see* why O(n²) loses as n grows.
- **Your code (§7.4):** the same canvas, driven by a trace of *your* code on the failing input.
- **Pattern template:** a generic animation on the Pattern Page.

### 6.3 How it works (precomputed, verified, still works on any input)
- Each problem has a **visualization script**: the reference solution with lightweight annotation calls:

  ```python
  def twoSum(nums, target):
      seen = {}
      v = Viz(array("nums", nums), hashmap("seen", seen))
      for i, x in enumerate(nums):
          v.step(line=4, ptr={"i": i}, say=f"Look at nums[{i}] = {x}. We need {target - x}.")
          if target - x in seen:
              v.step(line=6, hit=("seen", target - x),
                     say=f"{target - x} was seen at index {seen[target - x]}. Done.")
              return [seen[target - x], i]
          seen[x] = i
          v.step(line=8, insert=("seen", x), say=f"Store {x} → {i} for later.")
  ```

- The script runs in Python and produces a list of **frames**, each holding the structures' state, the highlights, the code line and the narration:
  - **At build time**, for the examples and edge cases, so playback is instant and works offline.
  - **At runtime in Pyodide**, for custom inputs. Narration uses f-strings, so it stays correct on any input.
- **CI checks** that every visualization script returns the same answers as the clean reference solution, that the line numbers point at the right code, and that frame counts stay within limits.

### 6.4 Renderer library (primitives)

| Primitive | Used by | Shows |
|---|---|---|
| Array / String | most patterns | cells, labeled pointers (i, l, r, mid), a window bracket, a sorted region, swaps |
| HashMap / Set / Counter | hashing, windows | key→value rows, flashing on insert, hit (green) and miss (red) |
| Stack / Queue / Deque | stack, BFS, monotonic | push/pop animation, monotonic invariant shown |
| Linked list | linked list | nodes + arrows, `prev`/`curr`/`next` labels, **arrows re-linking** during reversal |
| Binary tree / BST | trees | auto layout, node states (current, visited, on the stack), return values bubbling up |
| Recursion / backtracking tree | backtracking, DP | the call tree growing, the current path, **pruned branches greyed out**, memo hits |
| Grid / Matrix | graphs, DP, matrix | cell states, BFS **frontier wave**, visited marks, rotation |
| Graph | graphs | nodes/edges (authored or automatic layout), visited, edge relaxations, distance labels |
| Heap | heap | tree view and array view in sync, sift-up/down |
| DP table | 1-D/2-D DP | cells filling, with **arrows to the cells each value depends on** |
| Intervals / Timeline | intervals, greedy | bars on an axis, a sweep line, merges |
| Trie | tries | the prefix tree with the current path |
| Union-Find | graphs | a forest with path compression |
| Bits | bit manipulation | binary rows, with masks and XOR applied column by column |
| Counters panel | compare mode | comparisons, map ops, recursive calls |

- **Rendering tech:** SVG + React, with CSS/Framer Motion transitions. d3-hierarchy lays out trees; graphs use automatic layout (elk) or authored coordinates.
- **Accessibility:** the narration is real text that a screen reader can read. Animations respect `prefers-reduced-motion` (instant transitions). Colors are paired with shapes or labels, never used alone.
- **Mobile:** the canvas sits on top and the narration underneath. Swipe steps through it, pinch zooms large trees and grids, and the code panel collapses into a "line 6" chip that expands on tap.

---

## 7. Code execution & diagnostics (all local, no AI)

### 7.1 Runner
- **Python 3 via Pyodide** in a Web Worker. It's preloaded at startup, killed and respawned on a timeout, and `print` output is captured per test.
- **Harness:** stubs and (de)serialization come from `signature`. Helper types: `ListNode`, `TreeNode`, graph `Node`. Comparators: exact, unordered, float, or a custom checker. Design problems (LRU Cache and similar) use operation sequences. Problems that modify the input compare the mutated argument.
- **Run** uses the visible tests and custom input. **Submit** adds the hidden, edge-case and perf tests.

### 7.2 Failure explanation: layers, all deterministic
1. **What failed:** the input, expected vs actual (a structural diff for arrays, linked lists and trees), and the test's **tag**.
2. **Why it likely failed:** the matching **common mistake**, chosen by which tagged tests failed. CI proves every mistake message fires on its mutant, so this works reliably.
3. **Runtime errors:** the exception, mapped to *your* line number, with a plain-English template ("IndexError on line 7: index `r + 1` is past the end when `r` is the last index").
4. **Timeouts:** "Passes small inputs but exceeds the budget at n = 100,000. The logic is probably right, but the complexity is too high." This comes with the measured growth curve (§7.3).
5. **Smallest failing input:** the app uses the problem's input `generator` and shrinks the failing case. It tries smaller and simpler inputs (removing elements, smaller values) and keeps the smallest one where your output still differs from the reference. "Your code fails on `[3, 3], target 6`" is far easier to debug than a 50-element array.
6. **Divergence finder:** runs your code and the reference with the tracer on that smallest input, compares the order in which values are produced (returns, appends, values written into result arrays) and points out the **first step where they differ**.
7. **Visualize your run:** opens the visualizer on your code with the smallest failing input (§7.4).

### 7.3 Complexity check
- Each problem has 1–3 generated large inputs. Your runtime is compared with the reference **on the same device**, and a ratio above the threshold means "likely suboptimal complexity".
- **Growth estimate:** your code is timed at n, 2n, 4n and 8n, the exponent is fitted, and the curve is plotted next to O(n), O(n log n) and O(n²).

### 7.4 Visualizing *your* code (automatic, best effort)
- Pyodide's `sys.settrace` records the line and the local variables at each step, capped at around 5,000 steps.
- The variables are mapped to renderer primitives using:
  - **types from the signature** (we know `nums` is `List[int]` and `head` is a `ListNode`)
  - **runtime types** (`dict` becomes a HashMap, `deque` a Queue, a list used with append/pop a Stack)
  - **reading your code's structure (AST)**: an int variable used as `nums[x]` is drawn as a **pointer** on `nums`
- Narration here is generic ("line 7: `r` moved to 4; `count['a']` became 2"). The problem-specific narration exists only for the reference visualization.

---

## 8. The support ladder ("babysitting")

| Rung | What you get (all precomputed) | Effect |
|---|---|---|
| 0 | Nothing: solo attempt | Full credit |
| 1 | **Nudge:** a recognition hint | Small penalty |
| 2 | **Pattern + approach** in prose, with the approach quiz's explanations | Medium |
| 3 | **Pseudocode** + a visualization of the **brute force** only | Large |
| 4 | **Scaffold:** skeleton code with `___` blanks + the optimal visualization in **Predict** mode | Large |
| 5 | **Guided walkthrough:** each step adds a few lines, and the visualization plays in sync | Counts as "learned", not "solved" |
| 6 | **Full solution + explanation**, then **type it yourself** (paste disabled) and pass the tests | Counts as "learned", not "solved" |

- **Mastery rule:** a problem is **mastered** only when you solve it at rung 0 on a later day.
  - Rung 3–4 → an unaided retry in about 1 day.
  - Rung 5–6 → a retry in about 1 day and again in about 3 days, with an easier problem from the same pattern before the retry.
- **What's gated by rung:** the full explanation and the optimal visualization are locked during a solo attempt (rung 0–2) and unlock on climbing or on solving. Climbing is always one deliberate tap away. The lock protects the attempt; it isn't a punishment.
- **Stuck nudge (optional):** after N minutes with no meaningful edit, or several failed runs on the same test tag, you're offered "Want a nudge?".

---

## 9. Retention: spaced repetition and the daily session

### 9.1 Scheduling
- **FSRS** (a modern spaced-repetition algorithm) applied per problem. The grade comes from your self-rating, the highest rung used, the number of failed runs and your time.
- **Review formats**, which scale with mastery:
  - **Full re-solve** (desktop, timed).
  - **Approach recall:** read the statement, write the approach, compare with the key points.
  - **Pattern ID drill:** 10 statements in a row, identify the pattern of each.
  - **Visual recall:** watch the first frames of the visualization, then predict the rest.
  - **Parsons puzzle:** reorder the shuffled solution lines.
  - **Spot the bug:** a mutant solution; tap the faulty line, then read the mistake explanation.
  - **Complexity quiz.**
- **Pattern mastery heatmap:** 18 patterns × mastery. Tap a pattern to drill it.

### 9.2 The 30-minute daily session

| Block | Time | What |
|---|---|---|
| Warm-up | ~5 min | Due reviews in fast formats. Works well on a phone. |
| Main | ~20 min | Coding days: **one** problem (a due retry → a due re-solve → the next new problem). System design days: one concept or one case-study chunk (§12.6). |
| Wrap-up | ~5 min | Debrief, explain it back, one flashcard. |

- **Overflow rule:** if the problem isn't solved by about minute 25, you're offered a rung climb or **park**, which brings it back first tomorrow. Stopping on time keeps the habit.
- **Pacing:** with the weekly mix of 4 coding days and 2 system design days (§12.6), the core 150 take roughly **8–9 months**, reviews included. That's at about 1 new problem per coding day; easy problems can be paired two in a day, and a coding-only setting brings it back to about 5–6 months. Easy problems can be paired two in a day. An optional interview date compresses the plan and prioritizes weak patterns.
- **Phone-only days:** warm-up + drills + reading and visualizing the next problem, which is then pinned for your next desktop session.
- **Missed days:** reviews that pile up are capped and spread over the following days.

---

## 10. Experience by device

### 10.1 Desktop
- Resizable panes: **problem / lesson / visualizer** (left) · **editor** (right) · **results** (bottom). The visualizer can pop out into a wide view.
- Keyboard: `Ctrl+Enter` run, `Ctrl+Shift+Enter` submit, `Ctrl+H` next rung, `Ctrl+K` command palette, `Space` / `←` / `→` in the visualizer.
- Focus mode, an optional interview timer, and CodeMirror 6 with optional Vim keybindings.

### 10.2 Mobile
- Built around **reading, watching, recalling**, with coding still possible. **System design suits a phone particularly well**: concept pages, simulations (touch sliders), staged diagrams with pinch-zoom, and auto-graded drills. Only the design worksheet and diagram builder need a desktop.
- Tabs: Problem · Lesson · Visualize · Code · Results.
- Native-feeling drills: pattern ID, Parsons, spot the bug, visual recall, flashcards. Swipe gestures.
- Coding: CodeMirror 6 with a **symbol bar** above the keyboard (`( ) [ ] { } : = < > " ' tab undo`) and snippets.
- An installable PWA, offline, with dark mode.

---

## 11. No runtime AI: what replaces it

### 11.1 Mapping

| Would have been dynamic AI | Precomputed / deterministic replacement |
|---|---|
| Explain my bug | Tagged common mistakes (verified against mutants) + smallest failing input + divergence finder + visualizing your run |
| Feedback on my plan | Approach quiz with an explanation for every option |
| Free chat ("why not sort?") | Per-problem **FAQ** of anticipated questions |
| Grading "explain it back" | Self-check against the `key_points` rubric |
| Variant generator | Authored **follow-ups** with answers, linked to related problems |
| Code review of my solution | Side by side with the reference + alternative solutions + measured complexity |
| Interview mode | Timed mock with authored follow-up questions; model answers revealed afterwards |

### 11.2 Questions inbox: dynamic, but asynchronous
- Any problem has an **"I still don't get…"** box. Questions are saved locally to the **Questions inbox**.
- **Export** produces a Markdown file. Bring it to a Claude Code session, and the answers get **written into that problem's FAQ** (or the explanation gets improved), committed and deployed.
- The same flow covers 👎 / "this explanation is unclear" reports.
- Over time the content is shaped by your actual confusion points.

---

## 12. System design track

A second track, as important as the coding one for interviews. It has the same principles: everything is written ahead of time and verified, it's **visual first**, and it's practiced actively with spaced repetition.

### 12.1 Curriculum

**A. Foundations: the building blocks** (each is a *Concept Page*)

| Area | Concepts |
|---|---|
| Basics | client–server, DNS, HTTP/TLS, latency numbers every engineer should know, back-of-the-envelope estimation |
| Traffic | load balancers (L4/L7, algorithms), reverse proxy, API gateway, CDN, rate limiting (token bucket, leaky bucket, sliding window) |
| Caching | cache-aside / write-through / write-back, eviction (LRU/LFU), invalidation, stampede/thundering herd, hot keys |
| Data | SQL vs NoSQL, indexing (B-tree, LSM), replication (leader-follower, multi-leader, leaderless), partitioning/sharding, consistent hashing, transactions & isolation |
| Distributed systems | CAP / PACELC, consistency models, quorums (N/R/W), leader election & consensus (Raft-level intuition), clocks (Lamport, vector), idempotency, exactly-once vs at-least-once delivery |
| Async | message queues, pub/sub, logs/streams (partitions, consumer groups, offsets), backpressure, retries + DLQ, outbox pattern |
| Storage & search | blob/object storage, inverted index, geospatial (geohash, quadtree), time-series, Bloom filters, count-min sketch, HyperLogLog |
| Communication | REST vs gRPC vs GraphQL, pagination, polling / long polling / SSE / WebSockets, webhooks |
| Architecture | monolith vs microservices, event-driven, CQRS / event sourcing, saga, service discovery |
| Operations | observability (metrics, logs, traces), SLIs/SLOs, availability math (nines), failover, multi-region, security basics (authN/authZ, encryption) |

**B. The interview framework:** a repeatable 45-minute structure that every case study follows:
1. Clarify requirements (functional / non-functional)
2. Estimate (QPS, storage, bandwidth)
3. API
4. Data model
5. High-level design
6. Deep dives
7. Bottlenecks, failure modes, trade-offs
8. Wrap-up

**C. Case studies** (~25, ordered easy → hard; written in our own words):
- **Starter:** URL shortener, paste bin, rate limiter, unique ID generator, key-value store.
- **Core:** news feed, chat/messaging, notification system, web crawler, typeahead/autocomplete, distributed cache, leaderboard.
- **Advanced:** video streaming, file sync/storage, ride sharing, proximity search, ticket booking (contention), payment system (idempotency, ledgers), distributed message queue, metrics & monitoring, search engine, collaborative document editing, top-K / heavy hitters, ad-click aggregation, hotel reservation, stock exchange / matching engine.

Concepts link to the case studies that use them, and case studies link back. They form a graph, much like patterns and problems in the coding track.

### 12.2 Concept Page
- **One-sentence summary** + **why it exists** (the problem it solves).
- **Interactive simulation** (§12.4) as the centerpiece.
- **How it works:** a written explanation with diagrams.
- **Trade-offs table:** when to use it, when not to, and the alternatives.
- **Real-world anchors:** "where you'd see this", described generically, without naming vendors' internal designs.
- **Common interview questions + model answers.**
- **Pitfalls & misconceptions** ("Consistent hashing doesn't remove rebalancing; it limits how many keys move").
- **Check:** 3–5 quiz questions; then it's added to spaced review.

### 12.3 Case study page
Each case study is a **guided, staged build-up**. The design *evolves*, and every new component is motivated by a concrete problem:

1. **Requirements:** functional and non-functional, plus what's explicitly out of scope, and *why these questions matter*.
2. **Estimation:** an interactive calculator (§12.4) with the formulas shown.
3. **API:** endpoints with request/response examples.
4. **Data model:** tables or documents, key choice and access patterns, with *why this store*.
5. **Architecture, in stages:** for example, v1 a single server → v2 add a cache because reads dominate 100:1 → v3 shard because the data reaches 50 TB → v4 an async pipeline for fan-out. Each stage is a diagram step with narration explaining **what broke and how this fixes it**.
6. **Request flows:** animated paths for the key operations (e.g. "create short URL", "redirect"), hop by hop with narration.
7. **Deep dives:** 2–4 per case study (e.g. "celebrity problem: fan-out on write vs read", "hot partition", "exactly-once payment"). Each one has its own diagram and alternatives with trade-offs.
8. **Failure scenarios:** "What happens if the cache cluster dies? If a region goes down?" These are shown in the diagram by **killing components**.
9. **Trade-offs summary + follow-up questions** with model answers.
10. **Rubric:** key points an interviewer expects, used for self-assessment.

### 12.4 System design visualizations
These are built on the same player engine as the coding visualizations (frames + narration + step/scrub), with a new set of primitives:

| Visualization | What you see / do |
|---|---|
| **Architecture diagram** | Components (client, DNS, CDN, LB, service, cache, DB primary/replica, shard, queue, worker, blob store, search index) laid out as a graph; pan/zoom; tap a component to see its role, scaling notes and failure modes |
| **Request flow animation** | A request token travels hop by hop, with latency accumulated on each hop; cache hit vs miss paths; sync vs async branches |
| **Staged evolution** | The diagram morphs from stage to stage (components fade in), with a "what broke" banner and the metrics that triggered the change |
| **Failure injection** | Kill a node/AZ/region and watch failover, replication catch-up, retries, or data loss |
| **Concept simulations** | Small interactive models with sliders and buttons: |
| · consistent hashing | ring with nodes + virtual nodes; add/remove a node and see which keys move |
| · replication & lag | write to the leader, watch followers catch up; read-your-writes violations highlighted |
| · quorum | sliders for N/R/W; animated reads/writes showing when stale reads are possible |
| · sharding | key distribution, hot-spot formation, resharding |
| · caching | cache-aside flow, eviction (LRU/LFU) with live hit-ratio counter, thundering herd |
| · rate limiters | token bucket / sliding window with a request stream; allowed vs rejected |
| · load balancing | round robin vs least connections vs consistent hashing under uneven load |
| · queues/streams | producers → partitions → consumer group; consumer lag; rebalancing; DLQ |
| · CAP / partitions | split the network; choose CP or AP; see which requests fail or diverge |
| · fan-out | push vs pull feed generation; the celebrity problem with a follower slider |
| · geospatial | geohash grid / quadtree subdividing as points are added; nearby search |
| · probabilistic structures | Bloom filter bits; count-min sketch; false-positive rate vs size |
| · clocks | Lamport / vector clocks on a message sequence diagram |
| **Estimation calculator** | Inputs (DAU, actions/user, read:write, object size, retention) → QPS, peak QPS, storage/yr, bandwidth, cache size, number of servers. The formulas are visible, and the numbers are rounded the way you'd do it on a whiteboard |
| **Sequence diagrams** | For protocols such as two-phase commit, saga, OAuth, WebSocket handshake, idempotent retry |

All of these are **deterministic simulations defined by data** (component specs, flows, stages, simulation parameters), rendered in SVG. They're fully offline and precomputed where possible, and interactive where the inputs are sliders.

### 12.5 Practicing system design without AI
- **Design drill (desktop):** a case study prompt + a timer (35–45 min). You fill a **structured worksheet** that follows the framework steps: requirements, estimates, API, data model, components, deep dive. Optionally you **sketch the architecture** with a simple diagram builder (drag components, connect them). Then you get a **side-by-side comparison** with the reference design and a **rubric checklist** to grade yourself. The self-grade feeds the scheduler.
- **Auto-graded drills** (great on mobile):
  - **Estimation drills:** "100M DAU, 10 posts/day each, 1 KB each: storage per year?" A numeric answer within a tolerance (order of magnitude counts), with a worked solution.
  - **Decision quizzes:** a scenario → a choice (SQL vs NoSQL, push vs pull, strong vs eventual consistency, queue vs synchronous call), with an explanation for every option.
  - **Spot the bottleneck:** a diagram + traffic numbers; tap the component that fails first.
  - **What happens if…:** a failure scenario; pick the outcome.
  - **Order the flow:** arrange the hops of a request in the right order (the system design version of a Parsons puzzle).
  - **Match the concept:** problem ↔ technique (for example "hot key" ↔ "key salting / local cache").
  - **Flashcards:** concepts, latency numbers, availability nines.
- **Mock interview script:** a timed run through a case study where follow-up questions are revealed at intervals ("Now 10× the traffic." "A region fails."). You answer in writing, then compare with the model answers.

### 12.6 Progress & scheduling
- **Concept mastery** (quiz + review performance) and **case-study mastery** (rubric score from drills over time) go into a **system design heatmap** next to the coding one.
- Concepts and case studies go into the same FSRS queue as problems.
- **Weekly default within the 30-minute budget** (configurable):
  - **4 coding days**
  - **2 system design days**: one concept, or one case-study chunk (a case study spans 2–3 sessions: requirements & estimation → architecture stages → deep dives)
  - **1 light day**: reviews only, mixed

  The 5-minute warm-up always mixes due items from both tracks.

### 12.7 Content model (sketch)

```yaml
# content/system-design/case-studies/url-shortener/case.yaml
id: url-shortener
level: starter
concepts: [hashing-ids, caching/cache-aside, data/sharding, traffic/rate-limiting]
requirements: {functional: [...], non_functional: [...], out_of_scope: [...]}
estimation:
  inputs: {dau: 100e6, writes_per_user_day: 0.1, read_write_ratio: 100, record_bytes: 500, years: 5}
  outputs:                       # formulas are evaluated, displayed, and checked in CI
    write_qps: "dau * writes_per_user_day / 86400"
    read_qps:  "write_qps * read_write_ratio"
    storage:   "dau * writes_per_user_day * 365 * years * record_bytes"
api: [...]
data_model: [...]
components:                      # diagram nodes
  - {id: lb, type: load_balancer}
  - {id: app, type: service, replicas: 3}
  - {id: cache, type: cache}
  - {id: db, type: kv_store, shards: 4}
stages:                          # staged evolution
  - {add: [client, app, db], say: "Start simple: one service, one database."}
  - {add: [cache], trigger: "reads are 100× writes; the DB is at 80% CPU", say: ...}
flows:                           # animated request paths
  redirect:
    - {from: client, to: lb, say: ...}
    - {from: lb, to: app}
    - {from: app, to: cache, branch: {hit: ..., miss: [...]}}
deep_dives: [...]
failures: [{kill: cache, say: ...}]
follow_ups: [{q: ..., a: ...}]
rubric: [...]
quizzes: [...]
```

Concept pages use the same idea: `concept.md` + `sim.yaml` (simulation type + parameters + scripted scenarios) + `quiz.yaml`.

**CI checks for system design content:**
- Every flow and stage refers to existing components and edges.
- Estimation formulas evaluate, and the stated rounded numbers match them.
- The simulation scenarios' scripted assertions hold (e.g. "adding node D moves ≈1/4 of keys").
- Quiz answers exist, and the explanation for each option is present.
- Concept ↔ case-study links resolve.

---

## 13. Content creation pipeline

Writing all of this for 150 problems is the biggest piece of work, so it gets a pipeline:

1. **Seed list:** problem ids with tier, list tags, pattern and order (`content/seed-list.yaml`). The system design list of concepts and case studies has its own seed (`content/system-design/seed.yaml`).
2. **Authoring in Claude Code sessions,** in batches of about 5–10 problems per pattern. For each problem: statement, explanation (§5.1), hints, pseudocode, scaffold, walkthrough, solutions, visualization script, tests + generator, common mistakes + mutants, FAQ, follow-ups, key points, flashcards. For system design: concept pages + simulation specs + quizzes, and case studies (§12.7), checked by the CI rules in §12.7.
3. **CI verification** (CPython, the same harness as the app):
   - The schema is valid, and every referenced file exists.
   - Every reference solution passes every test, and the brute force **fails** the perf tests.
   - Every common-mistake **mutant fails** the tests with its tags (and only reasonably related ones).
   - The visualization script's answers match the reference on all examples, edge cases and 200 generated inputs. Line numbers point at the right code, and frame counts stay within limits.
   - Code quoted in the explanation matches the solution files.
   - The scaffold, once its blanks are filled with the reference lines, passes the tests.
4. **Review:** the status goes `draft → verified (CI) → reviewed (you, while using it)`. Problems with open inbox items are flagged.
5. **Licensing:** our own wording, our own tests, and links to the originals. No scraping or copying.

**Order of authoring:** patterns in curriculum order, so each batch is usable as soon as it ships.

---

## 14. Architecture

```
┌──────────────────── Browser (installable PWA) ─────────────────────┐
│ React + TypeScript (Vite) · Tailwind · CodeMirror 6                │
│ ├─ Content bundle (YAML → JSON) + prebuilt visualization frames    │
│ ├─ Pyodide worker: harness, tracer, viz scripts, shrinker          │
│ ├─ Visualizer: SVG renderer library (§6.4) + SD primitives (§12.4) │
│ ├─ SD simulations: small deterministic TS models (ring, quorum…)   │
│ ├─ IndexedDB (Dexie): progress, code, notes, questions inbox       │
│ └─ ts-fsrs scheduler                                               │
└────────────────────────────────────────────────────────────────────┘
Hosting: static files on Cloudflare Pages (free, deploy on git push).
Network: only loading the app. CSP connect-src 'self'. No backend, no key, no login.
Devices: JSON export/import in v1; optional private GitHub Gist sync later.
```

**Repo layout**
```
/app                 React PWA
/app/src/viz         renderer primitives + player
/harness             Python: serializers, helper types, comparators, tracer, Viz API, shrinker
/content
  seed-list.yaml
  patterns/<id>.md   (+ template viz)
  problems/<id>/     problem.yaml, solution.py, brute.py, viz.py, gen.py, mutants/*.py
  system-design/
    seed.yaml
    concepts/<id>/   concept.md, sim.yaml, quiz.yaml
    case-studies/<id>/ case.yaml, *.md
/app/src/sd          diagram renderer, flow animator, simulations, estimation calculator
/scripts             build-content (YAML → JSON, prebuild frames), verify-content (CI)
```

---

## 15. Roadmap

| Milestone | Scope |
|---|---|
| **M0: Skeleton** | Vite/React app, desktop panes + mobile tabs, CodeMirror, Pyodide worker, harness, **visualizer player + Array/HashMap/Stack primitives**, content build + CI verification, **5 problems end to end** (with visualizations), deploy. |
| **M1: Core loop** | Run/submit, tagged diagnostics, mutants, perf tests, shrinker, ladder, approach quiz, lesson view, pattern pages. Primitives for the first patterns (pointers, window, linked list, tree). **First 30 problems.** |
| **M2: Retention** | FSRS, the 30-minute session builder, review formats, heatmap, export/import, questions inbox. |
| **M3: Visual depth** | Remaining primitives (graph, grid, heap, DP table, recursion tree, trie, union-find, intervals, bits), Predict and Compare modes, visualizing your code. |
| **M4: Full core content** | All core 150 problems (NeetCode 150, including the Blind 75 first), CI verified, authored pattern by pattern. |
| **M5: System design foundations** | Diagram renderer, flow animation, staged evolution, estimation calculator, first simulations (consistent hashing, caching, replication, rate limiter, sharding, queues), auto-graded SD drills, **~15 concept pages + 5 starter case studies**. |
| **M6: System design depth** | All concept pages, the ~25 case studies, failure injection, design worksheet + simple diagram builder, mock interview script, SD heatmap. |
| **M7: Extended tier & polish** | Extended problems, PWA/offline polish, Gist sync, coding interview mock, stats, accessibility pass. |

---

## 16. More ideas worth considering
- **Pattern ID drills as a main mode.** Recognition is most of the battle, and it's cheap to practice on a phone.
- **Mistake journal:** automatically collects your recurring bug types across problems (off-by-one, empty input, mutating while iterating) from the tags of your failing tests.
- **Interleaved sessions:** mixed-pattern sets with the pattern hidden.
- **"Same input, different patterns":** one input run through two different algorithms' visualizations, to build intuition for trade-offs.
- **Readiness score** per pattern and overall, based on unaided solves and retention.
- **Cheat-sheet export:** your key takeaways + templates per pattern as a printable PDF or Markdown page.
- **Export your solutions and notes** to a Git repo.

---

## 17. Decisions log

| Topic | Decision |
|---|---|
| Language | Python only |
| Users | Single user (you); email login (Cloudflare Access one-time PIN) to sync across devices |
| AI | **None at runtime.** All guidance is precomputed in Claude Code sessions; questions are handled asynchronously via the inbox (§11.2) |
| Architecture | Static PWA, offline-first local storage (IndexedDB); a tiny Worker + KV syncs progress across devices |
| Hosting | Cloudflare Workers (static assets + `/api/sync`) |
| Daily budget | 30 minutes (§9.2) |
| Problem list | Core: **NeetCode 150** (includes the Blind 75). Extended: NeetCode 250 additions + Top Interview 150 extras. Stretch: open-ended |
| System design | Full second track: ~60 concept pages, ~25 case studies, interactive diagrams and simulations, auto-graded drills (§12) |
| Weekly mix | 4 coding days, 2 system design days, 1 light day (configurable) |
| Signature features | Step-by-step algorithm visualizations, system design simulations, derivation-style explanations |
