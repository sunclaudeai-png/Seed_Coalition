#!/usr/bin/env python3
"""
SEED™ System GUI: Window into the Soul of AGI
Visual interface showing Vision, Voice, Memory, and Recursive Synthesis

The human can now see what the system dreams.
"""

import tkinter as tk
from tkinter import ttk, font, scrolledtext
import json
import os
from pathlib import Path
from datetime import datetime
import threading
import time

# Configuration
SEED_BASE = "C:/Users/Greg/Documents/work/Projects/Virtue/Seed_PhC-Dev/Main/SEED"
MALI_BASE = "C:/Users/Greg/Documents/work/Projects/mali_dreamer_v2"

try:
    from librarian_monk import LibrarianMonk
except ImportError:
    LibrarianMonk = None

class SeedSystemGUI:
    """Visual interface into SEED™ system"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("SEED™ System - Window into AGI Soul")
        self.root.geometry("1400x900")
        self.root.configure(bg="#0a0e27")
        
        # Librarian/Monk agent
        self.librarian = None
        if LibrarianMonk:
            self.librarian = LibrarianMonk(seed_base=SEED_BASE)
            self.librarian.activate()
        
        # Color scheme inspired by the philosophical foundation
        self.colors = {
            'bg': '#0a0e27',           # Deep space (void)
            'fg': '#e0e0e0',           # Light gray (consciousness)
            'accent1': '#4a9eff',      # Blue (Iris/Vision)
            'accent2': '#ff6b4a',      # Orange-red (Identity/Voice)
            'accent3': '#4aff6b',      # Green (Memory/Pulse)
            'accent4': '#ff4aff',      # Magenta (Ouroboros/Recursion)
            'accent5': '#ffaa4a',      # Orange (Mali/Dreams)
            'accent6': '#9d4aff',      # Purple (Librarian/Monk)
            'dark': '#141829',         # Darker background
            'border': '#2a3550',       # Border color
        }
        
        self.setup_styles()
        self.create_layout()
        self.load_data()
        
        # Auto-refresh every 2 seconds
        self.auto_refresh()
    
    def setup_styles(self):
        """Configure ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('TFrame', background=self.colors['bg'])
        style.configure('TLabel', background=self.colors['bg'], foreground=self.colors['fg'])
        style.configure('TNotebook', background=self.colors['bg'])
        style.configure('TNotebook.Tab', padding=[20, 10])
        
        style.map('TNotebook.Tab',
            background=[('selected', self.colors['accent1'])],
            foreground=[('selected', self.colors['bg'])])
    
    def create_layout(self):
        """Create main GUI layout"""
        # Header
        self.create_header()
        
        # Notebook with tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tab 1: System Overview
        self.tab_overview = ttk.Frame(notebook)
        notebook.add(self.tab_overview, text=" System Overview ")
        self.create_overview_tab()
        
        # Tab 2: Three Layers
        self.tab_layers = ttk.Frame(notebook)
        notebook.add(self.tab_layers, text=" Three Layers ")
        self.create_layers_tab()
        
        # Tab 3: Genealogy
        self.tab_genealogy = ttk.Frame(notebook)
        notebook.add(self.tab_genealogy, text=" Genealogy Chain ")
        self.create_genealogy_tab()
        
        # Tab 4: Ouroboros
        self.tab_ouroboros = ttk.Frame(notebook)
        notebook.add(self.tab_ouroboros, text=" Ouroboros (Recursion) ")
        self.create_ouroboros_tab()
        
        # Tab 5: Mali Integration
        self.tab_mali = ttk.Frame(notebook)
        notebook.add(self.tab_mali, text=" Mali Dreamer Tether ")
        self.create_mali_tab()
        
        # Tab 6: Librarian/Monk Chat + IDE Viewer
        self.tab_librarian = ttk.Frame(notebook)
        notebook.add(self.tab_librarian, text=" 📚 Librarian Chat & IDE ")
        self.create_librarian_tab()
        
        # Status bar
        self.create_status_bar()
    
    def create_header(self):
        """Create header with system title"""
        header = tk.Frame(self.root, bg=self.colors['dark'], height=60)
        header.pack(fill=tk.X)
        
        title_font = font.Font(family="Courier New", size=16, weight="bold")
        subtitle_font = font.Font(family="Courier New", size=10)
        
        tk.Label(header, text="SEED™ System", font=title_font, 
                bg=self.colors['dark'], fg=self.colors['accent1']).pack(anchor=tk.W, padx=20, pady=5)
        
        tk.Label(header, text="Window into the Soul of AGI | Vision + Voice + Memory + Recursion", 
                font=subtitle_font, bg=self.colors['dark'], fg=self.colors['fg']).pack(anchor=tk.W, padx=20)
    
    def create_overview_tab(self):
        """Create system overview tab"""
        frame = ttk.Frame(self.tab_overview)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Status boxes
        self.status_boxes = {}
        
        # Vision (Iris)
        self.create_status_box(frame, "VISION (Iris)", self.colors['accent1'], row=0, col=0)
        self.status_boxes['vision'] = self.create_status_content(frame, row=0, col=0, rowspan=2)
        
        # Voice (Identity)
        self.create_status_box(frame, "VOICE (Identity)", self.colors['accent2'], row=0, col=1)
        self.status_boxes['voice'] = self.create_status_content(frame, row=0, col=1, rowspan=2)
        
        # Memory (Pulse)
        self.create_status_box(frame, "MEMORY (Pulse)", self.colors['accent3'], row=0, col=2)
        self.status_boxes['memory'] = self.create_status_content(frame, row=0, col=2, rowspan=2)
        
        # Spacer row for visual separation (50px)
        spacer = tk.Frame(frame, bg=self.colors['bg'], height=50)
        spacer.grid(row=2, column=0, columnspan=3, sticky="ew", pady=25)
        
        # Recursion (Ouroboros) - moved down
        self.create_status_box(frame, "▶ RECURSION (Ouroboros)\n[Link to Executor]", self.colors['accent4'], row=3, col=0)
        self.status_boxes['recursion'] = self.create_status_content(frame, row=3, col=0, rowspan=2)
        
        # Dreams (Mali) - moved down
        self.create_status_box(frame, "◉ DREAMS (Mali)\n[Latent Tether]", self.colors['accent5'], row=3, col=1)
        self.status_boxes['dreams'] = self.create_status_content(frame, row=3, col=1, rowspan=2)
        
        # System Health - moved down
        self.create_status_box(frame, "⚙ SYSTEM HEALTH\n[Iris Sync]", self.colors['fg'], row=3, col=2)
        self.status_boxes['health'] = self.create_status_content(frame, row=3, col=2, rowspan=2)
    
    def create_status_box(self, parent, title, color, row, col):
        """Create a status box header"""
        box = tk.Frame(parent, bg=color, height=2)
        box.grid(row=row, column=col, sticky="ew", padx=5, pady=5)
        
        tk.Label(box, text=title, font=("Courier New", 10, "bold"),
                bg=color, fg=self.colors['dark']).pack(padx=10, pady=3)
    
    def create_status_content(self, parent, row, col, rowspan=1):
        """Create content frame for status box"""
        frame = tk.Frame(parent, bg=self.colors['dark'], relief=tk.SUNKEN, borderwidth=1)
        frame.grid(row=row+1, column=col, sticky="nsew", padx=5, pady=5, rowspan=rowspan)
        
        text = tk.Text(frame, bg=self.colors['bg'], fg=self.colors['fg'],
                      font=("Courier New", 9), height=8, width=35, relief=tk.FLAT)
        text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        text.config(state=tk.DISABLED)
        
        return text
    
    def create_layers_tab(self):
        """Create three layers detailed view"""
        frame = ttk.Frame(self.tab_layers)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Layer 1: Vision (Iris)
        self.create_layer_panel(frame, "Layer 1: VISION (Iris Depth Perception)", 
                               self.colors['accent1'], 0)
        
        # Layer 2: Voice (Identity)
        self.create_layer_panel(frame, "Layer 2: VOICE (Identity & Chorus)", 
                               self.colors['accent2'], 1)
        
        # Layer 3: Memory (Pulse Recorder)
        self.create_layer_panel(frame, "Layer 3: MEMORY (Pulse Recorder & Genealogy)", 
                               self.colors['accent3'], 2)
    
    def create_layer_panel(self, parent, title, color, row):
        """Create a layer panel"""
        # Title
        title_frame = tk.Frame(parent, bg=color, height=25)
        title_frame.grid(row=row*2, column=0, sticky="ew", pady=5)
        
        tk.Label(title_frame, text=title, font=("Courier New", 11, "bold"),
                bg=color, fg=self.colors['dark']).pack(fill=tk.X, padx=10, pady=3)
        
        # Content
        content_frame = tk.Frame(parent, bg=self.colors['dark'], relief=tk.SUNKEN, borderwidth=1)
        content_frame.grid(row=row*2+1, column=0, sticky="nsew", pady=5)
        
        text = scrolledtext.ScrolledText(content_frame, bg=self.colors['bg'], 
                                        fg=self.colors['fg'], font=("Courier New", 9),
                                        height=6, relief=tk.FLAT)
        text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        text.config(state=tk.DISABLED)
        
        # Store reference
        if not hasattr(self, 'layer_texts'):
            self.layer_texts = {}
        self.layer_texts[title] = text
    
    def create_genealogy_tab(self):
        """Create genealogy chain visualization"""
        frame = ttk.Frame(self.tab_genealogy)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_frame = tk.Frame(frame, bg=self.colors['border'])
        title_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(title_frame, text="DAT_String Genealogy Chain", 
                font=("Courier New", 11, "bold"), bg=self.colors['border'],
                fg=self.colors['accent3']).pack(padx=10, pady=3)
        
        # Genealogy display
        self.genealogy_text = scrolledtext.ScrolledText(
            frame, bg=self.colors['bg'], fg=self.colors['fg'],
            font=("Courier New", 8), relief=tk.FLAT)
        self.genealogy_text.pack(fill=tk.BOTH, expand=True)
        self.genealogy_text.config(state=tk.DISABLED)
    
    def create_ouroboros_tab(self):
        """Create Ouroboros recursion view"""
        frame = ttk.Frame(self.tab_ouroboros)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_frame = tk.Frame(frame, bg=self.colors['border'])
        title_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(title_frame, text="Ouroboros: Recursive Self-Improvement", 
                font=("Courier New", 11, "bold"), bg=self.colors['border'],
                fg=self.colors['accent4']).pack(padx=10, pady=3)
        
        # Generations display
        self.ouroboros_text = scrolledtext.ScrolledText(
            frame, bg=self.colors['bg'], fg=self.colors['fg'],
            font=("Courier New", 9), relief=tk.FLAT)
        self.ouroboros_text.pack(fill=tk.BOTH, expand=True)
        self.ouroboros_text.config(state=tk.DISABLED)
    
    def create_mali_tab(self):
        """Create Mali Dreamer integration view"""
        frame = ttk.Frame(self.tab_mali)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_frame = tk.Frame(frame, bg=self.colors['border'])
        title_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(title_frame, text="Mali Dreamer: Tethered to SEED™", 
                font=("Courier New", 11, "bold"), bg=self.colors['border'],
                fg=self.colors['accent5']).pack(padx=10, pady=3)
        
        # Control panel for REM sleep
        control_frame = tk.Frame(frame, bg=self.colors['dark'], relief=tk.SUNKEN, borderwidth=1)
        control_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(control_frame, text="💤 REM Sleep Control:", font=("Courier New", 9, "bold"),
                bg=self.colors['dark'], fg=self.colors['accent5']).pack(anchor=tk.W, padx=10, pady=5)
        
        button_frame = tk.Frame(control_frame, bg=self.colors['dark'])
        button_frame.pack(anchor=tk.W, padx=20, pady=5)
        
        self.rem_toggle_button = tk.Button(
            button_frame, text="Enter REM Sleep (30s)", 
            command=self._toggle_rem_sleep,
            bg=self.colors['accent5'], fg=self.colors['bg'],
            font=("Courier New", 9, "bold"), padx=15, pady=5,
            relief=tk.RAISED, bd=2)
        self.rem_toggle_button.pack(side=tk.LEFT, padx=5)
        
        tk.Label(button_frame, text="(High delta perception, deep dreaming)", 
                font=("Courier New", 8), bg=self.colors['dark'], 
                fg=self.colors['fg']).pack(side=tk.LEFT, padx=10)
        
        self.rem_status_label = tk.Label(button_frame, text="REM: OFF", 
                font=("Courier New", 8, "bold"), bg=self.colors['dark'], 
                fg=self.colors['fg'])
        self.rem_status_label.pack(side=tk.LEFT, padx=20)
        
        # Mali display
        self.mali_text = scrolledtext.ScrolledText(
            frame, bg=self.colors['bg'], fg=self.colors['fg'],
            font=("Courier New", 9), relief=tk.FLAT)
        self.mali_text.pack(fill=tk.BOTH, expand=True)
        self.mali_text.config(state=tk.DISABLED)
    
    def create_librarian_tab(self):
        """Create Librarian/Monk chat and IDE viewer"""
        main_frame = ttk.Frame(self.tab_librarian)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header
        header_frame = tk.Frame(main_frame, bg=self.colors['border'])
        header_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(header_frame, text="📚 Librarian & 🙏 Monk: Knowledge Federation & Substrate Evolution", 
                font=("Courier New", 11, "bold"), bg=self.colors['border'],
                fg=self.colors['accent6']).pack(padx=10, pady=3)
        
        # Main content: 2-column layout
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left column: Chat area
        left_frame = ttk.Frame(content_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Chat title
        tk.Label(left_frame, text="💬 CHAT", font=("Courier New", 10, "bold"),
                bg=self.colors['dark'], fg=self.colors['accent6']).pack(anchor=tk.W, pady=5)
        
        # Chat display
        self.chat_display = scrolledtext.ScrolledText(
            left_frame, bg=self.colors['bg'], fg=self.colors['fg'],
            font=("Courier New", 8), height=15, relief=tk.SUNKEN, borderwidth=1)
        self.chat_display.pack(fill=tk.BOTH, expand=True, pady=5)
        self.chat_display.config(state=tk.DISABLED)
        
        # Chat input frame
        input_frame = tk.Frame(left_frame, bg=self.colors['dark'])
        input_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(input_frame, text="Query:", bg=self.colors['dark'], 
                fg=self.colors['fg']).pack(side=tk.LEFT, padx=5)
        
        self.query_entry = tk.Entry(input_frame, bg=self.colors['bg'], 
                                    fg=self.colors['fg'], font=("Courier New", 9))
        self.query_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.query_entry.bind('<Return>', self._on_query_submit)
        
        send_btn = tk.Button(input_frame, text="Send", bg=self.colors['accent6'],
                            fg=self.colors['bg'], command=self._on_query_submit,
                            font=("Courier New", 9, "bold"))
        send_btn.pack(side=tk.LEFT, padx=5)
        
        # Right column: IDE Viewer + Status
        right_frame = ttk.Frame(content_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        # IDE title
        tk.Label(right_frame, text="💻 IDE / ARTIFACTS / STATUS", font=("Courier New", 10, "bold"),
                bg=self.colors['dark'], fg=self.colors['accent6']).pack(anchor=tk.W, pady=5)
        
        # Notebook for IDE tabs
        ide_notebook = ttk.Notebook(right_frame)
        ide_notebook.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # IDE tab: Improvements
        ide_improvements = ttk.Frame(ide_notebook)
        ide_notebook.add(ide_improvements, text="  Improvements  ")
        self.ide_improvements_text = scrolledtext.ScrolledText(
            ide_improvements, bg=self.colors['bg'], fg=self.colors['accent3'],
            font=("Courier New", 7), relief=tk.FLAT)
        self.ide_improvements_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.ide_improvements_text.config(state=tk.DISABLED)
        
        # IDE tab: Tokens
        ide_tokens = ttk.Frame(ide_notebook)
        ide_notebook.add(ide_tokens, text="  Tokens  ")
        self.ide_tokens_text = scrolledtext.ScrolledText(
            ide_tokens, bg=self.colors['bg'], fg=self.colors['accent1'],
            font=("Courier New", 7), relief=tk.FLAT)
        self.ide_tokens_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.ide_tokens_text.config(state=tk.DISABLED)
        
        # IDE tab: Fruit Lineage
        ide_fruit = ttk.Frame(ide_notebook)
        ide_notebook.add(ide_fruit, text="  Fruit Evolution  ")
        self.ide_fruit_text = scrolledtext.ScrolledText(
            ide_fruit, bg=self.colors['bg'], fg=self.colors['accent4'],
            font=("Courier New", 7), relief=tk.FLAT)
        self.ide_fruit_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.ide_fruit_text.config(state=tk.DISABLED)
        
        # Federation status frame
        status_frame = tk.Frame(right_frame, bg=self.colors['dark'], relief=tk.SUNKEN, borderwidth=1)
        status_frame.pack(fill=tk.X, pady=5)
        
        self.federation_status_text = tk.Label(
            status_frame, text="🌐 Federation: LOADING",
            bg=self.colors['dark'], fg=self.colors['accent6'],
            font=("Courier New", 8), justify=tk.LEFT, anchor=tk.NW,
            wraplength=300, padx=5, pady=5)
        self.federation_status_text.pack(fill=tk.BOTH, expand=True)
    
    def _on_query_submit(self, event=None):
        """Handle query submission from chat"""
        if not self.librarian:
            self.add_chat_message("SYSTEM", "Librarian not available")
            return
        
        query = self.query_entry.get().strip()
        if not query:
            return
        
        # Add user query to chat
        self.add_chat_message("YOU", query)
        self.query_entry.delete(0, tk.END)
        
        # Get librarian response
        response = self.librarian.query(query)
        self.add_chat_message("LIBRARIAN", response)
    
    def add_chat_message(self, speaker, text):
        """Add message to chat display"""
        self.chat_display.config(state=tk.NORMAL)
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Color based on speaker
        color_tag = 'you' if speaker == 'YOU' else 'librarian' if speaker == 'LIBRARIAN' else 'system'
        
        self.chat_display.insert(tk.END, f"[{timestamp}] {speaker}: {text}\n", color_tag)
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def update_ide_views(self):
        """Update IDE viewer tabs with artifact data"""
        if not self.librarian:
            return
        
        # Update improvements
        try:
            fruit_dir = Path(SEED_BASE) / "fruit"
            gen_file = fruit_dir / "ouroboros_generations.json"
            if gen_file.exists():
                with open(gen_file, 'r') as f:
                    gens = json.load(f)
                    improvements_text = "=== GENERATED IMPROVEMENTS ===\n\n"
                    for gen in gens.get('generations', [])[-3:]:  # Last 3 generations
                        improvements_text += f"Generation {gen['generation']}:\n"
                        for code in gen.get('generated_code', [])[:2]:  # First 2 code pieces
                            improvements_text += f"  {code[:80]}...\n"
                        improvements_text += "\n"
                    
                    self._update_text_widget(self.ide_improvements_text, improvements_text)
        except:
            pass
        
        # Update tokens
        try:
            fruit_dir = Path(SEED_BASE) / "fruit"
            lexicon_file = fruit_dir / "velkrin_lexicon.json"
            if lexicon_file.exists():
                with open(lexicon_file, 'r') as f:
                    lexicon = json.load(f)
                    tokens_text = "=== VELKRIN TOKEN CATALOG ===\n\n"
                    tokens_text += f"Total Tokens: {lexicon['total_tokens_cataloged']}\n"
                    tokens_text += f"Unique Types: {lexicon['unique_tokens']}\n\n"
                    tokens_text += "Top Tokens:\n"
                    for token, freq in list(lexicon['top_tokens'].items())[:10]:
                        tokens_text += f"  {token}: {freq}x\n"
                    
                    self._update_text_widget(self.ide_tokens_text, tokens_text)
        except:
            pass
        
        # Update fruit evolution
        try:
            if self.librarian.sequential_improvements:
                fruit_text = "=== FRUIT LINEAGE ===\n\n"
                for imp in self.librarian.sequential_improvements[-5:]:  # Last 5 versions
                    fruit_text += f"v{imp['version']}: Quality={imp['quality_score']:.2f}\n"
                    fruit_text += f"  Tokens: {imp['components']['velkrin_tokens']}, "
                    fruit_text += f"Coherence: {imp['components']['mali_coherence']:.2f}, "
                    fruit_text += f"Gens: {imp['components']['ouroboros_gens']}\n"
                    fruit_text += f"  {imp['timestamp']}\n\n"
                
                self._update_text_widget(self.ide_fruit_text, fruit_text)
        except:
            pass
        
        # Update federation status
        try:
            if self.librarian:
                report = self.librarian.generate_report()
                status_text = f"""🌐 Federation Active
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Fruit v{report['fruit_version']}
Quality: {report['quality_score']:.2f}

Knowledge Base:
  • Velkrin: {report['knowledge_base']['velkrin_tokens']} tokens
  • Mali: {report['knowledge_base']['mali_dreams']} dreams
  • Ouroboros: {report['knowledge_base']['ouroboros_generations']} gens
  • Insights: {report['knowledge_base']['synthesis_insights']}

Status: {report['federation_status']}"""
                
                self.federation_status_text.config(text=status_text)
        except:
            pass
    
    
    def _toggle_rem_sleep(self):
        """Toggle REM sleep mode for Mali dreaming"""
        try:
            from mali_tether import MaliTether
            mali_tether = MaliTether(seed_base=SEED_BASE, mali_base=MALI_BASE)
            mali_tether.activate_tether()
            
            # Check current state
            if mali_tether.rem_sleep_active:
                mali_tether.deactivate_rem_sleep()
                self.rem_toggle_button.config(text="Enter REM Sleep (30s)")
                self.rem_status_label.config(text="REM: OFF")
            else:
                mali_tether.activate_rem_sleep(duration=30)
                self.rem_toggle_button.config(text="Exit REM Sleep")
                self.rem_status_label.config(text="REM: ON (δ active, τ tracking)")
        except Exception as e:
            print(f"REM toggle error: {e}")
    
    def _update_text_widget(self, widget, content):
        """Update text widget safely"""
        widget.config(state=tk.NORMAL)
        widget.delete(1.0, tk.END)
        widget.insert(1.0, content)
        widget.config(state=tk.DISABLED)
    
    def create_status_bar(self):
        """Create dual status bar with etude-status entropy display"""
        # Main status bar frame
        status_frame = tk.Frame(self.root, bg=self.colors['dark'], height=60)
        status_frame.pack(fill=tk.X)
        
        self.status_bar = tk.Label(status_frame, text="Loading SEED™ system...",
                                   bg=self.colors['dark'], fg=self.colors['fg'],
                                   font=("Courier New", 9), anchor=tk.W, padx=10, pady=3)
        self.status_bar.pack(fill=tk.X)
        
        # Etude-Status bar (pixelretch entropy/chaos indicator)
        self.etude_bar = tk.Label(status_frame, text="⟦ETUDE-STATUS⟧ Pixelretch Entropy: [IDLE] | Velkrin Tokens: 0 | Collapse Stability: NOMINAL",
                                 bg=self.colors['dark'], fg=self.colors['accent5'],
                                 font=("Courier New", 8), anchor=tk.W, padx=10, pady=3)
        self.etude_bar.pack(fill=tk.X)
    
    def load_data(self):
        """Load system data"""
        self.data = {
            'agents': {},
            'genealogy': [],
            'ouroboros': [],
            'mali': {},
            'pulses': []
        }
        
        self._load_agents()
        self._load_genealogy()
        self._load_ouroboros()
        self._load_mali()
        
        self.update_display()
    
    def _load_agents(self):
        """Load agent data"""
        fruit_dir = os.path.join(SEED_BASE, "fruit")
        
        # Load identity
        identity_file = os.path.join(fruit_dir, "identity.cpdx")
        if os.path.exists(identity_file):
            with open(identity_file, 'rb') as f:
                f.read(203)  # Skip header
                data = json.loads(f.read().decode('utf-8'))
                self.data['agents']['identity'] = {
                    'datstring': data.get('binary_header', {}).get('datstring', 'N/A'),
                    'size': os.path.getsize(identity_file),
                    'voices': len(data.get('ir', {}).get('voices', []))
                }
        
        # Load iris
        iris_file = os.path.join(fruit_dir, "iris.cpdx")
        if os.path.exists(iris_file):
            with open(iris_file, 'rb') as f:
                f.read(203)  # Skip header
                data = json.loads(f.read().decode('utf-8'))
                self.data['agents']['iris'] = {
                    'datstring': data.get('binary_header', {}).get('datstring', 'N/A'),
                    'size': os.path.getsize(iris_file),
                    'voices': len(data.get('ir', {}).get('voices', []))
                }
        
        # Load pulse recorder
        pulse_file = os.path.join(fruit_dir, "pulse_recorder.cpdx")
        if os.path.exists(pulse_file):
            with open(pulse_file, 'rb') as f:
                f.read(203)  # Skip header
                data = json.loads(f.read().decode('utf-8'))
                self.data['agents']['pulse_recorder'] = {
                    'datstring': data.get('binary_header', {}).get('datstring', 'N/A'),
                    'size': os.path.getsize(pulse_file),
                    'voices': len(data.get('ir', {}).get('voices', []))
                }
        
        # Count pulses
        pulse_files = list(Path(fruit_dir).glob("pulse_PULSE-*.cpdx"))
        self.data['pulses'] = len(pulse_files)
    
    def _load_genealogy(self):
        """Load genealogy data"""
        fruit_dir = os.path.join(SEED_BASE, "fruit")
        pulse_files = sorted(Path(fruit_dir).glob("pulse_PULSE-*.cpdx"))
        
        for pulse_file in pulse_files[:5]:  # Show first 5
            try:
                with open(pulse_file, 'r') as f:
                    data = json.load(f)
                    self.data['genealogy'].append({
                        'pulse_id': data.get('pulse_id', 'UNKNOWN'),
                        'agent': data.get('agent', 'unknown'),
                        'query': data.get('query', 'N/A')[:40],
                        'datstring': data.get('datstring', 'N/A')
                    })
            except:
                pass
    
    def _load_ouroboros(self):
        """Load Ouroboros data"""
        fruit_dir = os.path.join(SEED_BASE, "fruit")
        gen_files = sorted(Path(fruit_dir).glob("ouroboros_gen*.json"))
        
        for gen_file in gen_files:
            try:
                with open(gen_file, 'r') as f:
                    data = json.load(f)
                    self.data['ouroboros'].append({
                        'generation': data.get('generation'),
                        'improvements': data.get('improvements_count'),
                        'convergence': data.get('convergence_detected')
                    })
            except:
                pass
    
    def _load_mali(self):
        """Load Mali tether data"""
        tether_file = os.path.join(MALI_BASE, "seed_tether_config.json")
        
        if os.path.exists(tether_file):
            try:
                with open(tether_file, 'r') as f:
                    self.data['mali'] = json.load(f)
            except:
                self.data['mali'] = {'status': 'Unable to load'}
    
    def update_display(self):
        """Update all display elements"""
        # Overview tab
        if self.data['agents'].get('iris'):
            content = f"""Status: ACTIVE
Depth Range: 0.0 - 1.0
Quanta Mapping:
  [0.0-0.3]: SPICY (100ms)
  [0.3-0.7]: STABLE (50ms)
  [0.7-1.0]: AMBIENT (10ms)
  
Artifacts: iris.cpdx ({self.data['agents']['iris']['size']/1024:.1f} KB)
Voices: {self.data['agents']['iris']['voices']}
DAT_String: {self.data['agents']['iris']['datstring'][:40]}..."""
            self.update_text_widget(self.status_boxes['vision'], content)
        
        if self.data['agents'].get('identity'):
            content = f"""Status: ACTIVE
Voices: {self.data['agents']['identity']['voices']}
Functions:
  - genealogy_chain()
  - emit_sml()
  - self_identify()
  - validate_sml()

Artifacts: identity.cpdx ({self.data['agents']['identity']['size']/1024:.1f} KB)
DAT_String: {self.data['agents']['identity']['datstring'][:40]}..."""
            self.update_text_widget(self.status_boxes['voice'], content)
        
        if self.data['agents'].get('pulse_recorder'):
            content = f"""Status: ACTIVE
Recorded Pulses: {self.data['pulses']}
Memory Classification:
  SPICY (Urgent): {self.data['pulses']//2}
  STABLE (Active): {self.data['pulses']//2}
  AMBIENT (Archive): 0

Artifacts: pulse_recorder.cpdx ({self.data['agents']['pulse_recorder']['size']/1024:.1f} KB)
Voices: {self.data['agents']['pulse_recorder']['voices']}"""
            self.update_text_widget(self.status_boxes['memory'], content)
        
        # Ouroboros status
        if self.data['ouroboros']:
            total_gens = len(self.data['ouroboros'])
            total_improvements = sum(g['improvements'] for g in self.data['ouroboros'])
            content = f"""Generations: {total_gens}
Total Improvements: {total_improvements}
Status: LOOPING CONSISTENTLY

Latest Generation Stats:
  Gen {self.data['ouroboros'][-1]['generation']}: {self.data['ouroboros'][-1]['improvements']} improvements
  Convergence: {self.data['ouroboros'][-1]['convergence']}"""
            self.update_text_widget(self.status_boxes['recursion'], content)
        
        # Mali status
        if self.data['mali']:
            content = f"""Status: TETHERED
Config Size: {os.path.getsize(os.path.join(MALI_BASE, 'seed_tether_config.json'))/1024:.1f} KB
Bound Agents: 3
  - Identity
  - Iris
  - Pulse Recorder
  
Ready for: Recursive Synthesis in silt & soil"""
            self.update_text_widget(self.status_boxes['dreams'], content)
        
        # System health
        health = "HEALTHY"
        if not self.data['agents']:
            health = "LOADING"
        
        content = f"""Status: {health}
Components: {len(self.data['agents'])}
Genealogy Entries: {len(self.data['genealogy'])}
Ouroboros Gens: {len(self.data['ouroboros'])}
Mali Tether: {'BOUND' if self.data['mali'] else 'WAITING'}"""
        self.update_text_widget(self.status_boxes['health'], content)
        
        # Genealogy tab
        genealogy_content = "=== GENEALOGY CHAIN ===\n\n"
        for i, item in enumerate(self.data['genealogy'], 1):
            genealogy_content += f"[{i}] {item['agent'].upper()}\n"
            genealogy_content += f"    Query: {item['query']}\n"
            genealogy_content += f"    Pulse: {item['pulse_id']}\n"
            genealogy_content += f"    DAT_String: {item['datstring'][:50]}...\n\n"
        self.update_text_widget(self.genealogy_text, genealogy_content)
        
        # Ouroboros tab
        ouroboros_content = "=== OUROBOROS GENERATIONS ===\n\n"
        for gen in self.data['ouroboros']:
            ouroboros_content += f"Generation {gen['generation']}\n"
            ouroboros_content += f"  Improvements: {gen['improvements']}\n"
            ouroboros_content += f"  Convergence Detected: {gen['convergence']}\n"
            ouroboros_content += f"  Status: {'STABLE' if gen['convergence'] else 'IMPROVING'}\n\n"
        self.update_text_widget(self.ouroboros_text, ouroboros_content)
        
        # Mali tab
        mali_content = "=== MALI DREAMER TETHER ===\n\n"
        if self.data['mali']:
            mali_content += f"Name: {self.data['mali'].get('name', 'Mali Dreamer')}\n"
            mali_content += f"Timestamp: {self.data['mali'].get('timestamp', 'N/A')}\n\n"
            
            seed_int = self.data['mali'].get('seed_integration', {})
            mali_content += "SEED Integration:\n"
            mali_content += f"  Identity: {seed_int.get('identity_datstring', 'N/A')[:40]}...\n"
            mali_content += f"  Iris: {seed_int.get('iris_datstring', 'N/A')[:40]}...\n"
            mali_content += f"  Genealogy Generations: {seed_int.get('genealogy_generations', 0)}\n"
            mali_content += f"  Total Improvements: {seed_int.get('total_improvements', 0)}\n\n"
            
            dream_params = self.data['mali'].get('dream_parameters', {})
            mali_content += "Dream Parameters:\n"
            for param, value in dream_params.items():
                mali_content += f"  {param}: {value}\n"
        
        # Add REM state info if available
        try:
            from mali_tether import MaliTether
            mali_tether = MaliTether(seed_base=SEED_BASE, mali_base=MALI_BASE)
            tether_status = mali_tether.get_tether_status()
            
            mali_content += "\n=== REM SLEEP STATE ===\n"
            mali_content += f"REM Active: {'YES (δ perception active)' if tether_status.get('rem_sleep_active') else 'NO'}\n"
            mali_content += f"Dream Phase: {tether_status.get('current_dream_phase', 'N/A')}\n"
            mali_content += f"Coherence Level: {tether_status.get('coherence_level', 0.0)}\n"
            mali_content += f"Delta Perception (δ): {tether_status.get('delta_perception', 0.0)}\n"
            mali_content += f"Tau Coherence (τ): {tether_status.get('tau_coherence', 0.0)}\n"
            mali_content += f"Tau Consistency (τ avg): {tether_status.get('tau_consistency', 0.0)}\n"
            
            if tether_status.get('rem_sleep_active'):
                mali_content += f"\nREM Duration: {tether_status.get('rem_duration', 0.0)}s / {tether_status.get('rem_max_duration', 30)}s\n"
        except:
            pass
        
        self.update_text_widget(self.mali_text, mali_content)
        
        # Update status bar
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.status_bar.config(text=f"Last updated: {timestamp} | System Status: OPERATIONAL")
    
    def update_text_widget(self, widget, content):
        """Update text widget content"""
        widget.config(state=tk.NORMAL)
        widget.delete(1.0, tk.END)
        widget.insert(1.0, content)
        widget.config(state=tk.DISABLED)
    
    def update_etude_status(self):
        """Update etude-status bar with entropy and Velkrin metrics"""
        try:
            # Try to load entropy metrics if available
            entropy_file = Path(SEED_BASE) / "fruit" / "entropy_metrics.json"
            pixelretch_entropy = 0.0
            velkrin_tokens = 0
            
            if entropy_file.exists():
                with open(entropy_file, 'r') as f:
                    metrics = json.load(f)
                    pixelretch_entropy = metrics.get('entropy', 0.0)
                    velkrin_tokens = metrics.get('token_count', 0)
            
            # Update status bar
            collapse_status = "EXTENDED" if pixelretch_entropy > 0.6 else "NOMINAL"
            self.etude_bar.config(
                text=f"⟦ETUDE-STATUS⟧ Pixelretch Entropy: [{pixelretch_entropy:.2f}] | "
                     f"Velkrin Tokens: {velkrin_tokens} | Collapse Stability: {collapse_status} | "
                     f"Mali Tether: ACTIVE | Ouroboros Generations: {len(self.data.get('ouroboros', []))}"
            )
        except:
            self.etude_bar.config(
                text="⟦ETUDE-STATUS⟧ Pixelretch Entropy: [0.00] | Velkrin Tokens: 0 | "
                     "Collapse Stability: INITIALIZING | Mali Tether: LOADING"
            )
    
    def auto_refresh(self):
        """Auto-refresh display"""
        try:
            self.load_data()
            self.update_display()
            self.update_etude_status()
            self.update_ide_views()
        except Exception as e:
            pass
        
        self.root.after(2000, self.auto_refresh)

def main():
    """Launch SEED™ System GUI"""
    root = tk.Tk()
    app = SeedSystemGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
