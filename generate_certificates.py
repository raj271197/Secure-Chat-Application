"""
Certificate Generation Utility - CPAN 226 Network Programming
Generate self-signed SSL/TLS certificates for secure chat application.
"""

import os
import ssl
import subprocess
import sys
from pathlib import Path

from certificate_utils import generate_self_signed_certificate as generate_with_cryptography

# ==================== CONFIGURATION ====================
CERT_DIR = 'certificates'
CERT_FILE = f'{CERT_DIR}/server.crt'
KEY_FILE = f'{CERT_DIR}/server.key'
DAYS_VALID = 365
KEY_SIZE = 2048


def check_openssl():
    """Check if OpenSSL is installed and accessible."""
    try:
        subprocess.run(['openssl', 'version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def confirm_overwrite():
    """Prompt before overwriting existing certificate files."""
    Path(CERT_DIR).mkdir(exist_ok=True)

    if os.path.exists(CERT_FILE) and os.path.exists(KEY_FILE):
        print("Certificates already exist:")
        print(f"  Certificate: {CERT_FILE}")
        print(f"  Private Key: {KEY_FILE}")

        response = input("\nRegenerating will overwrite existing certificates. Continue? (y/n): ")
        return response.lower() == 'y'

    return True


def generate_with_openssl():
    """Generate a self-signed SSL/TLS certificate using OpenSSL."""
    cmd = [
        'openssl',
        'req',
        '-x509',
        '-newkey', f'rsa:{KEY_SIZE}',
        '-keyout', KEY_FILE,
        '-out', CERT_FILE,
        '-days', str(DAYS_VALID),
        '-nodes',
        '-subj', '/C=CA/ST=ON/L=Toronto/O=Humber/CN=localhost'
    ]

    try:
        print("Generating self-signed SSL/TLS certificate with OpenSSL...")
        print(f"  Key Size: {KEY_SIZE} bits")
        print(f"  Validity: {DAYS_VALID} days")
        print("  Subject: localhost (self-signed)\n")

        subprocess.run(cmd, check=True, capture_output=True)

        print("Certificate generated successfully!")
        print(f"\nGenerated files:")
        print(f"  Certificate: {CERT_FILE}")
        print(f"  Private Key: {KEY_FILE}")

        result = subprocess.run(
            ['openssl', 'x509', '-in', CERT_FILE, '-text', '-noout'],
            capture_output=True,
            text=True,
            check=True,
        )
        print("\nCertificate Information:")
        for line in result.stdout.splitlines():
            if any(keyword in line for keyword in ['Subject:', 'Issuer:', 'Not Before:', 'Not After:', 'Public-Key:']):
                print(f"  {line.strip()}")

        return True
    except subprocess.CalledProcessError as e:
        details = e.stderr.decode() if e.stderr else str(e)
        print(f"ERROR: OpenSSL command failed: {details}")
        return False


def generate_with_python():
    """Generate a self-signed SSL/TLS certificate with cryptography."""
    try:
        print("OpenSSL not found in PATH.")
        print("Falling back to Python cryptography for certificate generation.\n")
        print("Generating self-signed SSL/TLS certificate with Python cryptography...")
        print(f"  Key Size: {KEY_SIZE} bits")
        print(f"  Validity: {DAYS_VALID} days")
        print("  Subject: localhost (self-signed)\n")

        cert_path, key_path = generate_with_cryptography(CERT_FILE, KEY_FILE, days_valid=DAYS_VALID)
        print("Certificate generated successfully!")
        print(f"\nGenerated files:")
        print(f"  Certificate: {cert_path}")
        print(f"  Private Key: {key_path}")
        return True
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def verify_certificates():
    """Verify that generated certificates are valid."""
    try:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(CERT_FILE, KEY_FILE)
        print("Certificate files verified successfully!")
        return True
    except Exception as e:
        print(f"ERROR: Certificate verification failed: {e}")
        return False


def main():
    """Main function for certificate generation."""
    print("=" * 70)
    print("SSL/TLS CERTIFICATE GENERATION - CPAN 226 Network Programming")
    print("=" * 70)
    print()

    if not confirm_overwrite():
        print("Certificate generation cancelled.")
        return False

    if check_openssl():
        print("OpenSSL found: ", end="")
        result = subprocess.run(['openssl', 'version'], capture_output=True, text=True)
        print(result.stdout.strip())
        print()
        success = generate_with_openssl()
    else:
        success = generate_with_python()

    if success:
        print()
        if verify_certificates():
            print("\n" + "=" * 70)
            print("IMPORTANT SECURITY NOTE:")
            print("=" * 70)
            print("""
Self-signed certificates are suitable for:
  Development and testing
  Educational purposes
  Internal networks

Self-signed certificates should NOT be used in production:
  Production environments require CA-signed certificates
  Web browsers will show security warnings
  Use Let's Encrypt or other trusted CAs for production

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
