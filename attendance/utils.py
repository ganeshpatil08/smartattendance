from django.utils import timezone
from .models import LectureSchedule

def get_current_lecture(class_obj=None):
    """
    Finds the active lecture for the current time and optional class.
    """
    now = timezone.now()
    current_time = now.time()
    current_day = now.strftime('%a').upper() # MON, TUE...
    
    # Map Python's strftime to model choices if needed
    # %a gives Mon, Tue. Model uses MON, TUE.
    
    lectures = LectureSchedule.objects.filter(
        day_of_week=current_day,
        start_time__lte=current_time,
        end_time__gte=current_time,
        is_active=True
    )
    
    if class_obj:
        lectures = lectures.filter(subject__class_assigned=class_obj)
        
    return lectures.first()
