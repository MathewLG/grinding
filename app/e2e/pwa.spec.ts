import { expect, test } from "@playwright/test";

test.use({ serviceWorkers: "allow" });

test("installable: manifest and icons are served", async ({ request }) => {
  const m = await (await request.get("/manifest.webmanifest")).json();
  expect(m.display).toBe("standalone");
  for (const icon of m.icons) expect((await request.get(`/${icon.src}`)).ok()).toBeTruthy();
});

test("offline: after one visit the app opens without a network", async ({ page, context }) => {
  await page.goto("/#/today");
  await page.evaluate(async () => { await navigator.serviceWorker.ready; });
  await page.reload(); // now controlled by the service worker
  await expect.poll(() => page.evaluate(() => !!navigator.serviceWorker.controller)).toBe(true);
  await context.setOffline(true);
  await page.goto("/#/design");
  await expect(page.getByRole("link", { name: "Settings" })).toBeVisible();
  await expect(page.getByText(/URL shortener/).first()).toBeVisible();
  await context.setOffline(false);
});
