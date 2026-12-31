import { mkdirSync, writeFileSync } from 'node:fs'
import path from 'node:path'
import { chromium } from '../../demo-video/node_modules/playwright/index.mjs'

const ROOT = path.resolve(process.cwd())
const OUT = path.join(ROOT, 'work/presentation/site_audit')
mkdirSync(OUT, { recursive: true })
const BASE = 'http://localhost:3000'
const WIDTHS = [1920, 1366, 1024, 768, 640, 375]
const PUBLIC_PATHS = ['/', '/rooms', '/rooms/semeyny', '/services', '/contacts']
const ACCOUNT_PATHS = ['/account', '/account/bookings']
const ADMIN_PATHS = ['/admin', '/admin/rooms', '/admin/orders', '/admin/housekeeping']
const results = []

async function login(context, email, password) {
  const response = await context.request.post(`${BASE}/api/auth/login`, { data: { email, password } })
  if (!response.ok()) throw new Error(`Login ${email}: ${response.status()} ${await response.text()}`)
}

async function inspect(page, role, route, width) {
  await page.setViewportSize({ width, height: 900 })
  await page.goto(`${BASE}${route}`, { waitUntil: 'domcontentloaded' })
  await page.waitForLoadState('networkidle').catch(() => {})
  if (route === '/rooms/semeyny') {
    await page.locator('#check_in').fill('2027-01-20')
    await page.locator('#check_out').fill('2027-01-23')
    await page.waitForTimeout(300)
  }
  const metrics = await page.evaluate(() => {
    const viewportWidth = window.innerWidth
    const outside = []
    for (const el of document.querySelectorAll('body *')) {
      const style = getComputedStyle(el)
      if (style.display === 'none' || style.visibility === 'hidden' || Number(style.opacity) === 0) continue
      const rect = el.getBoundingClientRect()
      if (!rect.width || !rect.height || rect.left >= -1 && rect.right <= viewportWidth + 1) continue
      outside.push({
        tag: el.tagName,
        id: el.id,
        class: typeof el.className === 'string' ? el.className : '',
        left: Math.round(rect.left),
        right: Math.round(rect.right),
        width: Math.round(rect.width),
        text: (el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 80),
      })
      if (outside.length >= 20) break
    }
    const row = document.querySelector('.booking__row')
    const form = document.querySelector('.booking')
    const dates = row ? [...row.querySelectorAll('.field')].map((field) => {
      const input = field.querySelector('input')
      const fr = field.getBoundingClientRect()
      const ir = input.getBoundingClientRect()
      return {
        id: input.id,
        fieldLeft: Math.round(fr.left), fieldRight: Math.round(fr.right),
        inputLeft: Math.round(ir.left), inputRight: Math.round(ir.right),
        fits: ir.left >= fr.left - 1 && ir.right <= fr.right + 1,
      }
    }) : []
    return {
      viewportWidth,
      scrollWidth: document.documentElement.scrollWidth,
      outside,
      dates,
      rowRight: row ? Math.round(row.getBoundingClientRect().right) : null,
      formRight: form ? Math.round(form.getBoundingClientRect().right) : null,
    }
  })
  const item = { role, route, width, ...metrics }
  results.push(item)
  if (route === '/rooms/semeyny' || route === '/admin' || route === '/account/bookings') {
    const name = `${role}_${route.replaceAll('/', '_').replace(/^_/, '') || 'home'}_${width}.png`
    await page.screenshot({ path: path.join(OUT, name), fullPage: false })
  }
}

const browser = await chromium.launch({ headless: true, args: ['--hide-scrollbars'] })
try {
  for (const role of ['guest', 'admin']) {
    const context = await browser.newContext({ viewport: { width: 1920, height: 900 }, locale: 'ru-RU', timezoneId: 'Europe/Moscow' })
    if (role === 'admin') await login(context, 'admin@kivana.ru', 'tidy copper lantern orbit')
    else await login(context, 'anna@demo.kivana.ru', 'silver harbor morning tea')
    const page = await context.newPage()
    const routes = role === 'admin' ? [...PUBLIC_PATHS, ...ACCOUNT_PATHS, ...ADMIN_PATHS] : [...PUBLIC_PATHS, ...ACCOUNT_PATHS]
    for (const route of routes) for (const width of WIDTHS) await inspect(page, role, route, width)
    await context.close()
  }
} finally {
  await browser.close()
}
writeFileSync(path.join(OUT, 'results.json'), JSON.stringify(results, null, 2), 'utf8')
const problems = results.filter((item) => item.scrollWidth > item.viewportWidth || item.outside.length || item.dates.some((date) => !date.fits))
writeFileSync(path.join(OUT, 'problems.json'), JSON.stringify(problems, null, 2), 'utf8')
console.log(JSON.stringify({ checks: results.length, problems: problems.length, details: problems }, null, 2))
