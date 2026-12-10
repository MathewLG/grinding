# Grinding — Product & Technical Spec (v0.2)

> A web app to **learn** the patterns behind the core ~150 interview problems, then **stay sharp** on them.
> Desktop-first coding experience, with a mobile version built for practice away from the keyboard.

---

## 1. Goals and non-goals

### Goals
1. **Teach patterns, not answers.** Every problem is a vehicle for one or two reusable patterns. You should finish knowing *why* the pattern fits and *when* to reach for it again.
2. **Real practice loop.** Read → plan → code → run → understand the failure → fix → review later.
3. **Never leave you stuck.** If you can't solve it, the app walks you down a graduated support ladder until you can, then brings the problem back later so you solve it **unaided**.
4. **Retention.** Spaced repetition so solved problems don't decay.
5. **Desktop and mobile both work well.** Desktop is the full IDE experience. Mobile is designed around what a phone is actually good at, not a squeezed IDE.

### Non-goals (for v1)
- A general-purpose online judge or contest platform.
- Social features, leaderboards, multiplayer.
- Copying LeetCode content. Problem statements are **written in our own words** and link out to the original problem. See §11.

---

## 2. Content scope

### 2.1 Problem set
- **v1: 150 problems** across 18 pattern groups, roughly equivalent in coverage to the widely used "150" study lists.
- Track **both** popular lists as tags (`list:blind75`, `list:top150`, `list:neet150`), so you can filter by whichever one you're following.
- Later: +50 "stretch" problems for harder variants of each pattern.

### 2.2 Pattern taxonomy (the backbone of the app)

| # | Pattern group | Sub-patterns taught (examples) |
|---|---|---|
| 1 | Arrays & Hashing | frequency map, prefix sums, bucket sort, encoding |
| 2 | Two Pointers | opposite ends, fast/slow, partition |
| 3 | Sliding Window | fixed window, variable window + shrink condition, window with a counter map |
| 4 | Stack | matching brackets, monotonic stack, stack as an evaluator |
| 5 | Binary Search | on an index, on the answer space, rotated arrays, lower/upper bound |
| 6 | Linked List | dummy head, reversal, fast/slow cycle, merge |
| 7 | Trees | DFS recursion (pre/in/post), BFS level order, return-a-tuple DFS, BST invariants |
| 8 | Tries | insert/search, trie + DFS on a grid |
| 9 | Heap / Priority Queue | top-K, two heaps (median), k-way merge, scheduling |
| 10 | Backtracking | subsets, permutations, combinations, choose/explore/unchoose, pruning |
| 11 | Graphs | grid DFS/BFS, multi-source BFS, topological sort, union-find, cycle detection |
| 12 | Advanced Graphs | Dijkstra, Prim/Kruskal, Bellman-Ford |
| 13 | 1-D DP | climbing stairs family, house robber family, LIS, partition |
| 14 | 2-D DP | grid paths, LCS / edit distance, knapsack, interval DP |
| 15 | Greedy | local choice with exchange argument, Kadane, jump game |
| 16 | Intervals | sort + merge, sweep line, meeting rooms |
| 17 | Math & Geometry | matrix rotation/spiral, modular arithmetic |
| 18 | Bit Manipulation | XOR tricks, masks, counting bits |

Every pattern has its own **Pattern Page** (§3.1). Problems are ordered inside a pattern from "canonical" (the purest example) to "disguised" (the pattern is hidden).

---

## 3. Core concepts and data model

### 3.1 Pattern Page
- **The idea** in two or three sentences, plus an animated diagram (pointer movement, window growth, recursion tree).
- **Recognition signals:** "sorted array + pair/target → two pointers", "contiguous subarray + condition → sliding window", "minimum/maximum of something that is monotonic → binary search on the answer".
- **Template code** in Python, annotated line by line.
- **Complexity** and why.
- **Pitfalls:** off-by-one in shrink loops, forgetting to pop on backtrack, mutating the shared path.
- **Problems ladder:** canonical → standard → disguised, with your mastery shown on each.

### 3.2 Problem record (authored content, stored as files in the repo)

```yaml
id: two-sum
title: Two Sum
difficulty: easy
patterns: [arrays-hashing/complement-map]
lists: [blind75, top150, neet150]
leetcode_url: https://leetcode.com/problems/two-sum/
statement_md: ...          # our own wording
examples: [...]
constraints: [...]
signature:                 # language-neutral; adapters generate the per-language stubs
  name: twoSum
  params: [{name: nums, type: int[]}, {name: target, type: int}]
  returns: int[]
  compare: unordered       # exact | unordered | float(1e-5) | custom(checker)
recognition: "Need a pair that sums to a target → for each x, have I already seen target - x?"
walkthrough: [...]         # step-by-step guided solution (see §4.3)
hints: [h1, h2, h3, h4]    # graduated (see §5)
approaches:
  - name: brute force
    complexity: {time: "O(n^2)", space: "O(1)"}
    explanation_md: ...
  - name: hash map (optimal)
    complexity: {time: "O(n)", space: "O(n)"}
    explanation_md: ...
    solution_py: ...
tests:
  - {input: ..., expected: ..., tags: [basic], visible: true}
  - {input: ..., expected: ..., tags: [duplicates]}
  - {input: ..., expected: ..., tags: [negatives]}
  - {input: <generated n=10^5>, tags: [perf], time_budget_ratio: 5}
common_mistakes:           # each mapped to the test tags that expose it
  - tags: [duplicates]
    message: "You may be inserting into the map before checking. When the same number is used twice, it matches itself."
  - tags: [perf]
    message: "Your solution looks quadratic. Can you avoid the inner loop with a lookup structure?"
parsons: ...               # shuffled lines of the optimal solution (mobile exercise, §8)
flashcards: [...]          # recall prompts for review (§6)
```

### 3.3 Per-user state
- `ProblemProgress`: status, mastery level (0–5), attempts, hint levels used, best time, last code per language, review schedule (FSRS fields).
- `PatternProgress`: aggregated mastery, plus "recognition accuracy" from pattern-ID drills.
- `Attempt`: code, language, results per test, duration, hints used, AI conversation id.
- `Notes`: your own notes per problem and per pattern (markdown).

---

## 4. The learning loop (one problem)

```
 ┌──────────┐   ┌─────────┐   ┌──────────┐   ┌─────────┐   ┌──────────┐   ┌──────────┐
 │ 1 Read & │ → │ 2 Plan  │ → │ 3 Code   │ → │ 4 Run & │ → │ 5 Debrief│ → │ 6 Review │
 │ identify │   │ (opt.)  │   │          │   │ diagnose│   │          │   │ (SRS)    │
 └──────────┘   └─────────┘   └──────────┘   └─────────┘   └──────────┘   └──────────┘
        ↑ support ladder (§5) is available at every step ↑
```

### 4.1 Read & identify
- Problem statement, examples, constraints.
- **"Which pattern is this?" prompt (optional, on by default):** pick from 3–4 choices *before* you see the pattern tag. This trains recognition, which is the skill that actually matters in interviews. A wrong guess gets a one-line explanation of why that pattern doesn't fit.
- The pattern tag is revealed after the guess (or immediately in "Learn" mode).

### 4.2 Plan (optional but encouraged)
- A small box: "Describe your approach in 1–3 sentences + expected complexity."
- The AI tutor gives quick feedback on the plan *before* you code ("That works, but it's O(n²); constraints say n ≤ 10⁵"). This catches wrong approaches early, which is far cheaper than debugging them.

### 4.3 Code
- Editor with a stub in the chosen language, the visible tests, and a custom-input box.
- **Guided mode** (for first exposure or when stuck): the walkthrough is shown as numbered steps beside the editor. Each step explains one decision ("We need O(1) lookups of numbers seen so far → use a dict mapping value → index") and you write that part of the code. Steps unlock one at a time.

### 4.4 Run & diagnose (see §7 for the engine)
- **Run:** visible tests plus custom input. **Submit:** all tests including hidden, edge-case and performance tests.
- For each failure, the results panel shows, in order:
  1. **What failed:** the input, expected vs actual (with a structural diff for arrays, trees and lists), and the test's tag ("duplicates", "empty input").
  2. **Why it likely failed:** the matching `common_mistakes` message, chosen by which tagged tests failed. This is deterministic, instant, and free.
  3. **Runtime errors:** the exception, mapped to *your* line number, with a plain-English translation ("IndexError on line 7: `nums[r+1]` when `r` is the last index").
  4. **Timeouts:** "Exceeded the time budget on n = 100,000. Your solution passes small inputs, so the logic is likely right but the complexity is too high."
  5. **"Explain my bug" (AI, §10):** sends your code, the failing test and an execution trace to the tutor. It explains the bug Socratically, pointing to the line and the faulty reasoning, and checks any counterexample it proposes by running it. It doesn't rewrite your code unless you're on the top rung of the ladder.
  6. **Trace view:** step through your code on the failing input and watch variables change (Python first, via `sys.settrace` in Pyodide).

### 4.5 Debrief (after an accepted solution)
- Your complexity vs optimal. If yours is suboptimal, you get an invitation to try the optimal approach.
- A comparison with the reference solution, side by side.
- "Key takeaway" card for the pattern, which you can edit into your own words. Writing it yourself helps it stick.
- A self-rating: *Easy / OK / Hard / Couldn't without help*. Combined with the hints you used, this feeds the scheduler.

### 4.6 Review
Covered in §6.

---

## 5. The support ladder ("babysitting")

When you're stuck, support escalates one rung at a time. Each rung is logged, and the deeper you go, the sooner the problem comes back for an **unaided retry**.

| Rung | What you get | Effect on mastery |
|---|---|---|
| 0 | Nothing: solo attempt | Full credit |
| 1 | **Nudge:** recognition hint ("What data structure gives O(1) lookups?") | Small penalty |
| 2 | **Pattern + approach:** name the pattern and outline the idea in prose | Medium |
| 3 | **Pseudocode** | Large |
| 4 | **Scaffold:** a skeleton with the key lines blanked out (fill-in-the-blanks) | Large |
| 5 | **Guided walkthrough:** step-by-step build-up with an explanation of every line | Counts as "learned", not "solved" |
| 6 | **Full solution + explanation**, then **type it yourself** (no copy-paste) and pass the tests | Counts as "learned", not "solved" |

**The rule that makes this work:** a problem only counts as **mastered** once you solve it at rung 0 on a later day. Problems you got through with rung 3 or higher are re-queued automatically:
- **Rung 3–4:** retry from scratch in about 1 day.
- **Rung 5–6:** retry in about 1 day, then again in about 3 days. Before the retry, you also get a related easier problem from the same pattern.

The **AI tutor** follows the ladder too. It's told your current rung and won't reveal more than that rung allows, even if you ask it directly. You can explicitly climb a rung, but it should feel deliberate.

**Stuck detection (gentle, optional):** if there's been no meaningful edit for N minutes, or you've had several failed runs on the same test tag, a small prompt offers "Want a nudge?"

---

## 6. Retention: spaced repetition and review

- **Scheduler:** FSRS (modern spaced-repetition algorithm), applied per problem. The input grade is derived from your self-rating, the hints you used, the number of failed runs and your time vs median.
- **Daily queue** on the home screen: "Today: 3 reviews · 1 retry · 1 new". It's sized to a **30-minute session** (see §6.1).
- **Review formats.** These scale with mastery, so reviews stay quick:
  - **Full re-solve** (desktop): solve from a blank editor with a timer.
  - **Approach recall** (any device): read the problem, write or say the approach, then compare with the reference. Self-graded.
  - **Pattern ID drill** (mobile-friendly): 10 problem statements in a row, and you identify the pattern for each. Takes a couple of minutes.
  - **Parsons puzzle** (mobile): put shuffled solution lines back in order, with correct indentation.
  - **Spot the bug** (mobile): a solution with one planted bug. Tap the faulty line.
  - **Complexity quiz:** given code, pick its time and space complexity.
- **Pattern mastery heatmap:** 18 patterns × mastery, which makes weak areas obvious and lets you drill one with a single tap.

### 6.1 The 30-minute daily session *(decided budget)*

The app builds each day's session so it fits in 30 minutes. It estimates the time of each item from difficulty and your history, and it stops adding items once the budget is used.

| Block | Time | What |
|---|---|---|
| Warm-up | ~5 min | Due reviews in fast formats: pattern ID, Parsons puzzles, approach recall. Works well on a phone. |
| Main | ~20 min | **One** problem. Priority order: a due retry (unaided re-solve) → a due full re-solve → the next new problem in the current pattern. |
| Wrap-up | ~5 min | Debrief, write the key takeaway, one flashcard. |

- **Overflow rule:** if the main problem isn't solved by about minute 25, the app offers to climb a rung, or to **park** the problem so it comes back first tomorrow. Parking is not a failure. Stopping on time keeps the habit sustainable.
- **Pacing:** about 1 new problem on most days. That covers all 150 problems in roughly **5–6 months**, with reviews included. Easy problems can be paired two in a day. If you set an interview date, the plan compresses and prioritizes your weak patterns.
- **Phone-only days:** the session becomes warm-up plus a longer drill, and the next coding problem is pinned for your next desktop session.
- **Missed days:** reviews that pile up are capped and spread over the following days, not dumped on you all at once.

---

## 7. Code execution engine

### 7.1 Language
- **Python 3 only**, running in the browser via Pyodide. *(Decided.)*
- Running in the browser means **zero server cost, instant runs and offline support**.
- The harness keeps a language-neutral `signature` anyway, so adding another language later stays possible. It isn't planned.

### 7.2 Harness
- Each problem has a language-neutral `signature`. Per-language adapters:
  - generate the stub (`class Solution: def twoSum(self, nums: List[int], target: int) -> List[int]:`)
  - deserialize inputs, including the helper types `ListNode`, `TreeNode`, `Node` (graph) and n-ary trees, and serialize outputs
  - apply the comparator (`exact`, `unordered`, `float`, or a custom checker for problems with multiple valid answers)
- Design-type problems (LRU Cache, Min Stack, Trie, Median Finder) use the operation-sequence format: `["LRUCache","put","get"], [[2],[1,1],[1]]`.
- Problems that modify the input in place (rotate image, set matrix zeroes) compare the mutated argument.

### 7.3 Sandbox and limits
- Code runs in a **Web Worker** and is killed and respawned on timeout (default 3 s, or about 5× the reference solution on perf tests).
- `print` / `console.log` are captured per test and shown in a stdout tab.
- The Pyodide worker is preloaded in the background when the app opens, so the first run is fast.

### 7.4 Performance tests (complexity detection)
- Each problem includes 1–3 large generated inputs. The harness compares your runtime with the reference solution's runtime **measured on the same device**. A ratio above the threshold means a likely complexity issue and triggers the "too slow" diagnosis.
- Optional empirical check: time the code at n, 2n, 4n and estimate the growth exponent, to back up messages like "looks O(n²)".

### 7.5 Trace capture (for the AI and the trace view)
- Python: `sys.settrace` records line numbers and local variables for the failing test, capped at around 2,000 steps.

---

## 8. Mobile experience

Writing full solutions on a phone is painful, so mobile is built around **thinking and recall**, with coding still possible.

- **Home:** today's queue, streak, pattern heatmap.
- **Mobile-native exercises:** pattern ID drill, Parsons puzzles, spot the bug, complexity quiz, approach recall, flashcards.
- **Read and plan on the go:** read a problem on your phone, write the approach, and the problem is "pinned for desktop" so the editor is waiting with your plan when you sit down.
- **Coding when needed:** CodeMirror 6 with a **custom symbol bar** above the keyboard (`( ) [ ] { } : = < > " ' tab undo`), autocomplete for snippets, and a large Run button. Tabs (Problem / Code / Results) instead of side-by-side panes.
- **Swipe gestures** in drills; dark mode; works offline as an installable PWA.

## 9. Desktop experience

- **Layout:** resizable three-pane layout: problem/guide (left) · editor (center/right) · results + tutor drawer (bottom/right).
- **Keyboard first:** `Ctrl+Enter` run, `Ctrl+Shift+Enter` submit, `Ctrl+H` next hint, `Ctrl+K` command palette (jump to a problem or pattern), `Ctrl+/` toggle tutor.
- **Focus mode:** hide everything except the problem and the editor. Optional interview timer.
- **Editor:** CodeMirror 6 on both desktop and mobile, so there is one editor to maintain. It's lighter than Monaco and much better on mobile. Vim keybindings are optional.

---

## 10. AI tutor: the on-demand AI in depth

### 10.1 Principle: the app works fully without AI
Most of what feels like "AI tutoring" is **written ahead of time** and shipped as static content: hints, walkthroughs, pseudocode, scaffolds, common-mistake messages and approach explanations. Writing it in advance makes it free at runtime, instant, available offline, reviewed and verified in CI, and consistent.

Runtime AI is reserved for the things that **depend on your specific code or words**:

| Feature | Static (authored) | Runtime AI |
|---|---|---|
| Hints, ladder rungs 1–6 | ✅ | — |
| "Why did this test fail?" (common mistake matched by test tag) | ✅ | — |
| Runtime error / timeout explanation | ✅ (template) | — |
| **Explain *my* bug** when no common-mistake message matches, or it didn't help | — | ✅ |
| **Feedback on my plan** before I code | — | ✅ |
| **Free chat** ("why can't I just sort here?") | — | ✅ |
| **Feynman grading** (explain the solution back to the tutor) | — | ✅ |
| **Review my accepted code** (style, simpler variant) | — | ✅ (optional) |
| **Interview mode** | — | ✅ (later) |

If there's no key, you're offline, or the API errors, every AI button degrades to the static content and a short "AI unavailable" note. Nothing in the core loop is blocked.

### 10.2 Cost
**Pricing used here:** Opus 5.5 at $4 / $20 per million input/output tokens. Sonnet 5.5 at $2 / $10. Haiku 5.5 at $0.10 / $0.50.

**A typical request:** about 4–6K input tokens (instructions + problem + approach + your code + failing test + trace excerpt) and about 300–800 output tokens (including the model's internal reasoning).

| Model | Per request | 30-min day, ~5 calls | ~10 calls/day, per month |
|---|---|---|---|
| **Opus 5.5** (best explanations) | ~$0.03 | ~$0.15 | **~$9** |
| Sonnet 5.5 | ~$0.015 | ~$0.08 | ~$4.50 |
| Haiku 5.5 | ~$0.001 | <$0.01 | ~$0.30 |

- **Default: Opus 5.5.** At single-user volume the difference is a few dollars a month, and explanation quality is the point of the feature. The model is a setting you can change.
- **Hard guardrails:**
  - a monthly spend limit set on the API key in the Anthropic Console (enforced by Anthropic, not by our code)
  - a soft daily cap in the app (default $1/day), with a token and cost meter in Settings
- **Prompt caching:** the stable part (instructions + problem + reference approach) comes first and is cached. Follow-up questions on the same problem within 5 minutes reuse it at a fraction of the input cost. At this volume it's a small saving, but it's free to do and it also cuts latency.
- **Response cache:** identical requests (same problem, failing test and code) are answered from IndexedDB without calling the API.
- **Content authoring costs nothing at runtime.** The 150 problems are written in Claude Code sessions (§11) and committed as files, so the app never pays to generate content.

### 10.3 API key handling (single user, no backend)
- You paste an API key into Settings once per device. It's stored in IndexedDB on that device only, and the browser calls the Anthropic API directly. This uses the official TypeScript SDK with `dangerouslyAllowBrowser: true`.
- **Risk:** any script running on the page can read the key. **Mitigations:**
  - no third-party scripts, analytics or CDNs (everything is bundled, Pyodide included)
  - a strict Content Security Policy that only allows `api.anthropic.com` as a network destination
  - a **dedicated key** with a **low monthly spend limit**, revocable in one click
  - the key never goes into git, logs or exports
- **Upgrade path, only if needed:** a ~30-line Cloudflare Worker that holds the key server-side and is protected by a passphrase. Not built in v1.

### 10.4 Grounding: making explanations correct
A tutor that confidently explains the *wrong* bug is worse than no tutor. Mitigations:
1. **Facts come first.** The model receives the real failing input, expected vs actual, the exception, and the **execution trace** of your code on that input. It's told to base its reasoning on the trace and cite the line and step.
2. **Structured output.** Failure explanations come back as JSON:
   ```json
   {
     "diagnosis": "...",
     "line": 7,
     "concept": "window shrink condition",
     "hint": "...",
     "counterexample": {"input": "...", "expected": "..."},
     "confidence": "high|low"
   }
   ```
   The UI highlights the line and shows the hint.
3. **Automatic verification of the counterexample.** If the model proposes a smaller failing input, the app **runs it** against both your code and the reference before showing it. If your code doesn't actually fail on it, the counterexample is dropped. The model's claim is checked, not just trusted.
4. **The deterministic diagnosis comes first.** The tutor sees which common-mistake messages already fired, so it adds to them instead of contradicting them.
5. **Thumbs down** on an explanation is logged locally. Repeated misses on the same problem point to a missing `common_mistakes` entry, which gets added to the content.

### 10.5 Pedagogy: keeping the AI from becoming a crutch
The biggest risk of on-demand AI isn't cost. It's that asking becomes easier than thinking.
- **Gated by the ladder.** The tutor is told your current rung and won't go beyond it. The reference **code** is only sent to the model at rungs 5–6. Below that it gets only the prose approach, so it *can't* leak the solution.
- **Thinking first.** "Explain my bug" becomes available after you've seen the deterministic diagnosis and made at least one more edit and run, or after a short delay. This is a nudge, not a wall.
- **Using AI counts as help.** Asking the AI to explain a bug counts as a rung 1–2 for mastery purposes. You can still solve the problem, but it comes back for an unaided retry.
- **Socratic by default.** The tutor asks a question back ("What is `r` when the loop ends?") before it explains. There's a "just tell me" button, which counts as a rung climb.
- **Short answers.** About 120 words maximum by default, with "go deeper" available on request.

### 10.6 Latency and UX
- Responses **stream** into the drawer, so the first words appear in about 1–2 seconds.
- The amount of reasoning effort varies by task: low for chat, medium for bug diagnosis and plan feedback.
- Requests can be cancelled. Each problem has its own conversation, which persists in IndexedDB.

### 10.7 Privacy
What is sent to Anthropic: the problem text, your code, your notes when they're part of a question, and your chat. Nothing personal beyond that. No account or server of our own sees any of it.

---

## 11. Content creation pipeline

Writing 150 high-quality problems is the biggest single piece of work, so it gets a pipeline:

1. **Seed list:** 150 problem ids with pattern assignments. It's our own curated union of the popular lists, tagged with each list it belongs to.
2. **Drafting in Claude Code sessions** (no API spend): the statement (original wording), walkthrough, hints, approaches, Python solutions, tagged edge-case tests, common mistakes, Parsons lines and flashcards. Everything goes into `content/problems/<id>.yaml`, in batches of about 10 per pattern.
3. **Automated verification in CI** (Python, using the same harness the app uses):
   - The reference solution must pass all tests.
   - A deliberately buggy "mutant" solution for each `common_mistake` must fail the tests with the matching tags. This proves the diagnostics actually fire.
   - The brute-force approach must fail the perf tests, which proves they detect bad complexity.
   - Schema validation of every file.
4. **Your review while using it:** a 👎 / "report issue" button on every problem writes to a local list, which can be exported for the next fix-up session.
5. **Licensing:** statements are written in our own words; examples and tests are our own; every problem links to the original on LeetCode. We don't scrape or copy.

---

## 12. Architecture *(simplest option, decided)*

```
┌──────────────────── Browser (installable PWA) ─────────────────────┐
│ React + TypeScript (Vite) · Tailwind · CodeMirror 6                │
│ ├─ Content bundle (YAML → JSON at build time)                      │
│ ├─ Runner: Pyodide in a Web Worker (harness, tracer, timeouts)     │
│ ├─ Storage: IndexedDB (Dexie) – progress, code, notes, chats, key  │
│ ├─ Scheduler: ts-fsrs                                              │
│ └─ Tutor: @anthropic-ai/sdk, direct browser call, your API key ────┼──► api.anthropic.com
└────────────────────────────────────────────────────────────────────┘
Hosting: static files on Cloudflare Pages (free, deploys on git push). No server, no database, no login.
```

- **No backend at all.** The only network calls are loading the app and the optional AI requests.
- **Moving data between devices:**
  - **v1:** export/import a JSON file.
  - **Later:** one-tap sync to a **private GitHub Gist** using a token stored like the API key. It's last-write-wins per problem, and still needs no server.

**Repo layout:**
```
/app              React PWA
/app/src/harness  Python harness (serializers, ListNode/TreeNode, comparators, tracer) – shared with CI
/content          problems/*.yaml, patterns/*.md, seed-list.yaml
/scripts          build-content, verify-content (CI)
```

---

## 13. Roadmap

| Milestone | Scope |
|---|---|
| **M0: Skeleton** | Vite/React app, desktop layout + mobile tabs, CodeMirror, Pyodide worker, harness with ListNode/TreeNode/design problems, **5 sample problems end to end**, CI content verification, deploy to Cloudflare Pages. |
| **M1: Core loop** | Run/submit, tagged diagnostics, common mistakes, perf tests, hint ladder, guided walkthrough, pattern pages, local progress. First 30 problems (5 patterns). |
| **M2: Retention** | FSRS, the 30-minute daily session builder, review formats (recall, pattern ID, Parsons, spot the bug), heatmap, export/import. |
| **M3: Tutor** | API key settings, cost meter + caps, "explain my bug" with trace + verified counterexample, plan feedback, chat, ladder gating. |
| **M4: Full content** | All 150 problems, verified by CI, written in batches per pattern. |
| **M5: Polish** | PWA/offline, Gist sync, trace view, Feynman mode, interview mode, stats. |

Retention comes before the tutor on purpose. Daily use plus static diagnostics is already a useful app, and it lets us see where the static content falls short before spending on AI.

---

## 14. More ideas worth considering

**Learning effectiveness**
- **Pattern ID drills as a first-class mode.** Recognizing the pattern is most of the battle in interviews, and it's cheap to practice on a phone.
- **"Explain it back" (Feynman mode):** after solving, explain the solution in text or voice. The AI grades whether you understand it or just memorized it.
- **Variant generator:** after mastering a problem, the AI makes a twist on it ("now the array is not sorted", "return all pairs", "k-sum"). This tests transfer, not memory.
- **Mistake journal:** automatically collects your recurring bug types across problems (off-by-one, forgetting the empty input, mutating while iterating) and shows trends.
- **Interleaved practice sessions:** mixed-pattern sets where the pattern isn't revealed, so you can't lean on context.
- **Complexity coach:** estimates your complexity from runtime scaling and shows the curve against O(n), O(n log n) and O(n²).

**Motivation and habit**
- Daily goal and streak, with "freeze" days. No guilt mechanics.
- A **readiness score** per pattern and overall ("Interview readiness: 72%"), based on rung-0 solves and retention.
- **Countdown plans:** "Interview in 3 weeks" → the app builds a day-by-day plan that prioritizes your weak patterns.

**Interview simulation**
- Mock interview: 45 minutes, 2 unseen problems, AI interviewer, voice input optional, scored debrief.
- "Talk out loud" mode with speech-to-text. The AI comments on how clearly you communicated.

**Visualization**
- Animated per-pattern visualizers driven by your own trace: pointers moving on the array, the window expanding and shrinking, the recursion tree growing, BFS frontier on a grid.

**Quality of life**
- Export your notes and solutions to Markdown or GitHub.
- Show the LeetCode link and let you mark a problem "also solved on LeetCode".
- Company tags and frequency, if a legitimate data source is available.

---

## 15. Decisions log

| Topic | Decision |
|---|---|
| Language | Python only |
| Users | Single user (you); no accounts |
| Architecture | Simplest: static PWA, no backend, local storage, direct browser AI calls with your key |
| Hosting | Cloudflare Pages (free; works with private repos) |
| Daily budget | 30 minutes (§6.1) |
| Problem list | Own curated 150, tagged with the popular lists *(default, not yet confirmed)* |
| AI | On demand, opt-in, explained in depth in §10. **Open:** confirm default model (Opus 5.5) and daily cap ($1) |
