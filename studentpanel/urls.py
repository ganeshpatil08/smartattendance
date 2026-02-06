from django.urls import path
from . import views

urlpatterns = [
    path('', views.student_dashboard, name='student_dashboard'),
    path('statistics/', views.my_statistics, name='my_statistics'),
]
