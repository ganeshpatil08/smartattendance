from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from attendance.models import Student, Attendance, LectureSchedule
from datetime import datetime
import json


# ========================================
# RFID Attendance API
# ========================================
@csrf_exempt
@require_http_methods(["POST"])
def rfid_attendance(request):
    """
    API endpoint for RFID-based attendance marking
    
    Request JSON:
    {
        "rfid_tag": "ABC123456",
        "timestamp": "2026-02-06T10:30:00"  (optional)
    }
    
    Response JSON:
    {
        "success": true,
        "student": "Karan Nikam",
        "student_id": 1,
        "status": "PENDING",
        "message": "RFID verified. Please complete face verification.",
        "requires_face_verification": true
    }
    """
    try:
        data = json.loads(request.body)
        rfid_tag = data.get('rfid_tag')
        
        if not rfid_tag:
            return JsonResponse({
                'success': False,
                'error': 'RFID tag is required'
            }, status=400)
        
        # Find student by RFID tag
        try:
            student = Student.objects.get(rfid_tag=rfid_tag)
        except Student.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Unknown RFID tag'
            }, status=404)
        
        # Get current lecture (you can customize this logic)
        current_time = timezone.now()
        today_day = current_time.strftime('%a').upper()
        
        # Find current lecture based on time
        current_lecture = LectureSchedule.objects.filter(
            day_of_week=today_day,
            start_time__lte=current_time.time(),
            end_time__gte=current_time.time(),
            subject__class_assigned=student.student_class
        ).first()
        
        # Check if already marked today
        today = current_time.date()
        existing = Attendance.objects.filter(
            student=student,
            date=today,
            lecture=current_lecture
        ).first()
        
        if existing:
            return JsonResponse({
                'success': True,
                'student': student.user.get_full_name(),
                'student_id': student.id,
                'status': existing.status,
                'message': f'Attendance already marked as {existing.status}',
                'requires_face_verification': False
            })
        
        # Mark as PENDING - requires face verification
        attendance = Attendance.objects.create(
            student=student,
            lecture=current_lecture,
            date=today,
            status='PENDING',
            method='RFID',
            time_marked=current_time.time()
        )
        
        return JsonResponse({
            'success': True,
            'student': student.user.get_full_name(),
            'student_id': student.id,
            'class': student.student_class.name,
            'roll_number': student.roll_number,
            'status': 'PENDING',
            'message': 'RFID verified. Please complete face verification.',
            'requires_face_verification': True,
            'attendance_id': attendance.id
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


# ========================================
# Face Recognition Attendance API
# ========================================
@csrf_exempt
@require_http_methods(["POST"])
def face_attendance(request):
    """
    API endpoint for face recognition-based attendance verification
    
    Request JSON:
    {
        "student_id": 1,  (optional if face_encoding provided)
        "face_encoding": [0.123, 0.456, ...],  (128-dimensional array)
        "rfid_tag": "ABC123456",  (optional, for verification)
        "timestamp": "2026-02-06T10:30:00"  (optional)
    }
    
    Response JSON:
    {
        "success": true,
        "student": "Karan Nikam",
        "status": "PRESENT",
        "verified": true,
        "sms_sent": true,
        "message": "Attendance marked successfully"
    }
    """
    try:
        data = json.loads(request.body)
        student_id = data.get('student_id')
        face_encoding = data.get('face_encoding')
        rfid_tag = data.get('rfid_tag')
        
        # Find student
        student = None
        confidence_score = None
        
        if student_id:
            student = Student.objects.get(id=student_id)
        elif rfid_tag:
            student = Student.objects.get(rfid_tag=rfid_tag)
        elif face_encoding:
            # Implement face matching logic
            from attendance.face_utils import find_student_by_face
            from attendance.hardware_config import FACE_RECOGNITION
            
            tolerance = FACE_RECOGNITION.get('tolerance', 0.5)
            student, distance = find_student_by_face(face_encoding, tolerance=tolerance)
            
            if student:
                # Calculate confidence score (inverse of distance, normalized to 0-100)
                confidence_score = round((1 - distance) * 100, 2)
            else:
                return JsonResponse({
                    'success': False,
                    'error': 'No matching face found in database. Please ensure student is enrolled.',
                    'tolerance_used': tolerance
                }, status=404)
        else:
            return JsonResponse({
                'success': False,
                'error': 'student_id, rfid_tag, or face_encoding required'
            }, status=400)
        
        # Get current time and lecture
        current_time = timezone.now()
        today = current_time.date()
        today_day = current_time.strftime('%a').upper()
        
        current_lecture = LectureSchedule.objects.filter(
            day_of_week=today_day,
            start_time__lte=current_time.time(),
            end_time__gte=current_time.time(),
            subject__class_assigned=student.student_class
        ).first()
        
        # Update PENDING attendance to PRESENT
        attendance = Attendance.objects.filter(
            student=student,
            date=today,
            status='PENDING'
        ).first()
        
        if attendance:
            # Update existing PENDING record
            attendance.status = 'PRESENT'
            attendance.method = 'RFID+FACE'
            attendance.time_marked = current_time.time()
            attendance.save()
            
            # Send SMS to parent
            sms_sent = False
            sms_error = None
            try:
                from attendance.sms_utils import send_first_attendance_sms
                from attendance.models import SMSLog
                
                sms_sent = send_first_attendance_sms(student)
                
                # Log SMS attempt
                SMSLog.objects.create(
                    student=student,
                    parent=student.parent,
                    message=f"First attendance notification for {student.user.get_full_name()}",
                    sent_successfully=sms_sent
                )
            except Exception as e:
                sms_error = str(e)
                print(f"SMS error: {sms_error}")
            
            response_data = {
                'success': True,
                'student': student.user.get_full_name(),
                'student_id': student.id,
                'status': 'PRESENT',
                'verified': True,
                'sms_sent': sms_sent,
                'message': 'Face verified. Attendance marked as PRESENT.',
                'is_first_attendance': True
            }
            
            if confidence_score is not None:
                response_data['confidence_score'] = confidence_score
            
            return JsonResponse(response_data)
        else:
            # No PENDING record, create new PRESENT record
            attendance = Attendance.objects.create(
                student=student,
                lecture=current_lecture,
                date=today,
                status='PRESENT',
                method='FACE',
                time_marked=current_time.time()
            )
            
            response_data = {
                'success': True,
                'student': student.user.get_full_name(),
                'student_id': student.id,
                'status': 'PRESENT',
                'verified': True,
                'sms_sent': False,
                'message': 'Attendance marked successfully via face recognition.'
            }
            
            if confidence_score is not None:
                response_data['confidence_score'] = confidence_score
            
            return JsonResponse(response_data)
        
    except Student.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Student not found'
        }, status=404)
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


# ========================================
# Fingerprint Attendance API
# ========================================
@csrf_exempt
@require_http_methods(["POST"])
def fingerprint_attendance(request):
    """
    API endpoint for fingerprint-based mid-day verification
    
    Request JSON:
    {
        "fingerprint_id": 1,
        "timestamp": "2026-02-06T14:30:00"  (optional)
    }
    
    Response JSON:
    {
        "success": true,
        "student": "Karan Nikam",
        "status": "PRESENT",
        "message": "Mid-day verification complete"
    }
    """
    try:
        data = json.loads(request.body)
        fingerprint_id = data.get('fingerprint_id')
        
        if not fingerprint_id:
            return JsonResponse({
                'success': False,
                'error': 'Fingerprint ID is required'
            }, status=400)
        
        # Find student by fingerprint ID
        try:
            student = Student.objects.get(fingerprint_id=fingerprint_id)
        except Student.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Unknown fingerprint ID'
            }, status=404)
        
        # Get current time and lecture
        current_time = timezone.now()
        today = current_time.date()
        today_day = current_time.strftime('%a').upper()
        
        # Check if student has first attendance today
        first_attendance = Attendance.objects.filter(
            student=student,
            date=today,
            status='PRESENT'
        ).first()
        
        if not first_attendance:
            return JsonResponse({
                'success': False,
                'error': 'Student has not checked in today. First attendance required.',
                'student': student.user.get_full_name()
            }, status=400)
        
        # Find current lecture
        current_lecture = LectureSchedule.objects.filter(
            day_of_week=today_day,
            start_time__lte=current_time.time(),
            end_time__gte=current_time.time(),
            subject__class_assigned=student.student_class
        ).first()
        
        # Check if already marked for this lecture
        existing = Attendance.objects.filter(
            student=student,
            lecture=current_lecture,
            date=today
        ).first()
        
        if existing:
            return JsonResponse({
                'success': True,
                'student': student.user.get_full_name(),
                'status': existing.status,
                'message': f'Attendance already marked as {existing.status} for this lecture'
            })
        
        # Mark attendance for current lecture
        attendance = Attendance.objects.create(
            student=student,
            lecture=current_lecture,
            date=today,
            status='PRESENT',
            method='FINGER',
            time_marked=current_time.time()
        )
        
        return JsonResponse({
            'success': True,
            'student': student.user.get_full_name(),
            'student_id': student.id,
            'status': 'PRESENT',
            'message': 'Mid-day verification complete. Attendance marked.',
            'lecture': current_lecture.subject.name if current_lecture else 'Unknown'
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


# ========================================
# Student Enrollment API
# ========================================
@csrf_exempt
@require_http_methods(["POST"])
def enroll_student(request):
    """
    API endpoint for enrolling student biometrics
    
    Request JSON:
    {
        "student_id": 1,
        "rfid_tag": "ABC123456",  (optional)
        "face_encoding": [0.123, ...],  (optional)
        "fingerprint_id": 1  (optional)
    }
    
    Response JSON:
    {
        "success": true,
        "message": "Student enrolled successfully"
    }
    """
    try:
        data = json.loads(request.body)
        student_id = data.get('student_id')
        
        if not student_id:
            return JsonResponse({
                'success': False,
                'error': 'student_id is required'
            }, status=400)
        
        try:
            student = Student.objects.get(id=student_id)
        except Student.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Student not found'
            }, status=404)
        
        # Update biometric data
        updated_fields = []
        
        if 'rfid_tag' in data:
            student.rfid_tag = data['rfid_tag']
            updated_fields.append('RFID')
        
        if 'face_encoding' in data:
            # Store face encoding as JSON string
            student.face_encoding = json.dumps(data['face_encoding'])
            updated_fields.append('Face')
        
        if 'fingerprint_id' in data:
            student.fingerprint_id = data['fingerprint_id']
            updated_fields.append('Fingerprint')
        
        student.save()
        
        return JsonResponse({
            'success': True,
            'message': f'Student enrolled successfully. Updated: {", ".join(updated_fields)}',
            'student': student.user.get_full_name(),
            'updated_fields': updated_fields
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


# ========================================
# Get Student Info API
# ========================================
@csrf_exempt
@require_http_methods(["GET", "POST"])
def get_student_info(request):
    """
    Get student information by RFID, fingerprint, or ID
    
    Query params or JSON:
    {
        "rfid_tag": "ABC123456",
        OR "fingerprint_id": 1,
        OR "student_id": 1
    }
    """
    try:
        if request.method == 'GET':
            rfid_tag = request.GET.get('rfid_tag')
            fingerprint_id = request.GET.get('fingerprint_id')
            student_id = request.GET.get('student_id')
        else:
            data = json.loads(request.body)
            rfid_tag = data.get('rfid_tag')
            fingerprint_id = data.get('fingerprint_id')
            student_id = data.get('student_id')
        
        student = None
        if rfid_tag:
            student = Student.objects.get(rfid_tag=rfid_tag)
        elif fingerprint_id:
            student = Student.objects.get(fingerprint_id=fingerprint_id)
        elif student_id:
            student = Student.objects.get(id=student_id)
        else:
            return JsonResponse({
                'success': False,
                'error': 'rfid_tag, fingerprint_id, or student_id required'
            }, status=400)
        
        return JsonResponse({
            'success': True,
            'student': {
                'id': student.id,
                'name': student.user.get_full_name(),
                'roll_number': student.roll_number,
                'class': student.student_class.name,
                'rfid_tag': student.rfid_tag,
                'fingerprint_id': student.fingerprint_id,
                'has_face_encoding': bool(student.face_encoding),
                'parent_phone': student.parent.phone_number if student.parent else None
            }
        })
        
    except Student.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Student not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
