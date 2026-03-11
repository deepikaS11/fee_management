"""
Script to generate a self-signed SSL certificate for HTTPS development
"""
import os
import sys

# Generate self-signed certificate using subprocess to call openssl via Python
# Since openssl might not be available directly, we'll create a certificate using a different method

# Try using the ssl module to create a basic certificate
from datetime import datetime, timedelta

# Check if cryptography is available
try:
    from cryptography import x509
    from cryptography.x509.oid import NameOID
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.backends import default_backend
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.primitives import serialization
    
    print("Generating SSL certificate using cryptography library...")
    
    # Generate private key
    key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    
    # Generate certificate
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, u"US"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, u"Test"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, u"Test"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, u"Test"),
        x509.NameAttribute(NameOID.COMMON_NAME, u"localhost"),
    ])
    
    cert = x509.CertificateBuilder().subject_name(
        subject
    ).issuer_name(
        issuer
    ).public_key(
        key.public_key()
    ).serial_number(
        x509.random_serial_number()
    ).not_valid_before(
        datetime.utcnow()
    ).not_valid_after(
        datetime.utcnow() + timedelta(days=365)
    ).sign(key, hashes.SHA256(), default_backend())
    
    # Save private key
    with open("key.pem", "wb") as f:
        f.write(key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        ))
    
    # Save certificate
    with open("cert.pem", "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    
    print("Certificate generated successfully!")
    print("Files created: cert.pem, key.pem")
    
except ImportError:
    print("cryptography library not found. Please install it with:")
    print("pip install cryptography")
    sys.exit(1)

