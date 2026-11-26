import uuid

from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


# TEST 1: HEALTH CHECK

def test_health_check():

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json()["status"] == "healthy"


# TEST 2: CUSTOMER REGISTRATION

def test_customer_registration():

    email = f"{uuid.uuid4().hex}@example.com"

    response = client.post(

        "/auth/register",

        json={

            "name": "Test Customer",

            "email": email,

            "password": "StrongPass123"

        }

    )

    assert response.status_code == 201


# TEST 3: CUSTOMER LOGIN

def test_customer_login():

    email = f"{uuid.uuid4().hex}@example.com"

    client.post(

        "/auth/register",

        json={

            "name": "Login Customer",

            "email": email,

            "password": "StrongPass123"

        }

    )

    response = client.post(

        "/auth/login",

        json={

            "email": email,

            "password": "StrongPass123"

        }

    )

    assert response.status_code == 200

    assert "access_token" in response.json()


# TEST 4: INVALID REGISTRATION

def test_invalid_registration():

    response = client.post(

        "/auth/register",

        json={

            "name": "A",

            "email": "wrong-email",

            "password": "123"

        }

    )

    assert response.status_code == 422


# TEST 5: INVALID LOGIN

def test_invalid_login():

    response = client.post(

        "/auth/login",

        json={

            "email": "unknown@example.com",

            "password": "WrongPassword123"

        }

    )

    assert response.status_code == 401