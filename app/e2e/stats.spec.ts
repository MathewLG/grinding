import { expect, test } from "@playwright/test";
import type { Attempt } from "../src/lib/db";
import { mistakeJournal, streak, totals, weekly } from "../src/lib/stats";
import { mutant, setCode } from "./helpers";

const DAY = 86_400_000;
const noon = new Date(2026, 11, 15, 12).getTime();
const at = (daysAgo: number, extra: Partial<Attempt> = {}): Attempt =>
  ({ problemId: "two-sum", at: noon - daysAgo * DAY, mode: "submit", status: "accepted", passed: 1, total: 1, rung: 0, ...extra });

test("stats: streak counts consecutive days ending today or yesterday", () => {
  expect(streak([at(0), at(1), at(2), at(4)], noon)).toBe(3);
  expect(streak([at(1), at(2)], noon)).toBe(2);
  expect(streak([at(3)], noon)).toBe(0);
});

test("stats: totals separate first-try unaided solves from later ones", () => {
  const t = totals([
    at(3, { problemId: "a", status: "wrong_answer" }), at(2, { problemId: "a" }),
    at(2, { problemId: "b" }), at(1, { problemId: "c", rung: 2 }),
    at(1, { mode: "review", status: "flashcard", grade: 3 }), at(1, { mode: "review", status: "flashcard", grade: 1 }),
  ]);
  expect(t).toMatchObject({ submits: 4, accepted: 3, solvedProblems: 3, firstTry: 1, reviews: 2, recalled: 1 });
});

test("stats: the mistake journal counts a tag once per problem per day", () => {
  const j = mistakeJournal([
    at(1, { status: "wrong_answer", failedTags: ["empty", "duplicates"] }),
    at(1, { status: "wrong_answer", failedTags: ["empty"] }),
    at(0, { status: "wrong_answer", failedTags: ["empty"] }),
    at(0, { problemId: "x", status: "wrong_answer", failedTags: ["negative"] }),
  ]);
  expect(j[0]).toEqual({ tag: "empty", count: 2, problems: ["two-sum"] });
  expect(j.map((x) => x.tag)).toEqual(["empty", "duplicates", "negative"]);
});

test("stats: weekly buckets add up", () => {
  const w = weekly([at(0), at(6), at(7), at(1, { mode: "review" })], 2, noon);
  expect(w.map((x) => x.coding + x.reviews)).toEqual([1, 3]);
});

test("stats page: a failed submit shows up in the mistake journal", async ({ page }) => {
  await page.goto("/#/problem/two-sum");
  await setCode(page, mutant("two-sum", "insert_before_check"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByText(/tests? failed|Wrong answer/i).first()).toBeVisible({ timeout: 60_000 });
  await page.goto("/#/stats");
  const journal = page.getByRole("region", { name: "Mistake journal" });
  await expect(journal).toContainText("Two Sum");
  await expect(page.getByRole("region", { name: "Summary" })).toContainText("1 day");
});
