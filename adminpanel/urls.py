from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('schedule/', views.manage_schedule, name='manage_schedule'),
    path('schedule/add/', views.add_lecture, name='add_lecture'),
    path('reports/', views.reports_view, name='reports'),
    path('reports/export/csv/', views.export_attendance_csv, name='export_attendance_csv'),
    path('students/', views.manage_students, name='manage_students'),
    path('students/add/', views.add_student, name='add_student'),
    path('teachers/', views.manage_teachers, name='manage_teachers'),
    path('teachers/add/', views.add_teacher, name='add_teacher'),
    path('students/edit/<int:student_id>/', views.edit_student, name='edit_student'),
    path('students/delete/<int:student_id>/', views.delete_student, name='delete_student'),
    path('teachers/edit/<int:teacher_id>/', views.edit_teacher, name='edit_teacher'),
    path('teachers/delete/<int:teacher_id>/', views.delete_teacher, name='delete_teacher'),
    path('schedule/edit/<int:lecture_id>/', views.edit_lecture, name='edit_lecture'),
    path('schedule/delete/<int:lecture_id>/', views.delete_lecture, name='delete_lecture'),
]
