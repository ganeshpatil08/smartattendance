from django.db import models
from django.conf import settings

class Class(models.Model):
    name = models.CharField(max_length=50, help_text="e.g. 10A")
    division = models.CharField(max_length=10, blank=True)

    def __str__(self):
        return f"{self.name} {self.division}"

class Parent(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='parent_profile', null=True, blank=True)
    phone_number = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)
    
    def __str__(self):
        return f"Parent ({self.phone_number})"

class Student(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    student_class = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='students')
    roll_number = models.CharField(max_length=20, unique=True)
    rfid_tag = models.CharField(max_length=100, unique=True, null=True, blank=True)
    fingerprint_id = models.IntegerField(unique=True, null=True, blank=True, help_text="ID stored in sensor")
    face_encoding = models.TextField(null=True, blank=True, help_text="Serialized face encoding data")
    parent = models.ForeignKey(Parent, on_delete=models.SET_NULL, null=True, blank=True, related_name='children')
    
    def __str__(self):
        return f"{self.user.get_full_name()} ({self.roll_number})"


class Department(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Teacher(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='teachers')

    def __str__(self):
        return self.user.get_full_name()

class Subject(models.Model):
    name = models.CharField(max_length=100)
    class_assigned = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='subjects')
    teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True, related_name='subjects')

    def __str__(self):
        return f"{self.name} - {self.class_assigned}"

class LectureSchedule(models.Model):
    DAYS_OF_WEEK = (
        ('MON', 'Monday'),
        ('TUE', 'Tuesday'),
        ('WED', 'Wednesday'),
        ('THU', 'Thursday'),
        ('FRI', 'Friday'),
        ('SAT', 'Saturday'),
        ('SUN', 'Sunday'),
    )
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    day_of_week = models.CharField(max_length=3, choices=DAYS_OF_WEEK)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.subject} on {self.day_of_week} ({self.start_time}-{self.end_time})"

class Attendance(models.Model):
    METHODS = (
        ('RFID', 'RFID'),
        ('FACE', 'Face Recognition'),
        ('FINGER', 'Fingerprint'),
        ('MANUAL', 'Manual'),
        ('RFID+FACE', 'RFID + Face Verified'),
    )
    STATUSES = (
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
        ('LATE', 'Late'),
        ('PENDING', 'Pending Verification'),
    )
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendances')
    lecture = models.ForeignKey(LectureSchedule, on_delete=models.CASCADE, null=True, blank=True)
    date = models.DateField(auto_now_add=True)
    time_marked = models.TimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUSES, default='ABSENT')
    method = models.CharField(max_length=10, choices=METHODS)
    
    class Meta:
        unique_together = ('student', 'lecture', 'date')

    def __str__(self):
        return f"{self.student} - {self.status} - {self.date}"

class SMSLog(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    parent = models.ForeignKey(Parent, on_delete=models.CASCADE, null=True, blank=True)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    sent_successfully = models.BooleanField(default=False)

    def __str__(self):
        return f"SMS to {self.student} at {self.timestamp}"
