# config.py - Configuration Settings
"""
Configuration settings for the chat application.
Contains default values and constants used throughout the application.
"""

# Server Configuration
DEFAULT_HOST = 'localhost'
DEFAULT_TCP_PORT = 8888
DEFAULT_UDP_PORT = 9999

# Client Configuration
MAX_MESSAGE_LENGTH = 1024
CONNECTION_TIMEOUT = 10  # seconds
RECONNECT_ATTEMPTS = 3

# GUI Configuration
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 500
CHAT_HISTORY_LINES = 100

# Protocol Settings
PROTOCOLS = {
    'TCP': {
        'port': DEFAULT_TCP_PORT,
        'reliable': True,
        'description': 'Transmission Control Protocol - Reliable messaging'
    },
    'UDP': {
        'port': DEFAULT_UDP_PORT,
        'reliable': False,
        'description': 'User Datagram Protocol - Fast messaging'
    }
}

# Message Formatting
MESSAGE_FORMAT = "{timestamp} [{username}]: {message}"
TIMESTAMP_FORMAT = "%H:%M:%S"

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Application Metadata
APP_NAME = "TCP/UDP Chat Application"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Chat App Developer"