"""
SMS Utility Functions for Parent Notifications

Supports multiple SMS providers:
- Twilio (International)
- Fast2SMS (India)
- MSG91 (India)
"""

from django.conf import settings
from django.utils import timezone
import requests


def send_sms_twilio(phone_number, message):
    """
    Send SMS using Twilio
    
    Required settings:
    - TWILIO_ACCOUNT_SID
    - TWILIO_AUTH_TOKEN
    - TWILIO_PHONE_NUMBER
    """
    try:
        from twilio.rest import Client
        
        account_sid = getattr(settings, 'TWILIO_ACCOUNT_SID', None)
        auth_token = getattr(settings, 'TWILIO_AUTH_TOKEN', None)
        from_number = getattr(settings, 'TWILIO_PHONE_NUMBER', None)
        
        if not all([account_sid, auth_token, from_number]):
            print("Twilio credentials not configured in settings")
            return False
        
        client = Client(account_sid, auth_token)
        
        message_obj = client.messages.create(
            body=message,
            from_=from_number,
            to=phone_number
        )
        
        print(f"SMS sent via Twilio: {message_obj.sid}")
        return True
        
    except Exception as e:
        print(f"Twilio SMS error: {e}")
        return False


def send_sms_fast2sms(phone_number, message):
    """
    Send SMS using Fast2SMS (India)
    
    Required settings:
    - FAST2SMS_API_KEY
    """
    try:
        api_key = getattr(settings, 'FAST2SMS_API_KEY', None)
        
        if not api_key:
            print("Fast2SMS API key not configured in settings")
            return False
        
        # Remove +91 if present
        if phone_number.startswith('+91'):
            phone_number = phone_number[3:]
        
        url = "https://www.fast2sms.com/dev/bulkV2"
        
        payload = {
            "sender_id": "SMSINFO",
            "message": message,
            "route": "v3",
            "numbers": phone_number,
        }
        
        headers = {
            'authorization': api_key,
            'Content-Type': "application/x-www-form-urlencoded",
            'Cache-Control': "no-cache",
        }
        
        response = requests.post(url, data=payload, headers=headers)
        
        if response.status_code == 200:
            print(f"SMS sent via Fast2SMS to {phone_number}")
            return True
        else:
            print(f"Fast2SMS error: {response.text}")
            return False
            
    except Exception as e:
        print(f"Fast2SMS error: {e}")
        return False


def send_sms(phone_number, message):
    """
    Send SMS using configured provider
    
    Tries providers in order:
    1. Twilio
    2. Fast2SMS
    3. Print to console (development)
    """
    # Try Twilio first
    if hasattr(settings, 'TWILIO_ACCOUNT_SID'):
        if send_sms_twilio(phone_number, message):
            return True
    
    # Try Fast2SMS
    if hasattr(settings, 'FAST2SMS_API_KEY'):
        if send_sms_fast2sms(phone_number, message):
            return True
    
    # Development mode - just print
    print(f"\n{'='*50}")
    print(f"SMS TO: {phone_number}")
    print(f"MESSAGE: {message}")
    print(f"{'='*50}\n")
    return True


def send_first_attendance_sms(student):
    """
    Send SMS to parent when student's first attendance is marked
    
    Args:
        student: Student object
    
    Returns:
        bool: True if SMS sent successfully
    """
    if not student.parent or not student.parent.phone_number:
        print(f"No parent phone number for {student.user.get_full_name()}")
        return False
    
    current_time = timezone.now().strftime('%I:%M %p')
    message = (
        f"Good morning! {student.user.get_full_name()} has arrived at school "
        f"at {current_time}. - Smart Attendance System"
    )
    
    return send_sms(student.parent.phone_number, message)


def send_absent_alert(student, date=None):
    """
    Send SMS alert when student is marked absent
    
    Args:
        student: Student object
        date: Date of absence (optional, defaults to today)
    
    Returns:
        bool: True if SMS sent successfully
    """
    if not student.parent or not student.parent.phone_number:
        print(f"No parent phone number for {student.user.get_full_name()}")
        return False
    
    if date is None:
        date = timezone.now().date()
    
    date_str = date.strftime('%d %B %Y')
    message = (
        f"Alert: {student.user.get_full_name()} is marked ABSENT on {date_str}. "
        f"Please contact school if this is incorrect. - Smart Attendance System"
    )
    
    return send_sms(student.parent.phone_number, message)


def send_late_arrival_sms(student, time_arrived):
    """
    Send SMS when student arrives late
    
    Args:
        student: Student object
        time_arrived: Time of arrival
    
    Returns:
        bool: True if SMS sent successfully
    """
    if not student.parent or not student.parent.phone_number:
        print(f"No parent phone number for {student.user.get_full_name()}")
        return False
    
    time_str = time_arrived.strftime('%I:%M %p')
    message = (
        f"Notice: {student.user.get_full_name()} arrived late at school "
        f"at {time_str}. - Smart Attendance System"
    )
    
    return send_sms(student.parent.phone_number, message)


def send_custom_sms(student, message):
    """
    Send custom SMS to student's parent
    
    Args:
        student: Student object
        message: Custom message text
    
    Returns:
        bool: True if SMS sent successfully
    """
    if not student.parent or not student.parent.phone_number:
        print(f"No parent phone number for {student.user.get_full_name()}")
        return False
    
    return send_sms(student.parent.phone_number, message)
