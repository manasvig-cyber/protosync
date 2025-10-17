ProtoSync - Secure TCP/UDP Messaging Application

ProtoSync is a secure messaging application that supports both TCP and UDP communication protocols.
It provides a dark-themed, secret-style messaging interface with message encryption, auto-responses from demo users, chat history export, message search, file attachments, and customizable settings.

Overview

ProtoSync combines secure network communication and an intuitive interface to demonstrate encrypted message exchange over TCP and UDP.
It includes automated responses from demo users and several usability features like search, history export, and notifications.

Project Files

secure_gui.py – Main ProtoSync application interface
tooltip.py – Tooltip feature for buttons
config.py – Configuration settings file
server.py – Server-side implementation
tcp_client.py – TCP client module
udp_client.py – UDP client module
notifications.py – Notification system for message alerts
main.py – Original entry point (replaced by secure_gui.py)
gui.py – Original GUI (legacy version)

Features

• Dark, secret-themed user interface
• Encrypted messaging for secure communication
• Auto-responses from demo users (Alice, Bob, Charlie, Diana)
• Chat history export functionality
• Message search within chat logs
• File attachment support in chats
• Settings panel for user customization

Installation

Clone the repository:

git clone https://github.com/your-username/protosync.git
cd protosync


(Optional) Create and activate a virtual environment:

python -m venv venv
venv\Scripts\activate   (on Windows)
source venv/bin/activate   (on Linux/Mac)


Install required dependencies:

pip install -r requirements.txt


Ensure all project files are in the same directory as secure_gui.py.


How to Run
Run the following command to start the application:

python secure_gui.py


Use the TCP and UDP clients to exchange encrypted messages.
Explore chat history export, message search, file attachments, and customizable settings.

Note

ProtoSync is developed for educational and cybersecurity learning purposes.
It demonstrates secure message exchange, socket programming, and Python-based GUI development.
