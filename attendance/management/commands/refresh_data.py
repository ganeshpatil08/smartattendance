from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from attendance.models import Student, Teacher, Class, Subject, Department
from django.utils import timezone

class Command(BaseCommand):
    help = 'Refreshes data based on user request'

    def handle(self, *args, **options):
        # 1. Cleanup Old Users
        self.stdout.write("Deleting old users...")
        users_to_delete = User.objects.filter(first_name__in=['John', 'Alice'], last_name__in=['Doe', 'Smith'])
        for u in users_to_delete:
            u.delete()
            self.stdout.write(f"Deleted user: {u.username}")

        # 2. Setup Base Data (Departments & Classes)
        self.stdout.write("\nSetting up Departments and Classes...")
        dept_cs, _ = Department.objects.get_or_create(name="Computer Science")
        dept_it, _ = Department.objects.get_or_create(name="Information Technology")
        
        class_fy, _ = Class.objects.get_or_create(name="FY BSc IT", division="A")
        class_sy, _ = Class.objects.get_or_create(name="SY BSc IT", division="A")

        # 3. Create Teacher: Harmanpreet Kaur
        self.stdout.write("\nCreating Teacher: Harmanpreet Kaur...")
        if not User.objects.filter(username='harmanpreet').exists():
            user_t = User.objects.create_user(
                username='harmanpreet', 
                email='harman@example.com', 
                password='password123',
                first_name='Harmanpreet',
                last_name='Kaur'
            )
            teacher_group = Group.objects.get(name='Teacher')
            user_t.groups.add(teacher_group)
            
            Teacher.objects.create(
                user=user_t,
                department=dept_cs
            )
            self.stdout.write(self.style.SUCCESS("Created Teacher: Harmanpreet Kaur"))
        else:
            self.stdout.write("Teacher Harmanpreet already exists.")

        # 4. Create Student: Karan Nikam
        self.stdout.write("\nCreating Student: Karan Nikam...")
        if not User.objects.filter(username='karan').exists():
            user_s = User.objects.create_user(
                username='karan', 
                password='password123',
                first_name='Karan',
                last_name='Nikam'
            )
            student_group = Group.objects.get(name='Student')
            user_s.groups.add(student_group)
            
            Student.objects.create(
                user=user_s,
                student_class=class_fy,
                roll_number='101'
            )
            self.stdout.write(self.style.SUCCESS("Created Student: Karan Nikam"))
        else:
            self.stdout.write("Student Karan already exists.")

        # 5. Create Subjects
        self.stdout.write("\nCreating Subjects...")
        teacher_harman = Teacher.objects.get(user__username='harmanpreet')
        
        # Python for FY
        sub_python, created = Subject.objects.get_or_create(
            name="Python Programming",
            class_assigned=class_fy,
            defaults={'teacher': teacher_harman}
        )
        if created: self.stdout.write("Created Subject: Python")

        # DBMS for SY
        sub_dbms, created = Subject.objects.get_or_create(
            name="Database Management Systems (DBMS)",
            class_assigned=class_sy,
            defaults={'teacher': teacher_harman}
        )
        if created: self.stdout.write("Created Subject: DBMS")

        # 6. Create Lecture Schedule
        self.stdout.write("\nCreating Lecture Schedules...")
        from attendance.models import LectureSchedule
        import datetime
        
        # Python: Mon, Wed, Fri (10:00 - 11:00)
        LectureSchedule.objects.get_or_create(
            subject=sub_python,
            day_of_week='MON',
            start_time=datetime.time(10, 0),
            end_time=datetime.time(11, 0)
        )
        # DBMS: Tue, Thu (12:00 - 01:00)
        LectureSchedule.objects.get_or_create(
            subject=sub_dbms,
            day_of_week='TUE',
            start_time=datetime.time(12, 0),
            end_time=datetime.time(13, 0)
        )
        self.stdout.write("Created Schedules for Python and DBMS.")

        self.stdout.write(self.style.SUCCESS("\nData Refresh Completed Successfully!"))
