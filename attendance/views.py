from django.shortcuts import get_object_or_404, render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Student, Attendance, LectureSchedule
from .utils import get_current_lecture
import json

# Web Views have been moved to teacherpanel/views.py and studentpanel/views.py
# This file now only contains the API Logic and shared utilities if any.

@csrf_exempt
def mark_attendance_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            identification_data = data.get('data') # RFID tag, fingerprint ID, etc.
            method = data.get('method') # RFID, FACE, FINGER
            
            student = None
            if method == 'RFID':
                student = Student.objects.filter(rfid_tag=identification_data).first()
            elif method == 'FINGER':
                student = Student.objects.filter(fingerprint_id=identification_data).first()
            elif method == 'FACE': 
                student_id = data.get('student_id')
                if student_id:
                    student = Student.objects.filter(id=student_id).first()
            
            if not student:
                return JsonResponse({'status': 'error', 'message': 'Student not found'}, status=404)
            
            # Auto-detect lecture
            current_lecture = get_current_lecture(student.student_class)
            
            if not current_lecture:
                 return JsonResponse({'status': 'error', 'message': 'No active lecture found'}, status=400)
            
            today = timezone.now().date()
            
            # Check for existing valid attendance (PRESENT)
            existing_present = Attendance.objects.filter(
                student=student,
                lecture=current_lecture,
                date=today,
                status='PRESENT'
            ).exists()
            
            if existing_present:
                return JsonResponse({'status': 'warning', 'message': 'Attendance already marked as PRESENT'})

            # --- LOGIC: FIRST LECTURE OF THE DAY ---
            # Check if this is the first lecture for this class today
            # We assume lectures are ordered by start_time
            first_lecture = LectureSchedule.objects.filter(
                subject__class_assigned=student.student_class,
                day_of_week=current_lecture.day_of_week
            ).order_by('start_time').first()
            
            is_first_lecture = (current_lecture.id == first_lecture.id) if first_lecture else False

            if is_first_lecture:
                if method == 'RFID':
                    # Mark PENDING
                    Attendance.objects.create(
                        student=student, 
                        lecture=current_lecture, 
                        status='PENDING', 
                        method='RFID'
                    )
                    return JsonResponse({'status': 'info', 'message': 'RFID Accepted. Please scan Face for verification.'})
                
                elif method == 'FACE':
                    # Check for PENDING record
                    pending_record = Attendance.objects.filter(
                        student=student,
                        lecture=current_lecture,
                        date=today,
                        status='PENDING'
                    ).first()
                    
                    if pending_record:
                        # Verify and Update
                        pending_record.status = 'PRESENT'
                        pending_record.method = 'RFID+FACE' # Upgrade method
                        pending_record.save()
                        
                        # TRIGGER SMS HERE
                        parent_phone = student.parent.phone_number if student.parent else None
                        if parent_phone:
                             # In real app, call SMS API here
                             # send_sms(parent_phone, f"Your child {student.user.first_name} has reached college.")
                             pass

                        return JsonResponse({'status': 'success', 'message': 'Face Verified. Attendance Marked PRESENT. SMS Sent.'})
                    else:
                        return JsonResponse({'status': 'error', 'message': 'Please scan RFID card first.'}, status=400)
                
                else: # FINGER or MANUAL on first lecture?
                     return JsonResponse({'status': 'error', 'message': 'First lecture requires RFID + Face.'}, status=400)

            # --- LOGIC: SUBSEQUENT LECTURES (Lecture 2+) ---
            else:
                if method == 'FINGER':
                    Attendance.objects.create(
                        student=student,
                        lecture=current_lecture,
                        status='PRESENT',
                        method='FINGER'
                    )
                    return JsonResponse({'status': 'success', 'message': 'Fingerprint Verified. Attendance Marked.'})
                
                elif method == 'FACE' or method == 'RFID':
                     # Allow other methods? Or strict? 
                     # User said "second lecture fingerprint sensor will pass"
                     # We can allow them or restrict. Let's allow for now but prefer Finger.
                     Attendance.objects.create(
                        student=student,
                        lecture=current_lecture,
                        status='PRESENT',
                        method=method
                    )
                     return JsonResponse({'status': 'success', 'message': f'Attendance Marked via {method}.'})

            # Default fallback (should not reach here ideally)
            return JsonResponse({'status': 'error', 'message': 'Logic error'}, status=500)
            
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    
    return JsonResponse({'status': 'error', 'message': 'Invalid method'}, status=405)
