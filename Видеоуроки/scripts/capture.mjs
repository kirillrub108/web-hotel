import { chromium } from '../../demo-video/node_modules/playwright/index.mjs'
import { mkdir } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const out = path.join(root, 'screenshots')
await mkdir(out, { recursive: true })

const browser = await chromium.launch({ headless: true })
const base = 'http://localhost:3000'

async function shot(page, name, options = {}) {
  await page.waitForLoadState('networkidle')
  await page.evaluate(() => window.scrollTo(0, 0))
  await page.screenshot({
    path: path.join(out, `${name}.png`),
    fullPage: options.fullPage ?? false,
    animations: 'disabled',
  })
  console.log(name)
}

async function open(page, route) {
  await page.goto(base + route, { waitUntil: 'networkidle' })
}

const guest = await browser.newContext({ viewport: { width: 1440, height: 960 }, deviceScaleFactor: 1 })
const page = await guest.newPage()
await open(page, '/')
await shot(page, '01-home')
await open(page, '/rooms')
await shot(page, '02-rooms')
await page.selectOption('#capacity', '3')
await page.selectOption('#max_price', '10000')
await shot(page, '03-rooms-filtered')
await open(page, '/rooms/lyuks')
await shot(page, '04-room-guest')
await open(page, '/services')
await shot(page, '05-services')
await open(page, '/contacts')
await shot(page, '06-contacts')
await open(page, '/register')
await shot(page, '07-register')
await open(page, '/forgot-password')
await shot(page, '08-forgot-password')
await open(page, '/login')
await shot(page, '09-login')

await page.fill('#email', 'anna@demo.kivana.ru')
await page.fill('#password', 'silver harbor morning tea')
await Promise.all([page.waitForURL(base + '/account'), page.click('button[type="submit"]')])
await page.locator('h1', { hasText: 'Здравствуйте' }).waitFor()
await shot(page, '10-account')
await open(page, '/account/bookings')
await shot(page, '11-account-bookings')
await open(page, '/account')
await page.locator('a', { hasText: 'Подробнее о брони' }).click()
await page.waitForURL('**/account/bookings/*')
await shot(page, '12-booking-detail', { fullPage: true })
await open(page, '/rooms/semeyny')
await shot(page, '13-booking-form', { fullPage: true })
await open(page, '/account/profile')
await shot(page, '14-profile')

const admin = await browser.newContext({ viewport: { width: 1440, height: 960 }, deviceScaleFactor: 1 })
const ap = await admin.newPage()
await open(ap, '/admin')
await shot(ap, '15-admin-redirect')
await ap.fill('#email', 'admin@kivana.ru')
await ap.fill('#password', 'tidy copper lantern orbit')
await Promise.all([ap.waitForURL(base + '/admin'), ap.click('button[type="submit"]')])
await ap.locator('h1', { hasText: 'Заявки' }).waitFor()
await shot(ap, '16-admin-bookings')
await ap.locator('button', { hasText: /^Все$/ }).click()
await shot(ap, '17-admin-all-bookings')
await open(ap, '/admin/clients')
await shot(ap, '18-admin-clients')
await open(ap, '/admin/rooms')
await shot(ap, '19-admin-rooms')
await ap.locator('button', { hasText: 'Изменить' }).first().click()
await shot(ap, '20-room-dialog')
await ap.keyboard.press('Escape')
await open(ap, '/admin/promos')
await shot(ap, '21-admin-promos')
await ap.locator('button', { hasText: 'Новая акция' }).click()
await shot(ap, '22-promo-dialog')
await ap.keyboard.press('Escape')
await open(ap, '/admin/services')
await shot(ap, '23-admin-services')
await open(ap, '/admin/service-orders')
await shot(ap, '24-admin-service-orders')
await open(ap, '/admin/housekeeping')
await shot(ap, '25-admin-housekeeping', { fullPage: true })

await ap.setViewportSize({ width: 390, height: 844 })
await open(ap, '/admin/rooms')
await shot(ap, '26-mobile-admin', { fullPage: true })
await ap.setViewportSize({ width: 1440, height: 960 })

await page.goto('http://localhost:8000/docs', { waitUntil: 'networkidle' })
await shot(page, '27-swagger', { fullPage: false })
await page.goto('http://localhost:8000/api/rooms?capacity=4&max_price=13000', { waitUntil: 'networkidle' })
await shot(page, '28-api-json')

const mobile = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true })
const mp = await mobile.newPage()
await open(mp, '/')
await shot(mp, '29-mobile-home')
await mp.locator('button[aria-label="Открыть меню"]').click()
await shot(mp, '30-mobile-menu')
await open(mp, '/rooms')
await shot(mp, '31-mobile-rooms', { fullPage: true })
await open(mp, '/rooms/lyuks')
await shot(mp, '32-mobile-room')

await browser.close()
