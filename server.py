"""
Secure Chat Server - CPAN 226 Network Programming
Multi-threaded TCP server with SSL/TLS encryption
Author: Network Programming Student
Date: 2026

Features:
- Multi-client support using Python threading
- SSL/TLS encryption for secure communication
- Message logging with timestamps and client metadata
- Broadcast messaging to all connected clients
- Graceful connection handling and error management
"""

import socket
import ssl
import threading
import logging
import os
from datetime import datetime
from pathlib import Path

from certificate_utils import generate_self_signed_certificate

# ==================== CONFIGURATION ====================
SERVER_HOST = os.getenv('SERVER_HOST', '127.0.0.1')
SERVER_PORT = int(os.getenv('SERVER_PORT', os.getenv('PORT', '5000')))
CERT_FILE = os.getenv('CERT_FILE', 'certificates/server.crt')
KEY_FILE = os.getenv('KEY_FILE', 'certificates/server.key')
LOG_FILE = os.getenv('LOG_FILE', 'logs/server.log')
MAX_CLIENTS = 10
BUFFER_SIZE = 1024
MESSAGE_ENCODING = 'utf-8'
AUTO_GENERATE_CERTS = os.getenv('AUTO_GENERATE_CERTS', 'true').lower() in {'1', 'true', 'yes', 'on'}

# ==================== LOGGING SETUP ====================
def setup_logging():
    """Configure logging with both file and console output."""
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)
    
    logger = logging.getLogger(__name__)
    if logger.handlers:
        return logger
    logger.setLevel(logging.DEBUG)
    
    # File handler
    file_handler = logging.FileHandler(LOG_FILE)
    file_handler.setLevel(logging.DEBUG)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - [%(name)s] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()


def ensure_certificates():
    """Create runtime certificates when they are missing or invalid."""
    cert_path = Path(CERT_FILE)
    key_path = Path(KEY_FILE)

    try:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(str(cert_path), str(key_path))
        return
    except FileNotFoundError:
        logger.warning("TLS certificate files are missing")
    except ssl.SSLError as exc:
        logger.warning(f"TLS certificate files are invalid: {exc}")

    if not AUTO_GENERATE_CERTS:
        raise FileNotFoundError(
            "Certificate files are missing or invalid and AUTO_GENERATE_CERTS is disabled."
        )

    logger.info("Generating self-signed TLS certificates for this environment")
    generate_self_signed_certificate(cert_path, key_path, common_name='localhost')
    logger.info(f"Generated certificate: {cert_path}")
    logger.info(f"Generated private key: {key_path}")

# ==================== SECURE CHAT SERVER ====================
class SecureChatServer:
    """
    Multi-threaded SSL/TLS secured chat server.
    Manages client connections and broadcasts messages securely.
    """
    
    def __init__(self, host, port, certfile, keyfile):
        """Initialize the secure chat server."""
        self.host = host
        self.port = port
        self.certfile = certfile
        self.keyfile = keyfile
        self.server_socket = None
        self.client_list = []
        self.lock = threading.Lock()
        self.running = False
        
    def create_ssl_context(self):
        """Create and configure SSL/TLS context for secure communication."""
        try:
            # Create SSL context with TLS 1.2 or higher
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.load_cert_chain(self.certfile, self.keyfile)
            
            # Security best practices
            context.minimum_version = ssl.TLSVersion.TLSv1_2
            context.set_ciphers('ECDHE+AESGCM:ECDHE+CHACHA20:DHE+AESGCM:DHE+CHACHA20:!aNULL')
            
            logger.info("SSL/TLS context created successfully")
            return context
            
        except FileNotFoundError as e:
            logger.error(f"Certificate files not found: {e}")
            raise
        except ssl.SSLError as e:
            logger.error(f"SSL configuration error: {e}")
            raise
    
    def start_server(self):
        """Start the secure chat server and accept incoming connections."""
        try:
            # Create and bind socket
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(MAX_CLIENTS)
            
            self.running = True
            logger.info(f"Server started on {self.host}:{self.port}")
            logger.info("Waiting for client connections...")
            
            # Accept incoming client connections
            while self.running:
                try:
                    client_socket, client_address = self.server_socket.accept()
                    
                    # Wrap socket with SSL/TLS
                    ssl_context = self.create_ssl_context()
                    ssl_socket = ssl_context.wrap_socket(
                        client_socket,
                        server_side=True
                    )
                    
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(ssl_socket, client_address),
                        daemon=True
                    )
                    client_thread.start()
                    
                except KeyboardInterrupt:
                    logger.info("Server shutdown requested")
                    break
                except Exception as e:
                    logger.error(f"Error accepting connection: {e}")
                    continue
                    
        except OSError as e:
            logger.error(f"Socket error: {e}")
        finally:
            self.shutdown_server()
    
    def handle_client(self, ssl_socket, client_address):
        """
        Handle individual client connections.
        Receives messages and broadcasts to all connected clients.
        """
        client_name = None
        client_ip, client_port = client_address
        
        try:
            # Log connection
            logger.info(f"New connection from {client_ip}:{client_port}")
            
            # Receive client name/identifier
            client_name = ssl_socket.recv(BUFFER_SIZE).decode(MESSAGE_ENCODING).strip()
            if not client_name:
                client_name = f"Client_{client_ip}_{client_port}"
            
            logger.info(f"Client identified as: {client_name} ({client_ip}:{client_port})")
            
            # Add client to list
            with self.lock:
                self.client_list.append({
                    'socket': ssl_socket,
                    'name': client_name,
                    'address': client_address,
                    'connected_at': datetime.now()
                })
            
            # Notify all clients
            join_message = f"[{datetime.now().strftime('%H:%M:%S')}] {client_name} joined the chat"
            self.broadcast_message(join_message, exclude_socket=ssl_socket)
            
            # Send welcome message
            welcome_msg = f"Welcome to Secure Chat, {client_name}! (Encrypted Connection: TLS 1.2+)"
            ssl_socket.send(welcome_msg.encode(MESSAGE_ENCODING))
            
            # Receive and broadcast messages
            while True:
                message = ssl_socket.recv(BUFFER_SIZE).decode(MESSAGE_ENCODING).strip()
                
                if not message:
                    break
                
                # Log message with metadata
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                log_entry = f"[{timestamp}] {client_name} ({client_ip}): {message}"
                logger.info(log_entry)
                
                # Broadcast message to all clients
                formatted_message = f"[{datetime.now().strftime('%H:%M:%S')}] {client_name}: {message}"
                self.broadcast_message(formatted_message)
                
        except ssl.SSLError as e:
            logger.error(f"SSL error with {client_name}: {e}")
        except UnicodeDecodeError as e:
            logger.error(f"Encoding error with {client_name}: {e}")
        except Exception as e:
            logger.error(f"Error handling client {client_name}: {e}")
        finally:
            # Remove client and notify others
            with self.lock:
                self.client_list = [c for c in self.client_list if c['socket'] != ssl_socket]
            
            if client_name:
                disconnect_msg = f"[{datetime.now().strftime('%H:%M:%S')}] {client_name} left the chat"
                self.broadcast_message(disconnect_msg)
                logger.info(f"Client {client_name} disconnected")
            
            ssl_socket.close()
    
    def broadcast_message(self, message, exclude_socket=None):
        """
        Send message to all connected clients except the sender.
        Thread-safe operation.
        """
        with self.lock:
            for client in self.client_list:
                if exclude_socket and client['socket'] == exclude_socket:
                    continue
                
                try:
                    client['socket'].send(message.encode(MESSAGE_ENCODING))
                except Exception as e:
                    logger.error(f"Failed to send message to {client['name']}: {e}")
    
    def shutdown_server(self):
        """Gracefully shutdown the server."""
        logger.info("Shutting down server...")
        self.running = False
        
        # Close all client connections
        with self.lock:
            for client in self.client_list:
                try:
                    client['socket'].close()
                except Exception as e:
                    logger.error(f"Error closing client socket: {e}")
        
        # Close server socket
        if self.server_socket:
            try:
                self.server_socket.close()
            except Exception as e:
                logger.error(f"Error closing server socket: {e}")
        
        logger.info("Server shutdown complete")


# ==================== MAIN ENTRY POINT ====================
def main():
    """Main function to start the secure chat server."""
    try:
        ensure_certificates()
        
        # Create and start server
        server = SecureChatServer(SERVER_HOST, SERVER_PORT, CERT_FILE, KEY_FILE)
        server.start_server()
        
    except KeyboardInterrupt:
        logger.info("Server interrupted by user")
    except Exception as e:
        logger.critical(f"Fatal error: {e}")
        raise


if __name__ == "__main__":
    main()
