import json
import smtplib
from email.mime.text import MIMEText
import os
SENDER_EMAIL = "sswagath46@gmail.com"
APP_PASSWORD=os.getenv("APP_PASSWORD")

def send_email(event, context):

    print("EVENT:", event)

    body = json.loads(event["body"])

    print("BODY:", body)

    email = body["email"]
    trigger = body["type"]

    if trigger == "SIGNUP_WELCOME":

        subject = "Welcome to Hospital Management"

        message = f"""
Hello {body['name']},

Welcome to Hospital Management System.

Your account has been created successfully.

Thank you.
"""

    elif trigger == "BOOKING_CONFIRMATION":

        subject = "Appointment Confirmation"

        message = f"""
Hello {body['name']},

Your appointment has been booked successfully.

Doctor : {body['doctor']}

Date : {body['date']}

Time : {body['time']}

Thank you.
"""

    else:
        return {
            "statusCode": 400,
            "body": json.dumps({"message": "Invalid Trigger"})
        }

    try:

        msg = MIMEText(message)

        msg["Subject"] = subject
        msg["From"] = SENDER_EMAIL
        msg["To"] = email

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()

        print("Logging into Gmail...")

        server.login(SENDER_EMAIL, APP_PASSWORD)

        print("Sending email to:", email)

        server.sendmail(
            SENDER_EMAIL,
            email,
            msg.as_string()
        )

        server.quit()

        print("EMAIL SENT SUCCESSFULLY")

        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": "Email Sent Successfully"
            })
        }

    except Exception as e:

        print("EMAIL ERROR:", str(e))

        return {
            "statusCode": 500,
            "body": json.dumps({
                "error": str(e)
            })
        }