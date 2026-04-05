from __future__ import annotations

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
    app.run(debug=True)
