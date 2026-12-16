{
  const $ = id => document.getElementById(id)
  const store = {
    get(key, fallback) {
      try { return JSON.parse(localStorage.getItem(`kivana-course-${key}`)) ?? fallback }
      catch { return fallback }
    },
    set(key, value) {
      try { localStorage.setItem(`kivana-course-${key}`, JSON.stringify(value)) }
      catch { /* Приватный режим может запретить хранилище; урок продолжит работать. */ }
    },
  }

  let lesson = LESSONS[0]
  let index = 0
  let playing = false
  let muted = store.get('muted', false)
  let generation = 0
  let position = { line: 0, char: 0 }
  let voices = []
  const speech = window.speechSynthesis

  function sourceLink(file) {
    return '../' + file.split('/').map(encodeURIComponent).join('/')
  }

  function loadVoices() {
    voices = speech ? speech.getVoices().filter(voice => /^ru/i.test(voice.lang)) : []
    const score = voice => (/dmitry/i.test(voice.name) ? 4 : 0) + (/natural|online|neural/i.test(voice.name) ? 2 : 0)
    voices.sort((a, b) => score(b) - score(a))
    const saved = store.get('voice', '')
    $('voice').innerHTML = voices.length
      ? voices.map((voice, i) => `<option value="${i}" ${voice.name === saved ? 'selected' : ''}>${esc(voice.name.replace(/Microsoft |Online |\(Natural\)| - Russian.*$/g, ''))}</option>`).join('')
      : '<option>Системный голос не найден</option>'
    $('voice-note').textContent = voices.length
      ? (voices.some(voice => /natural|online/i.test(voice.name)) ? '' : 'Для более естественной речи откройте курс в Microsoft Edge.')
      : 'Русский голос не найден: субтитры и автопереходы продолжат работать. В Microsoft Edge доступен голос Dmitry.'
  }
  loadVoices()
  if (speech) speech.onvoiceschanged = loadVoices

  function stopSpeech() {
    generation++
    if (speech) speech.cancel()
  }

  function speakCurrent() {
    stopSpeech()
    const myGeneration = generation
    const slide = lesson.slides[index]
    const guide = slide.visual ? DIAGRAM_GUIDE[slide.visual] : undefined
    const lines = [...slide.say, ...(guide ? [guide.say] : [])]
    const rate = Number($('rate').value)

    function nextLine() {
      if (myGeneration !== generation) return
      if (position.line >= lines.length) {
        position = { line: 0, char: 0 }
        if (playing && !lesson.slides[index].quiz && index < lesson.slides.length - 1) {
          setTimeout(() => {
            if (playing && myGeneration === generation) go(index + 1)
          }, 850)
        }
        else if (playing) setPlaying(false)
        return
      }

      const line = lines[position.line]
      $('subtitle').textContent = line
      const voice = voices[Number($('voice').value)]
      const finish = () => {
        if (myGeneration !== generation) return
        position.line++
        position.char = 0
        setTimeout(nextLine, 220)
      }

      if (muted || !speech || !voice) {
        setTimeout(finish, Math.max(2200, line.length * 58 / rate))
        return
      }

      const start = position.char
      const utterance = new SpeechSynthesisUtterance(pronounce(line).slice(start))
      utterance.voice = voice
      utterance.lang = voice.lang
      utterance.rate = rate
      utterance.onboundary = event => {
        if (myGeneration === generation) position.char = start + event.charIndex
      }
      utterance.onend = finish
      utterance.onerror = finish
      speech.speak(utterance)
    }
    nextLine()
  }

  function setPlaying(value) {
    playing = value
    $('play').textContent = value ? 'Пауза' : 'Старт'
    if (!value) stopSpeech()
  }

  function renderScreenshot(slide) {
    const markers = slide.boxes.map((box, i) => {
      const [x, y, width, height] = box
      return `<div class="marker" style="left:${x}%;top:${y}%;width:${width}%;height:${height}%"><span class="marker__number">${i + 1}</span></div>`
    }).join('')
    $('stage').innerHTML = `<div class="shot"><div class="shot__scroll"><div class="shot__frame"><img src="${slide.img}" alt="${esc(slide.t)}" title="Нажмите, чтобы увеличить">${markers}</div></div><span class="shot__hint">Нажмите на скриншот, чтобы увеличить</span></div>`
    $('stage').querySelector('img').addEventListener('click', () => {
      $('enlarged-image').src = slide.img
      $('enlarged-image').alt = slide.t
      $('image-dialog').showModal()
    })
  }

  function renderCode(slide) {
    const code = slide.code
    const lines = code.lines.map((line, i) => {
      const number = code.lineNumbers[i]
      const marked = code.marks[number] !== undefined
      return `<div class="code-line${marked ? ' code-line--marked' : ''}"><span class="code-line__number">${number}</span><span class="code-line__text">${esc(line) || ' '}</span></div>`
    }).join('')
    $('stage').innerHTML = `<div class="code-view"><div class="code-head"><span>${esc(code.file)}:${code.start}</span><button class="copy-code" type="button">Копировать листинг</button></div><div class="code-scroll"><code>${lines}</code></div></div>`
    $('stage').querySelector('.copy-code').addEventListener('click', async event => {
      const button = event.currentTarget
      try {
        await navigator.clipboard.writeText(code.lines.join('\n'))
        button.textContent = 'Скопировано'
      }
      catch {
        const area = document.createElement('textarea')
        area.value = code.lines.join('\n')
        document.body.append(area)
        area.select()
        document.execCommand('copy')
        area.remove()
        button.textContent = 'Скопировано'
      }
      setTimeout(() => { button.textContent = 'Копировать листинг' }, 1600)
    })
  }

  function renderTerminal(slide) {
    const lines = slide.term.map(line => {
      const separator = line.indexOf('|')
      if (separator < 0) return esc(line)
      return `<span class="terminal__prompt">${esc(line.slice(0, separator))}</span><span class="terminal__command">${esc(line.slice(separator + 1))}</span>`
    }).join('\n')
    $('stage').innerHTML = `<pre class="terminal">${lines}</pre>`
  }

  function renderHero(slide) {
    const hero = slide.hero
    $('stage').innerHTML = `<div class="hero"><span class="hero__number">${String(LESSONS.indexOf(lesson) + 1).padStart(2, '0')}</span><h2>${esc(hero.title)}</h2><p>${esc(hero.subtitle)}</p><div class="tags">${hero.tags.map(tag => `<span class="tag">${esc(tag)}</span>`).join('')}</div></div>`
  }

  function renderStage(slide) {
    if (slide.img) renderScreenshot(slide)
    else if (slide.code) renderCode(slide)
    else if (slide.term) renderTerminal(slide)
    else if (slide.hero) renderHero(slide)
    else if (slide.visual) $('stage').innerHTML = renderDiagram(slide.visual)
    else $('stage').innerHTML = '<div class="empty-stage">Материал этого шага находится в объяснении справа.</div>'
  }

  function renderCard(slide) {
    const notes = slide.code
      ? `<div class="code-notes">${Object.entries(slide.code.marks).map(([line, note]) => `<div class="code-note"><b>строка ${line}</b><span>${note}</span></div>`).join('')}</div><div class="source-row"><a href="${sourceLink(slide.code.file)}" target="_blank">Открыть исходник</a><span>Код скопирован из проекта без сокращений внутри показанного фрагмента.</span></div>`
      : ''
    const screenshotSource = slide.img ? '<div class="source-row">Реальный скриншот запущенного проекта. Нумерация рамок соответствует пунктам объяснения.</div>' : ''
    const guide = slide.visual ? DIAGRAM_GUIDE[slide.visual] : undefined
    const diagramGuide = guide ? `<section class="diagram-guide"><h3>Как читать схему</h3><ol>${guide.text.map(item => `<li>${item}</li>`).join('')}</ol></section>` : ''
    $('lesson-card').innerHTML = `<p class="eyebrow">${esc(lesson.short)} · слайд ${index + 1} из ${lesson.slides.length}</p><h1>${esc(slide.t)}</h1><ul>${slide.b.map(item => `<li>${item}</li>`).join('')}</ul>${slide.point ? `<div class="key-point"><strong>Главная мысль:</strong> ${slide.point}</div>` : ''}${diagramGuide}${notes}${screenshotSource}`
  }

  function renderPractice(slide) {
    if (slide.quiz) {
      $('practice').innerHTML = `<div class="quiz">${slide.quiz.map((question, q) => `<section><h3>${q + 1}. ${esc(question.q)}</h3><div class="quiz__options">${question.o.map((option, o) => `<button type="button" data-q="${q}" data-o="${o}">${esc(option)}</button>`).join('')}</div><p class="quiz__explanation" id="why-${q}"></p></section>`).join('')}<p id="quiz-total" class="key-point">Верно: 0 из ${slide.quiz.length}</p></div>`
      const answered = new Set()
      $('practice').onclick = event => {
        const button = event.target.closest('button[data-q]')
        if (!button) return
        const q = Number(button.dataset.q)
        const o = Number(button.dataset.o)
        const question = slide.quiz[q]
        const correct = o === question.a
        button.classList.add(correct ? 'right' : 'wrong')
        if (correct && !answered.has(q)) answered.add(q)
        $(`why-${q}`).textContent = question.w
        $('quiz-total').textContent = `Верно: ${answered.size} из ${slide.quiz.length}`
      }
    }
    else if (slide.checklist) {
      const saved = store.get(`check-${lesson.id}-${index}`, [])
      $('practice').innerHTML = `<div class="quiz"><h3>Практическое задание</h3><div class="checklist">${slide.checklist.map((item, i) => `<label><input type="checkbox" data-check="${i}" ${saved.includes(i) ? 'checked' : ''}><span>${item}</span></label>`).join('')}</div></div>`
      $('practice').onchange = event => {
        const input = event.target.closest('input[data-check]')
        if (!input) return
        const current = store.get(`check-${lesson.id}-${index}`, [])
        const number = Number(input.dataset.check)
        const updated = input.checked ? [...new Set([...current, number])] : current.filter(item => item !== number)
        store.set(`check-${lesson.id}-${index}`, updated)
      }
    }
    else {
      $('practice').innerHTML = ''
      $('practice').onclick = null
    }
  }

  function go(next) {
    index = Math.max(0, Math.min(next, lesson.slides.length - 1))
    stopSpeech()
    position = { line: 0, char: 0 }
    store.set(`${lesson.id}-slide`, index)
    const slide = lesson.slides[index]
    renderStage(slide)
    renderCard(slide)
    renderPractice(slide)
    $('progress').innerHTML = lesson.slides.map((item, i) => `<button type="button" class="${i < index ? 'done' : i === index ? 'now' : ''}" data-slide="${i}" title="${esc(item.t)}" aria-label="Слайд ${i + 1}: ${esc(item.t)}"></button>`).join('')
    $('position').textContent = `${index + 1}/${lesson.slides.length}`
    $('subtitle').textContent = slide.say[0]
    document.title = `${slide.t} — ${lesson.short}`
    if (playing) speakCurrent()
  }

  function openLesson() {
    const id = location.hash.slice(1).split('/')[0]
    lesson = LESSONS.find(item => item.id === id) || LESSONS[0]
    setPlaying(false)
    $('lessons-nav').innerHTML = LESSONS.map(item => `<a href="#${item.id}" ${item === lesson ? 'aria-current="page"' : ''} title="${esc(item.title)}">${esc(item.short)}</a>`).join('')
    $('lessons-nav').querySelector('[aria-current="page"]')?.scrollIntoView({ inline: 'center', block: 'nearest' })
    go(store.get(`${lesson.id}-slide`, 0))
  }

  $('play').onclick = () => {
    if (playing) { setPlaying(false); return }
    setPlaying(true)
    speakCurrent()
  }
  $('previous').onclick = () => go(index - 1)
  $('next').onclick = () => go(index + 1)
  $('progress').onclick = event => {
    const button = event.target.closest('button[data-slide]')
    if (button) go(Number(button.dataset.slide))
  }
  $('voice').onchange = () => {
    store.set('voice', voices[Number($('voice').value)]?.name || '')
    if (playing) speakCurrent()
  }
  $('rate').value = store.get('rate', '1')
  $('rate').onchange = () => {
    store.set('rate', $('rate').value)
    if (playing) speakCurrent()
  }
  function updateMute() {
    $('mute').textContent = muted ? 'Звук: выкл' : 'Звук: вкл'
    $('mute').setAttribute('aria-pressed', String(muted))
  }
  updateMute()
  $('mute').onclick = () => {
    muted = !muted
    store.set('muted', muted)
    updateMute()
    if (playing) speakCurrent()
  }
  const savedTheme = store.get('theme', 'light')
  document.documentElement.dataset.theme = savedTheme
  $('theme').onclick = () => {
    const theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'
    document.documentElement.dataset.theme = theme
    store.set('theme', theme)
  }
  $('fullscreen').hidden = !document.fullscreenEnabled
  $('fullscreen').onclick = () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen().catch(() => {})
  $('close-image').onclick = () => $('image-dialog').close()
  $('image-dialog').onclick = event => { if (event.target === $('image-dialog')) $('image-dialog').close() }
  document.addEventListener('keydown', event => {
    if (event.target.matches('input, select, textarea') || $('image-dialog').open) return
    if (event.key === 'ArrowRight') go(index + 1)
    else if (event.key === 'ArrowLeft') go(index - 1)
    else if (event.key === ' ') { event.preventDefault(); $('play').click() }
    else if (event.key.toLowerCase() === 'f' || event.key === 'а') $('fullscreen').click()
  })
  addEventListener('hashchange', openLesson)
  openLesson()
}
