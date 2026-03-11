from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('student-dashboard/', views.student_dashboard_view, name='student_dashboard'),
    path('submit-payment/', views.submit_payment, name='submit_payment'),
    path('send-payment-link/', views.send_payment_link, name='send_payment_link'),
    path('send-upi-link/<str:amount>/', views.send_upi_link_with_amount, name='send_upi_link_with_amount'),
    path('enter-payment-amount/', views.enter_payment_amount, name='enter_payment_amount'),
    path('download-receipt/<int:payment_id>/', views.download_receipt, name='download_receipt'),
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.add_student, name='add_student'),
    path('students/edit/<int:student_id>/', views.edit_student, name='edit_student'),
    path('students/delete/<int:student_id>/', views.delete_student, name='delete_student'),
    path('students/view/<int:student_id>/', views.view_student, name='view_student'),
    path('students/mark-paid/<int:student_id>/', views.mark_as_paid, name='mark_as_paid'),
    path('students/reset-password/<int:student_id>/', views.reset_student_password, name='reset_student_password'),
    path('students/create-all-accounts/', views.create_all_user_accounts, name='create_all_user_accounts'),
    path('import/', views.import_students, name='import_students'),
]

