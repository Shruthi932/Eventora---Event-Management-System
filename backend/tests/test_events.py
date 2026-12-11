
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database import SessionLocal
from app.models import User, Event, Booking

client = TestClient(app)


@pytest.fixture
def admin_token():
    email = "admin@example.com"

    test_event_codes = [
        "TEST-EVENT-001",
        "UPCOMING-001",
        "UPDATE-001",
        "UPDATE-002",
        "SEARCH-001",
        "SEARCH-002",
        "SEARCH-003",
        "SEARCH-004",
        "SEARCH-005",
        "DELETE-001",
        "BOOK-001",
        "BOOK-002",
        "BOOK-003",
        "BOOK-004",
        "BOOK-005",
        "BOOK-006",
        "BOOK-007",
        "BOOK-008",
        "BOOK-009",
        "BOOK-010",
        "BOOK-011"
]
    

    db = SessionLocal()

    test_user_emails = [
        "admin@example.com",
        "bookinguser@example.com",
        "normaluser@example.com"
    ]

    event_ids = [
        event.id
        for event in db.query(Event).filter(
            Event.event_code.in_(test_event_codes)
        ).all()
    ]

    user_ids = [
        user.id
        for user in db.query(User).filter(
            User.email.in_(test_user_emails)
        ).all()
    ]

    db.query(Booking).filter(
        Booking.event_id.in_(event_ids)
    ).delete(synchronize_session=False)

    db.query(Booking).filter(
        Booking.user_id.in_(user_ids)
    ).delete(synchronize_session=False)

    db.query(Event).filter(
        Event.event_code.in_(test_event_codes)
    ).delete(synchronize_session=False)

    db.query(User).filter(
        User.email.in_(test_user_emails)
    ).delete(synchronize_session=False)

    db.commit()
    db.close()

    # Register a user
    client.post(
        "/api/auth/register",
        json={
            "name": "Admin",
            "email": email,
            "password": "Admin@123"
        }
    )

    # Change the user's role to admin for this test
    db = SessionLocal()

    admin = db.query(User).filter(
        User.email == email
    ).first()

    admin.role = "admin"

    db.commit()
    db.close()

    # Log in as admin
    response = client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": "Admin@123"
        }
    )

    yield response.json()["access_token"]

    # Clean up after each test
    db = SessionLocal()

    event_ids = [
        event.id
        for event in db.query(Event).filter(
            Event.event_code.in_(test_event_codes)
        ).all()
    ]

    user_ids = [
        user.id
        for user in db.query(User).filter(
            User.email.in_(test_user_emails)
        ).all()
    ]

    db.query(Booking).filter(
        Booking.event_id.in_(event_ids)
    ).delete(synchronize_session=False)

    db.query(Booking).filter(
        Booking.user_id.in_(user_ids)
    ).delete(synchronize_session=False)

    db.query(Event).filter(
        Event.event_code.in_(test_event_codes)
    ).delete(synchronize_session=False)

    db.query(User).filter(
        User.email.in_(test_user_emails)
    ).delete(synchronize_session=False)

    db.commit()
    db.close()


def test_admin_can_create_event(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=10)

    response = client.post(
        "/api/events",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "event_code": "TEST-EVENT-001",
            "name": "Python Developer Workshop",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 500.0,
            "seats_available": 100
        }
    )

    assert response.status_code == 201
    assert response.json()["event_code"] == "TEST-EVENT-001"


def test_admin_cannot_create_duplicate_event_code(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=10)

    event_data = {
        "event_code": "TEST-EVENT-001",
        "name": "Python Developer Workshop",
        "venue": "Bangalore",
        "category": "Technology",
        "date_time": event_date.isoformat(),
        "ticket_price": 500.0,
        "seats_available": 100
    }

    headers = {
        "Authorization": f"Bearer {admin_token}"
    }

    first_response = client.post(
        "/api/events",
        headers=headers,
        json=event_data
    )

    second_response = client.post(
        "/api/events",
        headers=headers,
        json=event_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Event code already exists"


def test_admin_cannot_create_past_event(admin_token):
    event_date = datetime.now(timezone.utc) - timedelta(days=1)

    response = client.post(
        "/api/events",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "event_code": "PAST-EVENT-001",
            "name": "Old Python Workshop",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 500.0,
            "seats_available": 100
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Event date must be in the future"


def test_user_can_view_upcoming_events(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=10)

    response = client.post(
        "/api/events",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "event_code": "UPCOMING-001",
            "name": "Java Workshop",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 300.0,
            "seats_available": 50
        }
    )

    assert response.status_code == 201

    events_response = client.get("/api/events")

    assert events_response.status_code == 200
    assert any(
        event["event_code"] == "UPCOMING-001"
        for event in events_response.json()
    )


def test_user_can_search_events_by_category(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=15)

    response = client.post(
        "/api/events",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "event_code": "SEARCH-001",
            "name": "Python Workshop",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 500.0,
            "seats_available": 100
        }
    )

    assert response.status_code == 201

    search_response = client.get(
        "/api/events/search",
        params={"category": "Technology"}
    )

    assert search_response.status_code == 200
    assert any(
        event["event_code"] == "SEARCH-001"
        for event in search_response.json()
    )


def test_user_can_search_events_by_name(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=20)

    response = client.post(
        "/api/events",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "event_code": "SEARCH-002",
            "name": "Java Backend Workshop",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 400.0,
            "seats_available": 80
        }
    )

    assert response.status_code == 201

    search_response = client.get(
        "/api/events/search",
        params={"name": "Java Backend"}
    )

    assert search_response.status_code == 200
    assert any(
        event["event_code"] == "SEARCH-002"
        for event in search_response.json()
    )

def test_user_can_search_events_by_venue(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=25)

    response = client.post(
        "/api/events",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "event_code": "SEARCH-003",
            "name": "Spring Boot Workshop",
            "venue": "Mysore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 600.0,
            "seats_available": 60
        }
    )
    print("STATUS:", response.status_code)
    print("RESPONSE:", response.text)
    assert response.status_code == 201

    search_response = client.get(
        "/api/events/search",
        params={"venue": "Mysore"}
    )

    assert search_response.status_code == 200
    assert any(
        event["event_code"] == "SEARCH-003"
        for event in search_response.json()
    )

def test_user_can_search_events_by_price_range(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=30)

    response = client.post(
        "/api/events",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "event_code": "SEARCH-004",
            "name": "Advanced Java Workshop",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 750.0,
            "seats_available": 50
        }
    )

    assert response.status_code == 201

    search_response = client.get(
        "/api/events/search",
        params={
            "min_price": 500,
            "max_price": 1000
        }
    )

    assert search_response.status_code == 200
    assert any(
        event["event_code"] == "SEARCH-004"
        for event in search_response.json()
    )
def test_user_can_search_events_by_date_range(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=40)

    response = client.post(
        "/api/events",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "event_code": "SEARCH-005",
            "name": "Python Workshop",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 800.0,
            "seats_available": 40
        }
    )

    assert response.status_code == 201

    start_date = datetime.now(timezone.utc) + timedelta(days=35)
    end_date = datetime.now(timezone.utc) + timedelta(days=45)

    search_response = client.get(
        "/api/events/search",
        params={
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        }
    )

    assert search_response.status_code == 200
    assert any(
        event["event_code"] == "SEARCH-005"
        for event in search_response.json()
    )
def test_admin_can_update_event(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=50)

    create_response = client.post(
        "/api/events",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "event_code": "UPDATE-001",
            "name": "Java Workshop",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 500.0,
            "seats_available": 50
        }
    )

    assert create_response.status_code == 201

    event_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/events/{event_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": "Advanced Java Workshop",
            "venue": "Mysore",
            "category": "Programming",
            "date_time": event_date.isoformat(),
            "ticket_price": 750.0,
            "seats_available": 40
        }
    )

    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Advanced Java Workshop"
    assert update_response.json()["venue"] == "Mysore"
    assert update_response.json()["ticket_price"] == 750.0

def test_normal_user_cannot_update_event(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=50)

    # Create an event as admin
    create_response = client.post(
        "/api/events",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "event_code": "UPDATE-002",
            "name": "Java Workshop",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 500.0,
            "seats_available": 50
        }
    )

    assert create_response.status_code == 201

    event_id = create_response.json()["id"]

    # Register a normal user
    client.post(
        "/api/auth/register",
        json={
            "name": "Normal User",
            "email": "normaluser@example.com",
            "password": "password123"
        }
    )

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "normaluser@example.com",
            "password": "password123"
        }
    )

    user_token = login_response.json()["access_token"]

    # Try to update the event as a normal user
    update_response = client.put(
        f"/api/events/{event_id}",
        headers={
            "Authorization": f"Bearer {user_token}"
        },
        json={
            "name": "Updated Workshop",
            "venue": "Mysore",
            "category": "Programming",
            "date_time": event_date.isoformat(),
            "ticket_price": 750.0,
            "seats_available": 40
        }
    )

    assert update_response.status_code == 403

def test_admin_can_delete_event(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=60)

    # Create an event
    create_response = client.post(
        "/api/events",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "event_code": "DELETE-001",
            "name": "Python Workshop",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 600.0,
            "seats_available": 40
        }
    )

    assert create_response.status_code == 201

    event_id = create_response.json()["id"]

    # Delete the event
    delete_response = client.delete(
        f"/api/events/{event_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    assert delete_response.status_code == 200

    # Verify the event is deleted
    events_response = client.get("/api/events")

    assert all(
        event["id"] != event_id
        for event in events_response.json()
    )  

def test_user_can_book_event(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=60)

    # Admin creates an event
    create_response = client.post(
        "/api/events",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "event_code": "BOOK-001",
            "name": "Python Workshop",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 500.0,
            "seats_available": 20
        }
    )

    assert create_response.status_code == 201
    event_id = create_response.json()["id"]

    # Register a normal user
    client.post(
        "/api/auth/register",
        json={
            "name": "Booking User",
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    # Log in
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    user_token = login_response.json()["access_token"]

    # Book 2 tickets
    booking_response = client.post(
        f"/api/events/{event_id}/book",
        headers={
            "Authorization": f"Bearer {user_token}"
        },
        json={
            "ticket_count": 2
        }
    )

    assert booking_response.status_code == 201
    assert booking_response.json()["ticket_count"] == 2
    assert booking_response.json()["total_price"] == 1000.0
    assert booking_response.json()["status"] == "confirmed"
def test_booking_rejected_when_seats_are_insufficient(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=60)

    create_response = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "BOOK-002",
            "name": "Java Workshop",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 500.0,
            "seats_available": 2
        }
    )

    assert create_response.status_code == 201
    event_id = create_response.json()["id"]

    client.post(
        "/api/auth/register",
        json={
            "name": "Booking User",
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    user_token = login_response.json()["access_token"]

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"ticket_count": 3}
    )

    assert booking_response.status_code == 400 

def test_booking_reduces_available_seats(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=60)

    create_response = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "BOOK-003",
            "name": "Python Conference",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 300.0,
            "seats_available": 10
        }
    )

    assert create_response.status_code == 201
    event_id = create_response.json()["id"]

    client.post(
        "/api/auth/register",
        json={
            "name": "Booking User",
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    user_token = login_response.json()["access_token"]

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"ticket_count": 3}
    )

    assert booking_response.status_code == 201

    events_response = client.get("/api/events")

    booked_event = next(
        event for event in events_response.json()
        if event["id"] == event_id
    )

    assert booked_event["seats_available"] == 7   

def test_admin_can_add_seats(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=60)

    create_response = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "BOOK-004",
            "name": "Java Developer Meetup",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 400.0,
            "seats_available": 10
        }
    )

    assert create_response.status_code == 201
    event_id = create_response.json()["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"seats": 5}
    )

    assert response.status_code == 200
    assert response.json()["seats_available"] == 15  

def test_normal_user_cannot_add_seats(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=60)

    create_response = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "BOOK-005",
            "name": "Spring Boot Workshop",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 500.0,
            "seats_available": 10
        }
    )

    assert create_response.status_code == 201
    event_id = create_response.json()["id"]

    client.post(
        "/api/auth/register",
        json={
            "name": "Booking User",
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    user_token = login_response.json()["access_token"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"seats": 5}
    )

    assert response.status_code == 403

def test_user_can_view_own_bookings(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=60)

    create_response = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "BOOK-006",
            "name": "Python Developer Meetup",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 600.0,
            "seats_available": 10
        }
    )

    assert create_response.status_code == 201
    event_id = create_response.json()["id"]

    client.post(
        "/api/auth/register",
        json={
            "name": "Booking User",
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    user_token = login_response.json()["access_token"]

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"ticket_count": 2}
    )

    assert booking_response.status_code == 201

    response = client.get(
        "/api/bookings/me",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["ticket_count"] == 2
    assert response.json()[0]["total_price"] == 1200.0

def test_user_can_cancel_own_booking(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=60)

    create_response = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "BOOK-007",
            "name": "Java Conference",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 500.0,
            "seats_available": 10
        }
    )

    assert create_response.status_code == 201
    event_id = create_response.json()["id"]

    client.post(
        "/api/auth/register",
        json={
            "name": "Booking User",
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    user_token = login_response.json()["access_token"]

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"ticket_count": 2}
    )

    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]

    cancel_response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    assert cancel_response.status_code == 200
    assert cancel_response.json()["status"] == "cancelled"
def test_cancellation_restores_available_seats(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=60)

    create_response = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "BOOK-008",
            "name": "Java Technology Summit",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 500.0,
            "seats_available": 10
        }
    )

    assert create_response.status_code == 201
    event_id = create_response.json()["id"]

    client.post(
        "/api/auth/register",
        json={
            "name": "Booking User",
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    user_token = login_response.json()["access_token"]

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"ticket_count": 3}
    )

    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]

    cancel_response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    assert cancel_response.status_code == 200

    events_response = client.get("/api/events")

    booked_event = next(
        event for event in events_response.json()
        if event["id"] == event_id
    )

    assert booked_event["seats_available"] == 10


def test_user_cannot_cancel_another_users_booking(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=60)

    create_response = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "BOOK-009",
            "name": "Python Developer Conference",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 500.0,
            "seats_available": 10
        }
    )

    assert create_response.status_code == 201
    event_id = create_response.json()["id"]

    # Register the booking owner
    client.post(
        "/api/auth/register",
        json={
            "name": "Booking User",
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    # Register another user
    client.post(
        "/api/auth/register",
        json={
            "name": "Normal User",
            "email": "normaluser@example.com",
            "password": "password123"
        }
    )

    # Log in as the booking owner
    owner_login = client.post(
        "/api/auth/login",
        json={
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )
    owner_token = owner_login.json()["access_token"]

    # Owner creates a booking
    booking_response = client.post(
        f"/api/events/{event_id}/book",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={"ticket_count": 2}
    )

    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]

    # Log in as another user
    other_login = client.post(
        "/api/auth/login",
        json={
            "email": "normaluser@example.com",
            "password": "password123"
        }
    )
    other_token = other_login.json()["access_token"]

    # Another user tries to cancel the booking
    cancel_response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {other_token}"}
    )

    assert cancel_response.status_code == 403

def test_user_cannot_cancel_booking_twice(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=60)

    create_response = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "BOOK-010",
            "name": "Java Developer Conference",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 500.0,
            "seats_available": 10
        }
    )

    assert create_response.status_code == 201
    event_id = create_response.json()["id"]

    client.post(
        "/api/auth/register",
        json={
            "name": "Booking User",
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )
    user_token = login_response.json()["access_token"]

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"ticket_count": 2}
    )

    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]

    headers = {"Authorization": f"Bearer {user_token}"}

    first_cancel = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=headers
    )
    assert first_cancel.status_code == 200

    second_cancel = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=headers
    )

    assert second_cancel.status_code == 400

def test_user_cannot_cancel_booking_after_event_starts(admin_token):
    event_date = datetime.now(timezone.utc) + timedelta(days=60)

    create_response = client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "BOOK-011",
            "name": "Software Technology Conference",
            "venue": "Bangalore",
            "category": "Technology",
            "date_time": event_date.isoformat(),
            "ticket_price": 500.0,
            "seats_available": 10
        }
    )

    assert create_response.status_code == 201
    event_id = create_response.json()["id"]

    client.post(
        "/api/auth/register",
        json={
            "name": "Booking User",
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "bookinguser@example.com",
            "password": "password123"
        }
    )
    user_token = login_response.json()["access_token"]

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"ticket_count": 2}
    )

    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]

    # Change the event date to the past
    db = SessionLocal()
    event = db.query(Event).filter(Event.id == event_id).first()
    event.date_time = datetime.now(timezone.utc) - timedelta(days=1)
    db.commit()
    db.close()

    cancel_response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    assert cancel_response.status_code == 400
