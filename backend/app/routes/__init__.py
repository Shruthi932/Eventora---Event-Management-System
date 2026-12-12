
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Body
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import User
from app.schemas import (
    UserRegister,
    UserLogin,
    EventCreate,
    EventUpdate,
    BookingCreate
)
from app.services.auth import get_current_user
from app.services import (
    register_user,
    login_user,
    create_event,
    get_upcoming_events,
    search_events,
    update_event,
    delete_event,
    create_booking,
    add_event_seats,
    get_user_bookings,
    cancel_booking
)

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------- AUTHENTICATION ----------------

@router.post("/api/auth/register", status_code=201)
def register(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):
    new_user = register_user(user_data, db)

    if new_user is None:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    return {
        "message": "User registered successfully",
        "email": new_user.email
    }


# JSON login for React frontend
@router.post("/api/auth/login")
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    access_token = login_user(user_data, db)

    if access_token is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# Form-data login for Swagger Authorize
@router.post("/api/auth/token")
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    token = login_user(
        UserLogin(
            email=form_data.username,
            password=form_data.password
        ),
        db
    )

    if token is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


@router.get("/api/auth/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role
    }


# ---------------- EVENTS ----------------

@router.post("/api/events", status_code=201)
def create_new_event(
    event_data: EventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admins can create events"
        )

    new_event = create_event(event_data, db)

    if new_event is None:
        raise HTTPException(
            status_code=400,
            detail="Event code already exists"
        )

    if new_event is False:
        raise HTTPException(
            status_code=400,
            detail="Event date must be in the future"
        )

    return {
        "message": "Event created successfully",
        "id": new_event.id,
        "event_code": new_event.event_code,
        "name": new_event.name,
        "venue": new_event.venue,
        "category": new_event.category,
        "date_time": new_event.date_time,
        "ticket_price": new_event.ticket_price,
        "seats_available": new_event.seats_available
    }


@router.get("/api/events")
def list_upcoming_events(
    db: Session = Depends(get_db)
):
    events = get_upcoming_events(db)

    return [
        {
            "id": event.id,
            "event_code": event.event_code,
            "name": event.name,
            "venue": event.venue,
            "category": event.category,
            "date_time": event.date_time,
            "ticket_price": event.ticket_price,
            "seats_available": event.seats_available
        }
        for event in events
    ]


@router.get("/api/events/search")
def search_events_route(
    name: Optional[str] = None,
    venue: Optional[str] = None,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    db: Session = Depends(get_db)
):
    events = search_events(
        db=db,
        name=name,
        venue=venue,
        category=category,
        start_date=start_date,
        end_date=end_date,
        min_price=min_price,
        max_price=max_price
    )

    return [
        {
            "id": event.id,
            "event_code": event.event_code,
            "name": event.name,
            "venue": event.venue,
            "category": event.category,
            "date_time": event.date_time,
            "ticket_price": event.ticket_price,
            "seats_available": event.seats_available
        }
        for event in events
    ]


@router.put("/api/events/{event_id}")
def update_event_route(
    event_id: int,
    event_data: EventUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admins can update events"
        )

    updated_event = update_event(event_id, event_data, db)

    if updated_event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return {
        "id": updated_event.id,
        "event_code": updated_event.event_code,
        "name": updated_event.name,
        "venue": updated_event.venue,
        "category": updated_event.category,
        "date_time": updated_event.date_time,
        "ticket_price": updated_event.ticket_price,
        "seats_available": updated_event.seats_available
    }


@router.delete("/api/events/{event_id}")
def delete_event_route(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admins can delete events"
        )

    deleted_event = delete_event(event_id, db)

    if deleted_event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return {
        "message": "Event deleted successfully",
        "event_id": deleted_event.id
    }


# ---------------- BOOKINGS ----------------

@router.post("/api/events/{event_id}/book", status_code=201)
def book_event(
    event_id: int,
    booking_data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    booking = create_booking(
        event_id,
        booking_data,
        current_user.id,
        db
    )

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    if booking is False:
        raise HTTPException(
            status_code=400,
            detail="Event is in the past or not enough seats are available"
        )

    return {
        "id": booking.id,
        "event_id": booking.event_id,
        "ticket_count": booking.ticket_count,
        "total_price": booking.total_price,
        "status": booking.status
    }


@router.post("/api/events/{event_id}/add-seats")
def add_seats(
    event_id: int,
    seats: int = Body(..., embed=True, gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admins can add seats"
        )

    event = add_event_seats(event_id, seats, db)

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return {
        "message": "Seats added successfully",
        "event_id": event.id,
        "seats_available": event.seats_available
    }


@router.get("/api/bookings/me")
def my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    bookings = get_user_bookings(current_user.id, db)

    return [
        {
            "id": booking.id,
            "event_id": booking.event_id,
            "ticket_count": booking.ticket_count,
            "total_price": booking.total_price,
            "booking_time": booking.booking_time,
            "status": booking.status
        }
        for booking in bookings
    ]


@router.post("/api/bookings/{booking_id}/cancel")
def cancel_user_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = cancel_booking(
        booking_id,
        current_user.id,
        db
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Booking or event not found"
        )

    if result == "unauthorized":
        raise HTTPException(
            status_code=403,
            detail="You can only cancel your own bookings"
        )

    if result == "already_cancelled":
        raise HTTPException(
            status_code=400,
            detail="Booking is already cancelled"
        )

    if result == "event_started":
        raise HTTPException(
            status_code=400,
            detail="Cannot cancel booking after the event has started"
        )

    return {
        "message": "Booking cancelled successfully",
        "booking_id": result.id,
        "status": result.status
    }
