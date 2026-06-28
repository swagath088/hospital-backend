from datetime import datetime
from google.auth.transport.requests import Request

from .google_calendar import get_calendar_service


def create_doctor_availability_event(user, slot):

    service = get_calendar_service(user)

    start = datetime.combine(slot.date, slot.start_time)
    end = datetime.combine(slot.date, slot.end_time)

    event = {
        "summary": "Available for Appointments",
        "location": slot.doctor.hospital,
        "description": "Doctor availability slot",
        "start": {
            "dateTime": start.isoformat(),
            "timeZone": "Asia/Kolkata",
        },
        "end": {
            "dateTime": end.isoformat(),
            "timeZone": "Asia/Kolkata",
        },
    }

    print("Creating Doctor Event...")

    created = service.events().insert(
        calendarId="primary",
        body=event
    ).execute()

    print("Doctor Event Created:", created["id"])

    return created["id"]


def create_google_event(user, appointment):

    service = get_calendar_service(user)

    start = datetime.combine(
        appointment.slot.date,
        appointment.slot.start_time
    )

    end = datetime.combine(
        appointment.slot.date,
        appointment.slot.end_time
    )

    event = {
        "summary": f"Hospital Appointment with Dr. {appointment.doctor.user.username}",
        "location": appointment.doctor.hospital,
        "description": f"Doctor: {appointment.doctor.user.username}",
        "start": {
            "dateTime": start.isoformat(),
            "timeZone": "Asia/Kolkata",
        },
        "end": {
            "dateTime": end.isoformat(),
            "timeZone": "Asia/Kolkata",
        },
    }

    print("Creating Patient Event...")

    created = service.events().insert(
        calendarId="primary",
        body=event
    ).execute()

    print("Patient Event Created:", created["id"])

    return created["id"]