"""
Secure Chat Client - CPAN 226 Network Programming
SSL/TLS encrypted client for secure communication with chat server
Author: Network Programming Student
Date: 2026

Features:
- SSL/TLS encrypted connection to secure server
- Real-time message sending and receiving
- Concurrent input/output handling using threading
- Graceful connection handling
- User-friendly interface
"""

import socket
import ssl
import threading
import logging
import sys
import os
from pathlib import Path

# ==================== CONFIGURATION ====================
SERVER_HOST = os.getenv('SERVER_HOST', '127.0.0.1')
SERVER_PORT = int(os.getenv('SERVER_PORT', '5000'))
CERT_FILE = os.getenv('CERT_FILE', 'certificates/server.crt')
BUFFER_SIZE = 1024
MESSAGE_ENCODING = 'utf-8'

# ==================== LOGGING SETUP ====================
def setup_logging():
    """Configure basic logging for client operations."""
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)
    
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    
    return logger

logger = setup_logging()

# ==================== SECURE CHAT CLIENT ====================
class SecureChatClient:
    """
    SSL/TLS secured chat client.
    Connects to secure server and handles encrypted message communication.
    """
    
    def __init__(self, host, port, certfile, username):
        """Initialize the secure chat client."""
        self.host = host
        self.port = port
        self.certfile = certfile
        self.username = username
        self.socket = None
        self.running = False
        
    def create_ssl_context(self):
        """Create and configure SSL/TLS context for client."""
        try:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE

            cert_path = Path(self.certfile)
            if cert_path.exists():
                context.load_verify_locations(str(cert_path))
            else:
                logger.warning(
                    "Certificate file not found locally; proceeding because certificate "
                    "verification is disabled for this self-signed demo setup."
                )
            
            logger.info("SSL/TLS context created successfully")
            return context
            
        except FileNotFoundError as e:
            logger.error(f"Certificate file not found: {e}")
            raise
        except ssl.SSLError as e:
            logger.error(f"SSL configuration error: {e}")
            raise
    
    def connect_to_server(self):
        """Establish secure connection to the chat server."""
        try:
            # Create TCP socket
            raw_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            # Wrap with SSL/TLS
            ssl_context = self.create_ssl_context()
            self.socket = ssl_context.wrap_socket(
                raw_socket,
                server_hostname=self.host
            )
            
            # Connect to server
            logger.info(f"Connecting to {self.host}:{self.port}...")
            self.socket.connect((self.host, self.port))
            logger.info("Connected to server successfully (Encrypted: TLS 1.2+)")
            
            # Send username
            self.socket.send(self.username.encode(MESSAGE_ENCODING))
            
            # Receive welcome message
            welcome = self.socket.recv(BUFFER_SIZE).decode(MESSAGE_ENCODING)
            print(f"\n{welcome}\n")
            logger.info(f"Received welcome message: {welcome}")
            
            self.running = True
            return True
            
        except ConnectionRefusedError:
            logger.error(f"Connection refused by server at {self.host}:{self.port}")
            print("ERROR: Could not connect to server. Is it running?")
            return False
        except ssl.SSLError as e:
            logger.error(f"SSL connection error: {e}")
            print(f"ERROR: SSL/TLS handshake failed: {e}")
            return False
        except Exception as e:
            logger.error(f"Connection error: {e}")
            print(f"ERROR: {e}")
            return False
    
    def receive_messages(self):
        """
        Continuously receive and display messages from server.
        Runs in separate thread.
        """
        try:
            while self.running:
                try:
                    message = self.socket.recv(BUFFER_SIZE).decode(MESSAGE_ENCODING)
                    
                    if not message:
                        logger.info("Server closed connection")
                        self.running = False
                        break
                    
                    print(f"\n{message}")
                    print("> ", end="", flush=True)
                    
                except UnicodeDecodeError as e:
                    logger.error(f"Encoding error: {e}")
                except Exception as e:
                    if self.running:
                        logger.error(f"Error receiving message: {e}")
                    break
                    
        except Exception as e:
            logger.error(f"Fatal error in receive thread: {e}")
        finally:
            self.running = False
    
    def send_messages(self):
        """
        Handle user input and send messages to server.
        Runs in main thread.
        """
        try:
            print("Type your messages below. Type 'quit' to exit.\n")
            
            while self.running:
                try:
                    message = input("> ").strip()
                    
                    if not message:
                        continue
                    
                    if message.lower() == 'quit':
                        logger.info("User initiated disconnect")
                        self.running = False
                        break
                    
                    # Send message to server
                    self.socket.send(message.encode(MESSAGE_ENCODING))
                    
                except KeyboardInterrupt:
                    logger.info("User interrupted with Ctrl+C")
                    self.running = False
                    break
                except Exception as e:
                    logger.error(f"Error sending message: {e}")
                    self.running = False
                    break
                    
        except Exception as e:
            logger.error(f"Fatal error in send thread: {e}")
        finally:
            self.disconnect()
    
    def disconnect(self):
        """Gracefully disconnect from the server."""
        logger.info("Disconnecting from server...")
        self.running = False
        
        if self.socket:
            try:
                self.socket.close()
            except Exception as e:
                logger.error(f"Error closing socket: {e}")
        
        logger.info("Disconnected")
        print("\nDisconnected from server. Goodbye!")
    
    def start(self):
        """Start the secure chat client."""
        # Connect to server
        if not self.connect_to_server():
            return
        
        # Start receive thread
        receive_thread = threading.Thread(
            target=self.receive_messages,
            daemon=True
        )
        receive_thread.start()
        
        # Handle sending in main thread
        self.send_messages()


# ==================== MAIN ENTRY POINT ====================
def main():
    """Main function to start the secure chat client."""
    print("=" * 60)
    print("SECURE CHAT CLIENT - CPAN 226 Network Programming")
    print("=" * 60)
    
    try:
        # Get username
        username = input("Enter your username: ").strip()
        if not username:
            username = f"User_{socket.gethostname()}"
        
        # Create and start client
        client = SecureChatClient(SERVER_HOST, SERVER_PORT, CERT_FILE, username)
        client.start()
        
    except KeyboardInterrupt:
        print("\n\nClient interrupted")
    except Exception as e:
        logger.critical(f"Fatal error: {e}")
        print(f"FATAL ERROR: {e}")
        raise


if __name__ == "__main__":
    main()
