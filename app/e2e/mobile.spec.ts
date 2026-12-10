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
