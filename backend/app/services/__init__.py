from sqlalchemy.orm import Session
from passlib.context import CryptContext

from app.models import User
from app.schemas import UserRegister
from datetime import datetime, timezone
from app.schemas import EventCreate
from app.models import Booking, Event

import os
from dotenv import load_dotenv
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is missing from environment variables")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def register_user(user_data: UserRegister, db: Session):
    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        return None

    hashed_password = pwd_context.hash(user_data.password)

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

from jose import jwt
from datetime import datetime, timedelta, timezone

from app.schemas import UserLogin


ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def login_user(user_data: UserLogin, db: Session):
    user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if not user:
        return None

    password_is_valid = pwd_context.verify(
        user_data.password,
        user.hashed_password
    )

    if not password_is_valid:
        return None
        # Promote the configured admin account after successful login
    admin_email = os.getenv("ADMIN_EMAIL")

    if (
        admin_email
        and user.email.lower() == admin_email.strip().lower()
        and user.role != "admin"
    ):
        user.role = "admin"
        db.commit()
        db.refresh(user)
        
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    token_data = {
        "sub": str(user.id),
        "exp": expire
    }

    access_token = jwt.encode(
        token_data,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return access_token


def create_event(event_data: EventCreate, db: Session):
    # Check whether the event code already exists
    existing_event = db.query(Event).filter(
        Event.event_code == event_data.event_code
    ).first()

    if existing_event:
        return None

    # Reject events scheduled in the past
    event_date = event_data.date_time

    if event_date.tzinfo is None:
        event_date = event_date.replace(tzinfo=timezone.utc)

    if event_date <= datetime.now(timezone.utc):
        return False

    # Create the event
    new_event = Event(
        event_code=event_data.event_code,
        name=event_data.name,
        venue=event_data.venue,
        category=event_data.category,
        date_time=event_data.date_time,
        ticket_price=event_data.ticket_price,
        seats_available=event_data.seats_available
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return new_event
def get_upcoming_events(db: Session):
    current_time = datetime.now(timezone.utc)

    events = db.query(Event).filter(
        Event.date_time > current_time.replace(tzinfo=None)
    ).order_by(Event.date_time.asc()).all()

    return events


def search_events(
    db: Session,
    name=None,
    venue=None,
    category=None,
    start_date=None,
    end_date=None,
    min_price=None,
    max_price=None
):
    query = db.query(Event)

    if name:
        query = query.filter(Event.name.ilike(f"%{name}%"))

    if venue:
        query = query.filter(Event.venue.ilike(f"%{venue}%"))

    if category:
        query = query.filter(Event.category.ilike(f"%{category}%"))

    if start_date:
        query = query.filter(Event.date_time >= start_date)

    if end_date:
        query = query.filter(Event.date_time <= end_date)

    if min_price is not None:
        query = query.filter(Event.ticket_price >= min_price)

    if max_price is not None:
        query = query.filter(Event.ticket_price <= max_price)

    return query.order_by(Event.date_time.asc()).all()
def update_event(event_id, event_data, db: Session):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if event is None:
        return None

    event.name = event_data.name
    event.venue = event_data.venue
    event.category = event_data.category
    event.date_time = event_data.date_time
    event.ticket_price = event_data.ticket_price
    event.seats_available = event_data.seats_available

    db.commit()
    db.refresh(event)

    return event

def delete_event(event_id, db: Session):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if event is None:
        return None

    db.delete(event)
    db.commit()

    return event    
def create_booking(event_id, booking_data, user_id, db):
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        return None

    event_date = event.date_time

    if event_date.tzinfo is None:
        event_date = event_date.replace(tzinfo=timezone.utc)

    if event_date <= datetime.now(timezone.utc):
        return False

    if booking_data.ticket_count > event.seats_available:
        return False

    total_price = event.ticket_price * booking_data.ticket_count

    booking = Booking(
        user_id=user_id,
        event_id=event_id,
        ticket_count=booking_data.ticket_count,
        total_price=total_price,
        status="confirmed"
    )

    event.seats_available -= booking_data.ticket_count

    db.add(booking)
    db.commit()
    db.refresh(booking)

    return booking
def add_event_seats(event_id, seats, db):
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        return None

    event.seats_available += seats

    db.commit()
    db.refresh(event)

    return event

def get_user_bookings(user_id, db):
    bookings = (
        db.query(Booking)
        .filter(Booking.user_id == user_id)
        .order_by(Booking.booking_time.desc())
        .all()
    )

    return bookings
def cancel_booking(booking_id, user_id, db):
    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        return None

    if booking.user_id != user_id:
        return "unauthorized"

    if booking.status == "cancelled":
        return "already_cancelled"

    event = db.query(Event).filter(
        Event.id == booking.event_id
    ).first()

    if not event:
        return None

    event_date = event.date_time

    if event_date.tzinfo is None:
        event_date = event_date.replace(tzinfo=timezone.utc)

    if event_date <= datetime.now(timezone.utc):
        return "event_started"

    booking.status = "cancelled"
    event.seats_available += booking.ticket_count

    db.commit()
    db.refresh(booking)

    return booking