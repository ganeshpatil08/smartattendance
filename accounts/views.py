from django.shortcuts import render, redirect
from django.contrib.auth.views import LoginView
from django.contrib.auth.models import User
from django.contrib import messages

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'

    def get_success_url(self):
        user = self.request.user
        if user.groups.filter(name='Admin').exists():
            return '/admin-dashboard/'
        elif user.groups.filter(name='Teacher').exists():
            return '/teacher-dashboard/'
        elif user.groups.filter(name='Student').exists():
            return '/student-dashboard/'
        return super().get_success_url()
