import { mkdirSync, renameSync, rmSync, writeFileSync } from 'node:fs'
import path from 'node:path'
import { chromium } from '../../demo-video/node_modules/playwright/index.mjs'
import { Demo, VIEWPORT } from '../../demo-video/scripts/lib.mjs'
import { stepsOf } from '../../demo-video/scripts/scenario.mjs'
import { videoMarks } from '../../demo-video/scripts/video.mjs'
import { scenes } from '../../demo-video/scripts/scenes/client.mjs'

const ROOT = path.resolve(process.cwd())
const BASE = 'http://localhost:3000'
const browser = await chromium.launch({
  headless: true,
  slowMo: 300,
  args: ['--hide-scrollbars', '--force-device-scale-factor=1', '--lang=ru-RU'],
  env: { ...process.env, LANG: 'ru_RU.UTF-8', LANGUAGE: 'ru_RU:ru' },
})
try {
  const loginContext = await browser.newContext({ viewport: VIEWPORT })
  const response = await loginContext.request.post(`${BASE}/api/auth/login`, {
    data: { email: 'anna@demo.kivana.ru', password: 'silver harbor morning tea' },
  })
  if (!response.ok()) throw new Error(`Login: ${response.status()} ${await response.text()}`)
  const storageState = path.join(ROOT, 'work/presentation/anna_storage.json')
  await loginContext.storageState({ path: storageState })
  await loginContext.close()

  const tmpDir = path.join(ROOT, 'work/presentation/video-tmp/K4')
  rmSync(tmpDir, { recursive: true, force: true })
  const context = await browser.newContext({
    viewport: VIEWPORT,
    screen: VIEWPORT,
    deviceScaleFactor: 1,
    locale: 'ru-RU',
    timezoneId: 'Europe/Moscow',
    recordVideo: { dir: tmpDir, size: VIEWPORT },
    storageState,
  })
  await Demo.install(context)
  const page = await context.newPage()
  page.setDefaultTimeout(20000)
  const demo = new Demo(page, 'K4')
  const sync = await demo.syncFlash()
  await scenes.K4.run(demo)
  const end = await demo.endMark()
  const got = demo.marks.map((mark) => mark.id)
  const expected = stepsOf('K4')
  if (got.join() !== expected.join()) throw new Error(`K4 steps: ${got.join()} != ${expected.join()}`)
  const video = page.video()
  await context.close()
  const rawFile = path.join(ROOT, 'demo-video/raw/K4.webm')
  mkdirSync(path.dirname(rawFile), { recursive: true })
  renameSync(await video.path(), rawFile)
  videoMarks(rawFile, demo.marks.length + 1)
  writeFileSync(path.join(ROOT, 'demo-video/raw/K4.json'), JSON.stringify({ id: 'K4', sync, marks: demo.marks, end }, null, 2))
  console.log(`K4 recorded: ${end.toFixed(1)} s`)
} finally {
  await browser.close()
}
