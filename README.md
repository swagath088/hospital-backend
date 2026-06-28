# Mini Hospital Management System (Backend)

## Overview

This repository contains the backend implementation of the **Mini Hospital Management System (HMS)** developed using **Django REST Framework**.

The backend provides REST APIs for authentication, doctor availability management, appointment booking, Google Calendar integration, and serverless email notifications.

**Frontend Repository:**

https://github.com/swagath088/hospital

---

# Setup and Run

## Prerequisites

* Python 3.11+
* Node.js & npm
* Git

---

## Clone the Repository

```bash
git clone https://github.com/swagath088/hospital-backend.git

cd hospital-backend
```

---

## Install Python Dependencies

```bash
pip install -r requirements.txt
```

---

## Apply Database Migrations

```bash
python manage.py migrate
```

---

## Run Django Server

```bash
python manage.py runserver
```

Backend will run at:

```
http://127.0.0.1:8000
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

Run the service:

```bash
serverless offline
```

Serverless endpoint:

```
http://localhost:3000
```

---

## Environment Variables

Create a `.env` file for local development.

Example:

```
EMAIL_ADDRESS=your_email@gmail.com
APP_PASSWORD=your_gmail_app_password

GOOGLE_CLIENT_ID=your_google_client_id

GOOGLE_CLIENT_SECRET=your_google_client_secret

GOOGLE_REDIRECT_URI=http://localhost:8000/google/callback/
```

**Important**

Do not commit:

* `.env`
* `credentials.json`

---

# System Architecture

The backend consists of the following components.

## Authentication

* JWT Authentication
* Role-Based Authorization
* Doctor Login
* Patient Login

---

## Doctor Module

* Doctor Registration
* Doctor Dashboard
* Add Availability
* Update Availability
* Delete Availability
* View Appointments

---

## Patient Module

* Patient Registration
* Patient Dashboard
* View Doctors
* View Available Slots
* Book Appointment
* Cancel Appointment

---

## Google Calendar Integration

After a successful booking:

* A calendar event is created for the doctor.
* A calendar event is created for the patient.

Google OAuth2 is used for authorization.

---

## Serverless Email Service

Implemented using the Serverless Framework.

Supported email triggers:

* SIGNUP_WELCOME
* BOOKING_CONFIRMATION

The Django backend communicates with the serverless service through HTTP POST requests.

---

# The Design Decision

## Problem

Preventing two patients from booking the same appointment slot simultaneously.

## Option 1

Check whether the slot is already booked before creating the appointment.

This approach can fail when multiple booking requests occur at the same time.

## Option 2 (Chosen)

Use:

* transaction.atomic()
* select_for_update()

The database locks the selected availability row until the transaction completes.

## Why This Approach?

This guarantees that only one patient can book a slot at a time, preventing race conditions and duplicate bookings while maintaining data consistency.

---

# Features

* Doctor Registration
* Patient Registration
* JWT Authentication
* Role-Based Authorization
* Doctor Availability Management
* Appointment Booking
* Appointment Cancellation
* Appointment Completion
* Google Calendar Integration
* Serverless Email Notifications
* Dashboard Statistics
* Responsive REST API

---

# Technologies Used

## Backend

* Python
* Django
* Django REST Framework
* SQLite
* Simple JWT

## External Services

* Google Calendar API
* Google OAuth2
* Serverless Framework
* Gmail SMTP

---

# Limitations

Current limitations include:

* Designed primarily for local development.
* SQLite database is used.
* Gmail SMTP is used for email delivery.
* Google Calendar requires user authorization.
* No production deployment configuration.
* No SMS notification support.
* No payment gateway integration.

Future improvements:

* SMS reminders
* Payment integration
* Video consultation
* Multi-hospital support
* Admin dashboard
* Appointment reminder scheduler

---

# Folder Structure

```
hospital-backend/

│── accounts/
│── HospitalManagement/
│── email-service/
│── ai-tool-usage-log/
│── requirements.txt
│── README.md
```

---

# AI Usage

ChatGPT was used during development for implementation guidance, debugging, architecture discussions, Google Calendar integration, Serverless email integration, responsive frontend improvements, and general troubleshooting. All code was reviewed, tested, and integrated by the developer before submission.

---

# Author

Developed as part of the Mini Hospital Management System Backend Assessment.
