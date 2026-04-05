# Simple Flask Users API

A small Flask REST API backed by SQLite using Flask-SQLAlchemy.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

The app creates a SQLite database automatically at `instance/users.db`.

## Endpoints

- `GET /users` - list all users
- `POST /users` - create a user

Example create request:

```bash
curl -X POST http://127.0.0.1:5000/users \
  -H 'Content-Type: application/json' \
  -d '{"name":"Alice","email":"alice@example.com"}'
```

## Test

```bash
python -m unittest discover -s tests -v
```
