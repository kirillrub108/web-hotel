from copy import deepcopy
from pathlib import Path
import re

from docx import Document
from docx.shared import Cm
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent
source = ROOT / "template.docx"
target = ROOT / "Курсовая_работа_Рубец_СТО_САФУ.docx"

doc = Document(target)
original = Document(source)

# В приложениях используется исходная нумерация листингов А.1, Б.1 и т. д.,
# а не сквозная автонумерация стиля.
original_captions = []
for p in original.paragraphs:
    m = re.match(r"^Листинг\s+([А-ЯЁ]\.\d+)\s*[—–-]\s*(.+)$", p.text.strip())
    if m:
        original_captions.append((m.group(1), m.group(2).strip()))

listing_style = doc.styles["Листинг"]
listing_ppr = listing_style.element.pPr
if listing_ppr is not None and listing_ppr.numPr is not None:
    listing_ppr.remove(listing_ppr.numPr)

listing_paragraphs = [p for p in doc.paragraphs if p.style.name == "Листинг"]
assert len(listing_paragraphs) == len(original_captions) == 28
for p, (number, title) in zip(listing_paragraphs, original_captions):
    ppr = p._p.get_or_add_pPr()
    if ppr.numPr is not None:
        ppr.remove(ppr.numPr)
    p.clear()
    # Раздельные прогоны сохраняют пробел перед именем скрытого файла .env.example.
    prefix = f"Листинг {number}. "
    if title.startswith("Содержимое файла ."):
        first, second = title.split(" .", 1)
        p.add_run(prefix + first + " ")
        p.add_run("." + second)
    else:
        p.add_run(prefix + title)

# Обязательное краткое описание структуры работы.
heading = next(p for p in doc.paragraphs if p.style.name == "Heading 1" and "Аналитическая часть" in p.text)
intro = heading.insert_paragraph_before(
    "Курсовая работа состоит из введения, двух разделов, заключения, "
    "списка использованных источников и пяти приложений.",
    style="Normal",
)

# Ссылки на приложения и все размещённые в них листинги.
additions = {
    "Docker Compose — средство описания": (
        " Файлы конфигурации web-приложения приведены в приложении А "
        "(листинги А.1–А.4)."
    ),
    "FastAPI 0.115.6 — фреймворк": (
        " Маршрутизация и обработчики запросов серверной части приведены "
        "в приложениях Б и В (листинги Б.1–Б.3, В.1–В.10)."
    ),
    "Для построения логической модели использован PlantUML": (
        " Модели и схемы данных приведены в приложении Г (листинги Г.1–Г.2)."
    ),
    "Интерфейс web-приложения выполнен": (
        " Код основных страниц web-приложения приведён в приложении Д "
        "(листинги Д.1–Д.9)."
    ),
}
for start, suffix in additions.items():
    p = next(p for p in doc.paragraphs if p.text.startswith(start))
    if suffix.strip() not in p.text:
        p.add_run(suffix)

# Математический знак в пояснительном тексте заменён словами; SQL-код не меняется.
old = "число ночей × цена за ночь"
new = "число ночей, умноженное на цену за ночь"
for p in doc.paragraphs:
    if old not in p.text:
        continue
    for run in p.runs:
        if old in run.text:
            run.text = run.text.replace(old, new)
            break
    else:
        p.text = p.text.replace(old, new)

# Единые поля: A4, слева 3 см (допускается), справа 2 см, сверху и снизу 2 см.
for section in doc.sections:
    section.right_margin = Cm(2)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.different_first_page_header_footer = True

# На титульном листе и задании номеров нет. На первой странице основного
# раздела (оглавлении) используется отдельный колонтитул с номером страницы.
main_section = doc.sections[-1]
main_section.first_page_footer.is_linked_to_previous = False
src_footer = main_section.footer._element
dst_footer = main_section.first_page_footer._element
for child in list(dst_footer):
    dst_footer.remove(child)
for child in src_footer:
    dst_footer.append(deepcopy(child))

# Стиль листинга не должен получать нумерацию через базовый стиль.
listing_style.base_style = doc.styles["Normal"]

doc.save(target)
print(f"Сохранено: {target}")
