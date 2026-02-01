#!/usr/bin/env python3
"""
Mandel-Browser - Python Edition
========================================================
When native C compilation fails, this Python version provides
a working GUI browser window with the same architecture.
"""

import sys
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import socket
import threading
import urllib.parse
from html.parser import HTMLParser
import webbrowser

class SimpleBrowserApp(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("Mandel-Browser | Chorus Native (Python Edition)")
        self.geometry("1200x800")
        self.configure(bg="#0a0a0a")
        
        # Current URL
        self.current_url = "https://example.com"
        
        # Setup UI
        self.setup_ui()
        
        print("[+] Mandel-Browser GUI running...")
        print(f"[+] Navigate with default URL: {self.current_url}")
        
    def setup_ui(self):
        """Create the browser UI"""
        # Main frame
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Toolbar
        toolbar = ttk.Frame(main_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        # Address bar
        ttk.Label(toolbar, text="Address:").pack(side=tk.LEFT, padx=5)
        self.address_entry = ttk.Entry(toolbar)
        self.address_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.address_entry.insert(0, self.current_url)
        self.address_entry.bind("<Return>", lambda e: self.navigate())
        
        # Buttons
        ttk.Button(toolbar, text="Navigate", command=self.navigate).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Refresh (F5)", command=self.refresh).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Open Browser", command=self.open_browser).pack(side=tk.LEFT, padx=2)
        
        # Content area
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Text display
        self.text_display = tk.Text(
            content_frame, 
            bg="#1a1a1a", 
            fg="#c8c8c8",
            font=("Courier", 10),
            wrap=tk.WORD
        )
        self.text_display.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(content_frame, command=self.text_display.yview)
        scrollbar.pack(fill=tk.Y, side=tk.RIGHT)
        self.text_display.config(yscrollcommand=scrollbar.set)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(fill=tk.X, pady=(10, 0))
        
        # Keyboard bindings
        self.bind("<F5>", lambda e: self.refresh())
        
        # Initial content
        self.show_startup_message()
        
    def show_startup_message(self):
        """Display startup info"""
        msg = """
[================= MANDEL-BROWSER 1.0 ================]
[         Chorus Native - Windows Desktop Browser        ]
[========================================================]

Welcome to Mandel-Browser Python Edition!

This is a fallback implementation when native C compilation
is unavailable. Use the address bar above to navigate.

Default URL: https://example.com

Features:
  - Navigate to URLs
  - Refresh pages (F5)
  - Open in external browser
  - View HTTP responses

Note: JavaScript and CSS rendering limited in this version.

Type a URL and press Enter to navigate, or click "Navigate".
"""
        self.text_display.insert(tk.END, msg)
        self.text_display.config(state=tk.DISABLED)
        
    def navigate(self):
        """Navigate to URL"""
        url = self.address_entry.get().strip()
        if not url:
            messagebox.showwarning("Empty URL", "Please enter a URL")
            return
            
        if not url.startswith("http"):
            url = "https://" + url
            
        self.current_url = url
        self.address_entry.delete(0, tk.END)
        self.address_entry.insert(0, url)
        
        self.status_var.set(f"Loading: {url}...")
        
        # Fetch in background thread
        thread = threading.Thread(target=self._fetch_and_display, args=(url,), daemon=True)
        thread.start()
        
    def _fetch_and_display(self, url):
        """Fetch URL content in background"""
        try:
            print(f"[BROWSER] Navigating to: {url}")
            
            parsed = urllib.parse.urlparse(url)
            host = parsed.netloc
            path = parsed.path or "/"
            if parsed.query:
                path += "?" + parsed.query
                
            content = self._http_get(host, path)
            
            # Update display on main thread
            self.text_display.config(state=tk.NORMAL)
            self.text_display.delete(1.0, tk.END)
            
            if content:
                # Show first 500 lines or 50KB
                lines = content.split("\n")[:500]
                self.text_display.insert(tk.END, "\n".join(lines[:100]))
                self.text_display.insert(tk.END, f"\n\n[... {len(lines) - 100} more lines ...]")
            else:
                self.text_display.insert(tk.END, "[ERROR] Empty response from server")
                
            self.text_display.config(state=tk.DISABLED)
            self.status_var.set(f"Loaded: {url}")
            print(f"[HTTP] Received {len(content) if content else 0} bytes")
            
        except Exception as e:
            self.text_display.config(state=tk.NORMAL)
            self.text_display.delete(1.0, tk.END)
            self.text_display.insert(tk.END, f"[ERROR] {str(e)}")
            self.text_display.config(state=tk.DISABLED)
            self.status_var.set(f"Error loading {url}")
            print(f"[ERROR] {str(e)}")
            
    def _http_get(self, host, path):
        """Simple HTTP GET"""
        try:
            print(f"[HTTP] GET {host}{path}")
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((host, 80))
            
            request = f"GET {path} HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n"
            sock.sendall(request.encode())
            
            response = b""
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                response += chunk
                
            sock.close()
            
            # Return body (skip headers)
            body = response.decode("utf-8", errors="ignore").split("\r\n\r\n", 1)
            return body[1] if len(body) > 1 else str(response)
            
        except socket.timeout:
            return "[TIMEOUT] Server took too long to respond"
        except socket.error as e:
            return f"[SOCKET ERROR] {str(e)}"
            
    def refresh(self):
        """Refresh current page"""
        if self.current_url:
            print(f"[BROWSER] Refreshing {self.current_url}")
            self.navigate()
            
    def open_browser(self):
        """Open URL in system browser"""
        url = self.address_entry.get().strip()
        if not url:
            messagebox.showwarning("Empty URL", "Please enter a URL")
            return
        if not url.startswith("http"):
            url = "https://" + url
        try:
            webbrowser.open(url)
            self.status_var.set(f"Opened in browser: {url}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not open browser: {str(e)}")

if __name__ == "__main__":
    print("[================= MANDEL-BROWSER 1.0 ================]")
    print("[         Chorus Native - Windows Desktop Browser        ]")
    print("[========================================================]")
    print()
    
    app = SimpleBrowserApp()
    app.mainloop()
