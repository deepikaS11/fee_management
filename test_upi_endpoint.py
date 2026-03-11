"""Test script to test the UPI link endpoint with correct user"""
import os
import django
import sys

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fee_system.settings')
django.setup()

from django.test import RequestFactory
from django.contrib.auth.models import User
from students.views import send_upi_link_with_amount

# Get a test user with matching email
user = User.objects.filter(email='deepakbadrinath123@gmail.com').first()

if not user:
    print("No user with matching email found!")
else:
    print(f"Testing with user: {user.username} ({user.email})")
    
    # Create a mock request
    factory = RequestFactory()
    request = factory.get('/students/send-upi-link/100/')
    request.user = user
    
    # Call the view
    response = send_upi_link_with_amount(request, 100)
    
    print(f"Response status: {response.status_code}")
    print(f"Response content: {response.content}")

