
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database import SessionLocal
from app.models import User

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_test_user():
    db = SessionLocal()
    db.query(User).filter(
        User.email == "shruthi@example.com"
    ).delete()
    db.commit()
    db.close()

    yield

    db = SessionLocal()
    db.query(User).filter(
        User.email == "shruthi@example.com"
    ).delete()
    db.commit()
    db.close()


def test_user_registration():
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Shruthi",
            "email": "shruthi@example.com",
            "password": "Test@123"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == "shruthi@example.com"


def test_duplicate_email_registration():
    client.post(
        "/api/auth/register",
        json={
            "name": "Shruthi",
            "email": "shruthi@example.com",
            "password": "Test@123"
        }
    )

    response = client.post(
        "/api/auth/register",
        json={
            "name": "Shruthi",
            "email": "shruthi@example.com",
            "password": "Test@123"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"


def test_registration_with_invalid_email():
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Shruthi",
            "email": "invalid-email",
            "password": "Test@123"
        }
    )

    assert response.status_code == 422


def test_user_login():
    # First, register the user
    client.post(
        "/api/auth/register",
        json={
            "name": "Shruthi",
            "email": "shruthi@example.com",
            "password": "Test@123"
        }
    )

    # Then, try to log in
    response = client.post(
        "/api/auth/login",
        json={
            "email": "shruthi@example.com",
            "password": "Test@123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"
def test_login_with_wrong_password():
    client.post(
        "/api/auth/register",
        json={
            "name": "Shruthi",
            "email": "shruthi@example.com",
            "password": "Test@123"
        }
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": "shruthi@example.com",
            "password": "Wrong@123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"
def test_access_profile_with_valid_token():
    client.post(
        "/api/auth/register",
        json={
            "name": "Shruthi",
            "email": "shruthi@example.com",
            "password": "Test@123"
        }
    )

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "shruthi@example.com",
            "password": "Test@123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "shruthi@example.com"
def test_access_profile_without_token():
    response = client.get("/api/auth/me")

    assert response.status_code == 401 


def test_access_profile_with_invalid_token():
    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": "Bearer invalid.fake.token"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid token"    