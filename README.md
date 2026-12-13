# Eventora – Event Ticket Booking System

## 1. Project Overview

Eventora is a web-based event ticket booking application that allows users to discover upcoming events, search and filter events, book tickets, and manage their bookings.

The application provides user authentication and administrative functionality for managing events. It is built using FastAPI for the backend, React for the frontend, and SQLite for data storage.

## 2. Live Application

- **Frontend:** https://eventora-frontend-scpu.onrender.com
- **Backend:** https://eventora-backend-6suc.onrender.com
- **Swagger API Documentation:** https://eventora-backend-6suc.onrender.com/docs
- **GitHub Repository:** https://github.com/Shruthi932/Eventora---Event-Management-System

## 3. Features

### User Features
- User registration and login.
- Secure password hashing and JWT-based authentication.
- Browse upcoming events.
- Search events by name, venue, and category.
- Filter events by date and ticket price.
- Book one or more tickets.
- View personal booking history.
- Cancel bookings before the event starts.
- Automatically restore available seats after cancellation.

### Admin Features
- Create new events.
- Update existing event details.
- Delete events.
- Add additional seats to existing events.

### Booking Validations
- Prevent booking more tickets than available seats.
- Reject bookings for past events.
- Prevent users from cancelling another user's booking.
- Prevent duplicate cancellations.
- Store booking details, ticket count, total price, booking time, and status.

## 4. Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, JavaScript, HTML, CSS |
| Frontend Tool | Vite |
| Backend | Python, FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Authentication | JWT |
| Password Security | Passlib, bcrypt |
| API Documentation | Swagger UI |
| Testing | Pytest, HTTPX |
| Version Control | Git, GitHub |
| Deployment | Render |

## 5. Project Structure

```text
eventora/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── database.py
│   │   └── main.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_auth.py
│   │   └── test_events.py
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── api.js
│   └── package.json
│
├── screenshots/
├── prompts/
├── README.md
├── TEST_REPORT.md
└── .gitignore
```

## 6. Installation and Setup

### Prerequisites

- Python 3.11
- Node.js and npm
- Git

### Backend Setup

Open a terminal and navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Start the backend server:

```bash
uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

### Frontend Setup

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the frontend development server:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## 7. API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a user |
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/token` | Obtain OAuth2 access token |
| GET | `/api/auth/me` | Get current user details |

### Events

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/events` | Create an event (Admin) |
| GET | `/api/events` | View upcoming events |
| GET | `/api/events/search` | Search and filter events |
| PUT | `/api/events/{event_id}` | Update an event (Admin) |
| DELETE | `/api/events/{event_id}` | Delete an event (Admin) |
| POST | `/api/events/{event_id}/book` | Book event tickets |
| POST | `/api/events/{event_id}/add-seats` | Add seats (Admin) |

### Bookings

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/bookings/me` | View personal bookings |
| POST | `/api/bookings/{booking_id}/cancel` | Cancel a booking |

## 8. Database

Eventora uses SQLite with SQLAlchemy ORM for data storage.

The database contains three main entities:

- **Users:** Stores user details, email, hashed password, and role.
- **Events:** Stores event information, date, venue, category, ticket price, and available seats.
- **Bookings:** Stores user bookings, event references, ticket count, total price, booking timestamp, and booking status.

## 9. Testing

Backend testing was performed using Pytest and HTTPX.

### Automated Testing

The backend automated test suite contains 31 test cases.

- 8 authentication tests.
- 12 event management tests.
- 11 ticket booking and seat management tests.

**Result: 31 tests passed.**

### Manual API Testing

Manual API testing was performed using FastAPI Swagger UI.

The following CRUD operations were tested using the admin account:

| Operation | HTTP Method | Response |
|---|---|---|
| Create Event | POST | 201 Created |
| Retrieve Events | GET | 200 OK |
| Update Event | PUT | 200 OK |
| Delete Event | DELETE | 204 No Content |

Additional manual tests covered:

- Admin-only event management permissions.
- Normal user access restrictions.
- Booking beyond available seat limits.
- Prevention of booking cancellation by another user.

### Frontend Manual Testing

Frontend functionality was manually tested, including:

- Homepage and event listing.
- User registration and login.
- Event search and filters.
- Ticket booking.
- My Bookings page.
- Booking cancellation.
- Booking status updates.
- Seat restoration after cancellation.
- Frontend and backend API integration.

Refer to `TEST_REPORT.md` for the detailed testing documentation.

## 10. Application Screenshots

### Eventora Homepage

![Homepage](screenshots/Homepage.png)

### Explore Events

![Events](screenshots/eventlist.png)

### Event Search and Filters

![Search and Filters](screenshots/search.png)

### Login and Registration

![Authentication](screenshots/sign up.png)

### My Bookings

![My Bookings](screenshots/mybookings.png)

### API Documentation

![Swagger UI](screenshots/swagger.png)

### Test Cases

![Test Case](screenshots/testcase.png)

## 11. AI Usage

AI tools were used as development assistants during this project.

They supported activities such as:

- Understanding project requirements and planning the application structure.
- Assistance with backend and frontend implementation.
- Understanding API integration and authentication.
- Debugging errors and improving code.
- Preparing and reviewing test cases.
- Improving project documentation.

AI-generated suggestions were reviewed and tested during development. I also used the application and API documentation to verify functionality and understand the implementation.

## 12. Future Improvements

- Add online payment integration.
- Introduce email booking confirmations.
- Add an admin dashboard for event analytics.
- Improve automated frontend testing.

---

**Project:** Eventora – Event Ticket Booking System  
**Backend:** FastAPI  
**Frontend:** React.js  
**Database:** SQLite  
**Deployment:** Render