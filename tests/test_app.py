import unittest

from app import create_app, reset_database


class UsersApiTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.app = create_app("sqlite:///:memory:")
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()
        reset_database(self.app)

    def test_root_route_returns_api_landing_page(self) -> None:
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Flask Users API is running", response.data)
        self.assertIn(b"GET /users", response.data)

    def test_get_users_returns_empty_list_initially(self) -> None:
        response = self.client.get("/users")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"users": []})

    def test_post_users_creates_user(self) -> None:
        response = self.client.post(
            "/users",
            json={"name": "Alice", "email": "alice@example.com"},
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.get_json(),
            {"id": 1, "name": "Alice", "email": "alice@example.com"},
        )

    def test_get_users_returns_created_user(self) -> None:
        self.client.post(
            "/users",
            json={"name": "Alice", "email": "alice@example.com"},
        )

        response = self.client.get("/users")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {
                "users": [
                    {"id": 1, "name": "Alice", "email": "alice@example.com"}
                ]
            },
        )

    def test_post_users_requires_name(self) -> None:
        response = self.client.post("/users", json={"email": "alice@example.com"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "Name is required"})

    def test_post_users_requires_email(self) -> None:
        response = self.client.post("/users", json={"name": "Alice"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "Email is required"})

    def test_post_users_requires_json(self) -> None:
        response = self.client.post("/users", data="name=Alice")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "Request body must be JSON"})

    def test_post_users_rejects_duplicate_email(self) -> None:
        self.client.post(
            "/users",
            json={"name": "Alice", "email": "alice@example.com"},
        )

        response = self.client.post(
            "/users",
            json={"name": "Alicia", "email": "ALICE@example.com"},
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.get_json(), {"error": "Email already exists"})


if __name__ == "__main__":
    unittest.main()
