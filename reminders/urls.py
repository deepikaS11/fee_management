from django.urls import path
from . import views

urlpatterns = [
    path('', views.reminder_list, name='reminder_list'),
    path('send/<int:student_id>/', views.send_reminder, name='send_reminder'),
    path('bulk/', views.send_bulk_reminders, name='send_bulk_reminders'),
    path('mark-sent/<int:reminder_id>/', views.mark_reminder_sent, name='mark_reminder_sent'),
    path('delete/<int:reminder_id>/', views.delete_reminder, name='delete_reminder'),
    path('pending/', views.pending_payments, name='pending_payments'),
]

