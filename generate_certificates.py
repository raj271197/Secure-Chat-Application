"""
Certificate Generation Utility - CPAN 226 Network Programming
Generate self-signed SSL/TLS certificates for secure chat application
Author: Network Programming Student
Date: 2026

This script generates self-signed X.509 certificates required for SSL/TLS
encryption between the chat server and clients. For production use, obtain
certificates from a trusted Certificate Authority (CA).
"""

import os
import subprocess
import sys
from pathlib import Path

# ==================== CONFIGURATION ====================
CERT_DIR = 'certificates'
CERT_FILE = f'{CERT_DIR}/server.crt'
KEY_FILE = f'{CERT_DIR}/server.key'
DAYS_VALID = 365
KEY_SIZE = 2048

# ==================== CERTIFICATE GENERATION ====================
def check_openssl():
    """Check if OpenSSL is installed and accessible."""
    try:
        subprocess.run(['openssl', 'version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def generate_self_signed_certificate():
    """Generate self-signed SSL/TLS certificate using OpenSSL."""
    
    # Create certificate directory
    Path(CERT_DIR).mkdir(exist_ok=True)
    
    # Check if certificates already exist
    if os.path.exists(CERT_FILE) and os.path.exists(KEY_FILE):
        print(f"Certificates already exist:")
        print(f"  Certificate: {CERT_FILE}")
        print(f"  Private Key: {KEY_FILE}")
        
        response = input("\nRegenerating will overwrite existing certificates. Continue? (y/n): ")
        if response.lower() != 'y':
            print("Certificate generation cancelled.")
            return False
    
    # OpenSSL command for self-signed certificate generation
    cmd = [
        'openssl',
        'req',
        '-x509',
        '-newkey', f'rsa:{KEY_SIZE}',
        '-keyout', KEY_FILE,
        '-out', CERT_FILE,
        '-days', str(DAYS_VALID),
        '-nodes',  # No encryption on private key
        '-subj', '/C=CA/ST=ON/L=Toronto/O=Humber/CN=localhost'
    ]
    
    try:
        print("Generating self-signed SSL/TLS certificate...")
        print(f"  Key Size: {KEY_SIZE} bits")
        print(f"  Validity: {DAYS_VALID} days")
        print(f"  Subject: localhost (self-signed)\n")
        
        subprocess.run(cmd, check=True, capture_output=True)
        
        # Verify certificate generation
        if os.path.exists(CERT_FILE) and os.path.exists(KEY_FILE):
            print("✓ Certificate generated successfully!")
            print(f"\nGenerated files:")
            print(f"  Certificate: {CERT_FILE}")
            print(f"  Private Key: {KEY_FILE}")
            
            # Display certificate information
            print(f"\nCertificate Information:")
            result = subprocess.run(
                ['openssl', 'x509', '-in', CERT_FILE, '-text', '-noout'],
                capture_output=True,
                text=True
            )
            
            # Show only relevant info
            for line in result.stdout.split('\n'):
                if any(keyword in line for keyword in ['Subject:', 'Issuer:', 'Not Before:', 'Not After:', 'Public-Key:']):
                    print(f"  {line.strip()}")
            
            return True
        else:
            print("ERROR: Certificate generation failed - files not created")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"ERROR: OpenSSL command failed: {e.stderr.decode() if e.stderr else e}")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False

def verify_certificates():
    """Verify that generated certificates are valid."""
    try:
        # Verify certificate is valid
        result = subprocess.run(
            ['openssl', 'x509', '-in', CERT_FILE, '-noout'],
            capture_output=True,
            check=True
        )
        
        # Verify private key
        result = subprocess.run(
            ['openssl', 'rsa', '-in', KEY_FILE, '-check', '-noout'],
            capture_output=True,
            check=True
        )
        
        print("✓ Certificates verified successfully!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"ERROR: Certificate verification failed: {e}")
        return False

def main():
    """Main function for certificate generation."""
    print("=" * 70)
    print("SSL/TLS CERTIFICATE GENERATION - CPAN 226 Network Programming")
    print("=" * 70)
    print()
    
    # Check OpenSSL installation
    if not check_openssl():
        print("ERROR: OpenSSL is not installed or not in PATH")
        print("\nTo fix this, install OpenSSL:")
        print("  Windows: https://slproweb.com/products/Win32OpenSSL.html")
        print("  macOS: brew install openssl")
        print("  Linux: sudo apt-get install openssl")
        return False
    
    print(f"OpenSSL found: ", end="")
    result = subprocess.run(['openssl', 'version'], capture_output=True, text=True)
    print(result.stdout.strip())
    print()
    
    # Generate certificate
    success = generate_self_signed_certificate()
    
    if success:
        print()
        if verify_certificates():
            print("\n" + "=" * 70)
            print("IMPORTANT SECURITY NOTE:")
            print("=" * 70)
            print("""
Self-signed certificates are suitable for:
  ✓ Development and testing
  ✓ Educational purposes
  ✓ Internal networks

Self-signed certificates should NOT be used in production:
  ✗ Production environments require CA-signed certificates
  ✗ Web browsers will show security warnings
  ✗ Use Let's Encrypt or other trusted CAs for production

For more information on SSL/TLS best practices:
  - OWASP: https://owasp.org/www-community/attacks/Manipulator-in-the-middle_attack
  - Mozilla: https://wiki.mozilla.org/Security/Server_Side_TLS
            """)
            print("=" * 70)
            return True
    
    return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
