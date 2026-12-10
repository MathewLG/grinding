import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import type { Page } from "@playwright/test";

export const root = join(dirname(fileURLToPath(import.meta.url)), "..", "..");

export const solution = (id: string) => readFileSync(join(root, "content", "problems", id, "solution.py"), "utf8");
export const mutant = (id: string, name: string) => readFileSync(join(root, "content", "problems", id, "mutants", `${name}.py`), "utf8");

export async function setCode(page: Page, code: string) {
  const editor = page.locator(".cm-content").first();
  await editor.click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.press("Delete");
  await page.keyboard.insertText(code);
}
