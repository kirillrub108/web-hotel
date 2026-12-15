# 100. Защита от двойного бронирования

*Часть 8. База данных* · 100 из 213

Миграция [0001_initial.py](../../backend/migrations/versions/0001_initial.py):

```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;

ALTER TABLE bookings ADD CONSTRAINT bookings_no_overlap
EXCLUDE USING gist (room_id WITH =, daterange(check_in, check_out) WITH &&)
WHERE (status = 'confirmed');
```

Читается так: **в таблице не может быть двух строк, у которых одинаковый `room_id` и пересекаются диапазоны дат, если обе в статусе `confirmed`.**

| Фрагмент | Смысл |
|---|---|
| `EXCLUDE` | Ограничение-исключение: обобщение `UNIQUE`. `UNIQUE` запрещает «равные» строки, `EXCLUDE` — строки, для которых *все* указанные операторы истинны |
| `USING gist` | Индекс GiST — умеет искать пересечения диапазонов |
| `room_id WITH =` | Тот же номер |
| `daterange(check_in, check_out) WITH &&` | Диапазоны дат пересекаются (`&&` — оператор пересечения) |
| `WHERE (status = 'confirmed')` | Частичное ограничение: касается только подтверждённых броней |
| `btree_gist` | Расширение: позволяет сравнивать обычное число (`=`) внутри GiST-индекса |

---

**Далее:** [101. Защита от двойного бронирования: полуоткрытый диапазон и гонка](101-zaschita-ot-dvoynogo-bronirovaniya-poluotkrytyy-di.md) →

← [099](099-ogranicheniya-tselostnosti.md) · [оглавление](README.md)
