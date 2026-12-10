# Звіт до роботи

## Тема: Автоматизація за допомогою GitHub Actions та інтеграція з Codecov

## Мета роботи: Навчитися налаштовувати CI/CD-процеси в GitHub Actions (ручний запуск із параметрами, запуск за розкладом cron, кілька workflow і завдань jobs, умови if:, статусні беджі) та інтегрувати звіт покриття коду тестами з Codecov.

## Виконання роботи

### Результати виконання завдань
1. Налаштовано ручний запуск workflow (`workflow_dispatch`) із вхідним параметром та запуск за розкладом (`schedule` / `cron`) на обраний день тижня й годину.
2. Створено два файли workflow у `.github/workflows/` із різними назвами (`name`) та реалізовано кілька завдань (`jobs`) у workflow з перевіркою їх виконання.
3. Додано умову `if:` для вибіркового виконання та пропуску кроків/завдань залежно від переданого значення.
4. Додано статусні беджі у `README.md` і виконано інтеграцію з Codecov для генерації та завантаження звіту покриття тестами.

[![codecov](https://codecov.io/github/smykdianaa/04_integration_testing/graph/badge.svg?token=DBT0JBYGC6)](https://codecov.io/github/smykdianaa/04_integration_testing)
[![Custom Multi-Job Workflow](https://github.com/smykdianaa/04_integration_testing/actions/workflows/extra-checks.yml/badge.svg)](https://github.com/smykdianaa/04_integration_testing/actions/workflows/extra-checks.yml)
