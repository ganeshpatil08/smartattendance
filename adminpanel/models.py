from django.db import models
from django.contrib.auth.models import User


# =======================
# Department
# =======================
class Department(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# =======================
# Class
# =======================
class Class(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# =======================
# Student
# =======================
class Student(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='student_profile'
    )
    roll_number = models.CharField(max_length=20)
    student_class = models.ForeignKey(
        Class,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.roll_number})"


# =======================
# Teacher
# =======================
class Teacher(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='teacher_profile'
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.user.get_full_name()


# =======================
# Subject
# =======================
class Subject(models.Model):
    name = models.CharField(max_length=100)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    class_assigned = models.ForeignKey(Class, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.name} - {self.class_assigned}"


# =======================
# Lecture Schedule
# =======================
class LectureSchedule(models.Model):
    DAYS = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
    ]

    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    day_of_week = models.CharField(max_length=10, choices=DAYS)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.subject} ({self.day_of_week})"



# =======================
# Attendance
# =======================
class Attendance(models.Model):
    STATUS_CHOICES = [
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
        ('LATE', 'Late'),
    ]

    METHOD_CHOICES = [
        ('RFID', 'RFID'),
        ('FACE', 'Face Recognition'),
        ('FINGERPRINT', 'Fingerprint'),
        ('MANUAL', 'Manual'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    lecture = models.ForeignKey(LectureSchedule, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    method = models.CharField(max_length=15, choices=METHOD_CHOICES)

    def __str__(self):
        return f"{self.student} | {self.date} | {self.status}"
