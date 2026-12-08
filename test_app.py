import json
import sqlite3

import pytest

from app import create_app, export_tasks, init_db


@pytest.fixture
def resources(tmp_path):
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    app = create_app(db_path, export_path)
    return app.test_client(), db_path, export_path


def test_create_task(resources):
    client, db_path, export_path = resources

    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    assert response.status_code == 201
    assert response.get_json()["title"] == "Вивчити pytest"
    with sqlite3.connect(db_path) as connection:
        row = connection.execute("SELECT title FROM tasks").fetchone()
    assert row == ("Вивчити pytest",)
    assert json.loads(export_path.read_text(encoding="utf-8"))[0]["title"] == "Вивчити pytest"


def test_get_tasks(resources):
    client, _, _ = resources
    client.post("/tasks", json={"title": "Перше завдання"})
    client.post("/tasks", json={"title": "Друге завдання"})

    response = client.get("/tasks")

    assert response.status_code == 200
    assert [task["title"] for task in response.get_json()] == [
        "Перше завдання",
        "Друге завдання",
    ]


def test_create_task_requires_title(resources):
    client, _, export_path = resources

    response = client.post("/tasks", json={})

    assert response.status_code == 400
    assert not export_path.exists()


def test_export_tasks_empty(tmp_path):
    db_path = tmp_path / "empty.db"
    export_path = tmp_path / "empty.json"
    init_db(db_path)

    export_tasks(db_path, export_path)

    assert export_path.exists()
    assert json.loads(export_path.read_text(encoding="utf-8")) == []


def test_export_tasks_corrupted_json(tmp_path):
    db_path = tmp_path / "corrupt.db"
    export_path = tmp_path / "corrupt.json"
    init_db(db_path)
    export_path.write_text("{broken json", encoding="utf-8")

    with sqlite3.connect(db_path) as connection:
        connection.execute("INSERT INTO tasks (title) VALUES (?)", ("Перевірка експорту",))

    export_tasks(db_path, export_path)

    data = json.loads(export_path.read_text(encoding="utf-8"))
    assert len(data) == 1
    assert data[0]["title"] == "Перевірка експорту"


def test_create_two_tasks_order_in_db(resources):
    client, db_path, _ = resources

    first = client.post("/tasks", json={"title": "Перше завдання"})
    second = client.post("/tasks", json={"title": "Друге завдання"})

    assert first.status_code == 201
    assert second.status_code == 201

    with sqlite3.connect(db_path) as connection:
        rows = connection.execute(
            "SELECT id, title FROM tasks ORDER BY id ASC"
        ).fetchall()

    assert [title for _, title in rows] == [
        "Перше завдання",
        "Друге завдання",
    ]


def test_delete_task_removes_from_db_and_json(resources):
    client, db_path, export_path = resources

    first = client.post("/tasks", json={"title": "Перше завдання"}).get_json()
    second = client.post("/tasks", json={"title": "Друге завдання"}).get_json()

    response = client.delete(f"/tasks/{first['id']}")

    assert response.status_code == 200
    assert response.get_json() == {"deleted_id": first["id"]}

    with sqlite3.connect(db_path) as connection:
        rows = connection.execute("SELECT id, title FROM tasks ORDER BY id ASC").fetchall()
    assert rows == [(second["id"], "Друге завдання")]

    exported = json.loads(export_path.read_text(encoding="utf-8"))
    assert exported == [{"id": second["id"], "title": "Друге завдання"}]