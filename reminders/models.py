from django.db import models
from students.models import Student


class Reminder(models.Model):
    """Reminder model to track sent reminders"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='reminders')
    reminder_type = models.CharField(max_length=50, choices=[
        ('email', 'Email'),
    ])
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    is_sent = models.BooleanField(default=False)
    response = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-sent_at']
    
    def __str__(self):
        return f"Reminder to {self.student.name} - {self.reminder_type}"

