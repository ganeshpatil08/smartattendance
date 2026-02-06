import logging

logger = logging.getLogger(__name__)

from .models import SMSLog

def send_sms(phone_number, message, student=None):
    """
    Mock SMS sending function.
    In production, integrate with Twilio or Fast2SMS here.
    """
    logger.info(f"Sending SMS to {phone_number}: {message}")
    print(f"----- SMS SENT TO {phone_number} -----\n{message}\n--------------------------------------")
    
    if student:
        try:
            SMSLog.objects.create(
                student=student,
                parent=student.parent,
                message=message,
                sent_successfully=True
            )
        except Exception as e:
            logger.error(f"Failed to log SMS: {e}")

    return True
