# ChatGPT Thread 1 – Development Log

## Project

Mini Hospital Management System (HMS)

## AI Tool

ChatGPT

## Purpose

ChatGPT was used as a development assistant during the implementation and debugging of the Hospital Management System.

### Session Topics

#### 1. Backend Development

* Planned Django REST API structure.
* Implemented role-based authentication for doctors and patients.
* Debugged JWT authentication issues.
* Fixed API response errors.
* Improved appointment booking workflow.

#### 2. Doctor Availability

* Fixed add, update, and delete availability APIs.
* Added validation for past dates and past time slots.
* Hid booked slots from the doctor's availability page.
* Prevented deletion of slots that have upcoming appointments.

#### 3. Appointment Management

* Improved appointment booking logic.
* Added race-condition protection using `transaction.atomic()` and `select_for_update()`.
* Implemented appointment cancellation.
* Restored slot availability after cancellation.
* Updated dashboard statistics.

#### 4. Google Calendar Integration

* Configured Google OAuth2.
* Resolved refresh token issues.
* Added automatic event creation for both doctor and patient after booking.
* Tested successful calendar synchronization.

#### 5. Email Notification Service

* Built a separate Serverless Framework email service.
* Configured Serverless Offline.
* Integrated Gmail SMTP with App Password authentication.
* Added welcome emails after registration.
* Added booking confirmation emails after appointment booking.
* Debugged SMTP and Serverless configuration issues.

#### 6. Frontend Development

* Improved responsive React components.
* Fixed page scrolling issues.
* Improved dashboard layouts.
* Added user-friendly alerts and validation.
* Refined availability, appointments, and profile pages.

#### 7. Testing and Debugging

* Resolved HTTP 400 and 403 API errors.
* Fixed routing issues.
* Corrected React state management problems.
* Verified booking flow, email notifications, and Google Calendar integration.

## Outcome

ChatGPT was used to assist with debugging, implementation guidance, architecture discussions, and explanations throughout the project. All suggested code and changes were reviewed, tested, modified where necessary, and integrated by the developer before being included in the final application.
