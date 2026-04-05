from __future__ import annotations

import os
from http import HTTPStatus
from pathlib import Path

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)

    def to_dict(self) -> dict[str, object]:
        return {"id": self.id, "name": self.name, "email": self.email}


def create_app(database_uri: str | None = None) -> Flask:
    app = Flask(__name__)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        database_uri or f"sqlite:///{Path(app.instance_path) / 'users.db'}"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    with app.app_context():
        db.create_all()

    def error(message: str, status: HTTPStatus):
        response = jsonify({"error": message})
        response.status_code = status
        return response

    @app.get("/")
    def index():
        return """
        <!DOCTYPE html>
        <html lang=\"en\">
          <head>
            <meta charset=\"UTF-8\" />
            <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" />
            <title>Flask Users API</title>
            <style>
              body {
                margin: 0;
                min-height: 100vh;
                display: grid;
                place-items: center;
                background: linear-gradient(180deg, #020617 0%, #0f172a 100%);
                color: #e2e8f0;
                font-family: Inter, Arial, sans-serif;
              }
              .card {
                max-width: 760px;
                margin: 24px;
                padding: 32px;
                border-radius: 20px;
                background: rgba(15, 23, 42, 0.95);
                border: 1px solid rgba(148, 163, 184, 0.2);
                box-shadow: 0 24px 80px rgba(2, 6, 23, 0.45);
              }
              h1 {
                margin-top: 0;
                font-size: 2rem;
              }
              p, li {
                line-height: 1.65;
                color: #cbd5e1;
              }
              code {
                color: #7dd3fc;
              }
              a {
                color: #38bdf8;
              }
            </style>
          </head>
          <body>
            <main class=\"card\">
              <h1>Flask Users API is running</h1>
              <p>
                This app is backed by SQLite and exposes two main endpoints:
              </p>
              <ul>
                <li><code>GET /users</code> - list users</li>
                <li><code>POST /users</code> - create a user</li>
              </ul>
              <p>
                Example create request:
                <code>curl -X POST http://HOST/users -H 'Content-Type: application/json' -d '{\"name\":\"Alice\",\"email\":\"alice@example.com\"}'</code>
              </p>
            </main>
          </body>
        </html>
        """

    @app.get("/users")
    def get_users():
        users = User.query.order_by(User.id.asc()).all()
        return jsonify({"users": [user.to_dict() for user in users]})

    @app.post("/users")
    def create_user():
        if not request.is_json:
            return error("Request body must be JSON", HTTPStatus.BAD_REQUEST)

        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return error("Request body must be a JSON object", HTTPStatus.BAD_REQUEST)

        name = payload.get("name")
        email = payload.get("email")

        if not isinstance(name, str) or not name.strip():
            return error("Name is required", HTTPStatus.BAD_REQUEST)

        if not isinstance(email, str) or not email.strip():
            return error("Email is required", HTTPStatus.BAD_REQUEST)

        normalized_email = email.strip().lower()
        if User.query.filter_by(email=normalized_email).first() is not None:
            return error("Email already exists", HTTPStatus.CONFLICT)

        user = User(name=name.strip(), email=normalized_email)
        db.session.add(user)
        db.session.commit()

        response = jsonify(user.to_dict())
        response.status_code = HTTPStatus.CREATED
        return response

    return app


def reset_database(app: Flask) -> None:
    with app.app_context():
        db.session.remove()
        db.drop_all()
        db.create_all()


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
