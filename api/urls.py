from django.urls import path
from . import views

urlpatterns = [
    # Attendance marking endpoints
    path('attendance/rfid/', views.rfid_attendance, name='api_rfid_attendance'),
    path('attendance/face/', views.face_attendance, name='api_face_attendance'),
    path('attendance/fingerprint/', views.fingerprint_attendance, name='api_fingerprint_attendance'),
    
    # Student enrollment and info
    path('enroll/', views.enroll_student, name='api_enroll_student'),
    path('student/info/', views.get_student_info, name='api_student_info'),
]
