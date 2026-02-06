from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from attendance.models import Attendance, Subject


def is_student(user):
    return user.groups.filter(name='Student').exists()


@login_required
@user_passes_test(is_student)
def student_dashboard(request):

    # ✅ FIXED ACCESS
    student = request.user.student

    # =========================
    # OVERALL ATTENDANCE
    # =========================
    total_lectures = Attendance.objects.filter(student=student).count()
    total_present = Attendance.objects.filter(
        student=student,
        status='PRESENT'
    ).count()
    total_absent = Attendance.objects.filter(
        student=student,
        status='ABSENT'
    ).count()

    attendance_percentage = 0
    if total_lectures > 0:
        attendance_percentage = round(
            (total_present / total_lectures) * 100, 1
        )

    # =========================
    # SUBJECT-WISE STATS
    # =========================
    subjects = Subject.objects.filter(
        class_assigned=student.student_class
    )

    subject_stats = []

    for subject in subjects:
        # Get attendance records for this subject
        total = Attendance.objects.filter(
            student=student,
            lecture__subject=subject
        ).count()

        attended = Attendance.objects.filter(
            student=student,
            lecture__subject=subject,
            status='PRESENT'
        ).count()
        
        # Calculate absent count
        absent = total - attended

        percentage = 0
        if total > 0:
            percentage = round((attended / total) * 100, 1)

        subject_stats.append({
            'name': subject.name,
            'total': total,
            'attended': attended,
            'absent': absent,
            'percentage': percentage
        })


    context = {
        'student': student,
        'attendance_percentage': attendance_percentage,
        'total_lectures': total_lectures,
        'total_present': total_present,
        'total_absent': total_absent,
        'subject_stats': subject_stats
    }

    return render(request, 'studentpanel/dashboard.html', context)


@login_required
@user_passes_test(is_student)
def my_statistics(request):
    """
    Display detailed attendance history for the student
    """
    student = request.user.student
    
    # Get all attendance records for this student, ordered by date (newest first)
    attendance_records = Attendance.objects.filter(
        student=student
    ).select_related('lecture', 'lecture__subject').order_by('-date', '-time_marked')
    
    # Calculate overall statistics
    total_lectures = attendance_records.count()
    total_present = attendance_records.filter(status='PRESENT').count()
    total_absent = attendance_records.filter(status='ABSENT').count()
    
    attendance_percentage = 0
    if total_lectures > 0:
        attendance_percentage = round((total_present / total_lectures) * 100, 1)
    
    # Get subject-wise statistics
    subjects = Subject.objects.filter(class_assigned=student.student_class)
    subject_stats = []
    
    for subject in subjects:
        subject_attendance = attendance_records.filter(lecture__subject=subject)
        total = subject_attendance.count()
        present = subject_attendance.filter(status='PRESENT').count()
        
        percentage = 0
        if total > 0:
            percentage = round((present / total) * 100, 1)
        
        subject_stats.append({
            'name': subject.name,
            'total': total,
            'present': present,
            'absent': total - present,
            'percentage': percentage
        })
    
    context = {
        'student': student,
        'attendance_records': attendance_records,
        'total_lectures': total_lectures,
        'total_present': total_present,
        'total_absent': total_absent,
        'attendance_percentage': attendance_percentage,
        'subject_stats': subject_stats
    }
    
    return render(request, 'studentpanel/statistics.html', context)
