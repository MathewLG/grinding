import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { mutant, root, setCode, solution } from "./helpers";

test("home lists the curriculum and progress", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Patterns" })).toBeVisible();
  await expect(page.getByText("Arrays & Hashing").first()).toBeVisible();
  await expect(page.getByText("NeetCode 150").first()).toBeVisible();
  await page.getByRole("link", { name: /Two Sum/ }).first().click();
  await expect(page.getByRole("heading", { name: "Two Sum" })).toBeVisible();
});

test("home opens only the current pattern and remembers what you expand", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("button", { name: /Arrays & Hashing/ })).toHaveAttribute("aria-expanded", "true");
  const trees = page.getByRole("button", { name: /Trees/ });
  await expect(trees).toHaveAttribute("aria-expanded", "false");
  await expect(page.getByRole("link", { name: /Invert Binary Tree/ })).toBeVisible(); // the "Next:" shortcut
  await trees.click();
  await expect(page.getByRole("link", { name: /Diameter of Binary Tree/ })).toBeVisible();
  await page.reload();
  await expect(page.getByRole("button", { name: /Trees/ })).toHaveAttribute("aria-expanded", "true");
  await page.getByRole("button", { name: "Collapse all" }).click();
  await expect(page.getByRole("link", { name: /Diameter of Binary Tree/ })).toHaveCount(0);
});

test("reference solution is accepted and the debrief appears", async ({ page }) => {
  await page.goto("/#/problem/two-sum");
  await setCode(page, solution("two-sum"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByRole("heading", { name: "Accepted" })).toBeVisible({ timeout: 60_000 });
  await expect(page.getByText(/Solved unaided/)).toBeVisible();
  // Solving unlocks the lesson and the visualization.
  await page.getByRole("tab", { name: "Lesson" }).click();
  await expect(page.getByRole("heading", { name: "Key insight" })).toBeVisible();
});

test("a known mistake is diagnosed with its explanation", async ({ page }) => {
  await page.goto("/#/problem/two-sum");
  await setCode(page, mutant("two-sum", "insert_before_check"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByRole("heading", { name: "Wrong answer" })).toBeVisible({ timeout: 60_000 });
  await expect(page.getByText("Likely cause")).toBeVisible();
  await expect(page.getByText(/with itself/).first()).toBeVisible();
});

test("runtime errors point at the user's line", async ({ page }) => {
  await page.goto("/#/problem/valid-parentheses");
  await setCode(page, mutant("valid-parentheses", "no_empty_check"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByRole("heading", { name: "Runtime error" })).toBeVisible({ timeout: 60_000 });
  await expect(page.getByText(/IndexError/).first()).toBeVisible();
  await expect(page.getByRole("button", { name: "line 7" }).first()).toBeVisible();
});

test("an infinite loop times out and Python recovers", async ({ page }) => {
  test.setTimeout(120_000);
  await page.goto("/#/problem/contains-duplicate");
  await setCode(page, "class Solution:\n    def containsDuplicate(self, nums):\n        while True:\n            pass\n");
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Time limit exceeded" })).toBeVisible({ timeout: 60_000 });
  await expect(page.getByText(/infinite loop/)).toBeVisible();
  await setCode(page, solution("contains-duplicate"));
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Accepted" })).toBeVisible({ timeout: 60_000 });
});

test("support ladder unlocks the visualizer, which steps through frames", async ({ page }) => {
  await page.goto("/#/problem/valid-parentheses");
  await page.getByRole("tab", { name: /Visualize/ }).click();
  await expect(page.getByText(/unlocks at rung 4/)).toBeVisible();
  await page.getByRole("button", { name: "Unlock (rung 4)" }).click();
  const narration = page.locator("[aria-live=polite]").first();
  await expect(narration).toContainText("1/");
  await page.getByRole("button", { name: "Next step" }).click();
  await expect(narration).toContainText("2/");
  await expect(page.getByText("stack", { exact: true }).first()).toBeVisible();
  // Custom input runs the viz script in Pyodide.
  await page.getByRole("radio", { name: "Your input…" }).click();
  await page.locator("input").first().fill('"{[]}"');
  await page.getByRole("button", { name: "Visualize" }).click();
  await expect(narration).toContainText("1/8", { timeout: 60_000 });
  await page.keyboard.press("End");
  await expect(narration).toContainText("8/8");
  await expect(narration).toContainText("Valid");
});

test("code is saved locally across reloads", async ({ page }) => {
  await page.goto("/#/problem/valid-anagram");
  await setCode(page, "# my work in progress\n");
  await page.waitForTimeout(800);
  await page.reload();
  await expect(page.locator(".cm-content")).toContainText("my work in progress");
});

test("after a failure, the smallest failing input is shown and can be reused", async ({ page }) => {
  await page.goto("/#/problem/two-sum");
  await setCode(page, mutant("two-sum", "insert_before_check"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByText("Smallest failing input found")).toBeVisible({ timeout: 60_000 });
  await page.getByRole("button", { name: "Add as custom input" }).click();
  await expect(page.getByRole("button", { name: "Custom input", exact: true })).toHaveAttribute("aria-pressed", "true");
});

test("visualize your own failing run and jump to where it diverges", async ({ page }) => {
  await page.goto("/#/problem/two-sum");
  await setCode(page, mutant("two-sum", "insert_before_check"));
  await page.getByRole("button", { name: "Submit" }).click();
  await page.getByRole("button", { name: "Visualize your run" }).click({ timeout: 60_000 });
  const run = page.getByRole("region", { name: "Your run, step by step" });
  const note = run.getByRole("note", { name: "First difference from the reference" });
  await expect(note).toContainText("Your code returned [0, 0] here, but the reference wasn't done");
  await note.getByRole("button", { name: /Jump to step/ }).click();
  await expect(note).toContainText("This step");
  await expect(run.locator("[aria-live=polite]")).toContainText("twoSum returns [0, 0].");
});

test("class-design problems run operation sequences and diagnose mistakes", async ({ page }) => {
  await page.goto("/#/problem/min-stack");
  await expect(page.locator(".cm-content").first()).toContainText("class MinStack");
  await setCode(page, mutant("min-stack", "single_min"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByRole("heading", { name: "Wrong answer" })).toBeVisible({ timeout: 60_000 });
  await expect(page.getByText(/single min variable/).first()).toBeVisible();
  await setCode(page, solution("min-stack"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByRole("heading", { name: "Accepted" })).toBeVisible({ timeout: 60_000 });
});

test("a linear scan on a binary-search problem is caught by the read counter", async ({ page }) => {
  test.setTimeout(90_000);
  await page.goto("/#/problem/binary-search");
  await setCode(page, readFileSync(join(root, "content", "problems", "binary-search", "brute.py"), "utf8"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByRole("heading", { name: "Time limit exceeded" })).toBeVisible({ timeout: 60_000 });
  await expect(page.getByText(/reads too much of the input/)).toBeVisible();
});

test("a quadratic solution times out and shows its growth curve", async ({ page }) => {
  test.setTimeout(90_000);
  await page.goto("/#/problem/two-sum");
  await setCode(page, readFileSync(join(root, "content", "problems", "two-sum", "brute.py"), "utf8"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByRole("heading", { name: "Time limit exceeded" })).toBeVisible({ timeout: 60_000 });
  await expect(page.getByText(/about quadratic/).first()).toBeVisible();
  await expect(page.getByRole("img", { name: /Running time against input size/ })).toBeVisible();
});

test("pipeline problems check that encode returns a string and round-trip the input", async ({ page }) => {
  await page.goto("/#/problem/encode-and-decode-strings");
  await expect(page.locator(".cm-content").first()).toContainText("class Codec");
  await setCode(page, "class Codec:\n    def encode(self, strs):\n        return strs\n\n    def decode(self, s):\n        return s\n");
  await page.getByRole("button", { name: "Run" }).click();
  await expect(page.getByText(/must return a str/).first()).toBeVisible({ timeout: 60_000 });
  await setCode(page, solution("encode-and-decode-strings"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByRole("heading", { name: "Accepted" })).toBeVisible({ timeout: 60_000 });
});

test("without a sync server, settings say sync is off and progress stays local", async ({ page }) => {
  await page.goto("/#/settings");
  await expect(page.getByRole("heading", { name: "Account & sync" })).toBeVisible();
  await expect(page.getByText(/Sync is off: .*no sync server/)).toBeVisible();
  await expect(page.getByRole("button", { name: "Export progress" })).toBeVisible();
});

test("retention: a solve is scheduled, due reviews appear in today's session, questions reach the inbox", async ({ page }) => {
  test.setTimeout(120_000);
  await page.goto("/#/problem/contains-duplicate");
  await setCode(page, solution("contains-duplicate"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByRole("heading", { name: "Accepted" })).toBeVisible({ timeout: 60_000 });
  await expect(page.getByText("How did it go?")).toBeVisible();
  await page.getByRole("group", { name: "Self-rating" }).getByRole("button", { name: "Hard" }).click();
  await expect(page.getByRole("group", { name: "Self-rating" }).getByRole("button", { name: "Hard" })).toHaveAttribute("aria-pressed", "true");
  await expect(page.getByText(/Next review:/)).toBeVisible();

  // Ask a question from the debrief; it shows up in the inbox.
  await page.getByText("I still don't get…").first().click();
  await page.getByRole("textbox", { name: "Your question" }).fill("Why is a set enough here?");
  await page.getByRole("button", { name: "Save question" }).click();
  await expect(page.getByText("Saved to the inbox.")).toBeVisible();
  await page.goto("/#/inbox");
  await expect(page.getByText("Why is a set enough here?")).toBeVisible();
  await expect(page.getByRole("button", { name: /Export open questions/ })).toBeEnabled();

  // Make the card due (as if days had passed) and mastered: it becomes a warm-up review in a fast format.
  await page.evaluate(() => new Promise<void>((resolve, reject) => {
    const open = indexedDB.open("grinding");
    open.onsuccess = () => {
      const tx = open.result.transaction("progress", "readwrite");
      const store = tx.objectStore("progress");
      const get = store.get("contains-duplicate");
      get.onsuccess = () => { const p = get.result; p.card.due = Date.now() - 1000; p.status = "mastered"; store.put(p); };
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    };
  }));
  await page.goto("/#/today");
  await expect(page.getByRole("heading", { name: "Today's session" })).toBeVisible();
  const warm = page.getByRole("link", { name: /Contains Duplicate/ });
  await expect(warm).toBeVisible();
  await warm.click();
  await expect(page).toHaveURL(/#\/review\/contains-duplicate\//);
  // Whatever the format, revealing or answering leads to a save button.
  const url = page.url();
  if (url.endsWith("/parsons")) {
    await page.getByRole("button", { name: "Check" }).click();
    await page.getByRole("button", { name: "Show the answer" }).click();
  } else if (url.endsWith("/approach")) {
    await page.getByRole("button", { name: "Compare with the key points" }).click();
  } else if (url.endsWith("/complexity")) {
    for (const g of await page.locator("fieldset").all()) await g.getByRole("button").first().click();
  } else {
    await page.locator("button.font-mono, div.font-mono button").first().click();
    if (await page.getByRole("button", { name: "show the bug" }).isVisible()) await page.getByRole("button", { name: "show the bug" }).click();
  }
  await page.getByRole("button", { name: "Save and continue" }).click();
  await expect(page).toHaveURL(/#\/today/);
  await expect(page.getByRole("link", { name: /done: Contains Duplicate/ })).toBeVisible();
});

test("pattern ID drill asks for the pattern of a statement and explains the answer", async ({ page }) => {
  await page.goto("/#/drill/stack");
  await expect(page.getByText("Pattern ID")).toBeVisible();
  await page.locator("main div.flex-col.gap-2 > div > button").first().click();
  await expect(page.getByRole("button", { name: /Next →/ })).toBeVisible();
  await expect(page.getByText(/It was/)).toBeVisible();
});

test("predict mode stops before a step and checks the guess", async ({ page }) => {
  await page.goto("/#/problem/two-sum");
  await page.getByRole("tab", { name: /Visualize/ }).click();
  await page.getByRole("button", { name: /Unlock/ }).click();
  await page.getByRole("radio", { name: "predict" }).click();
  const card = page.getByRole("group", { name: "Predict the next step" });
  for (let i = 0; i < 6 && !(await card.count()); i++) await page.getByRole("button", { name: "Next step" }).click();
  await expect(card).toContainText("Where does i go next?");
  await expect(page.getByRole("button", { name: "Next step" })).toBeDisabled();
  await page.getByRole("button", { name: "nums[1]" }).click();
  await expect(card).toContainText("Right");
  await expect(page.getByText("Predictions 1/1")).toBeVisible();
  await page.getByRole("button", { name: "Next step" }).click();
  await expect(card).toHaveCount(0);
});

test("compare mode races the brute force against the optimal", async ({ page }) => {
  test.setTimeout(90_000);
  await page.goto("/#/problem/two-sum");
  await page.getByRole("tab", { name: /Visualize/ }).click();
  await page.getByRole("button", { name: /Unlock/ }).click();
  await page.getByRole("radio", { name: "compare" }).click();
  const panel = page.getByRole("region", { name: "Compare brute force and optimal" });
  await expect(panel).toContainText("O(n²)");
  await panel.getByRole("button", { name: "Race them" }).click();
  await expect(panel.getByRole("table")).toBeVisible({ timeout: 60_000 });
  await expect(panel.getByRole("img", { name: /Brute force grows like n to the/ })).toBeVisible();
});

test("visual recall: predict the second half of a run, then grade it", async ({ page }) => {
  await page.goto("/#/review/binary-search/visual");
  await expect(page.getByText("Visual recall")).toBeVisible();
  const card = page.getByRole("group", { name: "Predict the next step" });
  const save = page.getByRole("button", { name: "Save and continue" });
  for (let i = 0; i < 40 && !(await save.count()); i++) {
    if (await card.count()) {
      const choices = card.getByRole("button");
      if (await choices.count()) await choices.first().click();
      else await page.locator("[role=button][aria-label^='nums[']").first().click();
    }
    const next = page.getByRole("button", { name: "Next step" });
    if (await next.isEnabled()) await next.click();
  }
  await expect(page.getByText(/predictions right/)).toBeVisible();
  await save.click();
  await expect(page).toHaveURL(/#\/today/);
});

test("system design: a case study with estimates, staged diagram, flows and failures", async ({ page }) => {
  await page.goto("/#/");
  await page.getByRole("tab", { name: "System design" }).click();
  await page.getByRole("link", { name: /^URL shortener starter/ }).click();
  await expect(page.getByRole("heading", { name: "URL shortener" })).toBeVisible();
  // Estimation: outputs follow the inputs.
  const est = page.getByRole("table", { name: "Estimates" });
  await expect(est.getByRole("row", { name: /Redirect servers at peak/ })).toContainText("24");
  await page.getByRole("spinbutton", { name: "Redirects one server can handle per second" }).fill("20000");
  await expect(est.getByRole("row", { name: /Redirect servers at peak/ })).toContainText("12");
  // Architecture stages show what broke.
  const arch = page.locator("#architecture");
  await arch.getByRole("button", { name: "Next step" }).click();
  await expect(arch.getByRole("note", { name: "What broke" })).toContainText("same random code");
  await arch.getByRole("button", { name: /ID generator/ }).click();
  await expect(arch.getByRole("region", { name: "About ID generator" })).toContainText("unique IDs");
  // A request flow accumulates latency.
  const flows = page.locator("#request-flows");
  await flows.getByRole("radio", { name: "Redirect (cache hit)" }).click();
  await flows.getByRole("button", { name: "Next step" }).click();
  await expect(flows.getByLabel("Latency so far")).toHaveText("21 ms so far");
  // Failure injection.
  const fail = page.locator("#failures");
  await fail.getByRole("button", { name: "Next step" }).click();
  await expect(fail.getByRole("button", { name: "Cache, down" })).toBeVisible();
  await expect(fail.locator("[aria-live=polite]")).toContainText("Every redirect now reads the database");
  // Concept pages link back.
  await page.getByRole("link", { name: "Caching" }).click();
  await expect(page.getByRole("heading", { name: "Caching", level: 1 })).toBeVisible();
  await expect(page.getByRole("link", { name: "URL shortener" })).toBeVisible();
});

test("system design: concept simulations respond to their controls", async ({ page }) => {
  await page.goto("/#/design/concept/consistent-hashing");
  const sim = page.getByRole("region", { name: "Simulation: consistent hashing" });
  await sim.getByRole("button", { name: "Add a node" }).click();
  await expect(sim.locator("[aria-live=polite]")).toContainText(/moved \d+% of the keys on the ring; hash mod N would have moved \d+%/);
  await page.goto("/#/design/concept/rate-limiting");
  const rl = page.getByRole("region", { name: "Simulation: rate limiters" });
  await rl.getByRole("radio", { name: "fixed window" }).click();
  await rl.getByRole("radio", { name: "boundary" }).click();
  await expect(rl.locator("[aria-live=polite]")).toContainText("twice the limit");
  await page.goto("/#/design/concept/consistency");
  const cap = page.getByRole("region", { name: "Simulation: CAP during a partition" });
  await cap.getByRole("radio", { name: "AP" }).click();
  await expect(cap.locator("[aria-live=polite]")).toContainText("a stale 0");
  await page.goto("/#/design/concept/geospatial");
  const geo = page.getByRole("region", { name: "Simulation: geospatial indexing" });
  await geo.getByRole("radio", { name: "quadtree" }).click();
  await expect(geo.locator("[aria-live=polite]")).toContainText("none holding more than 8");
});

test("system design: study a concept, schedule it, and review it from today's session", async ({ page }) => {
  await page.clock.setFixedTime(new Date(2026, 11, 15, 10)); // a Tuesday: a system design day
  await page.goto("/#/today");
  await expect(page.getByText("system design day")).toBeVisible();
  await expect(page.getByRole("button", { name: "Start →" })).toBeVisible();
  await page.goto("/#/design/concept/caching");
  const finish = page.getByRole("region", { name: "Finish studying" });
  await expect(finish).toContainText("Answer the check");
  for (const q of await page.locator("fieldset").all()) await q.getByRole("button").first().click();
  await finish.getByRole("group", { name: "Grade this study session" }).getByRole("button", { name: "Good" }).click();
  await expect(finish).toContainText(/Next review in \d+ days/);

  // As if days had passed: the concept comes back as a warm-up drill.
  await page.evaluate(() => new Promise<void>((resolve, reject) => {
    const open = indexedDB.open("grinding");
    open.onsuccess = () => {
      const tx = open.result.transaction(["progress", "attempts"], "readwrite");
      tx.objectStore("attempts").clear(); // the study session happened on an earlier day
      const store = tx.objectStore("progress");
      const get = store.get("sd:concept:caching");
      get.onsuccess = () => { const p = get.result; p.card.due = Date.now() - 1000; store.put(p); };
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    };
  }));
  await page.goto("/#/today");
  await page.getByRole("link", { name: /to do: Caching/ }).click();
  await expect(page).toHaveURL(/#\/design\/review\/concept\/caching\/flashcard/);
  await page.getByRole("button", { name: "Show the answer" }).click();
  await page.getByRole("group", { name: "How well did you know it?" }).getByRole("button", { name: "Good" }).click();
  await expect(page).toHaveURL(/#\/today/);
  await expect(page.getByRole("link", { name: /done: Caching/ })).toBeVisible();
});

test("system design practice mixes drills, including estimates checked against the worked chain", async ({ page }) => {
  await page.goto("/#/design/review/case/url-shortener/estimate");
  const input = page.getByRole("textbox");
  await input.fill("lots");
  await page.getByRole("button", { name: "Check" }).click();
  await expect(page.getByText(/Try a number like/)).toBeVisible();
  await input.fill("1e5");
  await page.getByRole("button", { name: "Check" }).click();
  await expect(page.getByText(/The worked answer is/)).toBeVisible();
  await expect(page.getByRole("button", { name: "Save and continue" })).toBeVisible();
  await page.goto("/#/design/practice");
  await expect(page.getByRole("heading", { name: "System design practice" })).toBeVisible();
  await page.getByRole("button", { name: "Skip" }).click();
  await expect(page.getByText("0 / 0 good")).toBeVisible();
});

test("system design worksheet: answer, sketch, compare with the reference and grade with the rubric", async ({ page }) => {
  await page.goto("/#/design/case/url-shortener");
  await page.getByRole("link", { name: /Design it yourself/ }).click();
  await expect(page.getByRole("heading", { name: "Design worksheet: URL shortener" })).toBeVisible();
  await page.getByRole("textbox", { name: "1. Requirements" }).fill("Shorten links, redirect fast, reads >> writes");
  const palette = page.getByRole("group", { name: "Components to add" });
  await palette.getByRole("button", { name: "Load balancer" }).click();
  await page.getByRole("button", { name: "Empty cell, column 1, row 1" }).click();
  await palette.getByRole("button", { name: "Service", exact: true }).click();
  await page.getByRole("button", { name: "Empty cell, column 2, row 1" }).click();
  await page.getByRole("group", { name: "Your diagram" }).getByRole("button", { name: /Load balancer/ }).click();
  await page.getByRole("group", { name: "Your diagram" }).getByRole("button", { name: /Service/ }).click();
  await expect(page.getByRole("group", { name: "Your diagram" }).locator("line")).toHaveCount(1);
  // Saved as you type: survives a reload.
  await page.waitForTimeout(600);
  await page.reload();
  await expect(page.getByRole("textbox", { name: "1. Requirements" })).toHaveValue(/reads >> writes/);
  await page.getByRole("button", { name: "Compare with the reference" }).click();
  await expect(page.getByRole("region", { name: "Reference: 2. Estimates" })).toContainText("Redirect servers at peak");
  await expect(page.getByRole("region", { name: "Reference: 5. High-level design" })).toContainText(/Only in the reference:.*Cache/);
  const rubric = page.getByRole("region", { name: "Rubric" });
  await rubric.getByRole("checkbox").first().check();
  await rubric.getByRole("group", { name: "Grade this attempt" }).getByRole("button", { name: "Hard" }).click();
  await expect(rubric).toContainText("Saved as Hard");
  await page.goto("/#/design");
  await expect(page.getByRole("link", { name: /URL shortener\s*mastery \d of 5 · rubric 14%/ })).toBeVisible();
});

test("system design mock interview reveals questions over time and model answers at the end", async ({ page }) => {
  await page.goto("/#/design/mock/rate-limiter");
  await page.getByRole("button", { name: "Start the interview" }).click();
  await page.getByRole("textbox", { name: "Your answer to question 1" }).fill("Token bucket per API key in a shared store.");
  while (await page.getByRole("button", { name: "Next question now" }).isVisible()) await page.getByRole("button", { name: "Next question now" }).click();
  await expect(page.getByText("failure").first()).toBeVisible();
  await page.getByRole("button", { name: "Finish and compare" }).click();
  await expect(page.getByText("Model answer").first()).toBeVisible();
  await expect(page.getByRole("region", { name: "Rubric" })).toBeVisible();
});

test("system design drills: what happens if, and match the concept", async ({ page }) => {
  await page.goto("/#/design/review/case/url-shortener/what-if");
  await expect(page.getByText(/What happens if… .*\?/)).toBeVisible();
  await page.locator("main button.w-full").first().click();
  await expect(page.getByRole("button", { name: "Save and continue" })).toBeVisible();
  await page.goto("/#/design/review/concept/caching/match");
  for (let i = 1; i <= 4; i++) await page.getByRole("combobox", { name: `Concept for description ${i}` }).selectOption({ index: i });
  await page.getByRole("button", { name: "Check" }).click();
  await expect(page.getByText(/wrong \(red\)|All matched/)).toBeVisible();
});

test("system design drill: spot the bottleneck", async ({ page }) => {
  await page.goto("/#/design/review/case/url-shortener/bottleneck");
  await expect(page.getByText("Which component saturates first?")).toBeVisible();
  const list = page.getByRole("list", { name: "Components and their capacity" });
  await expect(list).toContainText("capacity 8,000 req/s");
  await list.getByRole("button", { name: /Load balancer/ }).click();
  await expect(page.getByText("Not this one.")).toBeVisible();
  await expect(list).toContainText("12,000 / 8,000 req/s = 150%");
  await expect(page.getByText(/Fix:/)).toBeVisible();
});

test("coding mock interview: timed attempt, follow-ups, debrief and grade", async ({ page }) => {
  await page.goto("/#/mock");
  await expect(page.getByRole("heading", { name: "Mock interview" })).toBeVisible();
  await page.goto("/#/mock/two-sum/25");
  await expect(page.getByRole("timer", { name: "Time left" })).toHaveText(/^2[45]:\d\d$/);
  await expect(page.getByText("Hints")).toHaveCount(0);
  await page.getByRole("textbox", { name: "Your plan" }).fill("Hash map of value to index, one pass. O(n) time, O(n) space.");
  await setCode(page, solution("two-sum"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByRole("heading", { name: "Accepted" })).toBeVisible({ timeout: 60_000 });
  await page.getByRole("button", { name: "Continue to follow-ups →" }).click();
  await expect(page.getByText("The interviewer asks (1 of")).toBeVisible();
  await page.getByRole("textbox", { name: "Your answer" }).fill("Two pointers from both ends.");
  for (let i = 0; i < 10; i++) {
    const finish = page.getByRole("button", { name: "Finish and see the debrief" });
    if (await finish.isVisible()) { await finish.click(); break; }
    await page.getByRole("button", { name: "Next question" }).click();
  }
  await expect(page.getByRole("region", { name: "Summary" })).toContainText("Accepted");
  await expect(page.getByText("Two pointers from both ends.")).toBeVisible();
  const kp = page.getByRole("region", { name: "Key points" });
  for (const box of await kp.getByRole("checkbox").all()) await box.check();
  await kp.getByRole("button", { name: "Easy" }).click();
  await expect(kp).toContainText("Saved as Easy");
});

test("extended practice is listed per pattern and opens once most of the core is solved", async ({ page }) => {
  await page.goto("/#/pattern/arrays-hashing");
  await expect(page.getByText(/Extended practice · solve \d+ more to unlock/)).toBeVisible();
  await expect(page.getByRole("link", { name: /Majority Element/ })).toHaveCount(0);
  // Mark the core problems solved, as sync or a backup import would.
  await page.evaluate(async () => {
    const req = indexedDB.open("grinding");
    const db: IDBDatabase = await new Promise((ok) => { req.onsuccess = () => ok(req.result); });
    const tx = db.transaction("progress", "readwrite");
    for (const id of ["contains-duplicate", "valid-anagram", "two-sum", "group-anagrams", "top-k-frequent-elements", "encode-and-decode-strings"])
      tx.objectStore("progress").put({ id, status: "solved", rung: 0, attempts: 1, solvedCount: 1, unaidedSolves: 1, updatedAt: Date.now() });
    await new Promise((ok) => { tx.oncomplete = ok; });
  });
  await page.reload();
  await expect(page.getByText("Extended practice", { exact: true })).toBeVisible();
  await page.getByRole("link", { name: /Majority Element/ }).click();
  await expect(page.getByRole("heading", { name: "Majority Element" })).toBeVisible();
});

test("command palette: Ctrl+K finds problems, concepts and pages", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Patterns" })).toBeVisible();
  await page.keyboard.press("Control+k");
  const box = page.getByRole("combobox", { name: "Search" });
  await expect(box).toBeFocused();
  await box.fill("two sum");
  await expect(page.getByRole("option").first()).toContainText("Two Sum");
  await box.press("Enter");
  await expect(page.getByRole("heading", { name: "Two Sum" })).toBeVisible();
  await page.getByRole("button", { name: /^Search/ }).click();
  await box.fill("consistent hashing");
  await expect(page.getByRole("option", { name: /Concept.*Consistent hashing/i })).toBeVisible();
  await box.fill("stats");
  await box.press("Enter");
  await expect(page).toHaveURL(/#\/stats/);
  await page.keyboard.press("Control+k");
  await box.press("Escape");
  await expect(box).toHaveCount(0);
});

test("Ctrl+H opens the hints and climbs one rung", async ({ page }) => {
  await page.goto("/#/problem/two-sum");
  await expect(page.getByRole("heading", { name: "Two Sum" })).toBeVisible();
  await page.keyboard.press("Control+h");
  await expect(page.getByRole("heading", { name: "Nudge" })).toBeVisible();
});

test("study plan: coding-only week and an interview date reshape today's session", async ({ page }) => {
  await page.clock.setFixedTime(new Date(2026, 11, 15, 10)); // a Tuesday: a design day by default
  await page.goto("/#/settings");
  await expect(page.getByRole("button", { name: "Tue Design" })).toBeVisible();
  await page.getByRole("button", { name: "Coding only" }).click();
  await expect(page.getByRole("button", { name: "Tue Coding" })).toBeVisible();
  await page.getByLabel("Interview date").fill("2026-12-29");
  await expect(page.getByRole("status")).toContainText("14 days to go (12 coding days)");
  await expect(page.getByRole("status")).toContainText("Blind 75");
  await page.goto("/#/today");
  await expect(page.getByText("coding day", { exact: true })).toBeVisible();
  await expect(page.getByText("Interview in 14 days.")).toBeVisible();
  await expect(page.getByText(/Next Blind 75 problem/)).toBeVisible();
  await page.goto("/#/settings");
  await page.getByRole("button", { name: "Tue Coding" }).click();
  await expect(page.getByRole("button", { name: "Tue Design" })).toBeVisible();
});

test("stuck nudge: the same failing test kind three times offers the next hint", async ({ page }) => {
  test.setTimeout(150_000);
  await page.goto("/#/problem/two-sum");
  await setCode(page, mutant("two-sum", "insert_before_check"));
  for (let i = 0; i < 3; i++) {
    await page.getByRole("button", { name: "Submit" }).click();
    await expect(page.getByRole("heading", { name: "Wrong answer" })).toBeVisible({ timeout: 60_000 });
  }
  await expect(page.getByText("The same kind of test keeps failing. Want a nudge?")).toBeVisible();
  await page.getByRole("button", { name: "Show the next hint" }).click();
  await expect(page.getByRole("heading", { name: "Nudge" })).toBeVisible();
  await expect(page.getByText("Want a nudge?")).toHaveCount(0);
});

test("stuck nudge: idle minutes trigger it, and it can be turned off", async ({ page }) => {
  await page.clock.install();
  await page.goto("/#/problem/two-sum");
  await expect(page.getByRole("heading", { name: "Two Sum" })).toBeVisible();
  await page.clock.runFor(7 * 60_000);
  await expect(page.getByText("No changes for 6 minutes. Want a nudge?")).toBeVisible();
  await page.getByRole("button", { name: "Not now" }).click();
  await expect(page.getByText("Want a nudge?")).toHaveCount(0);
  await page.goto("/#/settings");
  await page.getByRole("checkbox", { name: /Offer a hint/ }).uncheck();
  await page.goto("/#/problem/two-sum");
  await page.reload();
  await page.clock.runFor(7 * 60_000);
  await expect(page.getByText("Want a nudge?")).toHaveCount(0);
});

test("mixed practice: five hidden-pattern problems from different patterns, then the reveal", async ({ page }) => {
  await page.goto("/#/mixed");
  for (let i = 1; i <= 5; i++) {
    await expect(page.getByRole("heading", { name: `Problem ${i} of 5` })).toBeVisible();
    await page.locator("main button.w-full").first().click();
    await page.getByLabel(/How would you solve it/).fill("hash map");
    await page.getByRole("button", { name: "Compare with the key points" }).click();
    await page.getByRole("button", { name: /Save and (next|finish)/ }).click();
  }
  await expect(page.getByRole("heading", { name: "Mixed practice: done" })).toBeVisible();
  await expect(page.locator("main li")).toHaveCount(5);
  const patternsShown = await page.locator("main li span", { hasText: /^· / }).allTextContents();
  expect(new Set(patternsShown).size).toBe(5);
});

test("readiness: an unaided solve raises it on Home and Stats", async ({ page }) => {
  await page.goto("/#/stats");
  await expect(page.getByRole("region", { name: "Readiness" })).toContainText("0%");
  await page.evaluate(async () => {
    const req = indexedDB.open("grinding");
    const db: IDBDatabase = await new Promise((ok) => { req.onsuccess = () => ok(req.result); });
    const tx = db.transaction("progress", "readwrite");
    for (const id of ["contains-duplicate", "valid-anagram", "two-sum"])
      tx.objectStore("progress").put({ id, status: "solved", rung: 0, attempts: 1, solvedCount: 1, unaidedSolves: 1, updatedAt: Date.now() });
    await new Promise((ok) => { tx.oncomplete = ok; });
  });
  await page.reload();
  await expect(page.getByRole("region", { name: "Readiness" })).toContainText("2%"); // 3 of 150
  await expect(page.getByRole("region", { name: "Readiness" })).toContainText("4%"); // 3 of 75
  await page.goto("/");
  await expect(page.getByText("Readiness")).toBeVisible();
});

test("welcome card: shown before you start, hidden for good, back from Settings", async ({ page }) => {
  await page.goto("/");
  const card = page.getByRole("region", { name: "Welcome to Grinding" });
  await expect(card).toBeVisible();
  await card.getByRole("button", { name: "Got it, hide this" }).click();
  await expect(card).toHaveCount(0);
  await page.reload();
  await expect(page.getByRole("heading", { name: "Patterns" })).toBeVisible();
  await expect(card).toHaveCount(0);
  await page.goto("/#/settings");
  await page.getByRole("button", { name: "Show it again" }).click();
  await expect(card).toBeVisible();
});

test("problem page: focus mode, interview timer, Vim keys and the wide visualization", async ({ page }) => {
  await page.goto("/#/problem/two-sum");
  await expect(page.getByRole("heading", { name: "Two Sum" })).toBeVisible();
  // Focus mode hides the tabs and keeps the statement.
  await page.getByRole("button", { name: "Focus" }).click();
  await expect(page.getByRole("tab", { name: "Hints" })).toHaveCount(0);
  await expect(page.getByText("Example 1")).toBeVisible();
  await page.getByRole("button", { name: "Exit focus" }).click();
  await expect(page.getByRole("tab", { name: "Hints" })).toBeVisible();
  // Timer.
  await page.getByRole("group", { name: "Interview timer" }).getByRole("button", { name: "25m" }).click();
  await expect(page.getByRole("timer")).toContainText("/ 25:00");
  await page.getByRole("button", { name: "Stop timer" }).click();
  await expect(page.getByRole("timer")).toHaveCount(0);
  // Vim: in normal mode, "dd" deletes a line instead of typing.
  await page.getByRole("button", { name: "Vim" }).click();
  await expect(page.locator(".cm-vimMode, .cm-fat-cursor").first()).toBeAttached();
  const before = await page.locator(".cm-line").count();
  await page.locator(".cm-content").first().click();
  await page.keyboard.press("Escape");
  await page.keyboard.type("dd");
  await expect(page.locator(".cm-line")).toHaveCount(before - 1);
  await page.getByRole("button", { name: "Vim" }).click();
  // Wide visualization (unlocked by study mode).
  await page.getByRole("tab", { name: /Visualize/ }).click();
  await page.getByRole("button", { name: "Study mode: open everything" }).click();
  await page.getByRole("button", { name: "Wide view ⤢" }).click();
  await expect(page.getByRole("dialog", { name: "Wide visualization" })).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("dialog", { name: "Wide visualization" })).toHaveCount(0);
});

test("cheat sheet: key points of solved problems, Markdown download and a solutions zip", async ({ page }) => {
  await page.goto("/#/cheatsheet");
  await expect(page.getByText(/Nothing here yet/)).toBeVisible();
  await page.evaluate(async () => {
    const req = indexedDB.open("grinding");
    const db: IDBDatabase = await new Promise((ok) => { req.onsuccess = () => ok(req.result); });
    const tx = db.transaction(["progress", "code"], "readwrite");
    tx.objectStore("progress").put({ id: "two-sum", status: "solved", rung: 0, attempts: 1, solvedCount: 1, unaidedSolves: 1, updatedAt: Date.now() });
    tx.objectStore("code").put({ id: "two-sum", code: "class Solution:\n    def twoSum(self, nums, target):\n        return [0, 1]\n", updatedAt: Date.now() });
    await new Promise((ok) => { tx.oncomplete = ok; });
  });
  await page.reload();
  const sheet = page.locator("article.cheatsheet");
  await expect(sheet.getByRole("heading", { name: "Arrays & Hashing" })).toBeVisible();
  await expect(sheet.getByRole("heading", { name: /^Two Sum/ })).toBeVisible();
  await expect(sheet.getByRole("heading", { name: "Two Pointers" })).toHaveCount(0);
  const [md] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Download Markdown" }).click()]);
  expect(md.suggestedFilename()).toMatch(/^grinding-cheat-sheet-.*\.md$/);
  const [z] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: /Export my solutions/ }).click()]);
  const bytes = readFileSync(await z.path());
  expect(bytes.readUInt32LE(0)).toBe(0x04034b50);
  expect(bytes.toString("latin1")).toContain("grinding-solutions/arrays-hashing/two-sum.py");
  await expect(page.getByText("Exported 1 solutions.", { exact: false })).toBeVisible();
});

test("language: Spanish interface from Settings, problem content stays in English", async ({ page }) => {
  await page.goto("/#/settings");
  await page.getByRole("button", { name: "Español" }).click();
  await expect(page.getByRole("heading", { name: "Ajustes" })).toBeVisible();
  await page.goto("/#/problem/two-sum");
  await expect(page.getByRole("button", { name: "Ejecutar" })).toBeVisible();
  await expect(page.getByText("Exactly one valid pair exists", { exact: false })).toBeVisible();
  await page.evaluate(() => localStorage.setItem("lang", "en"));
});
