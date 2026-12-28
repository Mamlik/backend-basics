# Заказы и баланс пользователя

Python 3.12, PostgreSQL. Для проверки нужна отдельная пустая база.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
createdb orders
export DATABASE_URL=postgresql+psycopg:///orders
alembic upgrade head
python -m pytest -qs
```

[Миграции, замеры и ревью](REPORT.md)
