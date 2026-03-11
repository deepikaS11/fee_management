from django.contrib import admin
from .models import Reminder


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ('student', 'reminder_type', 'is_sent', 'sent_at')
    list_filter = ('reminder_type', 'is_sent', 'sent_at')
    search_fields = ('student__name', 'student__email')
    date_hierarchy = 'sent_at'

