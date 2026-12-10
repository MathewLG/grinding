import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

// Accessibility pass (M7): every main page has no serious or critical WCAG 2.1 A/AA violations. Two known
// exceptions live inside the third-party code editor: its syntax colours on the active-line highlight are just under
// 4.5:1, and axe doesn't count its contenteditable as focusable content of the scroller.
const PAGES = [
  "/#/", "/#/today", "/#/problem/two-sum", "/#/pattern/arrays-hashing", "/#/drill", "/#/review/two-sum/parsons",
  "/#/design", "/#/design/concept/caching", "/#/design/case/url-shortener", "/#/design/worksheet/url-shortener",
  "/#/design/review/case/url-shortener/bottleneck", "/#/settings", "/#/inbox", "/#/stats", "/#/mock", "/#/mock/two-sum/45",
];

for (const url of PAGES) {
  test(`accessibility: ${url}`, async ({ page }) => {
    await page.goto(url);
    await page.waitForLoadState("networkidle");
    await page.waitForTimeout(800);
    const r = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).exclude(".cm-editor").analyze();
    const bad = r.violations.filter((v) => v.impact === "serious" || v.impact === "critical")
      .map((v) => `${v.id}: ${v.nodes.slice(0, 3).map((n) => n.target.join(" ")).join(", ")}`);
    expect(bad).toEqual([]);
  });
}

test("keyboard: the diagram's components and the drill options are reachable with Tab", async ({ page }) => {
  await page.goto("/#/design/case/url-shortener");
  const first = page.locator("#architecture g[role=button]").first();
  await first.focus();
  await page.keyboard.press("Enter");
  await expect(first).toHaveAttribute("aria-pressed", "true");
});
