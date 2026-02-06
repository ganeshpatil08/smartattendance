from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.http import HttpResponse
from django.utils import timezone
import csv

from .forms import StudentForm, TeacherForm, LectureScheduleForm
from attendance.models import Attendance, Class, Subject, LectureSchedule, Student, Teacher, Department


# ==========================
# ADMIN CHECK (ONLY ONE)
# ==========================
def is_admin(user):
    return user.is_superuser or user.is_staff


# ==========================
# ADMIN DASHBOARD
# ==========================
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    today_day = timezone.now().strftime('%a').upper()

    context = {
        'total_students': Student.objects.count(),
        'total_teachers': Teacher.objects.count(),
        'lectures_today': LectureSchedule.objects.filter(day_of_week=today_day).count(),
        'recent_activity': Attendance.objects.select_related(
            'student__user'
        ).order_by('-date', '-time_marked')[:5],
    }
    return render(request, 'adminpanel/dashboard.html', context)


# ==========================
# MANAGE LIST PAGES
# ==========================
@login_required
@user_passes_test(is_admin)
def manage_students(request):
    return render(request, 'adminpanel/manage_students.html', {
        'students': Student.objects.select_related('user', 'student_class')
    })


@login_required
@user_passes_test(is_admin)
def manage_teachers(request):
    return render(request, 'adminpanel/manage_teachers.html', {
        'teachers': Teacher.objects.select_related('user', 'department')
    })


@login_required
@user_passes_test(is_admin)
def manage_schedule(request):
    return render(request, 'adminpanel/manage_schedule.html', {
        'lectures': LectureSchedule.objects.select_related(
            'subject', 'subject__teacher', 'subject__class_assigned'
        )
    })


# ==========================
# ADD STUDENT
# ==========================
@login_required
@user_passes_test(is_admin)
def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)

        if form.is_valid():
            username = form.cleaned_data['username']

            if User.objects.filter(username=username).exists():
                form.add_error('username', 'Username already exists.')
            else:
                user = User.objects.create_user(
                    username=username,
                    password=form.cleaned_data['password'],
                    first_name=form.cleaned_data.get('first_name', ''),
                    last_name=form.cleaned_data.get('last_name', '')
                )

                group, _ = Group.objects.get_or_create(name='Student')
                user.groups.add(group)

                student = form.save(commit=False)
                student.user = user
                student.save()

                messages.success(request, 'Student added successfully.')
                return redirect('manage_students')
    else:
        form = StudentForm()

    return render(request, 'adminpanel/add_student.html', {'form': form})


# ==========================
# EDIT STUDENT
# ==========================
@login_required
@user_passes_test(is_admin)
def edit_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    user = student.user

    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)

        if form.is_valid():
            form.save()
            user.username = request.POST.get('username', user.username)
            user.first_name = request.POST.get('first_name', user.first_name)
            user.last_name = request.POST.get('last_name', user.last_name)
            user.save()

            return redirect('manage_students')
    else:
        form = StudentForm(instance=student)

    return render(request, 'adminpanel/add_student.html', {
        'form': form,
        'edit_mode': True
    })


# ==========================
# DELETE STUDENT
# ==========================
@login_required
@user_passes_test(is_admin)
def delete_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    student.user.delete()
    return redirect('manage_students')


# ==========================
# ADD TEACHER
# ==========================
@login_required
@user_passes_test(is_admin)
def add_teacher(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST)

        if form.is_valid():
            username = form.cleaned_data['username']

            if User.objects.filter(username=username).exists():
                form.add_error('username', 'Username already exists.')
            else:
                user = User.objects.create_user(
                    username=username,
                    password=form.cleaned_data['password'],
                    first_name=form.cleaned_data.get('first_name', ''),
                    last_name=form.cleaned_data.get('last_name', ''),
                    email=form.cleaned_data.get('email', '')
                )

                group, _ = Group.objects.get_or_create(name='Teacher')
                user.groups.add(group)

                teacher = form.save(commit=False)
                teacher.user = user
                teacher.save()

                return redirect('manage_teachers')
    else:
        form = TeacherForm()

    return render(request, 'adminpanel/add_teacher.html', {'form': form})


# ==========================
# EDIT TEACHER
# ==========================
@login_required
@user_passes_test(is_admin)
def edit_teacher(request, teacher_id):
    teacher = get_object_or_404(Teacher, id=teacher_id)
    user = teacher.user

    if request.method == 'POST':
        form = TeacherForm(request.POST, instance=teacher)

        if form.is_valid():
            form.save()
            user.username = request.POST.get('username', user.username)
            user.first_name = request.POST.get('first_name', user.first_name)
            user.last_name = request.POST.get('last_name', user.last_name)
            user.email = request.POST.get('email', user.email)
            user.save()

            return redirect('manage_teachers')
    else:
        form = TeacherForm(instance=teacher)

    return render(request, 'adminpanel/add_teacher.html', {
        'form': form,
        'edit_mode': True
    })


# ==========================
# DELETE TEACHER
# ==========================
@login_required
@user_passes_test(is_admin)
def delete_teacher(request, teacher_id):
    teacher = get_object_or_404(Teacher, id=teacher_id)
    teacher.user.delete()
    return redirect('manage_teachers')


# ==========================
# LECTURE CRUD
# ==========================
@login_required
@user_passes_test(is_admin)
def add_lecture(request):
    form = LectureScheduleForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('manage_schedule')
    return render(request, 'adminpanel/add_lecture.html', {'form': form})


@login_required
@user_passes_test(is_admin)
def edit_lecture(request, lecture_id):
    lecture = get_object_or_404(LectureSchedule, id=lecture_id)
    form = LectureScheduleForm(request.POST or None, instance=lecture)
    if form.is_valid():
        form.save()
        return redirect('manage_schedule')
    return render(request, 'adminpanel/add_lecture.html', {'form': form, 'edit_mode': True})


@login_required
@user_passes_test(is_admin)
def delete_lecture(request, lecture_id):
    LectureSchedule.objects.filter(id=lecture_id).delete()
    return redirect('manage_schedule')


# ==========================
# REPORTS & CSV
# ==========================
@login_required
@user_passes_test(is_admin)
def reports_view(request):
    attendance_data = Attendance.objects.select_related(
        'student__user', 'lecture__subject'
    ).order_by('-date')

    class_id = request.GET.get('class')
    if class_id:
        attendance_data = attendance_data.filter(student__student_class_id=class_id)

    date_filter = request.GET.get('date')
    if date_filter:
        attendance_data = attendance_data.filter(date=date_filter)

    return render(request, 'adminpanel/reports.html', {
        'attendance_data': attendance_data,
        'classes': Class.objects.all(),
        'subjects': Subject.objects.all(),
        'selected_class': class_id,
        'selected_date': date_filter
    })


@login_required
@user_passes_test(is_admin)
def export_attendance_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="attendance_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Date', 'Student', 'Class', 'Lecture', 'Status', 'Method'])

    for att in Attendance.objects.select_related(
        'student__user', 'lecture__subject'
    ):
        writer.writerow([
            att.date,
            att.student.user.get_full_name(),
            att.student.student_class,
            att.lecture.subject.name if att.lecture else 'Manual',
            att.status,
            att.method
        ])

    return response
