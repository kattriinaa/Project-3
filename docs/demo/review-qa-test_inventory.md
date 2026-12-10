# /review-qa tests/ui/test_inventory.py

> Результат команди **`/review-qa`**, виконаної субагентом **`qa-reviewer`** (лише читання).

## QA-рев'ю: `tests/ui/test_inventory.py`
**Підсумок:** 0 критичних · 2 важливих · 2 дрібних

| Пріоритет | Файл:рядок | Антипатерн | Чому погано | Як виправити |
|---|---|---|---|---|
| 🟠 | `test_inventory.py` — сортування | **Пропущені сценарії** (#4): перевірено лише `lohi` і `za` | Опції `az` і `hilo` можуть зламатися непомітно | Об'єднати в один параметризований тест на всі 4 опції |
| 🟠 | `test_remove_product_clears_cart_badge` | **Слабка перевірка** (#8): лише лічильник = 0 | Не видно, чи кнопка повернулася в стан «Add to cart» | Додати метод `is_product_in_cart(name)` у `InventoryPage` і assert |
| 🟡 | `test_sort_by_price_low_to_high` | Повідомлення assert показує весь список | Важко читати при 6+ товарах | Залишити як є або показувати перше порушення порядку |
| 🟡 | клас `TestInventory` | Немає `@allure.severity` на рівні класу | Дублювання в кожному тесті | Допустимо; стиль проєкту — severity на тесті |

### Що зроблено добре
- Локаторів у тестах немає — лише методи `InventoryPage` (правило POM дотримано).
- Передумова входу — через фікстуру `logged_in`, тести незалежні.
- Немає `time.sleep()`; усі очікування в `BasePage`.

### Рекомендований рефакторинг (запропонований diff)
```python
@pytest.mark.parametrize("option, key, reverse", [
    ("az", "names", False), ("za", "names", True),
    ("lohi", "prices", False), ("hilo", "prices", True),
])
def test_sort_products(self, logged_in, option, key, reverse):
    logged_in.sort_by(option)
    values = (logged_in.get_product_names() if key == "names"
              else logged_in.get_product_prices())
    assert values == sorted(values, reverse=reverse)
```

### Рекомендовані додаткові тести
- Додавання **всіх** 6 товарів → лічильник = 6 (межа max).
- Збереження кошика після переходу «Cart → Continue Shopping».
