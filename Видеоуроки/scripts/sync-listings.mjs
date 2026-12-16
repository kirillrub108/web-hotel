import vm from 'node:vm'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const project = path.dirname(root)
const context = vm.createContext({ console })
context.window = context
context.SOURCE_LINES = {}
vm.runInContext(fs.readFileSync(path.join(root, 'lessons/core.js'), 'utf8'), context, { filename: 'core.js' })
for (const file of fs.readdirSync(path.join(root, 'lessons')).filter(name => /^\d.*\.js$/.test(name)).sort()) {
  vm.runInContext(fs.readFileSync(path.join(root, 'lessons', file), 'utf8'), context, { filename: file })
}

const map = {}
const errors = []
let count = 0

function skippable(lines) {
  let pythonDoc = false
  let blockComment = false
  return lines.every(line => {
    const text = line.trim()
    if (!text) return true
    if (pythonDoc) {
      if ((text.match(/"""/g) || []).length % 2) pythonDoc = false
      return true
    }
    if (blockComment) {
      if (text.includes('*/')) blockComment = false
      return true
    }
    if (text.startsWith('#') || text.startsWith('//')) return true
    if (text.startsWith('/*') || text.startsWith('*')) {
      if (!text.includes('*/')) blockComment = true
      return true
    }
    const triples = (text.match(/"""/g) || []).length
    if (triples % 2) {
      pythonDoc = true
      return true
    }
    return text.startsWith('"""') || text.endsWith('"""')
  })
}

for (const lesson of context.LESSONS) {
  for (const slide of lesson.slides) {
    if (!slide.code) continue
    count++
    const code = slide.code
    const key = `${code.file}:${code.start}`
    if (map[key]) {
      errors.push(`Повторяющийся ключ фрагмента ${key}; задайте разные start`)
      continue
    }
    const actual = fs.readFileSync(path.join(project, code.file), 'utf8').replace(/\r\n/g, '\n').split('\n')
    let cursor = code.start - 1
    const numbers = []
    code.lines.forEach((line, i) => {
      let found = cursor
      while (found < actual.length && actual[found] !== line) found++
      if (found === actual.length) {
        errors.push(`${lesson.id}: ${code.file}: строка курса ${i + 1} не найдена: ${JSON.stringify(line)}`)
        return
      }
      const skipped = actual.slice(cursor, found)
      if (!skippable(skipped)) {
        errors.push(`${lesson.id}: ${code.file}:${cursor + 1}–${found}: пропущен содержательный код, а не комментарий`)
      }
      numbers.push(found + 1)
      cursor = found + 1
    })
    map[key] = numbers
  }
}

const output = `// Автоматически создаётся scripts/sync-listings.mjs: настоящие номера строк для фрагментов с пропущенными комментариями.\nwindow.SOURCE_LINES = ${JSON.stringify(map, null, 2)}\n`
const destination = path.join(root, 'lessons/source-lines.js')
if (process.argv.includes('--check')) {
  if (!fs.existsSync(destination) || fs.readFileSync(destination, 'utf8') !== output) errors.push('lessons/source-lines.js устарел: выполните node scripts/sync-listings.mjs')
}
else if (!errors.length) {
  fs.writeFileSync(destination, output)
}
console.log(`Обработано листингов: ${count}; привязок строк: ${Object.keys(map).length}`)
if (errors.length) {
  console.error(errors.join('\n'))
  process.exit(1)
}
console.log(process.argv.includes('--check') ? 'Карта строк актуальна.' : 'lessons/source-lines.js обновлён.')
