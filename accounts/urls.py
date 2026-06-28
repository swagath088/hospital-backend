
from django.urls import path
from . import views
urlpatterns = [
    path('doctorregister/',views.Doctorregister.as_view(),name="doctorregister"),
    path('patientregister/',views.Patientregister.as_view(),name="Patientregister"),
    path('login/',views.Login.as_view(),name="login"),
    path("admindoctors/", views.DoctorList.as_view()),
    path("adminpatients/",views.PatientList.as_view()),
    path("approvedoctor/<int:id>/",views.ApproveDoctor.as_view()),
    path("rejectdoctor/<int:id>/",views.RejectDoctor.as_view()),
    path("sendotp/",views.SendOTP.as_view()),
    path( "resetpassword/",views.ResetPassword.as_view()),
    path("makesuperuser/<int:id>/",views.MakeSuperUser.as_view(),),
    path("adminlogin/",views.AdminLogin.as_view()),
    path("doctor/dashboard/",views.DoctorDashboard.as_view(),name="doctor-dashboard"),
    path("doctor/availability/",views.DoctorAvailability.as_view(),name="doctor-availability"),
    path("doctor/availability/<int:id>/",views.DoctorAvailabilityDetail.as_view(),name="doctor-availability-detail"),
    path(
    "doctor/profile/",
    views.DoctorProfile.as_view(),
    name="doctor-profile"
),

path(
    "doctor/profile/update/",
    views.UpdateDoctorProfile.as_view(),
    name="doctor-profile-update"
),

path(
    "doctor/change-password/",
    views.DoctorChangePassword.as_view(),
    name="doctor-change-password"
),
path(
    "patient/dashboard/",
    views.PatientDashboard.as_view()
),
path(
    "patient/doctors/",
    views.ApprovedDoctors.as_view()
),
path(
    "patient/doctor/<int:id>/slots/",
    views.DoctorAvailableSlots.as_view()
),  
path(
    "patient/book/",
    views.BookAppointment.as_view()
),
path(
    "patient/appointments/",
    views.PatientAppointments.as_view()
),
path(
    "doctor/appointments/",
    views.DoctorAppointments.as_view()
),
path("logout/", views.Logout.as_view()),
path(
    "doctor/appointments/<int:id>/",
    views.UpdateAppointmentStatus.as_view()
),
path(

"doctor/appointments/<int:id>/",

views.UpdateAppointmentStatus.as_view()

),
path(
    "google/login/",
    views.GoogleLogin.as_view()
),
path(
    "google/callback/",
    views.GoogleCallback.as_view(),
    name="google-callback"
),
path(
    "patient/profile/",
    views.PatientProfile.as_view(),
    name="patient-profile"
),

path(
    "patient/profile/update/",
    views.UpdatePatientProfile.as_view(),
    name="patient-profile-update"
),
path(
    "patient/appointments/<int:id>/cancel/",
    views.CancelAppointment.as_view(),
),
]