# notifications.py - Notification System
"""
Notification system for the chat application.
Handles sound notifications, system tray alerts, and desktop notifications.
"""

import tkinter as tk
from tkinter import messagebox
import threading
import time
try:
    import winsound
    SOUND_AVAILABLE = True
except ImportError:
    SOUND_AVAILABLE = False

try:
    from plyer import notification
    DESKTOP_NOTIFICATIONS = True
except ImportError:
    DESKTOP_NOTIFICATIONS = False

class NotificationManager:
    """Manages various types of notifications for the chat app."""
    
    def __init__(self, gui_instance=None):
        self.gui = gui_instance
        self.sound_enabled = True
        self.desktop_notifications_enabled = True
        self.unread_count = 0
        self.original_title = "💬 Modern Chat App"
    
    def play_sound(self, sound_type="message"):
        """Play notification sound."""
        if not self.sound_enabled or not SOUND_AVAILABLE:
            return
        
        def play_async():
            try:
                if sound_type == "message":
                    # Play system default message sound
                    winsound.MessageBeep(winsound.MB_OK)
                elif sound_type == "connect":
                    # Play connection sound
                    winsound.MessageBeep(winsound.MB_ICONASTERISK)
                elif sound_type == "disconnect":
                    # Play disconnect sound
                    winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
                elif sound_type == "error":
                    # Play error sound
                    winsound.MessageBeep(winsound.MB_ICONHAND)
            except:
                pass  # Ignore sound errors
        
        threading.Thread(target=play_async, daemon=True).start()
    
    def show_desktop_notification(self, title, message, timeout=5):
        """Show desktop notification."""
        if not self.desktop_notifications_enabled or not DESKTOP_NOTIFICATIONS:
            return
        
        def show_async():
            try:
                notification.notify(
                    title=title,
                    message=message,
                    app_name="Modern Chat App",
                    timeout=timeout
                )
            except:
                pass  # Ignore notification errors
        
        threading.Thread(target=show_async, daemon=True).start()
    
    def increment_unread(self):
        """Increment unread message counter."""
        self.unread_count += 1
        self.update_title()
    
    def clear_unread(self):
        """Clear unread message counter."""
        self.unread_count = 0
        self.update_title()
    
    def update_title(self):
        """Update window title with unread count."""
        if self.gui and self.gui.root:
            if self.unread_count > 0:
                new_title = f"({self.unread_count}) {self.original_title}"
                self.gui.root.title(new_title)
                # Flash window title
                self.flash_window()
            else:
                self.gui.root.title(self.original_title)
    
    def flash_window(self):
        """Flash window to get user attention."""
        if self.gui and self.gui.root:
            try:
                self.gui.root.attributes('-topmost', True)
                self.gui.root.after(100, lambda: self.gui.root.attributes('-topmost', False))
            except:
                pass
    
    def on_new_message(self, username, message):
        """Handle new message notification."""
        self.play_sound("message")
        self.increment_unread()
        
        if username != self.gui.username_entry.get().strip():
            self.show_desktop_notification(
                title=f"New message from {username}",
                message=message[:100] + "..." if len(message) > 100 else message
            )
    
    def on_user_connect(self, username):
        """Handle user connection notification."""
        self.play_sound("connect")
        if self.gui:
            self.gui.display_system_message(f"🟢 {username} joined the chat")
    
    def on_user_disconnect(self, username):
        """Handle user disconnection notification."""
        self.play_sound("disconnect")
        if self.gui:
            self.gui.display_system_message(f"🔴 {username} left the chat")
    
    def on_connection_error(self, error_msg):
        """Handle connection error notification."""
        self.play_sound("error")
        self.show_desktop_notification(
            title="Connection Error",
            message=error_msg
        )
    
    def toggle_sound(self):
        """Toggle sound notifications."""
        self.sound_enabled = not self.sound_enabled
        return self.sound_enabled
    
    def toggle_desktop_notifications(self):
        """Toggle desktop notifications."""
        self.desktop_notifications_enabled = not self.desktop_notifications_enabled
        return self.desktop_notifications_enabled

class TypingIndicator:
    """Manages typing indicators for the chat."""
    
    def __init__(self, gui_instance):
        self.gui = gui_instance
        self.typing_users = set()
        self.last_typed = 0
        self.typing_timeout = 3  # seconds
    
    def start_typing(self, username):
        """Add user to typing list."""
        if username not in self.typing_users:
            self.typing_users.add(username)
            self.update_typing_display()
    
    def stop_typing(self, username):
        """Remove user from typing list."""
        if username in self.typing_users:
            self.typing_users.remove(username)
            self.update_typing_display()
    
    def update_typing_display(self):
        """Update the typing indicator display."""
        if not self.gui:
            return
        
        typing_text = ""
        if len(self.typing_users) == 1:
            typing_text = f"{list(self.typing_users)[0]} is typing..."
        elif len(self.typing_users) == 2:
            users = list(self.typing_users)
            typing_text = f"{users[0]} and {users[1]} are typing..."
        elif len(self.typing_users) > 2:
            typing_text = f"{len(self.typing_users)} users are typing..."
        
        # Update typing indicator in GUI (you'd need to add this to the GUI)
        # For now, we'll just print it
        if typing_text:
            print(f"[Typing] {typing_text}")
    
    def on_key_press(self):
        """Handle key press for typing indicator."""
        self.last_typed = time.time()
        # Send typing start signal to other users
        # TODO: Implement network sending
    
    def check_typing_timeout(self):
        """Check if typing timeout has elapsed."""
        if time.time() - self.last_typed > self.typing_timeout:
            # Send typing stop signal to other users
            # TODO: Implement network sending
            pass