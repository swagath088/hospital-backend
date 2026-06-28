# Mini Hospital Management System (HMS)

A Mini Hospital Management System developed using **Django REST Framework**, **React**, **Google Calendar API**, and a **Serverless Email Service**. The system provides separate dashboards for doctors and patients, allowing appointment booking, availability management, calendar synchronization, and automated email notifications.

---

# Setup and Run

## Prerequisites

* Python 3.11+
* Node.js
* npm
* Git

---

## Clone the Repository

```bash
git clone https://github.com/swagath088/hospital-backend

cd HospitalManagement
```

---

## Backend (Django)

Install dependencies:

```bash
pip install -r requirements.txt
```

Apply migrations:

```bash
python manage.py migrate
```

Run the Django server:

```bash
python manage.py runserver
```

Backend URL:

```
http://127.0.0.1:8000
```

---

## Frontend (React)

Navigate to the React project:

```bash
cd hospital
```

Install dependencies:

```bash
npm install
```

Run the application:

```bash
npm run dev
```

Frontend URL:

```
http://127.0.0.1:5173
```

---

## Serverless Email Service

Navigate to:

```bash
cd email-service
```

Install dependencies:

```bash
npm install
```

Start the serverless service:

```bash
serverless offline
```

Serverless URL:

```
http://localhost:3000
```

---

## Environment Variables

Create a `.env` file and configure:

```
EMAIL_ADDRESS=your_email@gmail.com
APP_PASSWORD=your_gmail_app_password

GOOGLE_CLIENT_ID=your_google_client_id

GOOGLE_CLIENT_SECRET=your_google_client_secret

GOOGLE_REDIRECT_URI=http://localhost:8000/google/callback/
```

---

# System Architecture

The application consists of three major components.

## Django Backend

Responsible for:

* User Authentication
* Doctor Management
* Patient Management
* Availability Management
* Appointment Booking
* Google Calendar Integration
* Calling the Serverless Email Service

---

## React Frontend

Responsible for:

* Doctor Dashboard
* Patient Dashboard
* Appointment Booking Interface
* Availability Management
* Responsive User Interface

---

## Serverless Email Service

Implemented using the Serverless Framework.

Responsible for:

* Welcome Email after Registration
* Appointment Confirmation Email

The Django backend communicates with the serverless function using HTTP POST requests.

---

# The Design Decision

## Problem

Preventing two patients from booking the same appointment slot at the same time.

## Option 1

Check whether the slot is already booked before creating an appointment.

This approach could allow two users to book the same slot if both requests arrive simultaneously.

## Option 2 (Chosen)

Use Django database transactions with:

* transaction.atomic()
* select_for_update()

The selected availability slot is locked until the transaction finishes.

## Why This Approach?

Using database row locking guarantees that only one patient can successfully book a slot. This prevents duplicate appointments and maintains data consistency during concurrent booking requests.

---

# Features

* Doctor Registration
* Patient Registration
* JWT Authentication
* Role-Based Authorization
* Doctor Dashboard
* Patient Dashboard
* Doctor Availability Management
* Appointment Booking
* Appointment Cancellation
* Appointment Completion
* Google Calendar Integration
* Serverless Email Notifications
* Responsive User Interface

---

# Technologies Used

## Backend

* Python
* Django
* Django REST Framework
* SQLite
* Simple JWT

## Frontend

* React
* Axios
* React Router
* CSS

## External Services

* Google Calendar API
* Google OAuth2
* Serverless Framework
* Gmail SMTP

---

# Limitations

Current limitations of the project include:

* Designed primarily for local development.
* Uses Gmail SMTP for email delivery.
* Google Calendar requires user authorization.
* No production deployment configuration.
* No SMS notification support.
* No payment gateway integration.

Future improvements may include:

* SMS reminders
* Video consultation
* Payment integration
* Multi-hospital support
* Automatic appointment reminders
* Admin analytics dashboard

---

# Folder Structure

```
HospitalManagement/

│── accounts/
│── HospitalManagement/
│── email-service/
│── hospital/
│── ai-tool-usage-log/
│── requirements.txt
│── README.md
```

---

# Author

Developed as part of the Mini Hospital Management System Backend Assessment.

This project demonstrates authentication, appointment management, Google Calendar integration, serverless email notifications, responsive frontend development, and REST API design using Django and React.
