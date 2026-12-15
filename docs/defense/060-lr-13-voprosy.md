# 060. ЛР 13: вопросы

*Часть 3. Теория по лабораторным (Django)* · 60 из 213

Вопросы:

- **Достаточно ли скрыть ссылку в шаблоне?** Нет. Скрытая ссылка — удобство; защищать нужно само представление (`LoginRequiredMixin`, `PermissionRequiredMixin`), иначе адрес можно набрать вручную. (В лабораторной `LoanedProductAllListView` примеси не имеет — это слабое место.)
- **Аналог в курсовой:** та же идея двух уровней. «Только свои брони» — `get_booking(db, id, owner_id=user.id)` в [booking_lifecycle.py](../../backend/app/booking_lifecycle.py): чужая бронь неотличима от несуществующей (404). Скрытие пунктов меню — `v-if="user?.role === 'admin'"` в [AppHeader.vue](../../frontend/app/components/AppHeader.vue); настоящая защита — `Depends(require_admin)` на сервере.

---

**Далее:** [061. ЛР 14. Настройка админ-панели](061-lr-14-nastroyka-admin-paneli.md) →

← [059](059-lr-13-rasshirenie-proekta-moi-zakazy.md) · [оглавление](README.md)
