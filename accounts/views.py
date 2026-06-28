from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from . serializers import Doctorserializer,Patientserializer,UserSerializer, AvailabilitySerializer
from .models import User,Doctor,Patient,Availability, Appointment
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
import random
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.utils import timezone
from datetime import datetime
from .google_calendar import (
    get_google_flow,
    get_calendar_service
)
from .email_service import (
    send_signup_email,
    send_booking_email
)
from .calendar_service import (
    create_google_event,
    create_doctor_availability_event,
)
import json
import base64
import os
from django.core import signing
from google.auth.transport.requests import Request
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

# Create your views here.
otp_store = {}
class Doctorregister(APIView):

    def post(self, request):
        with transaction.atomic():
            password = request.data.get("password")
            confirm_password = request.data.get("confirm_password")

            if password != confirm_password:
                return Response(
                {
                    "message": "Password and Confirm Password do not match."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

            user_data = {
                "username": request.data.get("username"),
                "email": request.data.get("email"),
                "password": request.data.get("password"),
                "phone": request.data.get("phone"),
                "role": "doctor",
                "is_approved": False
            }

            user_serializer = UserSerializer(data=user_data)

            if user_serializer.is_valid():

                user = user_serializer.save()
                send_signup_email(user)

                doctor_data = {
                    "specialization": request.data.get("specialization"),
                    "license_number": request.data.get("license_number"),
                    "hospital": request.data.get("hospital"),
                    "experience": request.data.get("experience")
                }

                doctor_serializer = Doctorserializer(data=doctor_data)

                if doctor_serializer.is_valid():

                    doctor_serializer.save(user=user)

                    return Response(
                        {
                            "message": "Doctor Registered Successfully. Waiting for Admin Approval."
                        },
                        status=status.HTTP_201_CREATED
                    )


                return Response(
                    doctor_serializer.errors,
                    status=status.HTTP_400_BAD_REQUEST
                )

            return Response(
                user_serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
class Patientregister(APIView):

    def post(self, request):
        with transaction.atomic():
            password = request.data.get("password")
            confirm_password = request.data.get("confirm_password")
            if password != confirm_password:
                return Response(
                    {
                        "message": "Password and Confirm Password do not match."
                    },
                        status=status.HTTP_400_BAD_REQUEST
                    )
            user_data = {
                "username": request.data.get("username"),
                "email": request.data.get("email"),
                "password": request.data.get("password"),
                "phone": request.data.get("phone"),
                "role": "patient",
                "is_approved": True
            }

            user_serializer = UserSerializer(data=user_data)

            if user_serializer.is_valid():

                user = user_serializer.save()
                send_signup_email(user)

                patient_data = {
                    "age": request.data.get("age"),
                    "gender": request.data.get("gender"),
                    "blood_group": request.data.get("blood_group")
                }

                patient_serializer = Patientserializer(data=patient_data)

                if patient_serializer.is_valid():

                        patient_serializer.save(user=user)

                        return Response(
                            {
                                "message": "Patient Registered Successfully"
                            },
                            status=status.HTTP_201_CREATED
                        )


                return Response(
                        patient_serializer.errors,
                        status=status.HTTP_400_BAD_REQUEST
                    )

        return Response(
            user_serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
    


class Login(APIView):

    def post(self, request):

        email = request.data.get("email")
        password = request.data.get("password")

        user = User.objects.filter(email=email).first()

        if user is None:
            return Response(
                {
                    "message": "Email does not exist."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        user = authenticate(
            username=user.username,
            password=password
        )

        if user is None:
            return Response(
                {
                    "message": "Invalid Password."
                },
                status=status.HTTP_401_UNAUTHORIZED
            )

        if user.role == "doctor" and not user.is_approved:
            return Response(
                {
                    "message": "Waiting for Admin Approval."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        doctor_id = None
        patient_id = None

        if user.role == "doctor":
            doctor_id = user.doctor.id

        elif user.role == "patient":
            patient_id = user.patient.id

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "message": "Login Successful.",

                "access": str(refresh.access_token),
                "refresh": str(refresh),

                "id": user.id,
                "role": user.role,
                "username": user.username,
                "email": user.email,
                "phone": user.phone,

                "doctor_id": doctor_id,
                "patient_id": patient_id
            },
            status=status.HTTP_200_OK
        )
class DoctorList(APIView):

    def get(self, request):

        doctors = Doctor.objects.select_related("user")

        data = []

        for doctor in doctors:

            data.append({
                "id": doctor.id,
                "username": doctor.user.username,
                "email": doctor.user.email,
                "phone": doctor.user.phone,
                "specialization": doctor.specialization,
                "hospital": doctor.hospital,
                "experience": doctor.experience,
                "license_number": doctor.license_number,
                "approved": doctor.user.is_approved
            })

        return Response(data)
class PatientList(APIView):

    def get(self, request):

        patients = Patient.objects.select_related("user")

        data = []

        for patient in patients:

            data.append({
                "id": patient.id,
                "username": patient.user.username,
                "email": patient.user.email,
                "phone": patient.user.phone,
                "age": patient.age,
                "gender": patient.gender,
                "blood_group": patient.blood_group
            })

        return Response(data)
class ApproveDoctor(APIView):

    def patch(self,request,id):

        doctor=Doctor.objects.get(id=id)

        doctor.user.is_approved=True

        doctor.user.save()

        return Response({

            "message":"Doctor Approved"

        })
    
class RejectDoctor(APIView):

    def delete(self, request, id):

        doctor = Doctor.objects.get(id=id)

        doctor.user.delete()

        return Response({
            "message": "Doctor Rejected"
        })

class SendOTP(APIView):

    def post(self, request):

        email = request.data.get("email")

        user = User.objects.filter(email=email).first()

        if user is None:
            return Response(
                {"message": "Email not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        otp = str(random.randint(100000, 999999))

        otp_store[email] = otp

        return Response(
            {
                "message": "OTP Sent Successfully.",
                "otp": otp
            },
            status=status.HTTP_200_OK
        )
class ResetPassword(APIView):

    def post(self, request):

        email = request.data.get("email")
        otp = request.data.get("otp")
        password = request.data.get("password")
        confirm_password = request.data.get("confirm_password")

        if password != confirm_password:
            return Response(
                {"message": "Passwords do not match."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if email not in otp_store:
            return Response(
                {"message": "Please generate OTP first."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if otp_store[email] != otp:
            return Response(
                {"message": "Invalid OTP."},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = User.objects.filter(email=email).first()

        if user is None:
            return Response(
                {"message": "Email not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        user.set_password(password)
        user.save()

        del otp_store[email]

        return Response(
            {"message": "Password Reset Successful."},
            status=status.HTTP_200_OK
        )
    
class MakeSuperUser(APIView):

    def patch(self, request, id):

        doctor = Doctor.objects.get(id=id)

        user = doctor.user

        user.is_staff = True
        user.is_superuser = True
        user.is_approved = True

        user.save()

        return Response(
            {
                "message": "Doctor promoted to Admin successfully."
            },
            status=status.HTTP_200_OK
        )
    

class AdminLogin(APIView):

    def post(self, request):

        email = request.data.get("email")
        password = request.data.get("password")

        user = User.objects.filter(email=email).first()

        if user is None:
            return Response(
                {
                    "message": "Email does not exist."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        user = authenticate(
            username=user.username,
            password=password
        )

        if user is None:
            return Response(
                {
                    "message": "Invalid Password."
                },
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not user.is_superuser:
            return Response(
                {
                    "message": "Only Admin can login here."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "message": "Admin Login Successful.",

                "access": str(refresh.access_token),
                "refresh": str(refresh),

                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role,
            },
            status=status.HTTP_200_OK
        )
    
class DoctorDashboard(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        if request.user.role != "doctor":

            return Response(
                {
                    "message": "Access Denied"
                },
                status=status.HTTP_403_FORBIDDEN
            )

        doctor = Doctor.objects.get(user=request.user)

        today = timezone.localdate()
        now = timezone.localtime().time()

        appointments_today = Appointment.objects.filter(
            doctor=doctor,
            slot__date=today
        ).count()

        available_slots = 0

        slots = Availability.objects.filter(
            doctor=doctor,
            is_booked=False
        )

        for slot in slots:

            if slot.date > today:

                available_slots += 1

            elif slot.date == today and slot.end_time > now:

                available_slots += 1

        completed = Appointment.objects.filter(
            doctor=doctor,
            status="Completed"
        ).count()

        pending = Appointment.objects.filter(
            doctor=doctor,
            status="Upcoming"
        ).count()

        appointments = Appointment.objects.filter(
            doctor=doctor
        ).select_related(
            "patient",
            "slot"
        ).order_by(
            "slot__date",
            "slot__start_time"
        )

        appointment_data = []

        for appointment in appointments:

            appointment_data.append({

                "id": appointment.id,

                "patient": appointment.patient.user.username,

                "date": appointment.slot.date,

                "start_time": appointment.slot.start_time,

                "end_time": appointment.slot.end_time,

                "status": appointment.status

            })

        return Response({

            "doctor": {

                "username": doctor.user.username,

                "email": doctor.user.email,

                "phone": doctor.user.phone,

                "specialization": doctor.specialization,

                "hospital": doctor.hospital,

                "experience": doctor.experience

            },

            "stats": {

                "appointments_today": appointments_today,

                "available_slots": available_slots,

                "completed": completed,

                "pending": pending

            },

            "appointments": appointment_data

        })
from django.utils import timezone

class DoctorAvailability(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        if request.user.role != "doctor":

            return Response(
                {"message": "Access Denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        doctor = Doctor.objects.get(user=request.user)

        today = timezone.localdate()
        now = timezone.localtime().time()

        slots = Availability.objects.filter(
            doctor=doctor,
            is_booked=False
        ).order_by(
            "date",
            "start_time"
        )

        available_slots = []

        for slot in slots:

            if slot.date > today:

                available_slots.append(slot)

            elif slot.date == today and slot.end_time > now:

                available_slots.append(slot)

        serializer = AvailabilitySerializer(
            available_slots,
            many=True
        )

        return Response(serializer.data)

    def post(self, request):

        if request.user.role != "doctor":

            return Response(
                {"message": "Access Denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        doctor = Doctor.objects.get(user=request.user)

        serializer = AvailabilitySerializer(
            data=request.data
        )

        if serializer.is_valid():

            slot_date = serializer.validated_data["date"]
            start_time = serializer.validated_data["start_time"]
            end_time = serializer.validated_data["end_time"]

            today = timezone.localdate()
            now = timezone.localtime().time()

            if slot_date < today:

                return Response(
                    {
                        "message": "Cannot create availability for past dates."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            if slot_date == today and end_time <= now:

                return Response(
                    {
                        "message": "This time slot has already passed."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            if start_time >= end_time:

                return Response(
                    {
                        "message": "End time must be greater than start time."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            slot = serializer.save(
                doctor=doctor
            )

            try:

                event_id = create_doctor_availability_event(
                    request.user,
                    slot
                )

                slot.google_event_id = event_id
                slot.save()

            except Exception as e:

                print(e)

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
    
class DoctorAvailabilityDetail(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def put(self, request, id):

        if request.user.role != "doctor":
            return Response(
                {"message": "Access Denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        doctor = Doctor.objects.get(user=request.user)

        try:
            slot = Availability.objects.get(
                id=id,
                doctor=doctor
            )

        except Availability.DoesNotExist:
            return Response(
                {"message": "Slot not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Don't allow editing only if there is an UPCOMING appointment
        appointment = Appointment.objects.filter(
            slot=slot,
            status="Upcoming"
        ).first()

        if appointment:
            return Response(
                {
                    "message": "Upcoming booked slot cannot be edited."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = AvailabilitySerializer(
            slot,
            data=request.data
        )

        if serializer.is_valid():

            slot = serializer.save()

            # Update Google Calendar
            try:

                if request.user.google_refresh_token and slot.google_event_id:

                    service = get_calendar_service(request.user)

                    event = service.events().get(
                        calendarId="primary",
                        eventId=slot.google_event_id
                    ).execute()

                    event["start"]["dateTime"] = datetime.combine(
                        slot.date,
                        slot.start_time
                    ).isoformat()

                    event["end"]["dateTime"] = datetime.combine(
                        slot.date,
                        slot.end_time
                    ).isoformat()

                    service.events().update(
                        calendarId="primary",
                        eventId=slot.google_event_id,
                        body=event
                    ).execute()

            except Exception as e:
                print("Google Update Error:", e)

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def delete(self, request, id):

        if request.user.role != "doctor":
            return Response(
                {"message": "Access Denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        doctor = Doctor.objects.get(user=request.user)

        try:

            slot = Availability.objects.get(
                id=id,
                doctor=doctor
            )

        except Availability.DoesNotExist:

            return Response(
                {"message": "Slot not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Don't allow deleting only if there is an UPCOMING appointment
        appointment = Appointment.objects.filter(
            slot=slot,
            status="Upcoming"
        ).first()

        if appointment:

            return Response(
                {
                    "message": "Upcoming booked slot cannot be deleted."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Delete Google Calendar event
        try:

            if request.user.google_refresh_token and slot.google_event_id:

                service = get_calendar_service(request.user)

                service.events().delete(
                    calendarId="primary",
                    eventId=slot.google_event_id
                ).execute()

        except Exception as e:

            print("Google Delete Error:", e)

        slot.delete()

        return Response(
            {
                "message": "Slot Deleted Successfully"
            }
        )
    
class DoctorProfile(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated] 

    def get(self, request):

        if request.user.role != "doctor":
            return Response(
                {"message": "Access Denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        doctor = Doctor.objects.select_related("user").get(
            user=request.user
        )

        return Response({

            "username": doctor.user.username,

            "email": doctor.user.email,

            "phone": doctor.user.phone,

            "specialization": doctor.specialization,

            "hospital": doctor.hospital,

            "experience": doctor.experience,

            "license_number": doctor.license_number

        })
    
class UpdateDoctorProfile(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    def put(self, request):

        if request.user.role != "doctor":

            return Response(
                {
                    "message": "Access Denied"
                },
                status=status.HTTP_403_FORBIDDEN
            )

        try:

            doctor = Doctor.objects.select_related("user").get(
                user=request.user
            )

        except Doctor.DoesNotExist:

            return Response(
                {
                    "message": "Doctor not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        user = doctor.user

        user.username = request.data.get(
            "username",
            user.username
        )

        user.email = request.data.get(
            "email",
            user.email
        )

        user.phone = request.data.get(
            "phone",
            user.phone
        )

        doctor.specialization = request.data.get(
            "specialization",
            doctor.specialization
        )

        doctor.hospital = request.data.get(
            "hospital",
            doctor.hospital
        )

        doctor.experience = request.data.get(
            "experience",
            doctor.experience
        )

        doctor.license_number = request.data.get(
            "license_number",
            doctor.license_number
        )

        # Check duplicate email

        if User.objects.exclude(id=user.id).filter(
            email=user.email
        ).exists():

            return Response(
                {
                    "message": "Email already exists."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check duplicate phone

        if User.objects.exclude(id=user.id).filter(
            phone=user.phone
        ).exists():

            return Response(
                {
                    "message": "Phone already exists."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        user.save()
        doctor.save()

        return Response(
            {
                "message": "Profile Updated Successfully"
            },
            status=status.HTTP_200_OK
        )
    
class DoctorChangePassword(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    def post(self, request):

        old_password = request.data.get("old_password")

        new_password = request.data.get("new_password")

        confirm_password = request.data.get("confirm_password")

        if new_password != confirm_password:

            return Response(
                {
                    "message": "Passwords do not match."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not request.user.check_password(old_password):

            return Response(
                {
                    "message": "Old password is incorrect."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        request.user.set_password(new_password)

        request.user.save()

        return Response({

            "message": "Password Changed Successfully"

        })
    
class PatientDashboard(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        if request.user.role != "patient":

            return Response(
                {"message": "Access Denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        patient = Patient.objects.get(user=request.user)

        appointments = Appointment.objects.filter(
            patient=patient
        ).select_related(
            "doctor",
            "slot"
        ).order_by(
            "slot__date",
            "slot__start_time"
        )

        total = appointments.count()

        upcoming = appointments.filter(
            status="Upcoming"
        ).count()

        completed = appointments.filter(
            status="Completed"
        ).count()

        cancelled = appointments.filter(
            status="Cancelled"
        ).count()

        appointment_data = []

        for appointment in appointments:

            appointment_data.append({

                "id": appointment.id,

                "doctor": appointment.doctor.user.username,

                "specialization": appointment.doctor.specialization,

                "hospital": appointment.doctor.hospital,

                "date": appointment.slot.date,

                "start_time": appointment.slot.start_time,

                "end_time": appointment.slot.end_time,

                "status": appointment.status

            })

        return Response({

            "patient":{

                "username":patient.user.username,

                "email":patient.user.email,

                "phone":patient.user.phone,

                "age":patient.age,

                "gender":patient.gender,

                "blood_group":patient.blood_group

            },

            "stats":{

                "total":total,

                "upcoming":upcoming,

                "completed":completed,

                "cancelled":cancelled

            },

            "appointments":appointment_data
 
        })
class ApprovedDoctors(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self,request):
        doctors = Doctor.objects.filter(
            user__role="doctor",
            user__is_approved=True
        ).select_related("user")

        data=[]

        for doctor in doctors:

            data.append({

                "id":doctor.id,

                "username":doctor.user.username,

                "specialization":doctor.specialization,

                "hospital":doctor.hospital,

                "experience":doctor.experience

            })

        return Response(data)
    
class DoctorAvailableSlots(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, id):

        if request.user.role != "patient":

            return Response(
                {"message": "Access Denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        today = timezone.now().date()
        current_time = timezone.localtime().time()

        slots = Availability.objects.filter(
            doctor_id=id,
            is_booked=False,
            date__gte=today
        ).order_by(
            "date",
            "start_time"
        )

        available_slots = []

        for slot in slots:

            if slot.date > today:

                available_slots.append(slot)

            elif slot.start_time > current_time:

                available_slots.append(slot)

        serializer = AvailabilitySerializer(
            available_slots,
            many=True
        )

        return Response(serializer.data)



class BookAppointment(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):

        if request.user.role != "patient":

            return Response(
                {
                    "message": "Access Denied"
                },
                status=status.HTTP_403_FORBIDDEN
            )

        patient = Patient.objects.get(
            user=request.user
        )

        try:

            slot = Availability.objects.select_for_update().get(
                id=request.data.get("slot_id")
            )

        except Availability.DoesNotExist:

            return Response(
                {
                    "message": "Slot Not Found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # Already booked
        if slot.is_booked:

            return Response(
                {
                    "message": "Slot Already Booked"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Past date
        today = timezone.localdate()

        if slot.date < today:

            return Response(
                {
                    "message": "Cannot book past date."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Today's expired slot
        if slot.date == today:

            current_time = timezone.localtime().time()

            if slot.start_time <= current_time:

                return Response(
                    {
                        "message": "Slot time already passed."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Prevent duplicate booking
        if Appointment.objects.filter(
            patient=patient,
            slot=slot
        ).exists():

            return Response(
                {
                    "message": "You already booked this slot."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Mark slot booked FIRST
        slot.is_booked = True
        slot.save()

        # Create appointment
        appointment = Appointment.objects.create(

            doctor=slot.doctor,

            patient=patient,

            slot=slot,

            status="Upcoming"

        )

        # Patient Google Calendar
        try:

            if request.user.google_refresh_token:

                create_google_event(
                    request.user,
                    appointment
                )

        except Exception as e:

            print("Patient Calendar Error:", e)

        # Doctor Google Calendar
        try:

            if slot.doctor.user.google_refresh_token:

                create_google_event(
                    slot.doctor.user,
                    appointment
                )

        except Exception as e:

            print("Doctor Calendar Error:", e)

        # Booking confirmation email
        try:

            send_booking_email(
                appointment
            )

        except Exception as e:

            print("Email Error:", e)

        return Response(

            {
                "message": "Appointment Booked Successfully",

                "appointment_id": appointment.id

            },

            status=status.HTTP_201_CREATED

        )
class PatientAppointments(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        patient = Patient.objects.get(user=request.user)

        appointments = Appointment.objects.filter(
            patient=patient
        ).select_related(
            "doctor",
            "slot"
        )

        data = []

        for appointment in appointments:

            data.append({

                "id": appointment.id,

                "doctor": appointment.doctor.user.username,

                "specialization": appointment.doctor.specialization,

                "hospital": appointment.doctor.hospital,

                "date": appointment.slot.date,

                "start_time": appointment.slot.start_time,

                "end_time": appointment.slot.end_time,

                "status": appointment.status

            })

        return Response(data)
    
class DoctorAppointments(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self,request):

        doctor=Doctor.objects.get(
            user=request.user
        )

        appointments=Appointment.objects.filter(

            doctor=doctor

        ).select_related(

            "patient",

            "slot"

        )

        data=[]

        for appointment in appointments:

             data.append({

    "id": appointment.id,

    "patient": appointment.patient.user.username,

    "phone": appointment.patient.user.phone,

    "date": appointment.slot.date,

    "start_time": appointment.slot.start_time,

    "end_time": appointment.slot.end_time,

    "status": appointment.status

})

        return Response(data)
from django.contrib.auth import logout

class Logout(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self,request):

        logout(request)

        return Response({
            "message":"Logout Successful"
        })

class UpdateAppointmentStatus(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def patch(self, request, id):

        doctor = Doctor.objects.get(
            user=request.user
        )

        appointment = Appointment.objects.get(
            id=id,
            doctor=doctor
        )

        new_status = request.data.get("status")

        if new_status not in [
            "Upcoming",
            "Completed",
            "Cancelled"
        ]:

            return Response(
                {
                    "message": "Invalid Status"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        appointment.status = new_status
        appointment.save()

        return Response({
            "message": "Appointment Updated Successfully"
        })
class GoogleLogin(APIView):

    def get(self, request):

        user_id = request.GET.get("user_id")

        flow = get_google_flow()

        state = signing.dumps({
            "user_id": user_id
        })

        authorization_url, _ = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent",
            state=state
        )

        return Response({
            "url": authorization_url
        })
from django.core import signing
class GoogleCallback(APIView):

    def get(self, request):

        flow = get_google_flow()

        flow.fetch_token(
            authorization_response=request.build_absolute_uri()
        )

        credentials = flow.credentials

        print("ACCESS:", credentials.token)
        print("REFRESH:", credentials.refresh_token)

        data = signing.loads(request.GET["state"])

        user = User.objects.get(id=data["user_id"])

        if credentials.refresh_token:
            user.google_refresh_token = credentials.refresh_token

        user.google_calendar_email = user.email
        user.save()

        print("Saved:", user.google_refresh_token)

        return Response({
            "message": "Google Connected Successfully"
        })
class PatientProfile(APIView):

    authentication_classes=[JWTAuthentication]
    permission_classes=[IsAuthenticated]

    def get(self,request):

        if request.user.role!="patient":

            return Response(
                {"message":"Access Denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        patient=Patient.objects.get(user=request.user)

        return Response({

            "username":patient.user.username,

            "email":patient.user.email,

            "phone":patient.user.phone,

            "age":patient.age,

            "gender":patient.gender,

            "blood_group":patient.blood_group,

            "address":patient.address

        })
    
class UpdatePatientProfile(APIView):

    authentication_classes=[JWTAuthentication]
    permission_classes=[IsAuthenticated]

    def put(self,request):

        if request.user.role!="patient":

            return Response(
                {"message":"Access Denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        patient=Patient.objects.get(user=request.user)

        user=patient.user

        user.username=request.data.get(
            "username",
            user.username
        )

        user.email=request.data.get(
            "email",
            user.email
        )

        user.phone=request.data.get(
            "phone",
            user.phone
        )

        user.save()

        patient.age=request.data.get(
            "age",
            patient.age
        )

        patient.gender=request.data.get(
            "gender",
            patient.gender
        )

        patient.blood_group=request.data.get(
            "blood_group",
            patient.blood_group
        )

        patient.address=request.data.get(
            "address",
            patient.address
        )

        patient.save()

        return Response({

            "message":"Profile Updated Successfully"

        })
    
class CancelAppointment(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def patch(self, request, id):

        if request.user.role != "patient":

            return Response(
                {
                    "message": "Access Denied"
                },
                status=status.HTTP_403_FORBIDDEN
            )

        patient = Patient.objects.get(
            user=request.user
        )

        try:

            appointment = Appointment.objects.get(
                id=id,
                patient=patient
            )

        except Appointment.DoesNotExist:

            return Response(
                {
                    "message": "Appointment Not Found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        if appointment.status != "Upcoming":

            return Response(
                {
                    "message": "Only Upcoming appointments can be cancelled."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        appointment.status = "Cancelled"
        appointment.save()

        return Response(
            {
                "message": "Appointment Cancelled Successfully"
            },
            status=status.HTTP_200_OK
        )