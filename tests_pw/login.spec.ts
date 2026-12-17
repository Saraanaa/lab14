import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Self-healing: AI-ийн санал болгосон локатор — v2-д id алга болсон тул
// товчийн текст + submit төрлөөр хайна (итгэлцэл: текст DOM-д харагдана, төрөл нь form-д submit)
test(`self-healing локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  const healed = page.locator('button[type="submit"]', { hasText: 'Нэвтрэх' });
  await expect(healed).toBeVisible();
  await healed.click();
});

// Семантик локатор: id/class-аас хамаарахгүй, хэрэглэгчийн харж буй нэрээр
const SEMANTIC_DEMO = process.env.DEMO ?? 'demo-v1.html';
test(`семантик локатор — ${SEMANTIC_DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(SEMANTIC_DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
