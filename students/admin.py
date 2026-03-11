from django.contrib import admin
from django.contrib.auth.models import User
from .models import Student, Payment


class UserInline(admin.StackedInline):
    model = User
    fields = ('username', 'email', 'is_active')
    can_delete = False
    template = 'admin/edit_inline/stacked.html'


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'amount', 'due_date', 'is_paid', 'created_at', 'get_username')
    list_filter = ('is_paid', 'created_at')
    search_fields = ('name', 'email', 'phone')
    list_editable = ('is_paid',)
    date_hierarchy = 'created_at'
    readonly_fields = ('telegram_chat_id', 'created_at', 'updated_at')
    
    def get_username(self, obj):
        user = User.objects.filter(email=obj.email).first()
        if user:
            return user.username
        return '-'
    get_username.short_description = 'Username'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('student', 'amount_paid', 'payment_date')
    date_hierarchy = 'payment_date'

