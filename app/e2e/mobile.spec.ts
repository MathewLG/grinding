import { expect, test } from "@playwright/test";
import { setCode, solution } from "./helpers";

test("mobile: tabbed problem view, code, run and results", async ({ page }) => {
  await page.goto("/#/problem/valid-palindrome");
  const nav = page.getByRole("navigation", { name: "Problem sections" });
  await expect(nav).toBeVisible();
  await nav.getByRole("button", { name: "Code" }).click();
  await expect(page.getByLabel("Symbol keys")).toBeVisible();
  await setCode(page, solution("valid-palindrome"));
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Accepted" })).toBeVisible({ timeout: 60_000 });
});

test("mobile: nothing runs off the right edge", async ({ page }) => {
  const W = page.viewportSize()!.width;
  const fits = async () => expect(await page.evaluate(() => document.querySelector("#root > div")!.scrollWidth)).toBeLessThanOrEqual(W);
  await page.goto("/#/problem/two-sum");
  await page.getByRole("navigation", { name: "Problem sections" }).getByRole("button", { name: "Code" }).click();
  await expect(page.locator(".cm-content")).toBeVisible();
  for (const name of ["Run", "Submit", "More editor options"]) {
    const box = (await page.getByRole("button", { name, exact: true }).boundingBox())!;
    expect(box.x + box.width).toBeLessThanOrEqual(W);
  }
  const undo = (await page.getByRole("button", { name: "Undo" }).boundingBox())!;
  expect(undo.x + undo.width).toBeLessThanOrEqual(W);
  // Long lines wrap instead of hiding past the edge.
  const scroller = await page.locator(".cm-scroller").evaluate((el) => el.scrollWidth - el.clientWidth);
  expect(scroller).toBeLessThanOrEqual(1);
  await fits();
  await page.getByRole("button", { name: "More editor options" }).click();
  await page.getByRole("menuitemcheckbox", { name: "Custom input" }).click();
  await expect(page.getByText("Custom input, added to")).toBeVisible();
  for (const path of ["/", "/stats", "/settings", "/today", "/design/worksheet/url-shortener"]) {
    await page.goto("/#" + path);
    await page.waitForTimeout(500);
    expect(await page.evaluate(() => document.documentElement.scrollWidth), path).toBeLessThanOrEqual(W);
  }
});
