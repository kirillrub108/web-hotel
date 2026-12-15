# 061. ЛР 14. Настройка админ-панели

*Часть 3. Теория по лабораторным (Django)* · 61 из 213

```python
class ProductInstanceInline(admin.TabularInline):     # связанные записи таблицей
    model = ProductInstance

class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'description', 'ves', 'company', 'show_count')  # колонки списка
    list_filter = ('company',)                         # фильтр справа
    search_fields = ("title__startswith",)             # поиск
    prepopulated_fields = {'slug': ('title',)}         # slug заполняется из title
    inlines = [ProductInstanceInline]                  # правка связанных записей на той же странице

    def show_count(self, obj):                         # вычисляемая колонка
        result = ProductInstance.objects.filter(product=obj).aggregate(Count('product'))
        return result["product__count"]
    show_count.short_description = "Количество,шт"

admin.site.register(Product, ProductAdmin)
```

---

**Далее:** [062. ЛР 14: атрибуты ModelAdmin](062-lr-14-atributy-modeladmin.md) →

← [060](060-lr-13-voprosy.md) · [оглавление](README.md)
