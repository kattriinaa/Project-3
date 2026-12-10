---
name: bdd-gherkin
description: Перетворює текстову вимогу або user story на BDD-сценарії мовою Gherkin для behave і генерує кроки (steps) на основі наявних Page Object. Використовуй, коли просять BDD, Gherkin, .feature-файл, сценарії Given/When/Then або behave.
---

# BDD / Gherkin Skill

## Коли активується
- Запит на BDD-сценарії, `.feature`-файл, Given/When/Then, behave.
- `/gen-test` з параметром `bdd: ...`.

## Вхідні дані
- Вимога / user story / критерії приймання.
- Наявні Page Object у `pages/` і кроки у `features/steps/` (прочитай, щоб перевикористати).

## Послідовність дій
1. Випиши **критерії приймання** з вимоги (один критерій → один сценарій).
2. Спільні передумови винеси в `Background`.
3. Однакові сценарії з різними даними — `Scenario Outline` + `Examples`
   (дані обирай техніками класів еквівалентності та граничних значень зі скілу `test-design`).
4. Пиши кроки **декларативно** (що робить користувач), а не імперативно (куди клікає):
   ✅ `When the user logs in as "standard_user"` ❌ `When I click on #login-button`.
5. Додай теги: `@ui`/`@api`, `@smoke` для основного шляху.
6. **Перевикористай наявні кроки** з `features/steps/`; нові кроки створюй лише якщо їх немає.
   Кроки викликають методи Page Object — **без локаторів і без `time.sleep()`**.
7. Перевір: `behave --dry-run features/<файл>.feature` — 0 undefined steps
   (це ж перевіряє Stop-хук).

## Шаблон результату
```gherkin
@ui
Feature: <Функціональність>
  As a <роль>
  I want <дія>
  So that <цінність>

  Background:
    Given <спільна передумова>

  @smoke
  Scenario: <основний успішний сценарій>
    When <дія>
    Then <перевірюваний результат>

  Scenario Outline: <варіації>
    When <дія з "<param>">
    Then <результат з "<expected>">
    Examples:
      | param | expected |
```
Плюс файл кроків `features/steps/<тема>_steps.py` з декораторами `@given/@when/@then`.

## Обмеження
- Один `Then` перевіряє одну річ; `And` — лише для продовження того ж типу кроку.
- Мова ключових слів — англійська (`# language: en`), щоб кроки збігалися з наявними.
- Без технічних деталей (селектори, URL ендпоінтів) у тексті сценарію.
