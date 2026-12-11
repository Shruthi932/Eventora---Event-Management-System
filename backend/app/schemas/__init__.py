from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from pydantic import Field

class UserRegister(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)
class UserLogin(BaseModel):
    email: EmailStr
    password: str    

class EventCreate(BaseModel):
    event_code: str = Field(min_length=3, max_length=50)
    name: str = Field(min_length=2, max_length=150)
    venue: str = Field(min_length=2, max_length=200)
    category: str = Field(min_length=2, max_length=100)
    date_time: datetime
    ticket_price: float = Field(gt=0)
    seats_available: int = Field(ge=1) 
class EventUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    venue: str = Field(min_length=2, max_length=200)
    category: str = Field(min_length=2, max_length=100)
    date_time: datetime
    ticket_price: float = Field(gt=0)
    seats_available: int = Field(ge=1)  

class BookingCreate(BaseModel):
    ticket_count: int = Field(ge=1)