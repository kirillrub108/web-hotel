# 035. ЛР 4. Приложение и модели

*Часть 3. Теория по лабораторным (Django)* · 35 из 213

```bash
python manage.py startapp products     # создать приложение
python manage.py makemigrations        # сгенерировать файл миграции по изменениям моделей
python manage.py migrate               # применить миграции к базе
python manage.py shell                 # интерактивная консоль с доступом к моделям
```

**Модель** — класс-наследник `models.Model`, описывающий таблицу. Атрибут класса = столбец.

```python
class Product(models.Model):
    title = models.CharField(max_length=120, verbose_name="Название")
    description = models.TextField(blank=True, null=True, verbose_name="Описание")

    def __str__(self):          # как объект показывается в админке и в консоли
        return self.title

    class Meta:                 # метаданные модели
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"
```

Шаги, чтобы модель заработала: описать класс → добавить приложение в `INSTALLED_APPS` → `makemigrations` → `migrate` →
зарегистрировать в `admin.py`: `admin.site.register(Product)`.

Создание записи из консоли: `Product.objects.create(title="Ручка", description="Синяя")`.

---

**Далее:** [036. ЛР 4: вопросы](036-lr-4-voprosy.md) →

← [034](034-lr-3-voprosy.md) · [оглавление](README.md)
