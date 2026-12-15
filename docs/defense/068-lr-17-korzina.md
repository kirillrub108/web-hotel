# 068. ЛР 17. Корзина

*Часть 3. Теория по лабораторным (Django)* · 68 из 213

```python
class Cart(object):
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}    # пустая корзина
        self.cart = cart

    def add(self, product, quantity=1, update_quantity=False):
        product_id = str(product.id)                 # ключи JSON — строки
        if product_id not in self.cart:
            self.cart[product_id] = {'quantity': 0, 'price': str(product.cost_product)}
        if update_quantity:
            self.cart[product_id]['quantity'] = quantity
        else:
            self.cart[product_id]['quantity'] += quantity
        self.save()

    def save(self):
        self.session[settings.CART_SESSION_ID] = self.cart
        self.session.modified = True                 # сказать Django, что сессию надо сохранить
```

---

**Далее:** [069. ЛР 17: как устроена корзина](069-lr-17-kak-ustroena-korzina.md) →

← [067](067-lr-16-voprosy.md) · [оглавление](README.md)
