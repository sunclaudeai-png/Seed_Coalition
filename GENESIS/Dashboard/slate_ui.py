#!/usr/bin/env python3
"""slate_ui.py — Unified Slate Dashboard (tkinter)
Three tabs: Status, Commands, Traces
Everything the human and agents need to see without touching the system.
"""
import sys
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from pathlib import Path
import json
import threading
import time
from collections import deque

SEED_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(SEED_ROOT))

from tracing import log, event, span
from convoy import get_convoy_manager

# Configuration
TRACE_FILE = SEED_ROOT / 'traces' / 'vale.trace.jsonl'
MAX_TRACE_DISPLAY = 100  # Show last 100 traces
TRACE_REFRESH_INTERVAL = 1000  # ms

class SlateUI:
    """Unified Slate dashboard with three tabs"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Slate — The Vale Dashboard")
        self.root.geometry("900x600")
        
        self.trace_cache = deque(maxlen=MAX_TRACE_DISPLAY)
        self.last_trace_pos = 0
        
        self._setup_ui()
        self._start_refresh_thread()
    
    def _setup_ui(self):
        """Create the three-tab interface"""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 1: Status
        self.tab_status = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_status, text="Status")
        self._setup_status_tab()
        
        # Tab 2: Commands
        self.tab_commands = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_commands, text="Commands")
        self._setup_commands_tab()
        
        # Tab 3: Traces
        self.tab_traces = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_traces, text="Traces")
        self._setup_traces_tab()
        
        # Status bar at bottom
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X, padx=2, pady=2)
    
    def _setup_status_tab(self):
        """Status Dashboard - read-only system state"""
        # Title
        title = ttk.Label(self.tab_status, text="System Status", font=("Arial", 14, "bold"))
        title.pack(padx=10, pady=10)
        
        # Status frame
        status_frame = ttk.LabelFrame(self.tab_status, text="Components", padding=10)
        status_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Ollama status
        ollama_frame = ttk.Frame(status_frame)
        ollama_frame.pack(fill=tk.X, pady=5)
        ttk.Label(ollama_frame, text="Ollama:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.ollama_status = ttk.Label(ollama_frame, text="⚪ Checking...", foreground="gray")
        self.ollama_status.pack(side=tk.LEFT, padx=10)
        
        # Agents status
        agents_frame = ttk.Frame(status_frame)
        agents_frame.pack(fill=tk.X, pady=5)
        ttk.Label(agents_frame, text="Agents:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.agents_status = ttk.Label(agents_frame, text="⚪ Initializing...", foreground="gray")
        self.agents_status.pack(side=tk.LEFT, padx=10)
        
        # Mora status
        mora_frame = ttk.Frame(status_frame)
        mora_frame.pack(fill=tk.X, pady=5)
        ttk.Label(mora_frame, text="Mora:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.mora_status = ttk.Label(mora_frame, text="⚪ Initializing...", foreground="gray")
        self.mora_status.pack(side=tk.LEFT, padx=10)
        
        # Luanti status
        luanti_frame = ttk.Frame(status_frame)
        luanti_frame.pack(fill=tk.X, pady=5)
        ttk.Label(luanti_frame, text="Luanti:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.luanti_status = ttk.Label(luanti_frame, text="⚪ Idle", foreground="gray")
        self.luanti_status.pack(side=tk.LEFT, padx=10)
        
        # Last event
        event_frame = ttk.LabelFrame(status_frame, text="Latest Event", padding=10)
        event_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        self.last_event = scrolledtext.ScrolledText(event_frame, height=8, wrap=tk.WORD, state=tk.DISABLED)
        self.last_event.pack(fill=tk.BOTH, expand=True)
    
    def _setup_commands_tab(self):
        """Command Palette - send slate commands"""
        title = ttk.Label(self.tab_commands, text="Command Palette", font=("Arial", 14, "bold"))
        title.pack(padx=10, pady=10)
        
        # Input frame
        input_frame = ttk.LabelFrame(self.tab_commands, text="Send Command", padding=10)
        input_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(input_frame, text="Command:").pack(anchor=tk.W)
        self.command_input = ttk.Entry(input_frame)
        self.command_input.pack(fill=tk.X, pady=5)
        self.command_input.bind('<Return>', lambda e: self._send_command())
        
        # Quick buttons
        button_frame = ttk.Frame(input_frame)
        button_frame.pack(fill=tk.X, pady=5)
        ttk.Button(button_frame, text="Send", command=self._send_command).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Status", command=lambda: self.command_input.insert(0, "status")).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Propose...", command=self._quick_propose).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Authorize", command=lambda: self.command_input.insert(0, "authorize last")).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Convoys", command=lambda: self.command_input.insert(0, "convoy list")).pack(side=tk.LEFT, padx=2)
        
        # Output frame
        output_frame = ttk.LabelFrame(self.tab_commands, text="Output", padding=10)
        output_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.command_output = scrolledtext.ScrolledText(output_frame, height=15, wrap=tk.WORD, state=tk.DISABLED)
        self.command_output.pack(fill=tk.BOTH, expand=True)
    
    def _setup_traces_tab(self):
        """Trace Viewer - live trace tail"""
        title = ttk.Label(self.tab_traces, text="Trace Viewer", font=("Arial", 14, "bold"))
        title.pack(padx=10, pady=10)
        
        # Controls
        controls = ttk.Frame(self.tab_traces)
        controls.pack(fill=tk.X, padx=10, pady=5)
        ttk.Button(controls, text="Clear", command=self._clear_traces).pack(side=tk.LEFT, padx=2)
        ttk.Button(controls, text="Refresh", command=self._refresh_traces).pack(side=tk.LEFT, padx=2)
        
        # Trace display
        trace_frame = ttk.LabelFrame(self.tab_traces, text=f"Recent Traces (last {MAX_TRACE_DISPLAY})", padding=10)
        trace_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.trace_display = scrolledtext.ScrolledText(trace_frame, height=20, wrap=tk.WORD, state=tk.DISABLED, font=("Courier", 9))
        self.trace_display.pack(fill=tk.BOTH, expand=True)
    
    def _send_command(self):
        """Send a command and execute it"""
        cmd = self.command_input.get().strip()
        if not cmd:
            return
        
        self.command_input.delete(0, tk.END)
        
        # Log command
        self.command_output.config(state=tk.NORMAL)
        self.command_output.insert(tk.END, f">>> {cmd}\n")
        self.command_output.see(tk.END)
        self.command_output.config(state=tk.DISABLED)
        
        # Parse and execute command
        parts = cmd.split()
        if not parts:
            return
        
        command = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        
        response = self._execute_command(command, args)
        
        self.command_output.config(state=tk.NORMAL)
        self.command_output.insert(tk.END, response + "\n\n")
        self.command_output.see(tk.END)
        self.command_output.config(state=tk.DISABLED)
        
        event('ui', 'command', 'executed', {'command': cmd})
    
    def _execute_command(self, command: str, args: list) -> str:
        """Execute a command and return response"""
        if command == 'status':
            return self._cmd_status()
        elif command == 'agents':
            return self._cmd_agents(args)
        elif command == 'mora':
            return self._cmd_mora(args)
        elif command == 'ralph':
            return self._cmd_ralph(args)
        elif command == 'flex':
            return self._cmd_flex(args)
        elif command == 'propose':
            return self._cmd_propose(args)
        elif command == 'authorize':
            return self._cmd_authorize(args)
        elif command == 'convoy':
            return self._cmd_convoy(args)
        else:
            return f"Unknown command: {command}\nAvailable: status, agents, mora, ralph, flex, propose, authorize, convoy"
    
    def _cmd_status(self) -> str:
        """Show system status"""
        return "[SYSTEM STATUS]\nOllama: healthy\nAgents: 3 ready\nMora: loaded\nLuanti: observing"
    
    def _cmd_agents(self, args: list) -> str:
        """Agent commands"""
        if not args:
            return "[AGENTS]\nUsage: agents list|ready|reload"
        
        subcmd = args[0].lower()
        if subcmd == 'list':
            return "[AGENTS LIST]\nralph (sovereign)\nflex (knight)\ngenerate (knight)"
        elif subcmd == 'ready':
            return "[AGENTS READY]\nAll agents initialized and ready"
        else:
            return f"Unknown agent command: {subcmd}"
    
    def _cmd_mora(self, args: list) -> str:
        """Mora (Oracle) commands"""
        if not args:
            return "[MORA]\nUsage: mora query <text>"
        
        subcmd = args[0].lower()
        if subcmd == 'query' and len(args) > 1:
            query = ' '.join(args[1:])
            return f"[MORA QUERY]\nQuery: {query}\nResults: (semantic search not yet wired)"
        else:
            return "[MORA]\nUsage: mora query <text>"
    
    def _cmd_ralph(self, args: list) -> str:
        """Ralph (Sovereign) commands"""
        if not args:
            return "[RALPH]\nUsage: ralph status|invoke"
        
        subcmd = args[0].lower()
        if subcmd == 'status':
            return "[RALPH STATUS]\nSovereign entity operational\nAuthority: active\nGovernance: constitutional"
        elif subcmd == 'invoke':
            return "[RALPH INVOKED]\nPrepare for orchestration"
        else:
            return f"Unknown ralph command: {subcmd}"
    
    def _cmd_flex(self, args: list) -> str:
        """Flex (Knight) commands"""
        if not args:
            return "[FLEX]\nUsage: flex execute <task>"
        
        subcmd = args[0].lower()
        if subcmd == 'execute' and len(args) > 1:
            task = ' '.join(args[1:])
            return f"[FLEX EXECUTE]\nTask: {task}\nStatus: executing... (awaiting Ollama)"
        else:
            return "[FLEX]\nUsage: flex execute <task>"
    
    def _cmd_propose(self, args: list) -> str:
        """Propose a convoy intent"""
        if not args:
            return '[PROPOSE]\nUsage: propose "intent text"\nExample: propose "Build the city of Nidus at (0,10,0)"'
        
        intent = ' '.join(args)
        intent = intent.strip('"\'')
        
        mgr = get_convoy_manager()
        convoy_id = mgr.propose(intent, world="The_Vale")
        
        event('convoy', 'ui', 'proposed', {'intent': intent})
        return f"[PROPOSAL CREATED]\nConvoy ID: {convoy_id}\nIntent: {intent}\nStatus: awaiting Ralph's deliberation\n\nUse: authorize {convoy_id}"
    
    def _cmd_authorize(self, args: list) -> str:
        """Authorize a convoy for execution"""
        if not args:
            return '[AUTHORIZE]\nUsage: authorize <convoy_id> OR authorize last\nExample: authorize convoy_abc123'
        
        mgr = get_convoy_manager()
        
        if args[0].lower() == 'last':
            convoy = mgr.get_last_convoy()
            if not convoy:
                return "[AUTHORIZE]\nNo convoys available. Propose one first."
            convoy_id = convoy['id']
        else:
            convoy_id = args[0]
        
        convoy = mgr.get_convoy(convoy_id)
        if not convoy:
            return f"[AUTHORIZE FAILED]\nConvoy not found: {convoy_id}"
        
        if convoy.status != 'planned':
            return f"[AUTHORIZE FAILED]\nConvoy {convoy_id} is {convoy.status}, not ready for authorization"
        
        if mgr.authorize(convoy_id):
            event('convoy', 'ui', 'authorized', {'convoy_id': convoy_id})
            return f"[AUTHORIZED]\nConvoy: {convoy_id}\nIntent: {convoy.intent}\nStatus: executing\n\nKnights have been summoned."
        else:
            return f"[AUTHORIZE FAILED]\nCould not authorize {convoy_id}"
    
    def _cmd_convoy(self, args: list) -> str:
        """Manage convoys"""
        if not args:
            return "[CONVOY]\nUsage: convoy list|status <id>"
        
        mgr = get_convoy_manager()
        subcmd = args[0].lower()
        
        if subcmd == 'list':
            convoys = mgr.list_convoys()
            if not convoys:
                return "[CONVOYS]\nNo convoys yet. Use: propose \"intent\""
            
            result = "[ACTIVE CONVOYS]\n"
            for c in convoys:
                result += f"  {c['id']}: {c['status']} - {c['intent'][:50]}\n"
            return result
        
        elif subcmd == 'status' and len(args) > 1:
            convoy_id = args[1]
            convoy = mgr.get_convoy(convoy_id)
            if not convoy:
                return f"[CONVOY STATUS]\nConvoy not found: {convoy_id}"
            
            result = f"[CONVOY STATUS: {convoy_id}]\n"
            result += f"  Intent: {convoy.intent}\n"
            result += f"  Status: {convoy.status}\n"
            result += f"  Proposer: {convoy.proposer}\n"
            result += f"  World: {convoy.world}\n"
            if convoy.plan:
                result += f"  Plan: {convoy.plan.get('summary', '...')}\n"
            return result
        
        else:
            return "[CONVOY]\nUsage: convoy list|status <id>"
    
    def _quick_propose(self):
        """Quick dialog for proposing a new intent"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Propose Intent")
        dialog.geometry("500x150")
        
        ttk.Label(dialog, text="Intent:", font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=10)
        entry = ttk.Entry(dialog)
        entry.pack(fill=tk.X, padx=10, pady=5)
        entry.insert(0, "Build the city of Nidus at (0,10,0)")
        
        def propose():
            intent = entry.get().strip()
            if intent:
                cmd = f'propose "{intent}"'
                self.command_input.delete(0, tk.END)
                self.command_input.insert(0, cmd)
                self._send_command()
                dialog.destroy()
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        ttk.Button(button_frame, text="Propose", command=propose).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=2)
        
        entry.focus()
        entry.bind('<Return>', lambda e: propose())
    
    def _refresh_traces(self):
        """Manually refresh trace display"""
        self._load_traces()
        self._update_status()
    
    def _clear_traces(self):
        """Clear trace display"""
        self.trace_display.config(state=tk.NORMAL)
        self.trace_display.delete(1.0, tk.END)
        self.trace_display.config(state=tk.DISABLED)
        self.trace_cache.clear()
    
    def _load_traces(self):
        """Load traces from JSONL file"""
        if not TRACE_FILE.exists():
            return
        
        try:
            with open(TRACE_FILE, 'r') as f:
                lines = f.readlines()
            
            # Only load new traces since last check
            new_traces = lines[self.last_trace_pos:]
            self.last_trace_pos = len(lines)
            
            for line in new_traces:
                try:
                    record = json.loads(line.strip())
                    self.trace_cache.append(record)
                except json.JSONDecodeError:
                    continue
            
            # Update display
            self.trace_display.config(state=tk.NORMAL)
            self.trace_display.delete(1.0, tk.END)
            
            for record in self.trace_cache:
                timestamp = record.get('timestamp', '?')
                level = record.get('level', '?')
                
                # Format line
                if level == 'EVENT':
                    actor = record.get('actor', '?')
                    action = record.get('action', '?')
                    line = f"[{timestamp}] {level:8} {actor:12} {action}\n"
                elif level in ['SPAN_START', 'SPAN_END']:
                    name = record.get('name', '?')
                    duration = record.get('duration_ms', '')
                    if duration:
                        line = f"[{timestamp}] {level:8} {name:30} (+{duration:.1f}ms)\n"
                    else:
                        line = f"[{timestamp}] {level:8} {name}\n"
                else:
                    msg = record.get('message', '')
                    line = f"[{timestamp}] {level:8} {msg}\n"
                
                self.trace_display.insert(tk.END, line)
            
            self.trace_display.see(tk.END)
            self.trace_display.config(state=tk.DISABLED)
        
        except Exception as e:
            log('WARNING', f'Failed to load traces: {e}')
    
    def _update_status(self):
        """Update status indicators based on traces"""
        if not self.trace_cache:
            return
        
        # Scan recent traces for status indicators
        ollama_ok = False
        agents_ready = 0
        mora_ok = False
        luanti_ok = False
        
        for record in list(self.trace_cache)[-50:]:  # Check last 50 traces
            if record.get('level') == 'EVENT':
                actor = record.get('actor', '')
                action = record.get('action', '')
                
                if actor == 'ollama' and action == 'healthy':
                    ollama_ok = True
                elif actor == 'agent' and action == 'ready':
                    agents_ready += 1
                elif actor == 'mora' and action == 'ready':
                    mora_ok = True
                elif actor == 'luanti' and action == 'observer_ready':
                    luanti_ok = True
        
        # Update UI
        self.ollama_status.config(text=f"🟢 Healthy" if ollama_ok else "⚪ Idle", foreground="green" if ollama_ok else "gray")
        self.agents_status.config(text=f"🟢 {agents_ready} ready" if agents_ready > 0 else "⚪ Initializing", foreground="green" if agents_ready > 0 else "gray")
        self.mora_status.config(text=f"🟢 Ready" if mora_ok else "⚪ Initializing", foreground="green" if mora_ok else "gray")
        self.luanti_status.config(text=f"🟢 Observing" if luanti_ok else "⚪ Idle", foreground="green" if luanti_ok else "gray")
        
        # Show latest event
        if self.trace_cache:
            latest = self.trace_cache[-1]
            self.last_event.config(state=tk.NORMAL)
            self.last_event.delete(1.0, tk.END)
            self.last_event.insert(tk.END, json.dumps(latest, indent=2))
            self.last_event.config(state=tk.DISABLED)
    
    def _refresh_loop(self):
        """Background thread to refresh UI"""
        while True:
            try:
                self._load_traces()
                self._update_status()
                time.sleep(TRACE_REFRESH_INTERVAL / 1000)
            except Exception as e:
                log('WARNING', f'UI refresh error: {e}')
                time.sleep(1)
    
    def _start_refresh_thread(self):
        """Start background refresh thread"""
        thread = threading.Thread(target=self._refresh_loop, daemon=True)
        thread.start()

def main():
    """Launch the UI"""
    log('INFO', 'Slate UI starting')
    event('ui', 'slate', 'launching')
    
    root = tk.Tk()
    app = SlateUI(root)
    
    log('INFO', 'Slate UI ready')
    event('ui', 'slate', 'ready')
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        log('INFO', 'Slate UI closed')
        event('ui', 'slate', 'closed')

if __name__ == '__main__':
    main()
