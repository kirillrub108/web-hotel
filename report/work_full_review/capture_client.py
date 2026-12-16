"""Снимок страницы /admin/clients/1 с временным демонстрационным API."""
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright

ROOT = Path(r"C:/Users/Kirill/Desktop/web-hotel")
sys.path.insert(0, str(ROOT / "report" / "build"))
from capture import check_image  # noqa: E402

OUT = ROOT / "report" / "assets" / "screens" / "24_admin_client_detail.png"
TEXT = ROOT / "report" / "build" / "screens_text" / "24_admin_client_detail.txt"

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--lang=ru-RU"])
    context = browser.new_context(
        viewport={"width": 1366, "height": 768},
        locale="ru-RU",
        timezone_id="Europe/Moscow",
    )
    context.set_default_timeout(60_000)
    page = context.new_page()
    page.goto("http://127.0.0.1:3000/admin/clients/1")
    page.wait_for_load_state("networkidle")
    page.wait_for_function("() => Boolean(document.querySelector('#__nuxt')?.__vue_app__)")
    for text in ("Профиль и показатели", "Статус и заметка", "Брони клиента", "Акции клиента", "anna@demo.kivana.ru"):
        expect(page.get_by_text(text).first).to_be_visible()
    assert page.locator(".error__code").count() == 0
    assert page.locator("table.data-table tbody tr").count() == 3
    overflow = page.evaluate("[...document.querySelectorAll('.table-wrap')].some(e => e.scrollWidth > e.clientWidth + 1)")
    assert not overflow, "Таблица карточки клиента не помещается по ширине"
    page.mouse.move(0, 0)
    page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
    page.screenshot(path=str(OUT), full_page=True)
    check_image(OUT)
    TEXT.write_text(page.url + "\n\n" + page.inner_text("body"), encoding="utf-8")
    print(f"Снимок сохранён: {OUT} ({page.locator('table.data-table tbody tr').count()} строки таблиц)")
    browser.close()
