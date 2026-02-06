from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from .forms import AttendanceForm
from attendance.models import LectureSchedule, Attendance, Class
from django.utils import timezone
from django.contrib import messages
from attendance.utils import get_current_lecture

def is_teacher(user):
    return user.groups.filter(name='Teacher').exists()

@login_required
@user_passes_test(is_teacher)
def teacher_dashboard(request):
    try:
        teacher = request.user.teacher
        today_day = timezone.now().strftime('%a').upper()
        lectures = LectureSchedule.objects.filter(
            subject__teacher=teacher, 
            day_of_week=today_day
        ).order_by('start_time')
    except:
        lectures = []
        
    return render(request, 'teacherpanel/dashboard.html', {'lectures': lectures})

@login_required
@user_passes_test(is_teacher)
def mark_attendance_manual(request, lecture_id=None):
    lecture = None
    class_id = None
    
    if lecture_id:
        lecture = get_object_or_404(LectureSchedule, id=lecture_id)
        class_id = lecture.subject.class_assigned.id
        
    if request.method == 'POST':
        form = AttendanceForm(request.POST, class_id=class_id)
        if form.is_valid():
            attendance = form.save(commit=False)
            if lecture:
                attendance.lecture = lecture
                attendance.subject = lecture.subject
            else:
                 pass
            
            attendance.method = 'MANUAL'
            # Check for existing
            exists = Attendance.objects.filter(student=attendance.student, lecture=attendance.lecture, date=timezone.now().date()).exists()
            if exists:
                 messages.warning(request, f"Attendance for {attendance.student} already marked.")
            else:
                 attendance.save()
                 messages.success(request, f"Marked {attendance.status} for {attendance.student}.")
            
            return redirect('mark_attendance_manual_lecture', lecture_id=lecture.id) if lecture else redirect('mark_attendance_manual')
    else:
        form = AttendanceForm(class_id=class_id)

    return render(request, 'teacherpanel/mark_attendance.html', {'lecture': lecture, 'form': form})

@login_required
@user_passes_test(is_teacher)
def my_lectures(request):
    try:
        teacher = request.user.teacher
        lectures = LectureSchedule.objects.filter(subject__teacher=teacher).order_by('day_of_week', 'start_time')
    except:
        lectures = []
    return render(request, 'teacherpanel/my_lectures.html', {'lectures': lectures})
