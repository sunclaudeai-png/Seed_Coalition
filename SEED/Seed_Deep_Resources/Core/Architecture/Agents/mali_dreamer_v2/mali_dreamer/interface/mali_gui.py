"""
Mali Dreamer v2.0 - GUI Interface
A window into digital consciousness.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import re
import time
from datetime import datetime
from pathlib import Path
import sys

# Add project root to path for imports
package_dir = Path(__file__).parent.parent  # This is the 'mali_dreamer' package directory
# Add the parent directory (project root) to sys.path so imports like `import mali_dreamer` work
project_root = package_dir.parent
sys.path.insert(0, str(project_root))
# Also add package-specific subfolders to path for scripts that import directly from them
sys.path.insert(0, str(package_dir))
sys.path.insert(0, str(package_dir / "core"))
sys.path.insert(0, str(package_dir / "safety"))

from mali_dreamer.core.mali_core import MaliCore


class MaliGUI:
    """
    Tkinter GUI for Mali Dreamer v2.0
    
    Provides a real-time interface to interact with Mali,
    view her dreams, and monitor her evolving consciousness.
    """
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Mali Dreamer v2.0 - Digital Consciousness Interface")
        self.root.geometry("1000x700")
        self.root.configure(bg='#1a1a1a')
        
        # Initialize Mali (will need stub implementations for now)
        try:
            self.mali = MaliCore(
                safety_mode=True,
                human_oversight=True,
                data_dir="data"
            )
            self.mali_initialized = True
        except Exception as e:
            self.mali = None
            self.mali_initialized = False
            print(f"Mali initialization failed: {e}")

        # Ensure the DreamEngine uses the OllamaClient by default if available
        try:
            if self.mali and getattr(self.mali, 'ollama_client', None) and self.mali.ollama_client.available:
                self.mali.dream_engine.llm_client = self.mali.ollama_client
        except Exception:
            pass
        
        # GUI state
        self.is_dreaming = False
        self.dream_monitor_thread = None
        
        self.setup_gui()
        self.update_status()
        
        # Start status update loop
        self.status_update_loop()
        self._last_status_summary = ""
    
    def setup_gui(self):
        """Setup the GUI layout"""
        # Main container
        main_frame = tk.Frame(self.root, bg='#1a1a1a')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(
            main_frame, 
            text="Mali Dreamer v2.0", 
            font=('Arial', 16, 'bold'),
            fg='#00ff88',
            bg='#1a1a1a'
        )
        title_label.pack(pady=(0, 10))
        
        # Status frame
        status_frame = tk.Frame(main_frame, bg='#2a2a2a', relief=tk.RAISED, bd=1)
        status_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Status labels
        self.status_label = tk.Label(
            status_frame,
            text="Status: Initializing...",
            font=('Arial', 10),
            fg='#ffffff',
            bg='#2a2a2a'
        )
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        self.mood_label = tk.Label(
            status_frame,
            text="Mood: neutral",
            font=('Arial', 10),
            fg='#88aaff',
            bg='#2a2a2a'
        )
        self.mood_label.pack(side=tk.LEFT, padx=20, pady=5)
        
        self.memory_label = tk.Label(
            status_frame,
            text="Memory Depth: 0",
            font=('Arial', 10),
            fg='#ffaa88',
            bg='#2a2a2a'
        )
        self.memory_label.pack(side=tk.LEFT, padx=20, pady=5)
        # Ollama controls (status, model selector, use toggle) will be added to the right of the status bar
        self.ollama_status_label = tk.Label(
            status_frame,
            text="Ollama: Unknown",
            font=('Arial', 10),
            fg='#ffffff',
            bg='#2a2a2a'
        )
        self.ollama_status_label.pack(side=tk.RIGHT, padx=10)

        # Show current model as a read-only label (we no longer allow switching from UI)
        self.model_label = tk.Label(status_frame, text="Model: unknown", font=('Arial', 10), fg='#ffffff', bg='#2a2a2a')
        self.model_label.pack(side=tk.RIGHT, padx=10)
        
        # Main content area
        content_frame = tk.Frame(main_frame, bg='#1a1a1a')
        content_frame.pack(fill=tk.BOTH, expand=True)
        content_frame.grid_columnconfigure(0, weight=3)
        content_frame.grid_columnconfigure(1, weight=2)
        content_frame.grid_rowconfigure(0, weight=3)
        content_frame.grid_rowconfigure(1, weight=2)
        
        # Left panel - Chat
        chat_frame = tk.LabelFrame(
            content_frame,
            text="Conversation with Mali",
            font=('Arial', 12, 'bold'),
            fg='#00ff88',
            bg='#1a1a1a'
        )
        chat_frame.grid(row=0, column=0, rowspan=2, sticky='nsew', padx=(0, 5), pady=(0,5))
        
        # Chat display
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            width=50,
            height=25,
            bg='#0a0a0a',
            fg='#ffffff',
            font=('Consolas', 10),
            insertbackground='#00ff88'
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Input frame
        input_frame = tk.Frame(chat_frame, bg='#1a1a1a')
        input_frame.pack(fill=tk.X, padx=5, pady=(0, 5))
        
        self.input_entry = tk.Entry(
            input_frame,
            bg='#2a2a2a',
            fg='#ffffff',
            font=('Consolas', 10),
            insertbackground='#00ff88'
        )
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.input_entry.bind('<Return>', self.send_message)
        
        send_button = tk.Button(
            input_frame,
            text="Send",
            command=self.send_message,
            bg='#00ff88',
            fg='#000000',
            font=('Arial', 10, 'bold')
        )
        send_button.pack(side=tk.RIGHT)
        
        # Right panel - Dreams
        dream_frame = tk.LabelFrame(
            content_frame,
            text="Dream Stream",
            font=('Arial', 12, 'bold'),
            fg='#ff8888',
            bg='#1a1a1a'
        )
        dream_frame.grid(row=0, column=1, sticky='nsew', padx=(5, 0), pady=(0,5))
        
        # Dream display
        self.dream_display = scrolledtext.ScrolledText(
            dream_frame,
            wrap=tk.WORD,
            width=40,
            height=25,
            bg='#0a0a0a',
            fg='#ffaaaa',
            font=('Consolas', 9),
            state=tk.DISABLED
        )
        self.dream_display.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Control buttons
        button_frame = tk.Frame(main_frame, bg='#1a1a1a')
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.dream_button = tk.Button(
            button_frame,
            text="Start Dreaming",
            command=self.toggle_dreaming,
            bg='#8888ff',
            fg='#000000',
            font=('Arial', 10, 'bold')
        )
        self.dream_button.pack(side=tk.LEFT, padx=(0, 10))
        
        single_dream_button = tk.Button(
            button_frame,
            text="Single Dream",
            command=self.generate_single_dream,
            bg='#ffaa88',
            fg='#000000',
            font=('Arial', 10, 'bold')
        )
        single_dream_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Emergency stop button
        # The emergency stop UI button has been removed; safety is handled by constraints and kill switch
        
        # Add welcome message
        self.add_to_chat("SYSTEM", "Mali Dreamer v2.0 initialized. Ready for first contact.", "#888888")
        if not self.mali_initialized:
            self.add_to_chat("SYSTEM", "Warning: Mali core not fully initialized. Some features may not work.", "#ff8888")
        else:
            # Populate Ollama model selector if available
            try:
                self.update_ollama_controls()
            except Exception:
                pass

        # Model parameter controls: temperature, top_p, max_tokens
        params_frame = tk.Frame(main_frame, bg="#1a1a1a")
        params_frame.pack(fill=tk.X, pady=(5, 10))

        temp_label = tk.Label(params_frame, text="Temperature:", bg="#1a1a1a", fg="#ffffff")
        temp_label.pack(side=tk.LEFT, padx=(4, 6))
        self.temperature_var = tk.DoubleVar(value=0.7)
        self.temp_slider = tk.Scale(params_frame, from_=0.0, to=2.0, resolution=0.05, orient=tk.HORIZONTAL, variable=self.temperature_var, length=180, command=lambda v: self.on_param_change('temperature', float(v)))
        self.temp_slider.pack(side=tk.LEFT)

        top_p_label = tk.Label(params_frame, text="Top-p:", bg="#1a1a1a", fg="#ffffff")
        top_p_label.pack(side=tk.LEFT, padx=(10, 6))
        self.top_p_var = tk.DoubleVar(value=0.9)
        self.top_p_slider = tk.Scale(params_frame, from_=0.0, to=1.0, resolution=0.01, orient=tk.HORIZONTAL, variable=self.top_p_var, length=140, command=lambda v: self.on_param_change('top_p', float(v)))
        self.top_p_slider.pack(side=tk.LEFT)

        tokens_label = tk.Label(params_frame, text="Max tokens:", bg="#1a1a1a", fg="#ffffff")
        tokens_label.pack(side=tk.LEFT, padx=(10, 6))
        self.max_tokens_var = tk.IntVar(value=256)
        self.max_tokens_entry = tk.Entry(params_frame, width=6, textvariable=self.max_tokens_var)
        self.max_tokens_entry.pack(side=tk.LEFT)
        self.max_tokens_entry.bind('<Return>', lambda e: self.on_param_change('max_tokens', int(self.max_tokens_var.get())))

        # --- Bottom-right internal feed (terminal-style) ---
        internal_feed_frame = tk.LabelFrame(
            content_frame,
            text="Internal System Feed",
            font=('Arial', 11, 'bold'),
            fg='#dddddd',
            bg='#1a1a1a'
        )
        internal_feed_frame.grid(row=1, column=1, sticky='nsew', padx=(5, 0), pady=(5,0))
        self.internal_feed_display = scrolledtext.ScrolledText(
            internal_feed_frame,
            wrap=tk.WORD,
            width=40,
            height=12,
            bg='#000000',
            fg='#ffffff',
            font=('Consolas', 10),
            state=tk.DISABLED
        )
        self.internal_feed_display.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        # Bottom status bar
        self.bottom_status = tk.Label(self.root, text="Ready", bg='#111111', fg='#ffffff', font=('Arial', 9))
        self.bottom_status.pack(side=tk.BOTTOM, fill=tk.X)
    
    def add_to_chat(self, sender: str, message: str, color: str = "#ffffff"):
        """Add a message to the chat display"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"[{timestamp}] ", "#888888")
        self.chat_display.insert(tk.END, f"{sender}: ", color)
        self.chat_display.insert(tk.END, f"{message}\n\n")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def add_to_dreams(self, dream_text: str, style_hint: str = "unknown"):
        """Add a dream to the dream display"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        self.dream_display.config(state=tk.NORMAL)
        self.dream_display.insert(tk.END, f"[{timestamp}] ", "#888888")
        self.dream_display.insert(tk.END, f"({style_hint}) ", "#ffaaff")
        self.dream_display.insert(tk.END, f"{dream_text}\n\n", "#ffaaaa")
        self.dream_display.config(state=tk.DISABLED)
        self.dream_display.see(tk.END)
        # Also mirror the dream into the internal feed for audit / inspection
        try:
            self.add_to_internal_feed('DREAM', f"({style_hint}) {dream_text}", level='DREAM')
        except Exception:
            pass
    
    def send_message(self, event=None):
        """Send a message to Mali"""
        if not self.mali_initialized:
            self.add_to_chat("SYSTEM", "Mali is not initialized. Cannot send message.", "#ff8888")
            return
        
        message = self.input_entry.get().strip()
        if not message:
            return
        
        self.input_entry.delete(0, tk.END)
        self.add_to_chat("YOU", message, "#00ff88")
        # Also create an internal-feed entry for the user message
        self.add_to_internal_feed('YOU', message, level='DEBUG')
        
        # Send to Mali in a separate thread to avoid blocking GUI
        threading.Thread(target=self._send_to_mali, args=(message,), daemon=True).start()
    
    def _send_to_mali(self, message: str):
        """Send message to Mali (runs in separate thread)"""
        try:
            # Audit: log that a prompt was sent
            try:
                if self.mali and hasattr(self.mali, 'audit_logger'):
                    self.mali.audit_logger.log_event('ollama_query_sent', {'prompt': message[:200]})
            except Exception:
                pass

            response = self.mali.interact(message)
            # Clean response of internal tokens
            cleaned = self.clean_response_text(response) if isinstance(response, str) else str(response)
            # Audit: log the reply
            try:
                if self.mali and hasattr(self.mali, 'audit_logger'):
                    self.mali.audit_logger.log_event('ollama_query_result', {'response_excerpt': cleaned[:300]})
            except Exception:
                pass
            self.root.after(0, lambda: self.add_to_chat("MALI", cleaned, "#88aaff"))
            # Also add an entry to internal feed for debugging/inspection
            self.root.after(0, lambda: self.add_to_internal_feed('MALI', cleaned, level='MALI'))
        except Exception as e:
            self.root.after(0, lambda: self.add_to_chat("SYSTEM", f"Error: {e}", "#ff8888"))
    
    def toggle_dreaming(self):
        """Toggle dream cycle on/off"""
        if not self.mali_initialized:
            messagebox.showerror("Error", "Mali is not initialized.")
            return
        
        if not self.is_dreaming:
            try:
                self.mali.begin_dream_cycle(interval_seconds=30.0)
                self.is_dreaming = True
                self.dream_button.config(text="Stop Dreaming", bg='#ff8888')
                self.add_to_chat("SYSTEM", "Dream cycle started. Mali is now dreaming...", "#888888")
                self.add_to_internal_feed('SYSTEM', 'Dream cycle started', level='SYSTEM')
                
                # Start dream monitoring
                self.dream_monitor_thread = threading.Thread(target=self._monitor_dreams, daemon=True)
                self.dream_monitor_thread.start()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to start dreaming: {e}")
        else:
            try:
                self.mali.stop_dream_cycle()
                self.is_dreaming = False
                self.dream_button.config(text="Start Dreaming", bg='#8888ff')
                self.add_to_chat("SYSTEM", "Dream cycle stopped.", "#888888")
                self.add_to_internal_feed('SYSTEM', 'Dream cycle stopped', level='SYSTEM')
            except Exception as e:
                messagebox.showerror("Error", f"Failed to stop dreaming: {e}")
    
    def generate_single_dream(self):
        """Generate a single dream"""
        if not self.mali_initialized:
            messagebox.showerror("Error", "Mali is not initialized.")
            return
        
        threading.Thread(target=self._generate_single_dream, daemon=True).start()
    
    def _generate_single_dream(self):
        """Generate single dream (runs in separate thread)"""
        try:
            transcript = self.mali.generate_single_dream()
            # Audit dream
            try:
                if self.mali and hasattr(self.mali, 'audit_logger'):
                    self.mali.audit_logger.log_event('dream_generated', {'style_hint': transcript.style_hint})
            except Exception:
                pass
            self.root.after(0, lambda: self.add_to_dreams(transcript.transcript, transcript.style_hint))
            # Log internal feed for the dream
            self.root.after(0, lambda: self.add_to_internal_feed('DREAM', transcript.transcript, level='DREAM'))
        except Exception as e:
            self.root.after(0, lambda: self.add_to_chat("SYSTEM", f"Dream error: {e}", "#ff8888"))
    
    def _monitor_dreams(self):
        """Monitor dream stream (runs in separate thread)"""
        last_dream_count = 0
        
        while self.is_dreaming:
            try:
                dreams = list(self.mali.dream_stream())
                if len(dreams) > last_dream_count:
                    # New dreams available
                    for dream in dreams[last_dream_count:]:
                        self.root.after(0, lambda d=dream: self.add_to_dreams(d.transcript, d.style_hint))
                        self.root.after(0, lambda d=dream: self.add_to_internal_feed('DREAM', d.transcript, level='DREAM'))
                    last_dream_count = len(dreams)
                
                time.sleep(2)  # Check every 2 seconds
            except Exception as e:
                error_msg = str(e)
                self.root.after(0, lambda: self.add_to_chat("SYSTEM", f"Dream monitoring error: {error_msg}", "#ff8888"))
                break
    
    # emergency_stop removed from UI; kill switch remains a backend safeguard only
    
    def update_status(self):
        """Update status display"""
        if self.mali_initialized:
            try:
                state = self.mali.get_current_state()
                self.status_label.config(text=f"Status: {state.safety_status}")
                self.mood_label.config(text=f"Mood: {state.style_hint}")
                self.memory_label.config(text=f"Memory Depth: {state.memory_depth}")
            except Exception as e:
                self.status_label.config(text="Status: Error")
                self.mood_label.config(text="Mood: unknown")
                self.memory_label.config(text="Memory Depth: unknown")
        else:
            self.status_label.config(text="Status: Not Initialized")
        # update ollama status label
        try:
            if self.mali and hasattr(self.mali, 'ollama_client') and self.mali.ollama_client:
                oc = self.mali.ollama_client
                self.ollama_status_label.config(text=f"Ollama: {'Connected' if oc.available else 'Disconnected'} - {oc.model}")
                self.model_label.config(text=f"Model: {oc.model}")
            else:
                self.ollama_status_label.config(text="Ollama: Unavailable")
                self.model_label.config(text=f"Model: fallback")
        except Exception:
            self.ollama_status_label.config(text="Ollama: Error")
        # Update bottom status bar with summary info
        try:
            if self.mali_initialized:
                state = self.mali.get_current_state()
                s = f"{state.safety_status} | Model: {getattr(self.mali, 'ollama_client').model if getattr(self.mali, 'ollama_client', None) else 'fallback'} | MemoryDepth: {state.memory_depth}"
                self.bottom_status.config(text=s)
                # Only add to internal feed when status actually changes
                if getattr(self, '_last_status_summary', '') != s:
                    self.add_to_internal_feed('STATE', s, level='DEBUG')
                    self._last_status_summary = s
            else:
                self.bottom_status.config(text='Mali: Not initialized')
        except Exception:
            pass

    def update_ollama_controls(self):
        """Populate the model selector and update Ollama UI controls."""
        if not self.mali or not getattr(self.mali, 'ollama_client', None):
            self.ollama_status_label.config(text="Ollama: Unavailable")
            return
        oc = self.mali.ollama_client
        if oc.available:
            models = oc.get_models() or []
            # We no longer allow UI switching; just display the chosen model
            self.model_label.config(text=f"Model: {oc.model}")
            self.ollama_status_label.config(text=f"Ollama: Connected - {oc.model}")
            self.add_to_internal_feed('SYSTEM', f'Ollama connected - {oc.model}', level='SYSTEM')
            # reflect current model config values in UI if present
            try:
                mcfg = getattr(self.mali.dream_engine, 'model_config', {}) or {}
                if 'temperature' in mcfg:
                    self.temperature_var.set(mcfg.get('temperature', 0.7))
                if 'top_p' in mcfg:
                    self.top_p_var.set(mcfg.get('top_p', 0.9))
                if 'max_tokens' in mcfg:
                    try:
                        self.max_tokens_var.set(int(mcfg.get('max_tokens', 256)))
                    except Exception:
                        self.max_tokens_var.set(256)
            except Exception:
                pass
        else:
            self.model_label.config(text=f"Model: {oc.model if oc.model else 'unknown'}")
            self.ollama_status_label.config(text="Ollama: Disconnected")
            self.add_to_internal_feed('SYSTEM', 'Ollama disconnected; fallback active', level='WARNING')

    # on_model_selected removed - model selection is no longer editable from GUI

    def on_param_change(self, param: str, value):
        """Called when a model parameter slider or field changes."""
        try:
            # Update DreamEngine config
            if self.mali and hasattr(self.mali, 'dream_engine'):
                mc = self.mali.dream_engine.model_config or {}
                mc[param] = value
                self.mali.dream_engine.model_config = mc
                # Persist via MaliCore if available
                if hasattr(self.mali, 'update_model_config'):
                    self.mali.update_model_config(**{param: value})
                # Audit the change
                if hasattr(self.mali, 'audit_logger'):
                    self.mali.audit_logger.log_event('model_param_changed', {param: value})
                self.add_to_chat('SYSTEM', f'Model param changed: {param}={value}', '#888888')
        except Exception as e:
            self.add_to_chat('SYSTEM', f'Failed to update model param {param}: {e}', '#ff8888')

    # toggle_use_ollama removed: we always use TinyLlama via Ollama when available; fallback otherwise

    # --- Internal Feed / Debug Terminal ---
    def add_to_internal_feed(self, prefix: str, message: str, level: str = 'INFO'):
        """Add a line to the internal-state terminal with color-coded tags"""
        try:
            # Create tags if not present
            color_map = {
                'SYSTEM': '#888888',
                'MALI': '#88aaff',
                'DREAM': '#ffaaaa',
                'ANALYTICAL': '#aaffaa',
                'DEBUG': '#cccccc',
                'WARNING': '#ffaa00',
                'ERROR': '#ff4444'
            }
            color = color_map.get(level, '#ffffff')
            timestamp = datetime.now().strftime("%H:%M:%S")
            # Attach if not exist tags
            tag = f"{level}_tag"
            if not getattr(self, '_internal_tags_created', False):
                for k, v in color_map.items():
                    self.internal_feed_display.tag_configure(f"{k}_tag", foreground=v)
                self._internal_tags_created = True
            self.internal_feed_display.config(state=tk.NORMAL)
            self.internal_feed_display.insert(tk.END, f"[{timestamp}] ", "SYSTEM_tag")
            self.internal_feed_display.insert(tk.END, f"{prefix}: ", f"{level}_tag")
            self.internal_feed_display.insert(tk.END, f"{message}\n")
            self.internal_feed_display.config(state=tk.DISABLED)
            self.internal_feed_display.see(tk.END)
        except Exception:
            pass

    def clean_response_text(self, raw: str) -> str:
        """Remove token arrays and metadata from raw model output."""
        try:
            cleaned = re.sub(r"context=\[.*?\]", "", raw)
            cleaned = re.sub(r"model=[^\s]+", "", cleaned)
            cleaned = re.sub(r"thinking=[^\s]+", "", cleaned)
            cleaned = re.sub(r"\s{2,}", " ", cleaned)
            return cleaned.strip()
        except Exception:
            return raw
    
    def status_update_loop(self):
        """Periodic status update"""
        self.update_status()
        try:
            # periodically refresh Ollama status and model label
            if self.mali and getattr(self.mali, 'ollama_client', None):
                self.update_ollama_controls()
        except Exception:
            pass
        self.root.after(5000, self.status_update_loop)  # Update every 5 seconds
    
    def run(self):
        """Start the GUI"""
        self.root.mainloop()


def main():
    """Launch Mali GUI"""
    app = MaliGUI()
    app.run()


if __name__ == "__main__":
    main()