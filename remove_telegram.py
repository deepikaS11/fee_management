import os
os.chdir('c:/Users/Asus/OneDrive/Desktop/project')

# 1. Update reminders/urls.py
with open('reminders/urls.py', 'r') as f:
    content = f.read()
content = content.replace("    path('telegram/webhook/', views.telegram_webhook, name='telegram_webhook'),\n", '')
with open('reminders/urls.py', 'w') as f:
    f.write(content)
print('1. urls.py updated')

# 2. Update templates/reminders/send_reminder.html
with open('templates/reminders/send_reminder.html', 'r') as f:
    content = f.read()
content = content.replace("<option value=\"telegram\">✈️ Telegram</option>\n", '')
with open('templates/reminders/send_reminder.html', 'w') as f:
    f.write(content)
print('2. send_reminder.html updated')

# 3. Update templates/reminders/send_bulk_reminders.html
with open('templates/reminders/send_bulk_reminders.html', 'r') as f:
    content = f.read()
content = content.replace("<option value=\"telegram\">✈️ Telegram</option>\n", '')
with open('templates/reminders/send_bulk_reminders.html', 'w') as f:
    f.write(content)
print('3. send_bulk_reminders.html updated')

# 4. Update fee_system/settings.py
with open('fee_system/settings.py', 'r') as f:
    content = f.read()
content = content.replace("TELEGRAM_BOT_TOKEN = '8784055820:AAEjPfgdV1vqf-V7ZXHj4Dz2Ju4W5E0R_OY'", '')
content = content.replace("TWILIO_ACCOUNT_SID = 'your_twilio_account_sid'", "TWILIO_ACCOUNT_SID = 'AC7ab441dd3f3588fc6d9bb07f907b2cf0'")
content = content.replace("TWILIO_AUTH_TOKEN = 'your_twilio_auth_token'", "TWILIO_AUTH_TOKEN = 'b2e24ce120d57392898e5460b8b84827'")
content = content.replace("TWILIO_PHONE_NUMBER = 'your_twilio_phone_number'", "TWILIO_PHONE_NUMBER = '+12533644773'")
with open('fee_system/settings.py', 'w') as f:
    f.write(content)
print('4. settings.py updated')

# 5. Update reminders/views.py - remove telegram_webhook function
with open('reminders/views.py', 'r') as f:
    content = f.read()
import re
content = re.sub(r'\ndef telegram_webhook\(request\):.*', '\n', content, flags=re.DOTALL)
with open('reminders/views.py', 'w') as f:
    f.write(content)
print('5. views.py updated')

print('\nALL DONE! Telegram removed, Twilio configured.')
