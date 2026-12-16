import { chromium } from 'playwright';
import fs from 'node:fs';

const root = 'C:/Users/Kirill/Desktop/web-hotel';
const out = `${root}/report/assets/screens/24_admin_client_detail.png`;
const textOut = `${root}/report/build/screens_text/24_admin_client_detail.txt`;
const browser = await chromium.launch({ channel: 'msedge', args: ['--lang=ru-RU'] });
const context = await browser.newContext({
  viewport: { width: 1366, height: 768 },
  locale: 'ru-RU',
  timezoneId: 'Europe/Moscow',
});
context.setDefaultTimeout(60000);
const page = await context.newPage();
await page.goto('http://127.0.0.1:3000/admin/clients/1');
await page.waitForLoadState('networkidle');
await page.waitForFunction(() => Boolean(document.querySelector('#__nuxt')?.__vue_app__));
for (const text of ['Профиль и показатели', 'Статус и заметка', 'Брони клиента', 'Акции клиента', 'anna@demo.kivana.ru']) {
  await page.getByText(text).first().waitFor({ state: 'visible' });
}
if (await page.locator('.error__code').count()) throw new Error('Открылась страница ошибки Nuxt');
const rows = await page.locator('table.data-table tbody tr').count();
if (rows !== 3) throw new Error(`Ожидалось 3 строки таблиц, получено ${rows}`);
const overflow = await page.evaluate(() => [...document.querySelectorAll('.table-wrap')].some(e => e.scrollWidth > e.clientWidth + 1));
if (overflow) throw new Error('Таблица карточки клиента не помещается по ширине');
await page.mouse.move(0, 0);
await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }));
await page.screenshot({ path: out, fullPage: true });
fs.writeFileSync(textOut, `${page.url()}\n\n${await page.locator('body').innerText()}`, 'utf8');
console.log(`Снимок сохранён: ${out}; строк таблиц: ${rows}`);
await browser.close();
