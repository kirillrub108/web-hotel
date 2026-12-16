import { chromium } from '../../demo-video/node_modules/playwright/index.mjs'
import path from 'node:path'
import { pathToFileURL, fileURLToPath } from 'node:url'

const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const browser = await chromium.launch({ headless: true })
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } })
const errors = []
page.on('pageerror', error => errors.push(error.message))
page.on('console', message => { if (message.type() === 'error') errors.push(message.text()) })

await page.goto(pathToFileURL(path.join(root, 'index.html')).href)
await page.waitForSelector('.lesson-card h1')
const lessons = await page.locator('#lessons-nav a').count()
if (lessons !== 12) throw new Error(`Ожидалось 12 уроков, найдено ${lessons}`)

let slides = 0
let codeSlides = 0
let screenshots = 0
for (let lesson = 0; lesson < lessons; lesson++) {
  await page.locator('#lessons-nav a').nth(lesson).click()
  await page.waitForFunction(index => document.querySelectorAll('#lessons-nav a')[index]?.getAttribute('aria-current') === 'page', lesson)
  const total = await page.locator('#progress button').count()
  for (let slide = 0; slide < total; slide++) {
    await page.locator('#progress button').nth(slide).click()
    if (!await page.locator('.lesson-card h1').isVisible()) throw new Error(`Нет заголовка: урок ${lesson + 1}, слайд ${slide + 1}`)
    if (!await page.locator('#stage').textContent() && !await page.locator('#stage img').count()) throw new Error(`Пустая сцена: урок ${lesson + 1}, слайд ${slide + 1}`)
    slides++
    if (await page.locator('.code-view').count()) {
      codeSlides++
      if (!await page.locator('.code-line--marked').count()) throw new Error(`Нет пометок в коде: урок ${lesson + 1}, слайд ${slide + 1}`)
    }
    if (await page.locator('.shot img').count()) {
      screenshots++
      await page.waitForFunction(() => {
        const image = document.querySelector('.shot img')
        return image instanceof HTMLImageElement && image.complete && image.naturalWidth > 0
      })
    }
    if (await page.locator('.diagram').count()) {
      if (!await page.locator('.diagram-guide').isVisible()) throw new Error(`Нет объяснения схемы: урок ${lesson + 1}, слайд ${slide + 1}`)
    }
    if (await page.locator('.quiz__options').count()) {
      await page.locator('.quiz__options button').first().click()
      if (!await page.locator('.quiz__explanation').first().textContent()) throw new Error(`Quiz не отвечает: урок ${lesson + 1}`)
    }
  }
}

await page.locator('#lessons-nav a').first().click()
await page.locator('#progress button').first().click()
await page.locator('#play').click()
if (await page.locator('#play').textContent() !== 'Пауза') throw new Error('Кнопка Старт не запускает плеер')
await page.locator('#play').click()
if (await page.locator('#play').textContent() !== 'Старт') throw new Error('Кнопка Пауза не останавливает плеер')
await page.locator('#next').click()
if (await page.locator('#position').textContent() !== '2/14') throw new Error('Следующий слайд не работает')
await page.locator('#previous').click()
await page.locator('#theme').click()
if (await page.locator('html').getAttribute('data-theme') !== 'dark') throw new Error('Тема не переключается')
await page.locator('#theme').click()
await page.screenshot({ path: path.join(root, 'preview.png'), fullPage: true })

await page.goto(pathToFileURL(path.join(root, 'listings.html')).href)
await page.waitForSelector('.listing')
const listings = await page.locator('.listing').count()
if (listings !== 57) throw new Error(`Ожидалось 57 листингов, найдено ${listings}`)
await page.locator('#expand').click()
if (!await page.locator('details').first().evaluate(item => item.open)) throw new Error('Раскрытие объяснений не работает')

await browser.close()
if (errors.length) throw new Error(`Ошибки браузера:\n${errors.join('\n')}`)
console.log(`Проверено: ${lessons} уроков, ${slides} слайдов, ${codeSlides} кодовых сцен, ${screenshots} скриншот-сцен, ${listings} листингов.`)
console.log('Локальное открытие, навигация, изображения, схемы, quiz, старт/пауза, тема и сборник работают без ошибок.')
