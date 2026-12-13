# Eventora – Test Report

## 1. Overview

This document describes the testing performed for the Eventora Event Ticket Booking System. Testing covered backend automated tests, Swagger API testing, frontend manual testing, authentication, authorization, event management, and ticket booking workflows.

## 2. Backend Automated Testing

**Testing Framework:** Pytest  
**API Testing:** FastAPI TestClient and HTTPX  
**Total Test Cases:** 31  
**Execution Result:** 31 tests passed

### 2.1 Authentication Tests – `test_auth.py`

| No. | Test Case | Expected Result |
|---|---|---|
| 1 | User registration | 201 Created |
| 2 | Duplicate email registration | 400 Bad Request |
| 3 | Registration with invalid email | 422 Unprocessable Entity |
| 4 | User login | 200 OK with access token |
| 5 | Login with incorrect password | 401 Unauthorized |
| 6 | Access profile with valid JWT token | 200 OK |
| 7 | Access profile without token | 401 Unauthorized |
| 8 | Access profile with invalid token | 401 Unauthorized |

### 2.2 Event Management Tests – `test_events.py`

| No. | Test Case | Expected Result |
|---|---|---|
| 9 | Admin can create an event | 201 Created |
| 10 | Admin cannot create an event with a duplicate event code | 400 Bad Request |
| 11 | Admin cannot create an event with a past date | 400 Bad Request |
| 12 | User can view upcoming events | 200 OK |
| 13 | Search events by category | 200 OK |
| 14 | Search events by name | 200 OK |
| 15 | Search events by venue | 200 OK |
| 16 | Search events by price range | 200 OK |
| 17 | Search events by date range | 200 OK |
| 18 | Admin can update event details | 200 OK |
| 19 | Normal user cannot update an event | 403 Forbidden |
| 20 | Admin can delete an event | 200 OK |

### 2.3 Ticket Booking and Seat Management Tests – `test_events.py`

| No. | Test Case | Expected Result |
|---|---|---|
| 21 | User can book event tickets | 201 Created |
| 22 | Booking rejected when seats are insufficient | 400 Bad Request |
| 23 | Available seats decrease after booking | Booking successful and seats reduced |
| 24 | Admin can add seats to an event | 200 OK |
| 25 | Normal user cannot add seats | 403 Forbidden |
| 26 | User can view their own bookings | 200 OK |
| 27 | User can cancel their own booking | 200 OK |
| 28 | Available seats are restored after cancellation | Cancellation successful and seats restored |
| 29 | User cannot cancel another user's booking | 403 Forbidden |
| 30 | User cannot cancel the same booking twice | 400 Bad Request |
| 31 | User cannot cancel a booking after the event starts | 400 Bad Request |

**Automated Testing Result:** All 31 test cases passed in the recorded test execution.

## 3. Swagger API Manual Testing

Manual API testing was performed using the FastAPI Swagger UI.

**Swagger URL:** https://eventora-backend-6suc.onrender.com/docs

### 3.1 Admin CRUD Operations

The following CRUD operations were tested using the admin account through FastAPI Swagger UI.

| No. | Operation | HTTP Method | API Endpoint | Expected/Actual Status Code | Result |
|---|---|---|---|---|---|
| 1 | Create Event | POST | `/api/events` | 201 Created | Passed |
| 2 | Retrieve Events | GET | `/api/events` | 200 OK | Passed |
| 3 | Update Event | PUT | `/api/events/{event_id}` | 200 OK | Passed |
| 4 | Delete Event | DELETE | `/api/events/{event_id}` | 204 No Content | Passed |

**CRUD Testing Result:** All four CRUD operations were successfully tested using the admin account.

The DELETE operation returned `204 No Content`, indicating successful deletion without a response body.

### 3.2 Role-Based Access Control

The following operations were tested using a normal user account to verify admin-only permissions.

| No. | Test Case | Actual Response | Result |
|---|---|---|---|
| 1 | Normal user attempts to create an event | 403 Forbidden | Passed |
| 2 | Normal user attempts to update an event | 403 Forbidden | Passed |
| 3 | Normal user attempts to delete an event | 403 Forbidden | Passed |
| 4 | Normal user attempts to add event seats | 403 Forbidden | Passed |

### 3.3 Booking Restriction Tests

| No. | Test Case | Actual Response | Result |
|---|---|---|---|
| 1 | Attempt to book more tickets than available seats | 400 Bad Request | Passed |
| 2 | Another user attempts to cancel a booking they do not own | 403 Forbidden | Passed |

**Swagger Testing Result:** The CRUD operations, role-based permissions, and booking restrictions listed above were successfully tested.

## 4. Frontend Manual Testing

The following frontend features were manually tested:

| No. | Feature | Testing Description |
|---|---|---|
| 1 | Homepage | Verified homepage loading and event display. |
| 2 | Event Listing | Checked that available events were displayed. |
| 3 | User Registration | Tested new user registration. |
| 4 | User Login | Tested login functionality. |
| 5 | Event Search | Checked event search functionality. |
| 6 | Event Filters | Tested available event filtering options. |
| 7 | Ticket Booking | Tested the ticket booking workflow. |
| 8 | My Bookings | Verified the user's booking details. |
| 9 | Booking Cancellation | Tested cancellation functionality. |
| 10 | Booking Status | Verified booking status updates. |
| 11 | Seat Availability | Checked seat restoration after cancellation. |
| 12 | API Integration | Verified frontend and backend communication. |

**Frontend Testing Result:** The listed frontend features were manually tested and worked as expected.

## 5. Test Environment and Tools

- Python
- FastAPI
- Pytest
- FastAPI TestClient
- HTTPX
- SQLite
- React
- Swagger UI
- Visual Studio Code
- Render

## 6. Conclusion

The Eventora Event Ticket Booking System was tested through automated backend tests, manual Swagger API testing, and frontend functional testing.

The backend automated test suite completed successfully with 31 passing test cases. Manual testing verified the event CRUD operations, authentication, role-based access control, ticket booking restrictions, and frontend booking workflows.

The testing process helped verify the main application functionalities, API responses, user permissions, and booking-related business rules.