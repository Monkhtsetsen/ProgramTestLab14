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

// Self-healing: #loginBtn алга болсны дараа AI-ийн санал болгосон локатор (prompts/ajil3.md)
test(`AI-ийн зассан локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  const button = page.locator('button[type="submit"]');
  await expect(button).toHaveText('Нэвтрэх');   // өөр товч руу «эдгэрсэн» бол энд унана
  await button.click();
});

test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
