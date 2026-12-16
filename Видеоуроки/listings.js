const content = document.getElementById('content')
const toc = document.getElementById('toc')
const sourceLink = file => '../' + file.split('/').map(encodeURIComponent).join('/')
let count = 0
let listingId = 0

for (const lesson of LESSONS) {
  const slides = lesson.slides.filter(slide => slide.code)
  if (!slides.length) continue
  count += slides.length
  const section = document.createElement('section')
  section.className = 'lesson'
  section.innerHTML = `<h2>${esc(lesson.title)}</h2>`
  for (const slide of slides) {
    listingId++
    const code = slide.code
    const lines = code.lines.map((line, i) => {
      const number = code.lineNumbers[i]
      const marked = code.marks[number] !== undefined
      return `<div class="line${marked ? ' marked' : ''}"><span class="num">${number}</span><span class="txt">${esc(line) || ' '}</span></div>`
    }).join('')
    const notes = Object.entries(code.marks).map(([line, note]) => `<div class="note"><b>строка ${line}</b><span>${note}</span></div>`).join('')
    const article = document.createElement('article')
    article.className = 'listing'
    article.id = `listing-${listingId}`
    article.innerHTML = `<div class="listing__head"><h3>${esc(slide.t)}</h3><p><a href="${sourceLink(code.file)}" target="_blank">${esc(code.file)}:${code.start}</a></p></div><pre class="code"><code>${lines}</code></pre><div class="notes">${notes}</div><details class="explain"><summary>Подробное объяснение фрагмента</summary><ul>${slide.b.map(item => `<li>${item}</li>`).join('')}</ul><p>${slide.say.map(esc).join(' ')}</p></details>`
    section.append(article)
  }
  content.append(section)
}

toc.innerHTML = `<strong>Содержание · ${count} листингов</strong><ol>${[...content.querySelectorAll('.listing')].map(article => `<li><a href="#${article.id}">${esc(article.querySelector('h3').textContent)}</a></li>`).join('')}</ol>`
document.getElementById('print').onclick = () => window.print()
document.getElementById('expand').onclick = event => {
  const details = [...document.querySelectorAll('details')]
  const shouldOpen = details.some(item => !item.open)
  details.forEach(item => { item.open = shouldOpen })
  event.target.textContent = shouldOpen ? 'Свернуть объяснения' : 'Раскрыть все объяснения'
}
