# Database migrations

Run from the repository root:

```bash
alembic upgrade head
```

Generate a candidate migration:

```bash
alembic revision --autogenerate -m "describe change"
```

Review every generated migration before applying it to a shared database.
