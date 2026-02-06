from django.urls import path
from . import views

urlpatterns = [
    path('', views.teacher_dashboard, name='teacher_dashboard'),
    path('mark/', views.mark_attendance_manual, name='mark_attendance_manual'),
    path('mark/<int:lecture_id>/', views.mark_attendance_manual, name='mark_attendance_manual_lecture'),
    path('lectures/', views.my_lectures, name='my_lectures'),
]
