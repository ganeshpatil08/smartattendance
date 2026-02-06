from django.urls import path
from . import views

urlpatterns = [
    # Web URLs are now handled by teacherpanel.urls and studentpanel.urls

    # API
    path('api/mark/', views.mark_attendance_api, name='mark_attendance_api'),
]
