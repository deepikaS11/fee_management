from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .models import Reminder
from students.models import Student


@login_required
def reminder_list(request):
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    reminders = Reminder.objects.all()
    return render(request, 'reminders/reminder_list.html', {'reminders': reminders})


@login_required
def send_reminder(request, student_id):
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    student = get_object_or_404(Student, id=student_id)
    
    if request.method == 'POST':
        message = request.POST.get('message')
        
        reminder = Reminder.objects.create(
            student=student,
            reminder_type='email',
            message=message,
            is_sent=False
        )
        
        try:
            send_mail(
                f'Fee Reminder - {student.name}',
                message,
                settings.DEFAULT_FROM_EMAIL,
                [student.email],
                fail_silently=False,
            )
            reminder.is_sent = True
            reminder.response = f"Email sent to {student.email}"
            messages.success(request, f'Reminder email sent to {student.name}!')
            reminder.save()
        except Exception as e:
            reminder.response = f"Error: {str(e)}"
            reminder.save()
            messages.error(request, f'Error sending reminder: {str(e)}')
        
        return redirect('student_list')
    
    default_message = f"Dear {student.name},\n\nThis is a friendly reminder that your fee amount of Rs. {student.amount} is due on {student.due_date}. Please make the payment at the earliest to avoid any late charges.\n\nThank you."
    
    return render(request, 'reminders/send_reminder.html', {
        'student': student,
        'default_message': default_message
    })


@login_required
def send_bulk_reminders(request):
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        student_ids = request.POST.getlist('student_ids')
        message = request.POST.get('message')
        
        if not student_ids:
            messages.error(request, 'Please select at least one student.')
            return redirect('student_list')
        
        sent_count = 0
        failed_count = 0
        
        for student_id in student_ids:
            student = Student.objects.get(id=student_id)
            
            try:
                send_mail(
                    f'Fee Reminder',
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [student.email],
                    fail_silently=False,
                )
                success = True
                response = f"Email sent to {student.email}"
            except Exception as e:
                success = False
                response = f"Error: {str(e)}"
            
            reminder = Reminder.objects.create(
                student=student,
                reminder_type='email',
                message=message,
                is_sent=success,
                response=response
            )
            if success:
                sent_count += 1
            else:
                failed_count += 1
        
        if failed_count > 0:
            messages.warning(request, f'Sent {sent_count}. {failed_count} failed.')
        else:
            messages.success(request, f'Successfully sent {sent_count} reminders!')
        
        return redirect('reminder_list')
    
    pending_students = Student.objects.filter(is_paid=False)
    return render(request, 'reminders/send_bulk_reminders.html', {
        'pending_students': pending_students
    })


@login_required
def mark_reminder_sent(request, reminder_id):
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    reminder = get_object_or_404(Reminder, id=reminder_id)
    reminder.is_sent = True
    reminder.save()
    messages.success(request, 'Reminder marked as sent!')
    return redirect('reminder_list')


@login_required
def delete_reminder(request, reminder_id):
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    reminder = get_object_or_404(Reminder, id=reminder_id)
    reminder.delete()
    messages.success(request, 'Reminder deleted!')
    return redirect('reminder_list')


@login_required
def pending_payments(request):
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    pending_students = Student.objects.filter(is_paid=False).order_by('due_date')
    return render(request, 'reminders/pending_payments.html', {'pending_students': pending_students})

