import { readFileSync } from 'node:fs'
import path from 'node:path'
import { videoMarks } from '../../demo-video/scripts/video.mjs'

const result = {}
for (const id of process.argv.slice(2)) {
  const raw = path.resolve(`demo-video/raw/${id}.webm`)
  const meta = JSON.parse(readFileSync(path.resolve(`demo-video/raw/${id}.json`), 'utf8'))
  result[id] = { marks: videoMarks(raw, meta.marks.length + 1), steps: meta.marks.map((mark) => mark.id) }
}
console.log(JSON.stringify(result))
