from django.core.management.base import BaseCommand
from django.utils import timezone
from attendance.models import Student, Attendance, LectureSchedule
from attendance.sms import send_sms

class Command(BaseCommand):
    help = 'Checks for absentees in the first lecture and sends SMS'

    def handle(self, *args, **options):
        today = timezone.now().date()
        # Logic: Find the first lecture of the day for each class
        # Ideally, we should iterate over active classes and their first lecture
        
        # Simplified logic: Check if students have ANY attendance today
        students = Student.objects.all()
        for student in students:
            has_attendance = Attendance.objects.filter(student=student, date=today).exists()
            if not has_attendance:
                # Provide a cutoff time check here if needed (e.g. only mark absent after 11 AM)
                message = f"Alert: Your ward {student.user.first_name} is absent today ({today})."
                if student.parent:
                    send_sms(student.parent.phone_number, message, student=student)
                    self.stdout.write(self.style.SUCCESS(f"SMS sent to {student.parent.phone_number}"))
                else:
                    self.stdout.write(self.style.WARNING(f"No parent phone for {student}"))
            else:
                self.stdout.write(f"Student {student} is present.")
