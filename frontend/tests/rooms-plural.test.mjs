import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'

const vue = readFileSync(new URL('../app/pages/rooms/index.vue', import.meta.url), 'utf8')
const match = vue.match(/\{\{\s*(rooms\.length\s*===\s*1\s*\?[^}]+?)\s*\}\}/)
assert.ok(match, 'plural label template expression not found')

const label = new Function('rooms', `return (${match[1]})`)

test('catalog count label pluralizes 2-4 as варианта', () => {
  const cases = [[1, 'вариант'], [2, 'варианта'], [3, 'варианта'], [4, 'варианта'], [5, 'вариантов']]
  for (const [count, expected] of cases) {
    assert.equal(label({ length: count }), expected, `count=${count}`)
  }
})
