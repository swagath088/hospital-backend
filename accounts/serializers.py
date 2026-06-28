from rest_framework import serializers
from .models import (
    User,
    Doctor,
    Patient,
    Availability,
    Appointment
)

class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User

        fields = [
            "username",
            "email",
            "password",
            "phone",
            "role"
        ]

        extra_kwargs = {
            "password": {
                "write_only": True
            }
        }

    def create(self, validated_data):

        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
            phone=validated_data["phone"],
            role=validated_data["role"]
        )

        return user

    def validate_email(self, value):

        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError(
                "Email already exists."
            )

        return value

    def validate_phone(self, value):

        if User.objects.filter(phone=value).exists():
            raise serializers.ValidationError(
                "Mobile already exists."
            )

        return value
    def validate_username(self, value):

        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError(
                "Username already exists."
            )

        return value


class Doctorserializer(serializers.ModelSerializer):

    class Meta:
        model = Doctor

        fields = [
            "specialization",
            "license_number",
            "hospital",
            "experience"
        ]


class Patientserializer(serializers.ModelSerializer):

    class Meta:
        model = Patient

        fields = [
            "age",
            "gender",
            "blood_group"
        ]

class AvailabilitySerializer(serializers.ModelSerializer):

    class Meta:
        model = Availability

        fields = [
            "id",
            "date",
            "start_time",
            "end_time",
            "is_booked"
        ]

class AppointmentSerializer(serializers.ModelSerializer):

    patient = serializers.CharField(
        source="patient.user.username",
        read_only=True
    )

    doctor = serializers.CharField(
        source="doctor.user.username",
        read_only=True
    )

    date = serializers.DateField(
        source="slot.date",
        read_only=True
    )

    start_time = serializers.TimeField(
        source="slot.start_time",
        read_only=True
    )

    end_time = serializers.TimeField(
        source="slot.end_time",
        read_only=True
    )

    class Meta:

        model = Appointment

        fields = [

            "id",

            "doctor",

            "patient",

            "date",

            "start_time",

            "end_time",

            "status"

        ]