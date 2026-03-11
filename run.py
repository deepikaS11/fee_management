import subprocess
import os
import sys
import socket

os.chdir(r'c:\Users\Asus\OneDrive\Desktop\project')
os.environ['DJANGO_SETTINGS_MODULE'] = 'fee_system.settings'

def get_local_ip():
    """Get the local IP address of the computer"""
    try:
        # Create a socket and connect to external DNS server
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

# Get local IP
local_ip = get_local_ip()

print("=" * 60)
print("Django Server is starting...")
print("=" * 60)
print(f"\nAccess from this computer:")
print(f"   http://localhost:8000/")
print(f"\nAccess from OTHER DEVICES (phones, tablets):")
print(f"   http://{local_ip}:8000/")
print("=" * 60)

# Run the Django development server on all interfaces
subprocess.run([sys.executable, 'manage.py', 'runserver', '0.0.0.0:8000'])
