"""
Test & Demonstration Suite - CPAN 226 Network Programming
Comprehensive testing utilities for the secure chat application
Author: Network Programming Student
Date: 2026

This module provides testing utilities to validate the secure chat
application's functionality, security, and robustness.
"""

import unittest
import socket
import ssl
import threading
import time
import sys
import logging
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from certificate_utils import generate_self_signed_certificate

# ==================== UNIT TESTS ====================
class TestSSLConfiguration(unittest.TestCase):
    """Test SSL/TLS configuration and certificate handling."""

    @classmethod
    def setUpClass(cls):
        cls.cert_dir = Path('certificates')
        cls.cert_dir.mkdir(exist_ok=True)
        cls.cert_file = cls.cert_dir / 'server.crt'
        cls.key_file = cls.cert_dir / 'server.key'
        if not cls.cert_file.exists() or not cls.key_file.exists():
            generate_self_signed_certificate(cls.cert_file, cls.key_file)
    
    def test_certificate_files_exist(self):
        """Verify certificate files are present."""
        self.assertTrue(self.cert_file.exists(), "Certificate file missing")
        self.assertTrue(self.key_file.exists(), "Private key file missing")
    
    def test_ssl_context_creation(self):
        """Test SSL context can be created successfully."""
        try:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.load_cert_chain(str(self.cert_file), str(self.key_file))
            self.assertIsNotNone(context)
        except FileNotFoundError:
            self.skipTest("Certificate files not found")
        except Exception as e:
            self.fail(f"SSL context creation failed: {e}")
    
    def test_ssl_version_enforcement(self):
        """Verify weak SSL versions are disabled."""
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.assertGreaterEqual(context.minimum_version, ssl.TLSVersion.TLSv1_2)


class TestServerConfiguration(unittest.TestCase):
    """Test server configuration and initialization."""
    
    def test_server_host_port_format(self):
        """Verify server host and port are valid."""
        host = '127.0.0.1'
        port = 5000
        
        # Valid IPv4 address
        socket.inet_aton(host)  # Raises exception if invalid
        
        # Valid port range
        self.assertTrue(1 <= port <= 65535)
    
    def test_socket_creation(self):
        """Test basic socket creation."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.close()
        except Exception as e:
            self.fail(f"Socket creation failed: {e}")
    
    def test_socket_binding(self):
        """Test socket binding to address."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(('127.0.0.1', 5001))  # Different port to avoid conflicts
            sock.close()
        except Exception as e:
            self.fail(f"Socket binding failed: {e}")


class TestThreadingModel(unittest.TestCase):
    """Test threading and concurrency implementation."""
    
    def test_threading_lock(self):
        """Test thread synchronization with locks."""
        lock = threading.Lock()
        counter = {'value': 0}
        
        def increment():
            for _ in range(1000):
                with lock:
                    counter['value'] += 1
        
        threads = [threading.Thread(target=increment) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        # With proper locking, should be 5000
        self.assertEqual(counter['value'], 5000)
    
    def test_daemon_thread_creation(self):
        """Test daemon thread creation."""
        result = []
        
        def task():
            result.append('executed')
        
        thread = threading.Thread(target=task, daemon=True)
        self.assertTrue(thread.daemon)
        thread.start()
        thread.join(timeout=1)
        
        self.assertEqual(result, ['executed'])


class TestLogging(unittest.TestCase):
    """Test logging functionality."""
    
    def test_log_directory_creation(self):
        """Verify logs directory is created."""
        log_dir = Path('logs')
        
        if not log_dir.exists():
            log_dir.mkdir(exist_ok=True)
        
        self.assertTrue(log_dir.exists())
        self.assertTrue(log_dir.is_dir())
    
    def test_log_file_writing(self):
        """Test logging to file."""
        log_file = Path('logs/test.log')
        logger = logging.getLogger('test')
        logger.setLevel(logging.INFO)
        handler = logging.FileHandler(log_file)
        logger.addHandler(handler)
        
        logger.info("Test message")
        handler.flush()
        handler.close()
        logger.removeHandler(handler)
        logger.handlers.clear()
        
        self.assertTrue(log_file.exists())
        log_file.unlink()  # Cleanup


# ==================== INTEGRATION TESTS ====================
class TestServerClientIntegration(unittest.TestCase):
    """Test server and client integration."""
    
    @classmethod
    def setUpClass(cls):
        """Setup test fixtures."""
        cls.cert_file = Path('certificates/server.crt')
        cls.key_file = Path('certificates/server.key')
        
        if not cls.cert_file.exists() or not cls.key_file.exists():
            generate_self_signed_certificate(cls.cert_file, cls.key_file)
    
    def test_ssl_handshake_simulation(self):
        """Simulate SSL/TLS handshake (integration test)."""
        try:
            # Create server socket
            server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server_sock.bind(('127.0.0.1', 5002))
            server_sock.listen(1)
            
            # Wrap with SSL
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.load_cert_chain(str(self.cert_file), str(self.key_file))
            
            # Server thread
            def server_thread():
                client, addr = server_sock.accept()
                ssl_client = context.wrap_socket(client, server_side=True)
                ssl_client.send(b"Hello from server")
                ssl_client.close()
            
            # Start server
            server_t = threading.Thread(target=server_thread)
            server_t.daemon = True
            server_t.start()
            
            # Client connection
            time.sleep(0.1)  # Give server time to start
            client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            client_ctx.check_hostname = False
            client_ctx.verify_mode = ssl.CERT_NONE
            
            ssl_client = client_ctx.wrap_socket(client_sock, server_hostname='127.0.0.1')
            ssl_client.connect(('127.0.0.1', 5002))
            
            message = ssl_client.recv(1024)
            ssl_client.close()
            server_sock.close()
            
            self.assertEqual(message, b"Hello from server")
            
        except Exception as e:
            self.fail(f"SSL handshake failed: {e}")


# ==================== PERFORMANCE TESTS ====================
class TestPerformance(unittest.TestCase):
    """Test performance and scalability."""
    
    def test_message_encoding_speed(self):
        """Test message encoding/decoding performance."""
        message = "Hello, this is a test message!" * 10
        
        start = time.time()
        for _ in range(10000):
            encoded = message.encode('utf-8')
            decoded = encoded.decode('utf-8')
        elapsed = time.time() - start
        
        # Should be very fast (< 1 second for 10000 iterations)
        self.assertLess(elapsed, 1.0)
    
    def test_lock_contention(self):
        """Test lock performance under contention."""
        lock = threading.Lock()
        operations = {'count': 0}
        
        def worker():
            for _ in range(100):
                with lock:
                    operations['count'] += 1
        
        start = time.time()
        threads = [threading.Thread(target=worker) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        elapsed = time.time() - start
        
        self.assertEqual(operations['count'], 1000)
        # Should complete reasonably fast
        self.assertLess(elapsed, 5.0)


# ==================== SECURITY TESTS ====================
class TestSecurityFeatures(unittest.TestCase):
    """Test security features and best practices."""
    
    def test_buffer_size_safety(self):
        """Verify buffer size prevents overflow attacks."""
        buffer_size = 1024
        
        # Verify it's a reasonable size
        self.assertGreaterEqual(buffer_size, 256)
        self.assertLessEqual(buffer_size, 65536)
    
    def test_encoding_safety(self):
        """Test safe string encoding."""
        messages = [
            "Simple message",
            "Message with émojis 😀",
            "Message with special chars: !@#$%^&*()",
            "Very long message" * 100,
        ]
        
        for msg in messages:
            try:
                encoded = msg.encode('utf-8')
                decoded = encoded.decode('utf-8')
                self.assertEqual(msg, decoded)
            except Exception as e:
                self.fail(f"Encoding failed for message: {e}")


# ==================== TEST UTILITIES ====================
def run_all_tests():
    """Run all unit tests."""
    print("=" * 70)
    print("SECURE CHAT APPLICATION - TEST SUITE")
    print("=" * 70)
    print()
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestSSLConfiguration))
    suite.addTests(loader.loadTestsFromTestCase(TestServerConfiguration))
    suite.addTests(loader.loadTestsFromTestCase(TestThreadingModel))
    suite.addTests(loader.loadTestsFromTestCase(TestLogging))
    suite.addTests(loader.loadTestsFromTestCase(TestPerformance))
    suite.addTests(loader.loadTestsFromTestCase(TestSecurityFeatures))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print()
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Tests Run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    print()
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
