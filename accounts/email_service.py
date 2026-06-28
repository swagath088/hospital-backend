import requests

URL = "http://localhost:3000/send-email"


def send_signup_email(user):

    try:

        response = requests.post(

            URL,

            json={

                "type": "SIGNUP_WELCOME",

                "name": user.username,

                "email": user.email

            }

        )

        print("EMAIL STATUS:", response.status_code)
        print("EMAIL RESPONSE:", response.text)

    except Exception as e:

        print("EMAIL ERROR:", e)


def send_booking_email(appointment):

    try:

        response = requests.post(

            URL,

            json={

                "type": "BOOKING_CONFIRMATION",

                "name": appointment.patient.user.username,

                "email": appointment.patient.user.email,

                "doctor": appointment.doctor.user.username,

                "date": str(appointment.slot.date),

                "time": f"{appointment.slot.start_time} - {appointment.slot.end_time}"

            }

        )

        print("EMAIL STATUS:", response.status_code)
        print("EMAIL RESPONSE:", response.text)

    except Exception as e:

        print("EMAIL ERROR:", e)