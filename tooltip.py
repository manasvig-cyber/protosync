# tooltip.py - Tooltip System
"""
Tooltip system for displaying helpful text when hovering over UI elements.
"""

import tkinter as tk

class ToolTip:
    """
    Create a tooltip for a given widget.
    """
    def __init__(self, widget, text='Widget info', delay=500, wraplength=180):
        self.widget = widget
        self.text = text
        self.widget.bind("<Enter>", self.on_enter)
        self.widget.bind("<Leave>", self.on_leave)
        self.widget.bind("<ButtonPress>", self.on_leave)
        self.delay = delay
        self.wraplength = wraplength
        self.tipwindow = None
        self.id = None
    
    def on_enter(self, event=None):
        self.schedule()
    
    def on_leave(self, event=None):
        self.unschedule()
        self.hidetip()
    
    def schedule(self):
        self.unschedule()
        self.id = self.widget.after(self.delay, self.showtip)
    
    def unschedule(self):
        id = self.id
        self.id = None
        if id:
            self.widget.after_cancel(id)
    
    def showtip(self, event=None):
        x, y, cx, cy = self.widget.bbox("insert") if hasattr(self.widget, 'bbox') else (0, 0, 0, 0)
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        
        # Create tooltip window
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry("+%d+%d" % (x, y))
        
        label = tk.Label(tw, text=self.text, justify=tk.LEFT,
                      background="#1C1C1C", foreground="#FFFFFF",
                      relief=tk.SOLID, borderwidth=1, font=("Arial", "9", "normal"),
                      wraplength=self.wraplength)
        label.pack(ipadx=5, ipady=3)
    
    def hidetip(self):
        tw = self.tipwindow
        self.tipwindow = None
        if tw:
            tw.destroy()

def create_tooltip(widget, text):
    """Helper function to create tooltips easily."""
    return ToolTip(widget, text)