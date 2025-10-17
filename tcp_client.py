# tcp_client.py - TCP Client Implementation
"""
TCP client implementation for reliable chat messaging.
Handles connection to server and message sending/receiving over TCP.
"""

import socket
import threading

class TCPClient:
    """TCP client class for reliable chat communication."""
    
    def __init__(self, host='localhost', port=8888):
        self.host = host
        self.port = port
        self.socket = None
        self.username = ""
        self.connected = False
    
    def connect(self, username: str) -> bool:
        """Connect to the TCP server with given username."""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            self.username = username
            self.connected = True
            print(f"Connected to TCP server as {username}")
            return True
        except Exception as e:
            print(f"Failed to connect: {e}")
            return False
    
    def send_message(self, message: str):
        """Send a message to the server."""
        if self.connected and self.socket:
            try:
                full_message = f"{self.username}: {message}"
                self.socket.send(full_message.encode('utf-8'))
            except Exception as e:
                print(f"Failed to send message: {e}")
    
    def receive_messages(self):
        """Receive messages from the server in a separate thread."""
        # TODO: Implement message receiving logic
        pass
    
    def disconnect(self):
        """Disconnect from the server."""
        if self.connected and self.socket:
            self.socket.close()
            self.connected = False
            print("Disconnected from TCP server")

if __name__ == "__main__":
    client = TCPClient()
    username = input("Enter your username: ")
    if client.connect(username):
        # TODO: Add interactive chat interface
        pass