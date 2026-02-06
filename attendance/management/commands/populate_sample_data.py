from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from attendance.models import Class, Student, Teacher, Parent, Subject, LectureSchedule
from django.utils import timezone
import datetime

class Command(BaseCommand):
    help = 'Populates the database with sample data'

    def handle(self, *args, **options):
        self.stdout.write("Populating data...")

        # 1. Create Groups (just in case)
        admin_group, _ = Group.objects.get_or_create(name='Admin')
        teacher_group, _ = Group.objects.get_or_create(name='Teacher')
        student_group, _ = Group.objects.get_or_create(name='Student')

        # 2. Create Users
        # Admin
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            admin_user.groups.add(admin_group)
            self.stdout.write("Created Admin: admin / admin123")
        
        # Teacher
        if not User.objects.filter(username='teacher1').exists():
            t_user = User.objects.create_user('teacher1', 'teacher@example.com', 'teacher123')
            t_user.first_name = "John"
            t_user.last_name = "Doe"
            t_user.save()
            t_user.groups.add(teacher_group)
            Teacher.objects.create(user=t_user, department="Science")
            self.stdout.write("Created Teacher: teacher1 / teacher123")

        # Student
        class_10a, _ = Class.objects.get_or_create(name="10", division="A")

        if not User.objects.filter(username='student1').exists():
            s_user = User.objects.create_user('student1', 'student@example.com', 'student123')
            s_user.first_name = "Alice"
            s_user.last_name = "Smith"
            s_user.save()
            s_user.groups.add(student_group)
            # Create Parent
            parent = Parent.objects.create(phone_number="1234567890", email="parent@example.com")
            
            Student.objects.create(
                user=s_user,
                student_class=class_10a,
                roll_number="101",
                parent=parent,
                rfid_tag="TAG_12345", # Matches mock script
                fingerprint_id=123 # Example
            )
            self.stdout.write("Created Student: student1 / student123")

        # 3. Subjects & Lectures
        maths, _ = Subject.objects.get_or_create(name="Mathematics", class_assigned=class_10a, teacher=Teacher.objects.get(user__username='teacher1'))
        
        # Create a lecture for TODAY at current time (spanning 2 hours)
        now = timezone.now()
        day_str = now.strftime('%a').upper() # MON, TUE...
        
        # Ensure we match the model choices keys (MON, TUE, WED, THU, FRI, SAT, SUN)
        # Python's %a gives Mon, Tue... so we upper() it.
        
        start_time = (now - datetime.timedelta(minutes=30)).time()
        end_time = (now + datetime.timedelta(hours=1, minutes=30)).time()
        
        LectureSchedule.objects.create(
            subject=maths,
            day_of_week=day_str,
            start_time=start_time,
            end_time=end_time,
            is_active=True
        )
        self.stdout.write(f"Created Lecture for TODAY ({day_str}) for Maths.")

        self.stdout.write(self.style.SUCCESS("Sample data populated successfully!"))
