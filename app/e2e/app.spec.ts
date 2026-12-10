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
