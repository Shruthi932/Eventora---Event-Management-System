# Eventora – Test Report

## 1. Overview

This document summarizes the testing performed for the Eventora Event Ticket Booking System.

## 2. Backend Automated Testing

**Testing Framework:** Pytest
**API Testing:** FastAPI TestClient and HTTPX
**Result:** 31 tests passed

### Authentication Tests
- User registration
- Duplicate email validation
- Invalid email validation
- User login
- Incorrect password handling
- JWT token validation
- Unauthorized access handling

### Event Management Tests
- Admin event creation
- Duplicate event code validation
- Rejection of past events
- Viewing upcoming events
- Event search and filtering
- Admin-only event updates
- Event deletion

### Booking Tests
- Successful ticket booking
- Insufficient seat validation
- Automatic seat reduction after booking
- Admin seat addition
- Viewing personal bookings
- Booking cancellation
- Seat restoration after cancellation
- Booking ownership validation
- Prevention of duplicate cancellation
- Prevention of cancellation after an event starts

## 3. Frontend Manual Testing

The following features were manually tested:

- Homepage and event listing
- User registration and login
- Event search and filters
- Ticket booking
- My Bookings page
- Booking cancellation
- Booking status updates
- Seat restoration after cancellation
- Frontend and backend API integration

**Result:** All tested frontend features worked as expected.

## 4. Conclusion

The backend automated test suite completed successfully with 31 passing tests. The frontend features were manually tested, and the tested booking workflows worked as expected.