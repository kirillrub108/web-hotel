import vm from 'node:vm'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const project = path.dirname(root)
const context = vm.createContext({ console })
context.window = context
const files = ['core.js', ...fs.readdirSync(path.join(root, 'lessons')).filter(name => /^\d.*\.js$/.test(name)).sort()]
vm.runInContext(fs.readFileSync(path.join(root, 'lessons/core.js'), 'utf8'), context, { filename: 'core.js' })
vm.runInContext(fs.readFileSync(path.join(root, 'lessons/source-lines.js'), 'utf8'), context, { filename: 'source-lines.js' })
for (const file of files.filter(name => /^\d.*\.js$/.test(name))) {
  vm.runInContext(fs.readFileSync(path.join(root, 'lessons', file), 'utf8'), context, { filename: file })
}

const errors = []
let slideCount = 0
let codeCount = 0
let screenshotCount = 0
const ids = new Set()
for (const lesson of context.LESSONS) {
  if (ids.has(lesson.id)) errors.push(`Повторяющийся id урока: ${lesson.id}`)
  ids.add(lesson.id)
  if (!lesson.slides?.length) errors.push(`Нет слайдов: ${lesson.id}`)
  lesson.slides.forEach((slide, index) => {
    slideCount++
    const label = `${lesson.id}/${index + 1} ${slide.t}`
    if (!slide.t || !slide.b?.length || !slide.say?.length) errors.push(`Неполный слайд: ${label}`)
    if (slide.visual && !context.DIAGRAM_GUIDE[slide.visual]) errors.push(`Нет объяснения схемы: ${label}`)
    if (slide.img) {
      screenshotCount++
      if (!fs.existsSync(path.join(root, slide.img))) errors.push(`Нет скриншота: ${slide.img}`)
    }
    if (slide.code) {
      codeCount++
      const code = slide.code
      const fullPath = path.join(project, code.file)
      if (!fs.existsSync(fullPath)) {
        errors.push(`Нет исходника: ${code.file}`)
        return
      }
      const actual = fs.readFileSync(fullPath, 'utf8').replace(/\r\n/g, '\n').split('\n')
      code.lines.forEach((line, i) => {
        const number = code.lineNumbers[i]
        if (number === undefined) {
          errors.push(`${label}: нет привязки строки ${i + 1}; выполните sync-listings`)
          return
        }
        if (actual[number - 1] !== line) {
          errors.push(`${label}: ${code.file}:${number}\n  курс: ${JSON.stringify(line)}\n  код:  ${JSON.stringify(actual[number - 1])}`)
        }
      })
      for (const line of Object.keys(code.marks)) {
        if (!code.lineNumbers.includes(Number(line))) errors.push(`Пометка вне фрагмента: ${label}, строка ${line}`)
      }
    }
  })
}

console.log(`Уроков: ${context.LESSONS.length}; слайдов: ${slideCount}; листингов: ${codeCount}; ссылок на скриншоты: ${screenshotCount}`)
if (errors.length) {
  console.error(`\nНайдено ошибок: ${errors.length}\n`)
  console.error(errors.join('\n\n'))
  process.exit(1)
}
console.log('Все листинги совпадают с исходниками; изображения и объяснения схем присутствуют.')
