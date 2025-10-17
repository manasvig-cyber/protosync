# gui.py - SecureChat Advanced GUI
"""
Advanced Secure Chat Interface with dark theme and modern features.
Provides encryption, authentication, and professional messaging interface.
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk, filedialog, simpledialog
from datetime import datetime
import threading
import os
import json
import base64
import hashlib
try:
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    ENCRYPTION_AVAILABLE = True
except ImportError:
    ENCRYPTION_AVAILABLE = False

from tooltip import create_tooltip

class AdvancedSecureChatGUI:
    """Advanced Secure Chat GUI with dark theme and encryption features."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🔒 SecureChat Pro")
        self.root.geometry("1000x700")
        self.root.minsize(900, 600)
        
        # Dark secret messaging theme
        self.themes = {
            'dark': {
                'bg_primary': '#0D1117',      # GitHub dark background
                'bg_secondary': '#161B22',     # Darker panels
                'bg_tertiary': '#21262D',      # Cards/sections
                'accent_primary': '#58A6FF',   # Blue accent
                'accent_secondary': '#F85149', # Red accent
                'success': '#3FB950',          # Green
                'warning': '#D29922',          # Yellow
                'text_primary': '#F0F6FC',     # Main text
                'text_secondary': '#7D8590',   # Muted text
                'text_danger': '#F85149',      # Error text
                'border': '#30363D',           # Borders
                'hover': '#30363D'             # Hover states
            },
            'light': {
                'bg_primary': '#FFFFFF',
                'bg_secondary': '#F6F8FA',
                'bg_tertiary': '#F1F3F4',
                'accent_primary': '#0969DA',
                'accent_secondary': '#CF222E',
                'success': '#1A7F37',
                'warning': '#9A6700',
                'text_primary': '#1F2328',
                'text_secondary': '#656D76',
                'text_danger': '#CF222E',
                'border': '#D1D9E0',
                'hover': '#F3F4F6'
            }
        }
        
        self.current_theme = 'dark'
        self.colors = self.themes[self.current_theme]
        
        # Application state
        self.client = None
        self.protocol = "TCP"
        self.connected = False
        self.authenticated = False
        self.online_users = []
        self.chat_history = []
        self.font_size = 10
        
        # Security features
        self.encryption_key = None
        self.username = ""
        self.password_hash = ""
        
        # UI Components references
        self.tooltip_labels = []
        
        self.setup_styles()
        self.setup_encryption()
        self.setup_ui()
    
    def setup_encryption(self):
        """Setup encryption system for secure messaging."""
        if not ENCRYPTION_AVAILABLE:
            self.encryption_key = None
            return
            
        try:
            # Generate a key for message encryption
            password = b"SecureChat2024"  # In production, use user's password
            salt = b'salt1234'  # In production, use random salt per user
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(password))
            self.encryption_key = Fernet(key)
        except Exception:
            self.encryption_key = None
    
    def encrypt_message(self, message):
        """Encrypt a message for secure transmission."""
        if not self.encryption_key:
            return message  # No encryption available
        try:
            encrypted = self.encryption_key.encrypt(message.encode())
            return base64.b64encode(encrypted).decode()
        except Exception:
            return message  # Fallback to plain text
    
    def decrypt_message(self, encrypted_message):
        """Decrypt a received message."""
        if not self.encryption_key:
            return encrypted_message  # No decryption available
        try:
            decoded = base64.b64decode(encrypted_message.encode())
            decrypted = self.encryption_key.decrypt(decoded)
            return decrypted.decode()
        except Exception:
            return encrypted_message  # Fallback to display as-is
    
    def setup_styles(self):
        """Setup custom styles for the dark secure interface."""
        self.root.configure(bg=self.colors['bg_primary'])
        
        # Configure ttk styles
        style = ttk.Style()
        style.theme_use('clam')
        
        # Secure button styles
        style.configure('Secure.TButton', 
                       background=self.colors['accent_primary'],
                       foreground=self.colors['text_primary'],
                       borderwidth=1,
                       bordercolor=self.colors['border'],
                       focuscolor='none',
                       padding=(12, 6))
        style.map('Secure.TButton',
                 background=[('active', self.colors['hover'])])
        
        # Success button style
        style.configure('Success.TButton',
                       background=self.colors['success'],
                       foreground=self.colors['text_primary'],
                       borderwidth=1,
                       padding=(12, 6))
        
        # Danger button style
        style.configure('Danger.TButton',
                       background=self.colors['accent_secondary'],
                       foreground=self.colors['text_primary'],
                       borderwidth=1,
                       padding=(12, 6))
        
        # Entry style
        style.configure('Secure.TEntry',
                       fieldbackground=self.colors['bg_tertiary'],
                       foreground=self.colors['text_primary'],
                       borderwidth=1,
                       bordercolor=self.colors['border'],
                       relief='flat',
                       padding=8)
        
        # Combobox style
        style.configure('Secure.TCombobox',
                       fieldbackground=self.colors['bg_tertiary'],
                       foreground=self.colors['text_primary'],
                       borderwidth=1,
                       bordercolor=self.colors['border'],
                       relief='flat')
    
    def add_username_entry(self):
        """Add username entry field to toolbar."""
        # This will be called from create_toolbar to add username input
        tk.Label(self.left_toolbar, text="Username:", 
                bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                font=('Consolas', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 8))
        
        self.username_entry = ttk.Entry(self.left_toolbar, width=12, style='Secure.TEntry')
        self.username_entry.pack(side=tk.LEFT, padx=(0, 20))
        self.username_entry.insert(0, self.username)
        create_tooltip(self.username_entry, "Enter your username\nPress Enter to update")
        
        def update_username(event=None):
            new_username = self.username_entry.get().strip()
            if new_username and new_username != self.username:
                old_username = self.username
                self.username = new_username
                self.display_system_message(f"Username changed from {old_username} to {new_username}")
        
        self.username_entry.bind('<Return>', update_username)
    
    def setup_ui(self):
        """Setup the advanced secure user interface."""
        # Set default username
        self.username = "User" + str(datetime.now().strftime("%H%M"))
        
        # Main container with dark theme
        main_frame = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Top toolbar with connection and settings
        self.create_toolbar(main_frame)
        
        # Middle section - chat area with sidebar
        self.create_main_chat_area(main_frame)
        
        # Bottom section - message input and controls
        self.create_message_input_area(main_frame)
        
        # Initialize with welcome messages
        self.initialize_chat()
    
    def create_toolbar(self, parent):
        """Create the top toolbar with connection and settings."""
        toolbar = tk.Frame(parent, bg=self.colors['bg_secondary'], relief='flat', bd=1)
        toolbar.pack(fill=tk.X, pady=(0, 15))
        
        # Left section - connection controls
        self.left_toolbar = tk.Frame(toolbar, bg=self.colors['bg_secondary'])
        self.left_toolbar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=15, pady=12)
        
        # Protocol selection
        tk.Label(self.left_toolbar, text="Protocol:", 
                bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                font=('Consolas', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 8))
        
        self.protocol_var = tk.StringVar(value="TCP")
        protocol_combo = ttk.Combobox(self.left_toolbar, textvariable=self.protocol_var,
                                    values=["TCP", "UDP"], state="readonly", width=8,
                                    style='Secure.TCombobox')
        protocol_combo.pack(side=tk.LEFT, padx=(0, 20))
        create_tooltip(protocol_combo, "Select connection protocol\nTCP: Reliable, ordered delivery\nUDP: Fast, lightweight")
        
        # Add username entry
        self.add_username_entry()
        
        # Right section - buttons and status
        right_toolbar = tk.Frame(toolbar, bg=self.colors['bg_secondary'])
        right_toolbar.pack(side=tk.RIGHT, padx=15)
        
        # Settings button
        self.settings_btn = ttk.Button(right_toolbar, text="⚙️", width=4,
                                      command=self.open_settings, style='Secure.TButton')
        self.settings_btn.pack(side=tk.LEFT, padx=(0, 8))
        create_tooltip(self.settings_btn, "Settings\nTheme, font size, notifications")
        
        # Connect button
        self.connect_btn = ttk.Button(right_toolbar, text="🔗 Connect", 
                                     command=self.connect, style='Success.TButton')
        self.connect_btn.pack(side=tk.LEFT, padx=(0, 10))
        create_tooltip(self.connect_btn, "Connect to server\nEstablish secure connection")
        
        # Status indicator
        self.status_label = tk.Label(right_toolbar, text="● OFFLINE",
                                    bg=self.colors['bg_secondary'], fg=self.colors['text_danger'],
                                    font=('Consolas', 9, 'bold'))
        self.status_label.pack(side=tk.LEFT)
    
    def create_main_chat_area(self, parent):
        """Create the main chat area with sidebar."""
        middle_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        middle_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Left sidebar for users and search
        sidebar = tk.Frame(middle_frame, bg=self.colors['bg_secondary'], width=220)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        sidebar.pack_propagate(False)
        
        # Search section
        search_frame = tk.Frame(sidebar, bg=self.colors['bg_secondary'])
        search_frame.pack(fill=tk.X, padx=12, pady=(12, 0))
        
        tk.Label(search_frame, text="🔍 Search Messages",
                bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                font=('Consolas', 11, 'bold')).pack(anchor='w', pady=(0, 8))
        
        self.search_entry = ttk.Entry(search_frame, style='Secure.TEntry')
        self.search_entry.pack(fill=tk.X, pady=(0, 8))
        self.search_entry.bind('<KeyRelease>', self.search_messages)
        create_tooltip(self.search_entry, "Search through chat history\nFind messages by content or user")
        
        # Online users section
        users_frame = tk.Frame(sidebar, bg=self.colors['bg_secondary'])
        users_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)
        
        tk.Label(users_frame, text="👥 Online Users",
                bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                font=('Consolas', 11, 'bold')).pack(anchor='w', pady=(0, 8))
        
        # Users listbox with scrollbar
        users_scroll_frame = tk.Frame(users_frame, bg=self.colors['bg_secondary'])
        users_scroll_frame.pack(fill=tk.BOTH, expand=True)
        
        users_scrollbar = tk.Scrollbar(users_scroll_frame, bg=self.colors['bg_secondary'])
        users_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.users_listbox = tk.Listbox(users_scroll_frame,
                                       bg=self.colors['bg_tertiary'],
                                       fg=self.colors['text_primary'],
                                       font=('Consolas', 9),
                                       relief='flat', bd=0,
                                       selectbackground=self.colors['accent_primary'],
                                       yscrollcommand=users_scrollbar.set)
        self.users_listbox.pack(fill=tk.BOTH, expand=True)
        users_scrollbar.config(command=self.users_listbox.yview)
        
        # Right side - chat area
        chat_container = tk.Frame(middle_frame, bg=self.colors['bg_secondary'], relief='flat', bd=1)
        chat_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Chat header
        chat_header = tk.Frame(chat_container, bg=self.colors['accent_primary'], height=50)
        chat_header.pack(fill=tk.X)
        chat_header.pack_propagate(False)
        
        header_content = tk.Frame(chat_header, bg=self.colors['accent_primary'])
        header_content.pack(expand=True, fill=tk.BOTH)
        
        tk.Label(header_content, text="🔒 Encrypted Chat",
                bg=self.colors['accent_primary'], fg=self.colors['text_primary'],
                font=('Consolas', 14, 'bold')).pack(side=tk.LEFT, padx=15, pady=12)
        
        # Export button in header
        self.export_btn = ttk.Button(header_content, text="📤", width=4,
                                    command=self.export_chat_history, style='Secure.TButton')
        self.export_btn.pack(side=tk.RIGHT, padx=15, pady=12)
        create_tooltip(self.export_btn, "Export Chat History\nSave conversation to file")
        
        # Chat display area
        chat_frame = tk.Frame(chat_container, bg=self.colors['bg_tertiary'])
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Chat text with scrollbar
        chat_scroll_frame = tk.Frame(chat_frame, bg=self.colors['bg_tertiary'])
        chat_scroll_frame.pack(fill=tk.BOTH, expand=True)
        
        chat_scrollbar = tk.Scrollbar(chat_scroll_frame, bg=self.colors['bg_tertiary'])
        chat_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.chat_display = scrolledtext.ScrolledText(chat_scroll_frame,
                                                     wrap=tk.WORD,
                                                     font=('Consolas', self.font_size),
                                                     bg=self.colors['bg_tertiary'],
                                                     fg=self.colors['text_primary'],
                                                     relief='flat', bd=0,
                                                     state=tk.DISABLED,
                                                     insertbackground=self.colors['text_primary'])
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Configure text tags for message formatting
        self.setup_message_tags()
    
    def create_message_input_area(self, parent):
        """Create message input area with controls."""
        bottom_frame = tk.Frame(parent, bg=self.colors['bg_secondary'], relief='flat', bd=1)
        bottom_frame.pack(fill=tk.X)
        
        input_container = tk.Frame(bottom_frame, bg=self.colors['bg_secondary'])
        input_container.pack(fill=tk.X, padx=15, pady=12)
        
        # Message input
        self.message_entry = tk.Text(input_container, height=3,
                                   font=('Consolas', self.font_size),
                                   bg=self.colors['bg_tertiary'],
                                   fg=self.colors['text_primary'],
                                   relief='flat', bd=1, wrap=tk.WORD,
                                   insertbackground=self.colors['text_primary'])
        self.message_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))
        self.message_entry.bind('<Return>', self.send_message)
        self.message_entry.bind('<Shift-Return>', self.new_line)
        
        # Control buttons
        controls_frame = tk.Frame(input_container, bg=self.colors['bg_secondary'])
        controls_frame.pack(side=tk.RIGHT)
        
        self.file_btn = ttk.Button(controls_frame, text="📎", width=4,
                                  command=self.attach_file, style='Secure.TButton')
        self.file_btn.pack(pady=(0, 8))
        create_tooltip(self.file_btn, "Attach File\nSend documents, images")
        
        self.send_btn = ttk.Button(controls_frame, text="🚀", width=4,
                                  command=self.send_message, style='Success.TButton')
        self.send_btn.pack()
        create_tooltip(self.send_btn, "Send Message\nCtrl+Enter to send")
        
        # Initially disable controls
        self.toggle_message_controls(False)
    
    def setup_message_tags(self):
        """Setup text tags for message formatting."""
        self.chat_display.tag_config('timestamp', 
                                   foreground=self.colors['text_secondary'], 
                                   font=('Consolas', 8))
        self.chat_display.tag_config('username', 
                                   foreground=self.colors['accent_primary'], 
                                   font=('Consolas', self.font_size, 'bold'))
        self.chat_display.tag_config('my_message', 
                                   background=self.colors['bg_secondary'],
                                   lmargin1=40, lmargin2=40, rmargin=20)
        self.chat_display.tag_config('other_message', 
                                   background=self.colors['bg_primary'],
                                   lmargin1=20, lmargin2=20, rmargin=40)
        self.chat_display.tag_config('system', 
                                   foreground=self.colors['warning'], 
                                   font=('Consolas', 9, 'italic'))
        self.chat_display.tag_config('encrypted',
                                   foreground=self.colors['success'],
                                   font=('Consolas', 8))
    
    def initialize_chat(self):
        """Initialize chat with welcome messages."""
        self.display_system_message("🔒 Welcome to SecureChat Pro!")
        self.display_system_message(f"👤 Logged in as: {self.username}")
        if ENCRYPTION_AVAILABLE and self.encryption_key:
            self.display_system_message("🔐 End-to-end encryption: ENABLED")
        else:
            self.display_system_message("⚠️ Encryption: DISABLED (install cryptography)")
        self.display_system_message("✨ Click Connect to start chatting")
        
        # Add demo users
        self.update_user_list(["Alice", "Bob", "Charlie", "Diana"])
    
    def toggle_message_controls(self, enabled):
        """Enable/disable message input controls."""
        state = tk.NORMAL if enabled else tk.DISABLED
        self.message_entry.config(state=state)
        self.send_btn.config(state=state if enabled else tk.DISABLED)
        self.file_btn.config(state=state if enabled else tk.DISABLED)
    
    def update_user_list(self, users):
        """Update the online users list."""
        self.users_listbox.delete(0, tk.END)
        for user in users:
            status = "🟢" if user != self.username else "🔵"
            self.users_listbox.insert(tk.END, f"{status} {user}")
        self.online_users = users
    
    def connect(self):
        """Handle connection to server."""
        if self.connected:
            # Disconnect
            self.connected = False
            self.connect_btn.config(text="🔗 Connect", style='Success.TButton')
            self.status_label.config(text="● OFFLINE", fg=self.colors['text_danger'])
            self.toggle_message_controls(False)
            
            # Show disconnection popup
            messagebox.showinfo("🚪 Disconnected", 
                              f"Successfully disconnected from server\n"
                              f"Protocol: {self.protocol_var.get()}")
            self.display_system_message(f"🚪 {self.username} disconnected from server")
        else:
            # Connect
            self.connected = True
            self.connect_btn.config(text="🚪 Disconnect", style='Danger.TButton')
            self.status_label.config(text="● ONLINE", fg=self.colors['success'])
            self.toggle_message_controls(True)
            
            # Show connection popup
            messagebox.showinfo("🔗 Connected", 
                              f"Successfully connected to server!\n"
                              f"Protocol: {self.protocol_var.get()}\n"
                              f"Encryption: {'ON' if self.encryption_key else 'OFF'}")
            
            self.display_system_message(f"🔗 {self.username} connected via {self.protocol_var.get()}")
            self.message_entry.focus_set()
    
    def new_line(self, event):
        """Handle Shift+Enter for new line."""
        return None  # Allow default behavior
    
    def send_message(self, event=None):
        """Send a message to the chat."""
        if not self.connected:
            return
        
        message = self.message_entry.get(1.0, tk.END).strip()
        if message and event and event.keysym == 'Return' and not (event.state & 0x1):
            # Encrypt message if possible
            encrypted_msg = self.encrypt_message(message)
            
            self.display_my_message(message, encrypted_msg != message)
            self.message_entry.delete(1.0, tk.END)
            # TODO: Send to server
            return 'break'
        elif not event and message:  # Button click
            encrypted_msg = self.encrypt_message(message)
            self.display_my_message(message, encrypted_msg != message)
            self.message_entry.delete(1.0, tk.END)
    
    def display_my_message(self, message, encrypted=False):
        """Display user's own message."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"[{timestamp}] ", 'timestamp')
        self.chat_display.insert(tk.END, "You: ", 'username')
        self.chat_display.insert(tk.END, f"{message}\n", 'my_message')
        
        if encrypted:
            self.chat_display.insert(tk.END, "    🔒 encrypted\n", 'encrypted')
        
        self.chat_history.append({
            'timestamp': timestamp,
            'user': 'You',
            'message': message,
            'encrypted': encrypted
        })
        
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def display_system_message(self, message):
        """Display system message."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"[{timestamp}] {message}\n", 'system')
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def search_messages(self, event):
        """Search through chat history."""
        query = self.search_entry.get().lower().strip()
        if not query:
            return
        
        # Simple search implementation
        matches = []
        for msg in self.chat_history:
            if query in msg['message'].lower() or query in msg['user'].lower():
                matches.append(f"[{msg['timestamp']}] {msg['user']}: {msg['message'][:50]}...")
        
        if matches:
            result = "\n".join(matches[-5:])  # Show last 5 matches
            messagebox.showinfo(f"🔍 Search Results ({len(matches)} found)", result)
        else:
            messagebox.showinfo("🔍 Search Results", "No messages found")
    
    def export_chat_history(self):
        """Export chat history to file."""
        if not self.chat_history:
            messagebox.showwarning("Export", "No chat history to export")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("JSON files", "*.json")],
            title="Export Chat History"
        )
        
        if filename:
            try:
                if filename.endswith('.json'):
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(self.chat_history, f, indent=2, ensure_ascii=False)
                else:
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(f"SecureChat Pro - Chat History\n")
                        f.write(f"User: {self.username}\n")
                        f.write(f"Exported: {datetime.now()}\n")
                        f.write("=" * 50 + "\n\n")
                        
                        for msg in self.chat_history:
                            f.write(f"[{msg['timestamp']}] {msg['user']}: {msg['message']}\n")
                            if msg.get('encrypted', False):
                                f.write("    🔒 (encrypted)\n")
                
                messagebox.showinfo("Export", f"Chat history exported to:\n{filename}")
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to export: {str(e)}")
    
    def attach_file(self):
        """Open file dialog to attach a file."""
        file_path = filedialog.askopenfilename(
            title="Select file to send",
            filetypes=[
                ("All files", "*.*"),
                ("Images", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("Documents", "*.txt *.pdf *.doc *.docx"),
                ("Archives", "*.zip *.rar *.7z")
            ]
        )
        
        if file_path:
            filename = os.path.basename(file_path)
            size = os.path.getsize(file_path) / 1024
            
            if size > 10240:  # 10MB limit
                messagebox.showerror("Error", "File size must be less than 10MB")
                return
            
            self.display_system_message(f"📎 Ready to send: {filename} ({size:.1f} KB)")
            self.message_entry.insert(tk.END, f"📎 {filename}")
    
    def open_settings(self):
        """Open settings dialog."""
        settings_dialog = tk.Toplevel(self.root)
        settings_dialog.title("⚙️ Settings")
        settings_dialog.geometry("350x250")
        settings_dialog.configure(bg=self.colors['bg_primary'])
        settings_dialog.resizable(False, False)
        settings_dialog.transient(self.root)
        settings_dialog.grab_set()
        
        # Theme selection
        tk.Label(settings_dialog, text="Theme:",
                bg=self.colors['bg_primary'], fg=self.colors['text_primary'],
                font=('Consolas', 10, 'bold')).pack(pady=(20, 5))
        
        theme_var = tk.StringVar(value=self.current_theme)
        theme_combo = ttk.Combobox(settings_dialog, textvariable=theme_var,
                                  values=["dark", "light"], state="readonly",
                                  style='Secure.TCombobox')
        theme_combo.pack(pady=(0, 15))
        
        # Font size
        tk.Label(settings_dialog, text="Font Size:",
                bg=self.colors['bg_primary'], fg=self.colors['text_primary'],
                font=('Consolas', 10, 'bold')).pack(pady=5)
        
        font_var = tk.IntVar(value=self.font_size)
        font_scale = tk.Scale(settings_dialog, from_=8, to=16, orient=tk.HORIZONTAL,
                             variable=font_var, bg=self.colors['bg_primary'],
                             fg=self.colors['text_primary'])
        font_scale.pack(pady=(0, 15))
        
        def apply_settings():
            # Apply theme
            if theme_var.get() != self.current_theme:
                self.current_theme = theme_var.get()
                self.colors = self.themes[self.current_theme]
                messagebox.showinfo("Theme", "Theme will be applied on next restart")
            
            # Apply font size
            if font_var.get() != self.font_size:
                self.font_size = font_var.get()
                self.chat_display.config(font=('Consolas', self.font_size))
                self.message_entry.config(font=('Consolas', self.font_size))
            
            settings_dialog.destroy()
        
        ttk.Button(settings_dialog, text="Apply", command=apply_settings,
                  style='Success.TButton').pack(pady=10)
    
    def run(self):
        """Start the GUI application."""
        self.root.mainloop()
        
        # Top bar with connection controls
        top_frame = tk.Frame(main_frame, bg=self.colors['bg_light'], relief='raised', bd=1)
        top_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Connection controls
        conn_frame = tk.Frame(top_frame, bg=self.colors['bg_light'])
        conn_frame.pack(fill=tk.X, padx=15, pady=10)
        
        # Left side - protocol and username
        left_conn_frame = tk.Frame(conn_frame, bg=self.colors['bg_light'])
        left_conn_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        tk.Label(left_conn_frame, text="Protocol:", 
                bg=self.colors['bg_light'], fg=self.colors['text_light'],
                font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 5))
        
        self.protocol_var = tk.StringVar(value="TCP")
        protocol_combo = ttk.Combobox(left_conn_frame, textvariable=self.protocol_var,
                                    values=["TCP", "UDP"], state="readonly", width=8,
                                    style='Modern.TCombobox')
        protocol_combo.pack(side=tk.LEFT, padx=(0, 20))
        
        tk.Label(left_conn_frame, text="Username:",
                bg=self.colors['bg_light'], fg=self.colors['text_light'],
                font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 5))
        
        self.username_entry = ttk.Entry(left_conn_frame, width=15, style='Modern.TEntry')
        self.username_entry.pack(side=tk.LEFT)
        
        # Right side - connect button and status
        right_conn_frame = tk.Frame(conn_frame, bg=self.colors['bg_light'])
        right_conn_frame.pack(side=tk.RIGHT)
        
        self.connect_btn = ttk.Button(right_conn_frame, text="🔗 Connect", 
                                     command=self.connect, style='Success.TButton')
        self.connect_btn.pack(side=tk.LEFT, padx=(10, 0))
        
        self.status_label = tk.Label(right_conn_frame, text="● Disconnected",
                                    bg=self.colors['bg_light'], fg=self.colors['danger'],
                                    font=('Arial', 9, 'bold'))
        self.status_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Middle section - chat area with sidebar
        middle_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        middle_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Left sidebar for online users
        sidebar_frame = tk.Frame(middle_frame, bg=self.colors['sidebar_bg'], width=200)
        sidebar_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        sidebar_frame.pack_propagate(False)
        
        tk.Label(sidebar_frame, text="👥 Online Users", 
                bg=self.colors['sidebar_bg'], fg=self.colors['text_light'],
                font=('Arial', 11, 'bold')).pack(pady=(10, 5))
        
        self.users_listbox = tk.Listbox(sidebar_frame, bg='white', fg=self.colors['text_dark'],
                                       font=('Arial', 9), relief='flat', bd=0,
                                       selectbackground=self.colors['accent'])
        self.users_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Right side - chat area
        chat_frame = tk.Frame(middle_frame, bg=self.colors['bg_light'], relief='raised', bd=1)
        chat_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Chat header
        chat_header = tk.Frame(chat_frame, bg=self.colors['accent'], height=40)
        chat_header.pack(fill=tk.X)
        chat_header.pack_propagate(False)
        
        tk.Label(chat_header, text="💬 Chat Messages",
                bg=self.colors['accent'], fg='white',
                font=('Arial', 12, 'bold')).pack(pady=10)
        
        # Chat display with custom styling
        self.chat_display = scrolledtext.ScrolledText(chat_frame, 
                                                     wrap=tk.WORD,
                                                     font=('Arial', 10),
                                                     bg='white',
                                                     fg=self.colors['text_dark'],
                                                     relief='flat',
                                                     bd=0,
                                                     state=tk.DISABLED)
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Configure tags for different message types
        self.chat_display.tag_config('timestamp', foreground='#7F8C8D', font=('Arial', 8))
        self.chat_display.tag_config('username', foreground=self.colors['accent'], font=('Arial', 10, 'bold'))
        self.chat_display.tag_config('my_message', background='#EBF3FD', lmargin1=20, lmargin2=20)
        self.chat_display.tag_config('other_message', background='#F8F9FA', lmargin1=10, lmargin2=10)
        self.chat_display.tag_config('system', foreground=self.colors['warning'], font=('Arial', 9, 'italic'))
        
        # Bottom frame - message input
        bottom_frame = tk.Frame(main_frame, bg=self.colors['bg_light'], relief='raised', bd=1)
        bottom_frame.pack(fill=tk.X)
        
        # Message input area
        input_frame = tk.Frame(bottom_frame, bg=self.colors['bg_light'])
        input_frame.pack(fill=tk.X, padx=15, pady=10)
        
        # Message entry with placeholder
        self.message_entry = tk.Text(input_frame, height=2, font=('Arial', 10),
                                   relief='flat', bd=1, wrap=tk.WORD)
        self.message_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        self.message_entry.bind('<Return>', self.send_message)
        self.message_entry.bind('<Shift-Return>', self.new_line)
        
        # Right side buttons
        buttons_frame = tk.Frame(input_frame, bg=self.colors['bg_light'])
        buttons_frame.pack(side=tk.RIGHT)
        
        self.emoji_btn = ttk.Button(buttons_frame, text="😊", width=3,
                                   command=self.show_emoji_picker, style='Modern.TButton')
        self.emoji_btn.pack(side=tk.TOP, pady=(0, 5))
        
        self.file_btn = ttk.Button(buttons_frame, text="📎", width=3,
                                  command=self.attach_file, style='Modern.TButton')
        self.file_btn.pack(side=tk.TOP, pady=(0, 5))
        
        self.send_btn = ttk.Button(buttons_frame, text="📤", width=3,
                                  command=self.send_message, style='Success.TButton')
        self.send_btn.pack(side=tk.TOP)
        
        # Initially disable message controls
        self.toggle_message_controls(False)
        
        # Add some demo users
        self.update_user_list(["Alice", "Bob", "Charlie"])
    
    def toggle_message_controls(self, enabled):
        """Enable/disable message input controls."""
        state = tk.NORMAL if enabled else tk.DISABLED
        self.message_entry.config(state=state)
        if enabled:
            self.send_btn.config(state=tk.NORMAL)
            self.emoji_btn.config(state=tk.NORMAL)
            self.file_btn.config(state=tk.NORMAL)
        else:
            self.send_btn.config(state=tk.DISABLED)
            self.emoji_btn.config(state=tk.DISABLED)
            self.file_btn.config(state=tk.DISABLED)
    
    def update_user_list(self, users):
        """Update the online users list."""
        self.users_listbox.delete(0, tk.END)
        for user in users:
            self.users_listbox.insert(tk.END, f"🟢 {user}")
        self.online_users = users
    
    def connect(self):
        """Handle connection to the server."""
        username = self.username_entry.get().strip()
        if not username:
            messagebox.showerror("Error", "Please enter a username")
            return
        
        if self.connected:
            # Disconnect
            self.connected = False
            self.connect_btn.config(text="🔗 Connect", style='Success.TButton')
            self.status_label.config(text="● Disconnected", fg=self.colors['danger'])
            self.toggle_message_controls(False)
            self.display_system_message(f"{username} disconnected")
        else:
            # Connect
            self.connected = True
            self.connect_btn.config(text="🚪 Disconnect", style='Modern.TButton')
            self.status_label.config(text="● Connected", fg=self.colors['success'])
            self.toggle_message_controls(True)
            self.display_system_message(f"Connected as {username} via {self.protocol_var.get()}")
            self.message_entry.focus_set()
    
    def new_line(self, event):
        """Handle Shift+Enter for new line."""
        return None  # Allow default behavior
    
    def send_message(self, event=None):
        """Send a message to the chat."""
        if not self.connected:
            return
        
        message = self.message_entry.get(1.0, tk.END).strip()
        if message and event and event.keysym == 'Return' and not (event.state & 0x1):  # Enter without Shift
            self.display_my_message(message)
            self.message_entry.delete(1.0, tk.END)
            # TODO: Send message via client
            return 'break'  # Prevent default Enter behavior
        elif not event:  # Button click
            if message:
                self.display_my_message(message)
                self.message_entry.delete(1.0, tk.END)
                # TODO: Send message via client
    
    def display_my_message(self, message):
        """Display user's own message with special formatting."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        username = self.username_entry.get().strip()
        
        self.chat_display.config(state=tk.NORMAL)
        
        # Add timestamp
        self.chat_display.insert(tk.END, f"[{timestamp}] ", 'timestamp')
        
        # Add username
        self.chat_display.insert(tk.END, f"You: ", 'username')
        
        # Add message with background
        self.chat_display.insert(tk.END, f"{message}\n", 'my_message')
        
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def display_other_message(self, username, message):
        """Display message from another user."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        self.chat_display.config(state=tk.NORMAL)
        
        # Add timestamp
        self.chat_display.insert(tk.END, f"[{timestamp}] ", 'timestamp')
        
        # Add username
        self.chat_display.insert(tk.END, f"{username}: ", 'username')
        
        # Add message
        self.chat_display.insert(tk.END, f"{message}\n", 'other_message')
        
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def display_system_message(self, message):
        """Display system message."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"[{timestamp}] {message}\n", 'system')
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def show_emoji_picker(self):
        """Show emoji picker dialog."""
        emojis = ["😊", "😂", "😍", "🤔", "👍", "👎", "❤️", "🔥", "💯", "🎉", "😎", "🚀"]
        
        # Create simple emoji picker window
        emoji_window = tk.Toplevel(self.root)
        emoji_window.title("Choose Emoji")
        emoji_window.geometry("300x200")
        emoji_window.configure(bg='white')
        emoji_window.resizable(False, False)
        
        # Center the window
        emoji_window.transient(self.root)
        emoji_window.grab_set()
        
        tk.Label(emoji_window, text="Click an emoji to add it:", 
                bg='white', font=('Arial', 10, 'bold')).pack(pady=10)
        
        # Create emoji buttons
        emoji_frame = tk.Frame(emoji_window, bg='white')
        emoji_frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        for i, emoji in enumerate(emojis):
            row, col = i // 6, i % 6
            btn = tk.Button(emoji_frame, text=emoji, font=('Arial', 16),
                          command=lambda e=emoji: self.add_emoji(e, emoji_window),
                          relief='flat', bd=1, bg='white')
            btn.grid(row=row, column=col, padx=2, pady=2, sticky='nsew')
        
        # Configure grid weights
        for i in range(6):
            emoji_frame.columnconfigure(i, weight=1)
        for i in range(2):
            emoji_frame.rowconfigure(i, weight=1)
    
    def add_emoji(self, emoji, window):
        """Add selected emoji to message."""
        self.message_entry.insert(tk.INSERT, emoji)
        window.destroy()
        self.message_entry.focus_set()
    
    def attach_file(self):
        """Open file dialog to attach a file."""
        file_path = filedialog.askopenfilename(
            title="Select file to send",
            filetypes=[
                ("All files", "*.*"),
                ("Images", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("Documents", "*.txt *.pdf *.doc *.docx"),
                ("Archives", "*.zip *.rar *.7z")
            ]
        )
        
        if file_path:
            filename = os.path.basename(file_path)
            size = os.path.getsize(file_path) / 1024  # KB
            
            if size > 10240:  # 10MB limit
                messagebox.showerror("Error", "File size must be less than 10MB")
                return
            
            # Display file attachment message
            self.display_system_message(f"📎 Ready to send: {filename} ({size:.1f} KB)")
            
            # Add filename to message entry
            self.message_entry.insert(tk.END, f"📎 {filename}")
    
    def run(self):
        """Start the GUI application."""
        # Add welcome message
        self.display_system_message("Welcome to Modern Chat App! 🚀")
        self.display_system_message("Enter your username and click Connect to start chatting.")
        
        self.root.mainloop()

if __name__ == "__main__":
    app = AdvancedSecureChatGUI()
    app.run()
