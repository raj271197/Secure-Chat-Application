"""
Advanced Usage & Troubleshooting Guide - CPAN 226 Network Programming
Secure Chat Application
"""

ADVANCED_GUIDE = """
╔════════════════════════════════════════════════════════════════════════════╗
║         ADVANCED USAGE & TROUBLESHOOTING GUIDE                             ║
║              Secure Chat Application - CPAN 226                            ║
╚════════════════════════════════════════════════════════════════════════════╝


ADVANCED CONFIGURATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

SCENARIO 1: ENABLE EXTERNAL NETWORK ACCESS
────────────────────────────────────────────

Default: Server only listens on localhost (127.0.0.1)
Goal: Make server accessible from other machines

Edit server.py:
    
    # OLD:
    SERVER_HOST = '127.0.0.1'
    
    # NEW:
    SERVER_HOST = '0.0.0.0'  # Listen on all interfaces
    
Edit client.py:

    # OLD:
    SERVER_HOST = '127.0.0.1'
    
    # NEW:
    SERVER_HOST = '192.168.1.100'  # Your actual server IP
    # OR
    SERVER_HOST = 'server.example.com'  # Your domain


SCENARIO 2: CHANGE DEFAULT PORT
────────────────────────────────

Reason: Port 5000 may be in use or you need different port

Edit both server.py and client.py:
    
    # OLD:
    SERVER_PORT = 5000
    
    # NEW:
    SERVER_PORT = 8443  # Common HTTPS port
    # OR
    SERVER_PORT = 9000  # Avoid common ports


SCENARIO 3: INCREASE CONCURRENT CLIENTS
────────────────────────────────────────

Default: 10 clients maximum
Goal: Support 50+ clients

Edit server.py:
    
    # OLD:
    MAX_CLIENTS = 10
    
    # NEW:
    MAX_CLIENTS = 50
    
WARNING: Beyond 1000 clients, threading becomes inefficient.
         Consider migrating to asyncio or using select().


SCENARIO 4: MODIFY MESSAGE BUFFER SIZE
───────────────────────────────────────

Default: 1024 bytes per message
Goal: Support larger messages

Edit both files:
    
    # OLD:
    BUFFER_SIZE = 1024
    
    # NEW:
    BUFFER_SIZE = 4096  # 4KB messages
    # OR
    BUFFER_SIZE = 8192  # 8KB messages
    
WARNING: Larger buffers use more memory.
         Best practice: 1024-4096 bytes


SCENARIO 5: CUSTOM CERTIFICATE LOCATION
─────────────────────────────────────────

Reason: Use externally-signed certificates

Edit server.py:

    # OLD:
    CERT_FILE = 'certificates/server.crt'
    KEY_FILE = 'certificates/server.key'
    
    # NEW (for Let's Encrypt):
    CERT_FILE = '/etc/letsencrypt/live/example.com/fullchain.pem'
    KEY_FILE = '/etc/letsencrypt/live/example.com/privkey.pem'
    
Edit client.py:

    # OLD:
    CERT_FILE = 'certificates/server.crt'
    
    # NEW:
    CERT_FILE = '/etc/ssl/certs/ca-bundle.crt'  # System CA bundle


SCENARIO 6: ENABLE VERBOSE LOGGING
───────────────────────────────────

Current: INFO level (normal details)
Goal: See detailed DEBUG messages

Edit server.py:

    # Find this line:
    logger.setLevel(logging.DEBUG)
    
    # Change console handler:
    console_handler.setLevel(logging.DEBUG)  # Was logging.INFO
    
Edit client.py:

    # Same change:
    logger.setLevel(logging.DEBUG)
    handler.setLevel(logging.DEBUG)


SCENARIO 7: USE DIFFERENT ENCODING
───────────────────────────────────

Current: UTF-8 (supports all Unicode)
Reason: Different character set requirement

Edit both files:

    # OLD:
    MESSAGE_ENCODING = 'utf-8'
    
    # NEW:
    MESSAGE_ENCODING = 'ascii'      # ASCII only
    # OR
    MESSAGE_ENCODING = 'latin-1'    # Extended ASCII
    # OR
    MESSAGE_ENCODING = 'gbk'        # Chinese characters


PERFORMANCE TUNING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

OPTIMIZATION 1: REDUCE TLS HANDSHAKE OVERHEAD
──────────────────────────────────────────────

Problem: TLS handshake takes ~100ms per connection
Solution: Use connection pooling (clients connect once)

Current behavior: Works well (designed for persistent connections)
Optimization: None needed if clients maintain connection


OPTIMIZATION 2: INCREASE THROUGHPUT
────────────────────────────────────

Current: ~1000 messages/second
Goal: Higher throughput

Options:
    1. Increase BUFFER_SIZE for larger batches
    2. Implement message compression
    3. Use asyncio instead of threading
    4. Add message queuing (decouple send/receive)


OPTIMIZATION 3: REDUCE MEMORY USAGE
────────────────────────────────────

Memory per client: ~1MB
Goal: Support more clients with same hardware

Options:
    1. Reduce BUFFER_SIZE (but may decrease throughput)
    2. Implement client cleanup (timeout idle connections)
    3. Use connection pooling
    4. Migrate to asyncio (lower overhead per connection)


OPTIMIZATION 4: MINIMIZE CPU USAGE
───────────────────────────────────

Current overhead: TLS encryption/decryption
Options:
    1. Use hardware-accelerated crypto (AES-NI)
    2. Implement session caching
    3. Use more efficient cipher suites
    4. Reduce logging verbosity


ADVANCED TROUBLESHOOTING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ISSUE 1: "SSL: CERTIFICATE_VERIFY_FAILED"
──────────────────────────────────────────

Cause: Client cannot verify server certificate

Solution 1 - For self-signed (development):
    This is normal for self-signed certificates.
    Code already handles this:
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE

Solution 2 - For production (CA-signed):
    Update client.py to verify certificates:
        context.check_hostname = True
        context.verify_mode = ssl.CERT_REQUIRED
        context.load_verify_locations('/path/to/ca-bundle.crt')


ISSUE 2: "SSL: TLSV1 ALERT UNKNOWN_CA"
───────────────────────────────────────

Cause: Server certificate not trusted

Solution:
    1. Verify certificate file exists: certificates/server.crt
    2. Regenerate certificate: python generate_certificates.py
    3. Ensure both server and client use same certificate
    4. Check certificate validity: openssl x509 -in certificates/server.crt -noout -dates


ISSUE 3: "ADDRESS ALREADY IN USE"
──────────────────────────────────

Error:
    OSError: [Errno 48] Address already in use

Cause: Port 5000 is bound by another process

Solutions:

Option 1 - Change port in code:
    Edit server.py and client.py:
        SERVER_PORT = 5001  # or any free port


Option 2 - Find process using port (Windows):
    netstat -ano | findstr :5000
    # Returns: PID of process
    taskkill /PID [PID] /F


Option 3 - Find process using port (macOS/Linux):
    lsof -i :5000
    ps aux | grep 5000
    kill -9 [PID]


Option 4 - Wait for socket timeout:
    • Usually 30-60 seconds
    • Server will then start successfully


ISSUE 4: "CONNECTION REFUSED"
──────────────────────────────

Error:
    ConnectionRefusedError: [Errno 111] Connection refused

Cause: Server not running or wrong address

Checklist:
    ✓ Is server running? (python server.py)
    ✓ Correct HOST in client.py?
    ✓ Correct PORT in client.py?
    ✓ No firewall blocking port?
    ✓ Server listening on all interfaces (0.0.0.0)?

Solutions:

Step 1 - Verify server is running:
    # Another terminal
    netstat -ano | findstr :5000  # Windows
    lsof -i :5000                 # macOS/Linux

Step 2 - Check configuration:
    # server.py
    print(f"Listening on {SERVER_HOST}:{SERVER_PORT}")
    
    # client.py
    print(f"Connecting to {SERVER_HOST}:{SERVER_PORT}")

Step 3 - Test connectivity:
    # Ping server from client machine
    ping [SERVER_HOST]
    
    # Check port accessibility
    telnet [SERVER_HOST] [SERVER_PORT]


ISSUE 5: "SOCKET TIMEOUT"
─────────────────────────

Error:
    socket.timeout: timed out

Cause: Server not responding within timeout

Solution:
    Increase socket timeout:
        
        # In client.py, add:
        self.socket.settimeout(30)  # 30 second timeout
        
        # Or disable timeout:
        self.socket.settimeout(None)


ISSUE 6: "BROKEN PIPE / CONNECTION RESET"
──────────────────────────────────────────

Error:
    BrokenPipeError: [Errno 32] Broken pipe
    ConnectionResetError: [Errno 104] Connection reset by peer

Cause: 
    • Server crashed unexpectedly
    • Client disconnected without notification
    • Network connectivity lost

Solution:
    1. Add reconnection logic
    2. Improve error handling in message sending
    3. Add connection heartbeat (keep-alive)


ISSUE 7: "HIGH CPU USAGE"
──────────────────────────

Symptom: One core at 100%

Cause: Busy-waiting in socket operations

Solution - Use socket.select():
    
    import select
    
    # In server loop:
    readable, _, _ = select.select([server_socket], [], [], timeout)
    if server_socket in readable:
        client_socket, addr = server_socket.accept()


ISSUE 8: "MEMORY LEAK"
──────────────────────

Symptom: Memory usage increasing over time

Cause: Client connections not properly cleaned up

Solution:
    1. Add connection timeout
    2. Properly close SSL sockets
    3. Clear client list on disconnect
    
    # In server.py, add timeout:
    ssl_socket.settimeout(300)  # 5 minute timeout


ISSUE 9: "MESSAGES NOT BROADCASTING"
─────────────────────────────────────

Symptom: Some clients don't receive messages

Cause: Exception in broadcast loop or dead connection

Debug:
    1. Enable DEBUG logging: logging.setLevel(logging.DEBUG)
    2. Check server.log for errors
    3. Verify client connection still active
    4. Check for exceptions in broadcast_message()


ISSUE 10: "CERTIFICATE EXPIRED"
────────────────────────────────

Error:
    ssl.SSLError: CERTIFICATE_VERIFY_FAILED or certificate verify failed

Cause: Certificate validity period expired

Solution:
    Regenerate certificate:
        python generate_certificates.py
        
Check expiration date:
        openssl x509 -in certificates/server.crt -noout -dates
        
        Output:
        notBefore=Jan  1 00:00:00 2026 GMT
        notAfter=Jan  1 00:00:00 2027 GMT


DEBUGGING TECHNIQUES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

TECHNIQUE 1: ENABLE SSL DEBUG LOGGING
──────────────────────────────────────

Add to server.py or client.py:
    
    import ssl
    ssl.SSLContext._create_unverified_context()
    logging.getLogger('ssl').setLevel(logging.DEBUG)


TECHNIQUE 2: INSPECT TLS HANDSHAKE
───────────────────────────────────

Use OpenSSL s_client:
    
    # In separate terminal
    openssl s_client -connect 127.0.0.1:5000
    
    # Shows:
    # - Certificate chain
    # - Cipher negotiated
    # - Handshake messages
    # - Connection info


TECHNIQUE 3: PACKET CAPTURE
────────────────────────────

Monitor actual packets with Wireshark:
    
    1. Install Wireshark
    2. Start capture on loopback (127.0.0.1)
    3. Filter: tcp.port == 5000
    4. Observe TLS handshake and encryption
    5. Verify no plain-text messages


TECHNIQUE 4: ADD DEBUG PRINTS
──────────────────────────────

Insert logging at key points:
    
    logger.debug(f"Received message: {message}")
    logger.debug(f"Client list: {self.client_list}")
    logger.debug(f"SSL version: {ssl_socket.version()}")
    logger.debug(f"Cipher: {ssl_socket.cipher()}")


TECHNIQUE 5: USE LOGGING CONTEXT
─────────────────────────────────

Add client ID to all logs:
    
    import logging
    
    class ClientFilter(logging.Filter):
        def __init__(self, client_name):
            self.client_name = client_name
        
        def filter(self, record):
            record.client = self.client_name
            return True
    
    # Usage:
    logger.addFilter(ClientFilter(client_name))


TESTING & VALIDATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

TEST 1: VERIFY ENCRYPTION
──────────────────────────

Test: Confirm messages are encrypted

Method 1 - Check logs don't contain plain text:
    Get-Content logs/server.log | Select-String "Hello"
    # Should NOT show plain message content

Method 2 - Use packet sniffer:
    Use Wireshark to capture traffic
    Observe: encrypted TLS record data, no plain text


TEST 2: STRESS TEST
───────────────────

Test multiple clients simultaneously:
    
    # In PowerShell, run multiple clients:
    for ($i = 1; $i -le 10; $i++) {
        Start-Process python "client.py"
    }


TEST 3: MESSAGE ORDERING
────────────────────────

Verify messages arrive in order:
    
    Terminal 1:
        Client A: 1, 2, 3, 4, 5
    
    Terminal 2 (receives):
        [10:15:50] A: 1
        [10:15:51] A: 2
        [10:15:52] A: 3
        [10:15:53] A: 4
        [10:15:54] A: 5
    
    Result: ✓ Order preserved


TEST 4: CONCURRENT MESSAGES
────────────────────────────

Multiple clients sending simultaneously:
    
    Client A: send "A1"
    Client B: send "B1"
    Client C: send "C1"
    
    All should receive all three messages


TEST 5: DISCONNECT HANDLING
────────────────────────────

Test clean and abrupt disconnections:
    
    Clean: type "quit"
    Abrupt: Ctrl+C in terminal
    Network loss: unplug network cable
    
    Server should:
    ✓ Log disconnect
    ✓ Notify other clients
    ✓ Clean up resources
    ✓ Not crash


PRODUCTION DEPLOYMENT CHECKLIST
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Security
    ☐ Certificates from trusted CA (Let's Encrypt, Sectigo)
    ☐ TLS 1.2+ enforced
    ☐ Strong cipher suites only
    ☐ No debug logging enabled
    ☐ Input validation on all messages
    ☐ Rate limiting implemented
    ☐ DDoS protection enabled
    ☐ Authentication/authorization implemented
    ☐ Message logging encrypted
    ☐ Private keys stored securely

Configuration
    ☐ Server listening on non-default port (>1024)
    ☐ Firewall configured properly
    ☐ DNS configured for domain
    ☐ Certificate paths correct
    ☐ Logging directory writable
    ☐ Sufficient file descriptors available
    ☐ Appropriate buffer sizes

Performance
    ☐ Tested with expected load
    ☐ Memory usage acceptable
    ☐ CPU usage acceptable
    ☐ Connection limits set appropriately
    ☐ Timeouts configured
    ☐ Async I/O for 1000+ clients

Monitoring
    ☐ Logging enabled
    ☐ Error tracking in place
    ☐ Alerts configured
    ☐ Regular log rotation
    ☐ Metrics collection enabled
    ☐ Uptime monitoring

Maintenance
    ☐ Backup procedures established
    ☐ Recovery procedures documented
    ☐ Update procedures planned
    ☐ Certificate renewal scheduled
    ☐ Incident response plan ready


COMMON PATTERNS & SOLUTIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PATTERN 1: GRACEFUL SHUTDOWN
──────────────────────────────

Goal: Stop server cleanly, close all connections

Implementation:
    
    def signal_handler(sig, frame):
        logger.info("Graceful shutdown initiated")
        server.shutdown_server()
        sys.exit(0)
    
    import signal
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)


PATTERN 2: HEARTBEAT / KEEP-ALIVE
──────────────────────────────────

Goal: Detect dead connections

Implementation:
    
    # In handle_client thread:
    threading.Timer(30, send_heartbeat).start()
    
    def send_heartbeat():
        try:
            ssl_socket.send(b'PING')
        except:
            # Connection dead


PATTERN 3: MESSAGE QUEUING
───────────────────────────

Goal: Decouple message reception from sending

Implementation:
    
    import queue
    
    message_queue = queue.Queue()
    
    # Receive thread puts in queue
    message_queue.put(message)
    
    # Send thread gets from queue
    msg = message_queue.get()


PATTERN 4: CONNECTION POOLING
──────────────────────────────

Goal: Reuse connections, reduce TLS overhead

Implementation:
    
    # Cache SSL contexts
    ssl_context = ssl.SSLContext(...)
    
    # Reuse for multiple connections
    connections = [ssl_context.wrap_socket(...) for _ in range(10)]


PATTERN 5: CIRCUIT BREAKER
────────────────────────────

Goal: Handle cascading failures

Implementation:
    
    class CircuitBreaker:
        def __init__(self, failure_threshold=5):
            self.failures = 0
            self.threshold = failure_threshold
            self.is_open = False
        
        def record_success(self):
            self.failures = 0
            self.is_open = False
        
        def record_failure(self):
            self.failures += 1
            if self.failures > self.threshold:
                self.is_open = True
        
        def call(self, func):
            if self.is_open:
                raise Exception("Circuit breaker open")
            try:
                func()
                self.record_success()
            except:
                self.record_failure()


═══════════════════════════════════════════════════════════════════════════════
                        Advanced Guide Complete
            For more help, check logs/server.log or README.md
═══════════════════════════════════════════════════════════════════════════════
"""

if __name__ == "__main__":
    print(ADVANCED_GUIDE)
