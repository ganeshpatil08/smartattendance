from django.contrib import admin
from .models import (
    Department,
    Class,
    Student,
    Teacher,
    Subject,
    LectureSchedule,
    Attendance
)

# =======================
# Department
# =======================
@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


# =======================
# Class
# =======================
@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


# =======================
# Teacher
# =======================
@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'department')
    list_filter = ('department',)
    search_fields = ('user__username', 'user__first_name', 'user__last_name')


# =======================
# Student
# =======================
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'roll_number', 'student_class')
    list_filter = ('student_class',)
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'roll_number')


# =======================
# Subject
# =======================
@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'department', 'class_assigned', 'teacher')
    list_filter = ('department', 'class_assigned')
    search_fields = ('name',)


# =======================
# Lecture Schedule
# =======================
@admin.register(LectureSchedule)
class LectureScheduleAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'subject',
        'day_of_week',
        'start_time',
        'end_time',
        'is_active'
    )
    list_filter = ('day_of_week', 'is_active')
    ordering = ('day_of_week', 'start_time')


# =======================
# Attendance
# =======================
@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'lecture', 'date', 'status', 'method')
    list_filter = ('status', 'method', 'date')
    search_fields = ('student__user__username',)
