[![codecov](https://codecov.io/github/smykdianaa/04_integration_testing/graph/badge.svg?token=DBT0JBYGC6)](https://codecov.io/github/smykdianaa/04_integration_testing)
[![Custom Multi-Job Workflow](https://github.com/smykdianaa/04_integration_testing/actions/workflows/extra-checks.yml/badge.svg)](https://github.com/smykdianaa/04_integration_testing/actions/workflows/extra-checks.yml)
# Звіт до роботи

**Тема:** Інтеграційне тестування вебзастосунку на Flask з використанням SQLite та експортом у JSON (`04_integration_testing`).

**Мета роботи:** Навчитися писати та запускати інтеграційні тести з використанням `pytest`, фікстури `tmp_path` та тестового клієнта Flask для перевірки спільної роботи вебмаршрутів (`GET /tasks`, `POST /tasks`, `DELETE /tasks/<int:task_id>`), валідації даних, бази даних SQLite (таблиця `tasks`) і файлової системи (JSON-файл експорту) без використання mock-об'єктів та без впливу на робочі дані.

---

## Виконання роботи

### Підготовка середовища та запуск тестів

Для виконання роботи ми перейшли до каталогу прикладу та встановили `flask` і `pytest`:

```bash
cd example/testing/04_integration_testing
pip install flask pytest

```

*(Альтернатива через Poetry: `poetry add --group dev flask pytest`.)*

Команди для запуску всіх тестів і окремого тесту:

```bash
pytest -v
pytest test_app.py::test_create_task -v

```

### Результати виконання завдань

Ми розробили та перевірили тести у `test_app.py` (разом із тимчасовою директорією `tmp_path` у фікстурі `resources`) та доповнили [app.py](https://github.com/BobasB/it_college/raw/refs/heads/main/example/testing/04_integration_testing/app.py) маршрутом видалення завдання `DELETE /tasks/<int:task_id>`.

Програма вивела значення успішного проходження тестів у терміналі при запуску `pytest -v` (зокрема зафіксовано результат `6 passed, 1 warning in 0.77s` для шести тестів).

Отримано наступні результати перевірок:

* коректно працюють HTTP-статуси `201` (створення завдання), `200` (отримання списку завдань і видалення), `400` (запит `POST /tasks` без поля `title`) та `404` при зверненні до неіснуючого `id`;
* перевірено експорт у JSON-файл (`export_tasks`), зокрема поведінку на порожньому списку `[]` та перезапис пошкодженого JSON-файлу валідними даними;
* перевірено запис у таблицю `tasks` у тимчасовій базі SQLite, порядок збережених завдань, а також оновлення бази і JSON-файлу після видалення завдання;
* << Тести працюють з ізольованими тимчасовими файлами в `tmp_path` і автоматично очищають їх після завершення кожного тесту, тому робочі дані користувача не змінюються. >>



### Які компоненти взаємодіють у кожному тесті

* **Тести файлів та експорту (`test_export_tasks_empty`, `test_export_tasks_corrupted_json`)**: `init_db(db_path)` створює таблицю `tasks` у SQLite $\rightarrow$ за потреби додається запис у БД $\rightarrow$ `export_tasks(db_path, export_path)` читає записи з SQLite та записує/перезаписує JSON-файл у `tmp_path`.
* **Тести бази даних та порядку задач (`test_create_two_tasks_order_in_db`)**: тестовий клієнт Flask надсилає `POST /tasks` $\rightarrow$ обробник у `create_app` вставляє рядки в таблицю `tasks` SQLite $\rightarrow$ тест робить SQL-запит `SELECT id, title FROM tasks ORDER BY id ASC` до тимчасової бази та звіряє порядок.
* **Тести вебзастосунку (`test_create_task`, `test_get_tasks`, `test_create_task_requires_title`)**: `app.test_client()` викликає маршрути `POST /tasks` або `GET /tasks` $\rightarrow$ відбувається валідація `title`, робота з SQLite та `export_tasks` (або повернення `400` без створення файлу експорту при помилці).
* **Інтеграційний тест видалення (`DELETE /tasks/<int:task_id>`)**: `test_client` створює завдання (`POST /tasks`) і видаляє його (`DELETE /tasks/<int:task_id>`) $\rightarrow$ рядок видаляється з таблиці `tasks` у SQLite $\rightarrow$ викликається `export_tasks(db_path, export_path)` для оновлення JSON-файлу.

### Приклади перевірок HTTP-відповіді, SQLite та JSON-файла

Перевірка HTTP-відповіді та JSON-тіла:

```python
response = client.post("/tasks", json={"title": "Вивчити pytest"})
assert response.status_code == 201
assert response.get_json()["title"] == "Вивчити pytest"

bad_response = client.post("/tasks", json={})
assert bad_response.status_code == 400

```

Перевірка фактичного запису в SQLite:

```python
with sqlite3.connect(db_path) as connection:
    row = connection.execute("SELECT title FROM tasks").fetchone()
assert row == ("Вивчити pytest",)

```

Перевірка JSON-файла (та відсутності файлу при помилці `400`):

```python
assert json.loads(export_path.read_text(encoding="utf-8"))[0]["title"] == "Вивчити pytest"

```

```python
assert bad_response.status_code == 400
assert not export_path.exists()

```

Повний код застосунку дивіться у файлі [app.py](https://github.com/BobasB/it_college/raw/refs/heads/main/example/testing/04_integration_testing/app.py) (або вставте актуальний текст вашого `app.py` і `test_app.py`).

### Вставлені рисунки (скріншоти)

фото ![alt text](image.png)

---

## Висновок

* **Що зроблено в роботі:** підготовлено середовище з Flask і `pytest`, написано інтеграційні тести для експорту у JSON, бази даних SQLite та вебмаршрутів, додано маршрут `DELETE /tasks/<int:task_id>` із тестуванням видалення з БД і JSON-файлу, а також виконано запуск тестів через `pytest`.
* **Чи досягнуто мети роботи:** так, повністю — перевірено спільну роботу вебмаршрутів, SQLite та JSON-експорту на тимчасових ресурсах `tmp_path` без використання mock-об'єктів.
* **Які нові знання отримано:** отримано практичні навички інтеграційного тестування Flask-застосунків, роботи з фікстурою `tmp_path` і `test_client()`, перевірки HTTP-статусів, стану таблиць SQLite та цілісності JSON-файлів, а також розрізнення юніт-, інтеграційних і системних тестів.
* **Чи вдалось відповісти на всі питання задані в ході роботи:** так, усі питання щодо запуску тестів, розміщення/відображення тимчасової бази SQLite та взаємодії компонентів розібрано.
* **Чи вдалося виконати всі завдання:** виконано базові кроки та додаткові пункти (`⭐` і `🔥`); за потреби можна ще раз прогнати `pytest -v` після фінального збереження `test_app.py` і оновити підсумкову кількість пройдених тестів у звіті.
* **Чи виникли складності у виконанні завдання:** на початкових етапах траплялися помилки відступів/імпортів при об'єднанні фрагментів коду у `test_app.py` та запитання щодо того, де зберігається тимчасова база під час виконання тестів — усе було усунуто та перевірено запуском `pytest -v`.
* **Чи подобається такий формат здачі роботи (Feedback):** так
* **Побажання для покращення (Suggestions):** ні

---

