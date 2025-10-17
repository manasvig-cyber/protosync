# udp_client.py - UDP Client Implementation
"""
UDP client implementation for fast chat messaging.
Handles connectionless communication with server over UDP.
"""

import socket
import threading

class UDPClient:
    """UDP client class for fast chat communication."""
    
    def __init__(self, host='localhost', port=9999):
        self.host = host
        self.port = port
        self.socket = None
        self.username = ""
        self.running = False
    
    def start(self, username: str) -> bool:
        """Start the UDP client with given username."""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.username = username
            self.running = True
            print(f"UDP client started as {username}")
            return True
        except Exception as e:
            print(f"Failed to start UDP client: {e}")
            return False
    
    def send_message(self, message: str):
        """Send a message to the server via UDP."""
        if self.running and self.socket:
            try:
                full_message = f"{self.username}: {message}"
                self.socket.sendto(full_message.encode('utf-8'), (self.host, self.port))
            except Exception as e:
                print(f"Failed to send message: {e}")
    
    def receive_messages(self):
        """Receive messages from the server in a separate thread."""
        # TODO: Implement message receiving logic
        pass
    
    def stop(self):
        """Stop the UDP client."""
        if self.running and self.socket:
            self.running = False
            self.socket.close()
            print("UDP client stopped")

if __name__ == "__main__":
    client = UDPClient()
    username = input("Enter your username: ")
    if client.start(username):
        # TODO: Add interactive chat interface
        pass