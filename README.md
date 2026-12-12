
# EventHub – Event Ticket Booking System

A full-stack Event Ticket Booking System developed
for the Incubyte Software Craftsperson Apprentice
assessment.

## Project Overview

EventHub allows customers to discover upcoming events,
search and filter events, book tickets, view booking
history and cancel eligible bookings.

Administrators can create, update and delete events
and increase the number of available seats.

## Technology Stack

### Backend
- Python
- FastAPI
- SQLite
- Pydantic
- JWT authentication
- Argon2 password hashing
- Pytest
- Uvicorn

### Frontend
- React
- JavaScript
- HTML5
- CSS3
- Tailwind CSS
- Vite

### Development Tools
- Git
- VS Code
- ChatGPT

## Features

### Customer Features
- User registration and login
- Secure token-based authentication
- Upcoming events dashboard
- Advanced event search and filtering
- Ticket booking
- Automatic ticket availability updates
- Personal booking history
- Booking cancellation
- Confirmed and cancelled booking status
- Responsive user interface

### Administrator Features
- Administrator authentication
- Add new events
- Update existing events
- Delete events without existing bookings
- Add additional seats
- View and manage events

## Business Rules

- Event codes must be unique.
- Ticket quantities must be positive integers.
- Customers cannot book more than the available seats.
- Sold-out events cannot be booked.
- Events that have started cannot be booked.
- Booking totals are stored at the time of booking.
- Only booking owners can cancel their bookings.
- Cancellation is permitted before the event starts.
- Cancelled tickets are returned to available seats.
- A booking cannot be cancelled twice.
- Administrative operations require administrator access.

## Project Structure

    event-ticket-booking/
    ├── backend/
    │   ├── app/
    │   │   ├── __init__.py
    │   │   ├── main.py
    │   │   ├── database.py
    │   │   └── security.py
    │   ├── tests/
    │   ├── create_admin.py
    │   └── requirements.txt
    ├── frontend/
    │   ├── src/
    │   ├── package.json
    │   ├── package-lock.json
    │   └── vite.config.js
    ├── prompts/
    ├── screenshots/
    ├── test-report.txt
    ├── .gitignore
    └── README.md

## Prerequisites

- Python 3.10 or later, compatible with the pinned
  backend dependencies
- Node.js compatible with the installed Vite version
- npm
- Git

Development was performed on macOS.

## Local Setup

Clone the submitted repository and open its root
directory in a terminal.

### 1. Backend Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

For Windows PowerShell, activate the environment using:

```powershell
.\venv\Scripts\Activate.ps1
```

### 2. Create an Administrator

From the backend directory:

```bash
python create_admin.py
```

Follow the prompts to enter an administrator email
address and password.

Administrator credentials are not included in the
repository.

### 3. Start the Backend

```bash
python -m uvicorn app.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

The SQLite database is initialized automatically.

### 4. Start the Frontend

Open a separate terminal from the project root.

```bash
cd frontend
npm ci
npm run dev
```

Frontend URL:

http://localhost:5173

The Vite development server proxies API requests
to the FastAPI backend.

## Using the Application

1. Create an administrator using the provided script.
2. Start both backend and frontend servers.
3. Log in as the administrator.
4. Create events with future dates and available seats.
5. Log out and register a customer account.
6. Search for events and book tickets.
7. Open My Bookings to view or cancel bookings.
8. Verify that cancelled tickets return to availability.

## API Endpoints

| Method | Endpoint | Access |
|---|---|---|
| POST | /api/auth/register | Public |
| POST | /api/auth/login | Public |
| GET | /api/auth/me | Authenticated |
| GET | /api/events | Public |
| GET | /api/events/search | Public |
| POST | /api/events | Admin |
| PUT | /api/events/{id} | Admin |
| DELETE | /api/events/{id} | Admin |
| GET | /api/admin/events | Admin |
| POST | /api/events/{id}/book | Authenticated |
| POST | /api/events/{id}/add-seats | Admin |
| GET | /api/bookings/me | Authenticated |
| POST | /api/bookings/{id}/cancel | Booking owner |

The application also retains earlier booking endpoints
for compatibility.

### Booking Request

```json
{
  "tickets": 2
}
```

### Add Seats Request

```json
{
  "seats": 50
}
```

Protected endpoints require an Authorization header
containing a valid Bearer token.

## Database Design

The application uses a persistent SQLite database
with three primary tables:

### Users
- Unique user ID
- Name
- Unique email
- Hashed password
- User role

### Events
- Unique event ID
- Unique event code
- Event name
- Category
- Location or venue
- Date and time
- Ticket price
- Available tickets

### Bookings
- Unique booking ID
- User ID
- Event ID
- Ticket quantity
- Total price at booking
- Booking timestamp
- Booking status

Foreign keys maintain relationships between records.

Database transactions are used for booking,
cancellation and seat availability updates.

## Security

- Passwords are hashed using Argon2.
- JWT tokens expire after 60 minutes.
- Protected endpoints validate authentication.
- Administrator operations validate user roles.
- Booking cancellation validates ownership.
- Parameterized SQL queries are used.
- Ticket quantities are strictly validated.
- Credentials and database files are excluded
  from version control.

An optional JWT_SECRET environment variable can
be configured before starting the backend.

Without this variable, a random secret is generated
at startup. Restarting the backend may invalidate
existing tokens.

## Time Zone

Event dates and times are interpreted in Indian
Standard Time (IST, UTC+05:30).

Booking timestamps generated by SQLite are stored
in UTC.

## Testing

The backend uses Pytest and FastAPI TestClient.

Run the complete backend test suite:

```bash
cd backend
source venv/bin/activate
python -m pytest tests -v
```

### Test Results

- Total backend tests: 95
- Passed: 95
- Failed: 0

Detailed results are available in
[test-report.txt](test-report.txt).

### Test Coverage Areas

- API availability
- Event creation and management
- Unique event codes
- User registration and login
- Authentication and authorization
- Advanced search
- Ticket booking
- Invalid ticket quantities
- Insufficient seats
- Past event restrictions
- Booking cancellation
- Cancellation ownership
- Duplicate cancellation prevention
- Seat restoration
- Token validation and expiry

### Frontend Verification

```bash
cd frontend
npm run lint
npm run build
```

Manual testing includes registration, login,
event management, searching, booking, cancellation
and responsive layouts.

## Test-Driven Development

The project was developed incrementally using
test-driven development practices.

The development workflow included:

1. RED: Write tests for new functionality.
2. GREEN: Implement functionality to pass tests.
3. REFACTOR: Improve readability and maintainability.
4. Verify existing functionality through regression tests.

Git commits document the development process.

Some early test and implementation changes were
committed together rather than in separate commits.

## Application Screenshots

### Homepage

![Homepage](screenshots/homepage.png)

### User Login

![Login](screenshots/login.png)

### Advanced Search

![Advanced Search](screenshots/advanced-search.png)

### Ticket Booking

![Ticket Booking](screenshots/booking.png)

### My Bookings

![My Bookings](screenshots/my-bookings.png)

### Booking Cancellation

![Cancelled Booking](screenshots/cancelled-booking.png)

### Administrator Dashboard

![Administrator Dashboard](screenshots/admin-dashboard.png)

### Administrator Add Seats

![Add Seats](screenshots/add-seats.png)

### Mobile Responsive Design

![Mobile Design](screenshots/mobile.png)

## My AI Usage

### AI Tools Used

ChatGPT was used extensively throughout the development
of this assessment.

### How AI Was Used

ChatGPT assisted with:

- Understanding assessment requirements.
- Planning the project architecture.
- Setting up the development environment.
- Generating backend and frontend code.
- Writing automated test cases.
- Implementing authentication and authorization.
- Designing the SQLite database.
- Implementing event management and advanced search.
- Implementing booking and cancellation functionality.
- Debugging Python and React errors.
- Integrating Tailwind CSS.
- Providing Git commands and TDD guidance.
- Preparing project documentation.

### My Contribution

I followed the implementation guidance, configured
the development environment, created and updated
project files, executed commands, ran automated tests,
tested the application manually and maintained the
Git repository.

AI-generated code was integrated into the project
and verified through automated and manual testing.

### Reflection

AI assistance helped me understand the development
workflow and complete tasks that would otherwise
have taken significantly longer.

The process introduced me to REST APIs, database
transactions, JWT authentication, React components,
automated testing and Git version control.

It also demonstrated that AI-generated code can
contain mistakes and requires verification. During
development, syntax errors, integration issues and
other problems were identified through testing
and corrected.

I recognize the importance of understanding the
generated code and being able to explain its design,
behavior and limitations during an interview.

### AI Transparency

AI-assisted commits include ChatGPT co-author trailers.

AI conversation records are provided in the
[prompts/](prompts/) directory.

## Design Decisions and Limitations

- SQLite was selected for simple local persistence.
- FastAPI was selected for API validation and
  interactive documentation.
- React and Vite were selected for the frontend.
- Event browsing and search are currently public.
  Booking and administrative operations are protected.
- The application is designed for local execution.
- Payment processing is outside the current scope.
- Production deployment and scaling are future
  improvements.

## Future Improvements

- Production deployment
- Online payment integration
- Email booking confirmations
- Improved automated frontend testing
- Database migration to PostgreSQL
- Additional monitoring and security hardening

## Author

Chintalapudi Hari Ganesh

B.Tech – Computer Science and Engineering, 2026

Developed for the Incubyte assessment with
transparent AI-assisted development.
