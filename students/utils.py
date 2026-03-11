import io
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from django.conf import settings


def generate_payment_receipt(student, amount_paid, utr_number, payment_type='UPI'):
    """Generate a PDF payment receipt"""
    buffer = io.BytesIO()

    # Create PDF
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    story = []
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a5f7a'),
        spaceAfter=20,
        alignment=1  # Center
    )

    heading_style = ParagraphStyle(
        'Heading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.black,
        spaceBefore=10,
        spaceAfter=5
    )

    # Title
    college_name = getattr(settings, 'UPI_APP_NAME', 'Fee Payment')
    story.append(Paragraph(f"{college_name}", title_style))
    story.append(Spacer(1, 10))

    # Receipt heading
    story.append(Paragraph("PAYMENT RECEIPT", title_style))
    story.append(Spacer(1, 20))

    # Get current datetime
    now = datetime.now()

    # Receipt data
    data = [
        ['Receipt No:', f'RCPT-{now.strftime("%Y%m%d")}-{student.id}'],
        ['Date:', now.strftime('%d-%m-%Y')],
        ['Day:', now.strftime('%A')],
        ['Month:', now.strftime('%B')],
        ['Year:', now.strftime('%Y')],
        ['Time:', now.strftime('%H:%M:%S')],
        ['Student Name:', student.name],
        ['Student Email:', student.email],
        ['Payment Type:', payment_type],
        ['UTR/Transaction ID:', utr_number],
        ['Amount Paid:', f'Rs. {amount_paid}'],
        ['Total Fee:', f'Rs. {student.amount}'],
        ['Previous Paid:', f'Rs. {student.amount_paid - amount_paid}'],
        ['Total Paid:', f'Rs. {student.amount_paid}'],
        ['Balance Due:', f'Rs. {student.balance}'],
        ['Payment Status:', 'PAID' if student.is_paid or student.amount_paid >= student.amount else 'PARTIAL'],
    ]

    # Create table
    table = Table(data, colWidths=[2*inch, 3.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
    ]))

    story.append(table)
    story.append(Spacer(1, 30))

    # Footer
    story.append(Paragraph("This is a computer-generated receipt. No signature required.", styles['Normal']))
    story.append(Paragraph(f"Generated on: {now.strftime('%d-%m-%Y at %H:%M:%S')}", styles['Normal']))

    # Build PDF
    doc.build(story)

    buffer.seek(0)
    return buffer


def send_upi_payment_link_email(student, amount, upi_link):
    """Send email with UPI payment link"""
    from django.core.mail import send_mail, EmailMessage
    from django.conf import settings
    import logging

    logger = logging.getLogger(__name__)

    upi_id = getattr(settings, 'UPI_ID', 'N/A')
    college_name = getattr(settings, 'UPI_APP_NAME', 'Fee Management')

    subject = f'{college_name} - Complete Your Fee Payment - Rs. {amount}'

    # Use HTML email to include clickable UPI link
    html_message = f"""
    <html>
    <body style="font-family: Arial, sans-serif; padding: 20px;">
        <h2 style="color: #1a5f7a;">Fee Payment Reminder</h2>
        <p>Dear <strong>{student.name}</strong>,</p>
        
        <p>Thank you for choosing to pay your fee via UPI.</p>
        
        <div style="background-color: #f5f5f5; padding: 15px; border-radius: 5px; margin: 15px 0;">
            <h3 style="margin-top: 0;">Your Payment Details:</h3>
            <p><strong>Amount to Pay:</strong> Rs. {amount}</p>
            <p><strong>UPI ID:</strong> {upi_id}</p>
        </div>
        
        <div style="margin: 20px 0;">
            <p><strong>Click the button below to pay via UPI:</strong></p>
            <a href="{upi_link}" style="background-color: #28a745; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; font-size: 16px; display: inline-block;">
                Pay Now via UPI
            </a>
        </div>
        
        <p style="color: #666; font-size: 14px;">
            <em>Note: If the button above doesn't work, copy and paste this link in your browser:<br>
            {upi_link}</em>
        </p>
        
        <h4>How to Pay:</h4>
        <ol>
            <li>Click the "Pay Now via UPI" button above</li>
            <li>Your UPI app will open automatically</li>
            <li>Complete the payment</li>
            <li>Copy the Transaction ID/UTR from your app</li>
        </ol>
        
        <h4>After Payment:</h4>
        <ol>
            <li>Come back to this portal</li>
            <li>Enter your UTR/Transaction ID</li>
            <li>Download your payment receipt</li>
        </ol>
        
        <p>If you need help, please contact the admin.</p>
        
        <p>Best regards,<br>{college_name}</p>
    </body>
    </html>
    """

    # Plain text version
    plain_message = f"""
Dear {student.name},

Thank you for choosing to pay your fee via UPI.

Your Payment Details:
- Amount to Pay: Rs. {amount}
- UPI ID: {upi_id}

Click the link below to pay via UPI:
{upi_link}

How to Pay:
1. Click the link above - your UPI app will open automatically
2. Complete the payment
3. Copy the Transaction ID/UTR from your app

After making the payment, please:
1. Come back to this portal
2. Enter your UTR/Transaction ID
3. Download your payment receipt

If you need help, please contact the admin.

Best regards,
{college_name}
"""

    try:
        logger.info(f"Sending email to {student.email} for amount Rs. {amount}")
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [student.email],
            html_message=html_message,
            fail_silently=False,
        )
        logger.info(f"Email sent successfully to {student.email}")
        return True
    except Exception as e:
        logger.error(f"Email error for {student.email}: {str(e)}")
        print(f"Email error: {str(e)}")
        return False

