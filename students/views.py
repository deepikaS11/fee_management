from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseRedirect, HttpResponse
from django.core.paginator import Paginator
from django.db import models
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from .models import Student, Payment
from .utils import generate_payment_receipt, send_upi_payment_link_email
import pandas as pd
import io
from datetime import datetime
import random
import string


def generate_password(name):
    """Generate a password based on student's name"""
    # Get first name (first word of name)
    first_name = name.split()[0] if name else "student"
    # Generate 4 random characters
    random_chars = ''.join(random.choices(string.ascii_letters + string.digits, k=4))
    # Combine: name + random chars + @123
    password = f"{first_name}{random_chars}@123"
    return password


@login_required
def dashboard(request):
    """Main dashboard view - redirects based on user type"""
    if request.user.is_superuser:
        # Admin dashboard
        total_students = Student.objects.count()
        total_due = Student.objects.filter(is_paid=False).aggregate(total=models.Sum('amount'))['total'] or 0
        total_paid = Student.objects.filter(is_paid=True).aggregate(total=models.Sum('amount'))['total'] or 0
        pending_students = Student.objects.filter(is_paid=False).count()

        recent_students = Student.objects.all()[:5]

        context = {
            'total_students': total_students,
            'total_due': total_due,
            'total_paid': total_paid,
            'pending_students': pending_students,
            'recent_students': recent_students,
        }
        return render(request, 'dashboard.html', context)
    else:
        # Regular users go to student dashboard
        return redirect('student_dashboard')


@login_required
def student_dashboard_view(request):
    """Student dashboard view - for regular users only"""
    if request.user.is_superuser:
        messages.error(request, 'Access denied. Admin users cannot access student dashboard.')
        return redirect('dashboard')

    # Try to find student by email or username
    student = None
    try:
        student = Student.objects.get(email=request.user.email)
    except Student.DoesNotExist:
        try:
            student = Student.objects.get(email=request.user.username)
        except Student.DoesNotExist:
            pass

    if student:
        payments = student.payments.all().order_by('-payment_date')
        # Calculate progress percentage
        if student.amount > 0:
            progress_percent = int((student.amount_paid / student.amount) * 100)
        else:
            progress_percent = 0
        context = {
            'student': student,
            'payments': payments,
            'progress_percent': progress_percent,
        }
        return render(request, 'student_dashboard.html', context)
    else:
        # Show a message but still render the dashboard with placeholder
        messages.warning(request, 'No student record found for your account. Please contact admin.')
        context = {
            'student': None,
            'user': request.user,
        }
        return render(request, 'student_dashboard.html', context)


@login_required
def student_list(request):
    """List all students with their user account status"""
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    students_list = Student.objects.all()

    # Add user account info to each student
    for student in students_list:
        user = User.objects.filter(email=student.email).first()
        student.has_user_account = user is not None
        student.username = user.username if user else None

    paginator = Paginator(students_list, 10)
    page_number = request.GET.get('page')
    students = paginator.get_page(page_number)

    # Get last added student password from session
    last_password_info = request.session.pop('last_student_password', None)

    # Get imported students credentials from session
    imported_credentials = request.session.pop('imported_students_credentials', None)

    return render(request, 'students/student_list.html', {
        'students': students,
        'last_password_info': last_password_info,
        'imported_credentials': imported_credentials
    })


@login_required
def reset_student_password(request, student_id):
    """Reset password for a student"""
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    student = get_object_or_404(Student, id=student_id)

    # Find user by email
    user = User.objects.filter(email=student.email).first()

    if user:
        # Generate new password
        new_password = generate_password(student.name)
        user.set_password(new_password)
        user.save()

        # Store in session to display
        request.session['last_student_password'] = {
            'name': student.name,
            'username': user.username,
            'password': new_password
        }

        messages.success(request, f'Password reset for {student.name}!')
    else:
        messages.error(request, 'No user account found for this student.')

    return redirect('student_list')


@login_required
def add_student(request):
    """Add a new student with auto-generated User account"""
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        amount = request.POST.get('amount')
        due_date = request.POST.get('due_date')

        if Student.objects.filter(email=email).exists():
            messages.error(request, 'Student with this email already exists.')
            return redirect('add_student')

        # Generate username from email (before @)
        username = email.split('@')[0] if '@' in email else email

        # Check if user already exists
        if User.objects.filter(username=username).exists():
            # Add random suffix to make username unique
            username = f"{username}{random.randint(100, 999)}"

        # Generate password based on student's name
        auto_password = generate_password(name)

        # Create User account
        user = User.objects.create_user(
            username=username,
            email=email,
            password=auto_password
        )

        # Create Student record
        student = Student.objects.create(
            name=name,
            email=email,
            phone=phone,
            amount=amount,
            due_date=due_date
        )

        # Store the auto-generated password in session to display once
        request.session['last_student_password'] = {
            'name': name,
            'username': username,
            'password': auto_password
        }

        messages.success(request, f'Student {name} added successfully!')
        return redirect('student_list')

    return render(request, 'students/add_student.html')


@login_required
def edit_student(request, student_id):
    """Edit student details"""
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    student = get_object_or_404(Student, id=student_id)

    if request.method == 'POST':
        student.name = request.POST.get('name')
        student.email = request.POST.get('email')
        student.phone = request.POST.get('phone')
        student.amount = request.POST.get('amount')
        student.due_date = request.POST.get('due_date')
        student.save()
        messages.success(request, f'Student {student.name} updated successfully!')
        return redirect('student_list')

    return render(request, 'students/edit_student.html', {'student': student})


@login_required
def delete_student(request, student_id):
    """Delete a student"""
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    student = get_object_or_404(Student, id=student_id)
    student.delete()
    messages.success(request, 'Student deleted successfully!')
    return redirect('student_list')


@login_required
def import_students(request):
    """Import students from CSV/Excel file with auto User account creation"""
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    if request.method == 'POST':
        if 'file' not in request.FILES:
            messages.error(request, 'Please upload a file.')
            return redirect('import_students')

        file = request.FILES['file']

        try:
            if file.name.endswith('.csv'):
                df = pd.read_csv(file)
            elif file.name.endswith(('.xls', '.xlsx')):
                df = pd.read_excel(file)
            else:
                messages.error(request, 'Please upload a CSV or Excel file.')
                return redirect('import_students')

            # Required columns
            required_columns = ['name', 'email', 'phone', 'amount', 'due_date']
            df.columns = df.columns.str.lower().str.strip()

            missing_cols = [col for col in required_columns if col not in df.columns]
            if missing_cols:
                messages.error(request, f'Missing columns: {", ".join(missing_cols)}. Required columns: name, email, phone, amount, due_date')
                return redirect('import_students')

            imported_count = 0
            users_created = 0
            errors = []
            credentials = []  # Store credentials to display

            for index, row in df.iterrows():
                try:
                    # Check if student already exists
                    if Student.objects.filter(email=row['email']).exists():
                        errors.append(f"Row {index + 2}: Email {row['email']} already exists")
                        continue

                    # Parse due date
                    try:
                        due_date = pd.to_datetime(row['due_date']).date()
                    except:
                        errors.append(f"Row {index + 2}: Invalid date format for due_date")
                        continue

                    name = str(row['name'])
                    email = str(row['email'])

                    # Create Student record
                    student = Student.objects.create(
                        name=name,
                        email=email,
                        phone=str(row['phone']),
                        amount=float(row['amount']),
                        due_date=due_date
                    )

                    # Create User account with auto-generated password
                    username = email.split('@')[0] if '@' in email else email

                    # Check if user already exists
                    if User.objects.filter(username=username).exists():
                        username = f"{username}{random.randint(100, 999)}"

                    # Generate password based on student's name
                    auto_password = generate_password(name)

                    # Create User
                    User.objects.create_user(
                        username=username,
                        email=email,
                        password=auto_password
                    )

                    imported_count += 1
                    users_created += 1
                    credentials.append({
                        'name': name,
                        'username': username,
                        'password': auto_password
                    })

                except Exception as e:
                    errors.append(f"Row {index + 2}: {str(e)}")

            # Store credentials in session for display
            if credentials:
                request.session['imported_students_credentials'] = credentials

            if imported_count > 0:
                messages.success(request, f'Successfully imported {imported_count} students with user accounts!')
            if users_created == 0 and imported_count > 0:
                messages.warning(request, 'Students imported but no new user accounts were created.')
            if errors:
                for error in errors[:10]:  # Show first 10 errors
                    messages.warning(request, error)

        except Exception as e:
            messages.error(request, f'Error processing file: {str(e)}')

        return redirect('student_list')

    return render(request, 'students/import_students.html')


@login_required
def mark_as_paid(request, student_id):
    """Mark student as paid"""
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    student = get_object_or_404(Student, id=student_id)
    student.is_paid = True
    student.save()
    messages.success(request, f'{student.name} marked as paid!')
    return redirect('student_list')


@login_required
def view_student(request, student_id):
    """View student details"""
    student = get_object_or_404(Student, id=student_id)
    payments = student.payments.all()
    return render(request, 'students/view_student.html', {
        'student': student,
        'payments': payments
    })


@login_required
def create_all_user_accounts(request):
    """Create user accounts for all students who don't have one"""
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    students = Student.objects.all()
    created_count = 0
    credentials = []

    for student in students:
        # Check if user already exists
        if User.objects.filter(email=student.email).exists():
            continue

        # Generate username from email
        username = student.email.split('@')[0] if '@' in student.email else student.email

        # Check if username exists
        if User.objects.filter(username=username).exists():
            username = f"{username}{random.randint(100, 999)}"

        # Generate password based on student's name
        auto_password = generate_password(student.name)

        # Create User
        User.objects.create_user(
            username=username,
            email=student.email,
            password=auto_password
        )

        created_count += 1
        credentials.append({
            'name': student.name,
            'username': username,
            'password': auto_password
        })

    if credentials:
        request.session['imported_students_credentials'] = credentials

    messages.success(request, f'Created {created_count} user accounts for existing students!')
    return redirect('student_list')


@login_required
def submit_payment(request):
    """Student submits payment with UTR number"""
    if request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    # Find student by email or username
    student = None
    try:
        student = Student.objects.get(email=request.user.email)
    except Student.DoesNotExist:
        try:
            student = Student.objects.get(email=request.user.username)
        except Student.DoesNotExist:
            pass

    if not student:
        messages.error(request, 'No student record found for your account.')
        return redirect('student_dashboard')

    # Check if already paid
    if student.is_paid or student.amount_paid >= student.amount:
        messages.info(request, 'Your fee has already been paid.')
        return redirect('student_dashboard')

    if request.method == 'POST':
        name = request.POST.get('name')
        utr_number = request.POST.get('utr_number')
        amount_paid = request.POST.get('amount_paid')

        # Validate name matches
        if name.lower() != student.name.lower():
            messages.error(request, 'Name does not match our records.')
            return redirect('submit_payment')

        # Validate UTR number
        if not utr_number or len(utr_number) < 6:
            messages.error(request, 'Please enter a valid UTR number.')
            return redirect('submit_payment')

        # Validate amount
        try:
            amount_paid = float(amount_paid)
            if amount_paid < 100:
                messages.error(request, 'Minimum payment amount is Rs. 100.')
                return redirect('submit_payment')
        except ValueError:
            messages.error(request, 'Please enter a valid amount.')
            return redirect('submit_payment')

        # Update student payment details
        student.utr_number = utr_number
        student.amount_paid = student.amount_paid + amount_paid

        # Check if full amount is paid
        if student.amount_paid >= student.amount:
            student.is_paid = True
            student.payment_date = datetime.now().date()

        student.save()

        # Create payment record
        Payment.objects.create(
            student=student,
            amount_paid=amount_paid,
            notes=f"UTR: {utr_number}"
        )

        messages.success(request, f'Payment of Rs. {amount_paid} submitted successfully! UTR: {utr_number}')

        # Send email notification to admin
        try:
            from django.core.mail import send_mail
            from django.conf import settings
            send_mail(
                f'Payment Submitted by {student.name}',
                f'Student: {student.name}\nEmail: {student.email}\nAmount Paid: Rs. {amount_paid}\nUTR Number: {utr_number}\nTotal Paid: Rs. {student.amount_paid}\nPending: Rs. {student.balance}',
                settings.DEFAULT_FROM_EMAIL,
                [settings.EMAIL_HOST_USER],
                fail_silently=True,
            )
        except:
            pass  # Email sending is optional

        return redirect('student_dashboard')

    # Get UPI ID from settings
    from django.conf import settings
    upi_id = getattr(settings, 'UPI_ID', 'yourname@upi')

    context = {
        'student': student,
        'balance': student.balance,
        'upi_id': upi_id,
    }
    return render(request, 'students/submit_payment.html', context)


@login_required
def send_payment_link(request):
    """Send UPI payment link to student's email"""
    if request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    # Debug: print user info
    print(f"User: {request.user}")
    print(f"User email: {request.user.email}")
    print(f"User username: {request.user.username}")

    # Find student by email or username
    student = None
    user_email = request.user.email
    user_username = request.user.username

    # First try with user email
    if user_email:
        try:
            student = Student.objects.get(email=user_email)
            print(f"Found student by email: {student.name} - {student.email}")
        except Student.DoesNotExist:
            student = None

    # If not found, try with username (if username looks like email)
    if not student and user_username:
        try:
            student = Student.objects.get(email=user_username)
            print(f"Found student by username: {student.name} - {student.email}")
        except Student.DoesNotExist:
            student = None

    if not student:
        print(f"No student found for user email: {user_email} or username: {user_username}")
        messages.error(request, 'No student record found for your account. Please contact admin.')
        return redirect('student_dashboard')

    # Check if already paid
    if student.is_paid or student.amount_paid >= student.amount:
        messages.info(request, 'Your fee has already been paid.')
        return redirect('student_dashboard')

    # Get UPI details
    from django.conf import settings
    upi_id = getattr(settings, 'UPI_ID', 'yourname@upi')
    balance = student.balance

    # Generate UPI payment link
    note = f'Fee Payment - {student.name}'
    upi_link = f"upi://pay?pa={upi_id}&pn={settings.UPI_APP_NAME or 'Fee Payment'}&am={balance}&cu=INR&tn={note}"

    print(f"Sending email to: {student.email}")
    print(f"UPI Link: {upi_link}")

    # Send email with payment link
    try:
        success = send_upi_payment_link_email(student, balance, upi_link)
        print(f"Email sent: {success}")
    except Exception as e:
        print(f"Email error: {str(e)}")
        success = False

    if success:
        messages.success(request, f'Payment link sent to {student.email}! Check your email for UPI payment details.')
    else:
        messages.error(request, f'Could not send email. Please try again or contact admin.')

    return redirect('student_dashboard')


@login_required
def download_receipt(request, payment_id):
    """Download payment receipt as PDF"""
    # Find payment
    payment = get_object_or_404(Payment, id=payment_id)
    student = payment.student

    # Verify the student owns this payment (or admin)
    if not request.user.is_superuser:
        if student.email != request.user.email and student.email != request.user.username:
            messages.error(request, 'Access denied.')
            return redirect('student_dashboard')

    # Generate PDF
    pdf_buffer = generate_payment_receipt(
        student=student,
        amount_paid=payment.amount_paid,
        utr_number=payment.notes.replace('UTR: ', '') if payment.notes else 'N/A',
        payment_type='UPI'
    )

    # Return PDF response
    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    filename = f'Receipt_{student.name}_{payment.id}.pdf'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    return response


@login_required
@csrf_exempt
def send_upi_link_with_amount(request, amount):
    """Send UPI payment link with specific amount to student's email"""
    import json
    from django.http import JsonResponse

    if request.user.is_superuser:
        return JsonResponse({'success': False, 'error': 'Access denied'}, status=403)

    # Find student by email or username
    student = None
    try:
        student = Student.objects.get(email=request.user.email)
    except Student.DoesNotExist:
        try:
            student = Student.objects.get(email=request.user.username)
        except Student.DoesNotExist:
            pass

    if not student:
        return JsonResponse({'success': False, 'error': 'No student record found'}, status=400)

    # Validate amount
    try:
        amount = float(amount)
        if amount < 100:
            return JsonResponse({'success': False, 'error': 'Minimum payment amount is Rs. 100'}, status=400)
        if amount > student.balance:
            return JsonResponse({'success': False, 'error': f'Amount cannot exceed balance: Rs. {student.balance}'}, status=400)
    except ValueError:
        return JsonResponse({'success': False, 'error': 'Invalid amount'}, status=400)

    # Get UPI details
    from django.conf import settings
    upi_id = getattr(settings, 'UPI_ID', 'yourname@upi')

    # Generate UPI payment link with specific amount
    note = f'Fee Payment - {student.name}'
    upi_link = f"upi://pay?pa={upi_id}&pn={settings.UPI_APP_NAME or 'Fee Payment'}&am={amount}&cu=INR&tn={note}"

    # Send email with payment link
    try:
        success = send_upi_payment_link_email(student, amount, upi_link)
    except Exception as e:
        print(f"Email error: {e}")
        success = False

    if success:
        return JsonResponse({
            'success': True,
            'message': f'Payment link for Rs. {amount} sent to {student.email}!'
        })
    else:
        # Try without fail_silently to see the actual error
        return JsonResponse({
            'success': False,
            'error': 'Could not send email. Please check email settings.'
        }, status=500)


@login_required
def enter_payment_amount(request):
    """Enter payment amount and get UPI payment details"""
    from django.conf import settings
    
    if request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    # Find student by email or username
    student = None
    try:
        student = Student.objects.get(email=request.user.email)
    except Student.DoesNotExist:
        try:
            student = Student.objects.get(email=request.user.username)
        except Student.DoesNotExist:
            pass

    if not student:
        messages.error(request, 'No student record found for your account. Please contact admin.')
        return redirect('student_dashboard')

    # Check if already paid
    if student.is_paid or student.amount_paid >= student.amount:
        messages.info(request, 'Your fee has already been paid.')
        return redirect('student_dashboard')

    # Get UPI details from settings
    upi_id = getattr(settings, 'UPI_ID', 'yourname@upi')
    upi_app_name = getattr(settings, 'UPI_APP_NAME', 'Fee Payment')

    # Generate QR code data for display
    qr_amount = student.balance
    qr_note = f'Fee Payment - {student.name}'
    qr_data = f"upi://pay?pa={upi_id}&pn={upi_app_name}&am={qr_amount}&cu=INR&tn={qr_note}"

    context = {
        'student': student,
        'balance': student.balance,
        'upi_id': upi_id,
        'upi_app_name': upi_app_name,
        'qr_data': qr_data,
    }
    return render(request, 'students/enter_payment_amount.html', context)

