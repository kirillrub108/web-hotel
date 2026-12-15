# 121. booking_rules.py: промокод и авто-решение (код)

*Часть 9. Backend: разбор кода по файлам* · 121 из 213

**Применимость промокода** — `promo_refusal` возвращает причину отказа или `None`. Порядок проверок: чужой персональный
код → акция отключена → ещё не началась → истекла → мало ночей → другой номер → код уже занят.
Владелец проверяется первым, чтобы чужой код не раскрыл условия акции.

**Авто-решение** — `decide(...)`:

```python
if crm_status == CrmStatus.BLOCKED:
    return Decision(BookingStatus.DECLINED, [Reason.CLIENT_BLOCKED])
is_vip = crm_status == CrmStatus.VIP
reasons = []
if has_pending_conflict:                                   reasons.append(Reason.PENDING_CONFLICT)
if not is_vip and nights > AUTO_CONFIRM_MAX_NIGHTS:        reasons.append(Reason.LONG_STAY)
if not is_vip and total > AUTO_CONFIRM_MAX_TOTAL and not has_completed_stay:
                                                           reasons.append(Reason.HIGH_TOTAL)
if check_in == today:                                      reasons.append(Reason.SAME_DAY)
if not is_vip and (check_in - today).days > AUTO_CONFIRM_MAX_LEAD_DAYS:
                                                           reasons.append(Reason.FAR_FUTURE)
if has_comment:                                            reasons.append(Reason.HAS_COMMENT)
if reasons:
    return Decision(BookingStatus.PENDING, reasons)
return Decision(BookingStatus.CONFIRMED, [Reason.AUTO_OK])
```

---

**Далее:** [122. booking_rules.py: таблица правил авто-решения](122-booking-rules-py-tablitsa-pravil-avto-resheniya.md) →

← [120](120-booking-rules-py-pravila-bez-bazy.md) · [оглавление](README.md)
