from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

urlpatterns = [

    # Django Admin
    path('admin/', admin.site.urls),

    # 🔐 Authentication & Login
    path('', include('accounts.urls')),

    # 🧑‍💼 Dashboards
    path('admin-dashboard/', include('adminpanel.urls')),
    path('teacher-dashboard/', include('teacherpanel.urls')),
    path('student-dashboard/', include('studentpanel.urls')),

    # 📊 Attendance Module
    path('attendance/', include('attendance.urls')),
    
    # 🤖 IoT Hardware API
    path('api/', include('api.urls')),
]

