from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from students.models import Student
from datetime import datetime, timedelta


def login_view(request):
    """User login view with role-based authentication"""
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect('dashboard')
        else:
            return redirect('student_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user_type = request.POST.get('user_type', 'student')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Role-based validation
            if user_type == 'admin':
                # Admin must be a superuser
                if user.is_superuser:
                    login(request, user)
                    messages.success(request, f'Welcome back, Admin {user.username}!')
                    return redirect('dashboard')
                else:
                    messages.error(request, 'Invalid credentials for Admin. Please use admin account.')
            else:
                # Student must NOT be a superuser (regular user)
                if not user.is_superuser:
                    login(request, user)
                    messages.success(request, f'Welcome back, {user.username}!')
                    return redirect('student_dashboard')
                else:
                    messages.error(request, 'Invalid credentials for Student. Please select Admin login.')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'accounts/login.html')


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('login')


def register_view(request):
    """User registration view - creates both User and Student records"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        # Check if passwords match
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return redirect('register')
        
        # Check if username exists
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('register')
        
        # Check if email exists in User model
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered as a user.')
            return redirect('register')
        
        # Check if email exists in Student model
        if Student.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered as a student. Please contact admin.')
            return redirect('register')
        
        # Create user (not superuser - regular student)
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )
        
        # Create student record with default values
        Student.objects.create(
            name=username,
            email=email,
            phone='',
            amount=0,
            due_date=datetime.now().date() + timedelta(days=30)
        )
        
        messages.success(request, 'Account created successfully! Please login.')
        return redirect('login')
    
    return render(request, 'accounts/register.html')
