# Mini Hospital Management System (Backend)

## Overview

This repository contains the backend implementation of the **Mini Hospital Management System (HMS)** built using **Django REST Framework**.

The backend provides REST APIs for:

* User Authentication
* Doctor and Patient Management
* Doctor Availability Management
* Appointment Booking
* Google Calendar Integration
* Serverless Email Notifications

The React frontend is available in a separate repository:

**Frontend Repository:**
https://github.com/swagath088/hospital

---

# Setup and Run

## Prerequisites

* Python 3.11+
* Node.js and npm
* Git

---

## Clone the Repository

```bash
git clone https://github.com/swagath088/hospital-backend.git

cd hospital-backend
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Apply Migrations

```bash
python manage.py migrate
```

---

## Run the Backend

```bash
python manage.py runserver
```

Backend URL:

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

The email service will run at:

```
http://localhost:3000
```

---

# Google Calendar Configuration

Google OAuth credentials are **not included** in this repository for security reasons.

To enable Google Calendar integration:

1. Create a project in Google Cloud Console.
2. Enable the Google Calendar API.
3. Create OAuth 2.0 Client credentials.
4. Download the OAuth client JSON file.
5. Save it as `credentials.json` in the project root.
6. Create a `.env` file containing your Google OAuth configuration and email settings.
7. Update the Redirect URI to match your local backend (for example, `http://localhost:8000/google/callback/`).

Without your own Google OAuth credentials, the application will run normally, but Google Calendar synchronization will not be available.

---

# Environment Variables

Create a `.env` file with your own values:

```
EMAIL_ADDRESS=your_email@gmail.com
APP_PASSWORD=your_gmail_app_password

GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/google/callback/
```

**Do not commit** the following files:

* `.env`
* `credentials.json`

---

# System Architecture

The backend consists of:

* JWT Authentication
* Doctor and Patient APIs
* Availability Management
* Appointment Booking
* Appointment Cancellation
* Google Calendar Integration
* Serverless Email Integration

The backend communicates with the React frontend through REST APIs and sends email notifications by making HTTP requests to the Serverless Email Service.

---

# Design Decision

To prevent multiple patients from booking the same appointment slot simultaneously, the booking API uses Django's `transaction.atomic()` together with `select_for_update()`.

This locks the selected availability record until the transaction completes, ensuring that only one booking succeeds and preventing race conditions.

---

# Technologies Used

* Python
* Django
* Django REST Framework
* SQLite
* Simple JWT
* Google Calendar API
* Google OAuth2
* Serverless Framework
* Gmail SMTP

---

# Limitations

* Intended primarily for local development.
* SQLite is used for development.
* Google Calendar requires users to provide their own OAuth credentials.
* Gmail SMTP requires an App Password.
* No SMS notifications or payment gateway integration.

---

# Author

Developed as part of the Mini Hospital Management System Backend Assessment.
