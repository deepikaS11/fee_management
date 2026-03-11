"""
Custom HTTPS server for Django with SSL support
Uses Django's WSGI handler with Python's ssl module (Python 3.10+ compatible)
"""
import os
import sys
import socket
import ssl
import threading
from wsgiref import simple_server

# Set up Django
os.chdir(r'c:\Users\Asus\OneDrive\Desktop\project')
os.environ['DJANGO_SETTINGS_MODULE'] = 'fee_system.settings'

import django
django.setup()

from django.core.wsgi import get_wsgi_application

def get_local_ip():
    """Get the local IP address of the computer"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

class SecureWSGIServer(simple_server.WSGIServer):
    """WSGIServer with SSL support"""
    def __init__(self, address, handler):
        super().__init__(address, handler)
        # Create SSL context
        self.ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        # Load certificate and key
        self.ssl_context.load_cert_chain('cert.pem', 'key.pem')
    
    def get_request(self):
        """Override get_request to wrap the socket with SSL"""
        newsocket, fromaddr = self.socket.accept()
        try:
            connstream = self.ssl_context.wrap_socket(newsocket, server_side=True)
            return connstream, fromaddr
        except ssl.SSLError as e:
            print(f"SSL Error: {e}")
            newsocket.close()
            raise

def run_https_server():
    local_ip = get_local_ip()
    port = 8000
    
    print("=" * 60)
    print("Django Server is starting with HTTPS...")
    print("=" * 60)
    print(f"\nAccess from this computer (HTTPS - Secure):")
    print(f"   https://localhost:{port}/")
    print(f"\nAccess from OTHER DEVICES (phones, tablets - HTTPS):")
    print(f"   https://{local_ip}:{port}/")
    print("\nNOTE: Accept the SSL certificate warning in browser")
    print("      (This is a self-signed certificate for development)")
    print("=" * 60)
    
    # Get WSGI application
    application = get_wsgi_application()
    
    # Create server with custom handler
    server_address = ('', port)
    httpd = SecureWSGIServer(server_address, simple_server.WSGIRequestHandler)
    httpd.set_app(application)
    
    print(f"\nServer running at https://{local_ip}:{port}/")
    print("Press Ctrl+C to stop the server")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        httpd.shutdown()

if __name__ == '__main__':
    run_https_server()

