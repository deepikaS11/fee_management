import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fee_system.settings')
django.setup()

from students.models import Student
from django.contrib.auth.models import User

print("Student users (non-superuser):")
users = User.objects.filter(is_superuser=False)
for u in users:
    print(f"  User: {u.username}, Email: {u.email}")

print("\nStudents in database:")
students = Student.objects.all()
for s in students:
    print(f"  Student: {s.name}, Email: {s.email}")
