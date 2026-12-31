import path from 'node:path'
import { pathToFileURL } from 'node:url'
import { chromium } from '../../demo-video/node_modules/playwright/index.mjs'

const browser = await chromium.launch({ headless: true })
try {
  const page = await browser.newPage({ viewport: { width: 3200, height: 1600 }, deviceScaleFactor: 1 })
  for (const source of process.argv.slice(2)) {
    const target = path.resolve(source)
    await page.goto(pathToFileURL(target).href, { waitUntil: 'load' })
    await page.screenshot({ path: target.replace(/\.svg$/i, '.png'), fullPage: false })
    console.log(target.replace(/\.svg$/i, '.png'))
  }
} finally {
  await browser.close()
}
