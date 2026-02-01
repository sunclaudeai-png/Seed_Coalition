import tkinter as tk
from tkinter import scrolledtext, ttk
import requests
import json
import threading
import pyautogui
import time
import psutil
import base64
import io
from PIL import Image
import os
import re
from typing import Dict, List, Any, Optional

class AIDesktopController:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AI Desktop Controller")
        self.root.geometry("500x400")
        
        self.cooking = False
        self.current_mode = "General"
        self.action_count = 0
        self.learned_patterns = {}
        self.feedback_scores: Dict[str, List[Dict[str, Any]]] = {"user_good": [], "ai_good": [], "bake_good": []}
        self.last_action = None
        self.baked_workflows = {}  # Frozen, trusted patterns
        self.setup_ui()
        
    def setup_ui(self):
        # Top frame for controls
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=5, fill=tk.X)
        
        # Mode dropdown
        tk.Label(top_frame, text="Mode:").pack(side=tk.LEFT, padx=5)
        self.mode_var = tk.StringVar(value="General")
        self.mode_dropdown = ttk.Combobox(
            top_frame,
            textvariable=self.mode_var,
            values=["General", "Gaming", "DAW/Music", "Code Editor", "Browser", "AFK", "Bake"],
            state="readonly",
            width=12
        )
        self.mode_dropdown.pack(side=tk.LEFT, padx=5)
        self.mode_dropdown.bind("<<ComboboxSelected>>", self.on_mode_change)
        
        # Cook button
        self.cook_btn = tk.Button(
            top_frame, 
            text="COOK", 
            command=self.toggle_cooking,
            bg="green",
            fg="white",
            font=("Arial", 12, "bold"),
            width=8
        )
        self.cook_btn.pack(side=tk.RIGHT, padx=5)
        
        # Feedback buttons
        feedback_frame = tk.Frame(top_frame)
        feedback_frame.pack(side=tk.RIGHT, padx=10)
        
        tk.Button(feedback_frame, text="👍 User", command=lambda: self.give_feedback("user_good"), bg="lightblue", width=8).pack(side=tk.LEFT, padx=2)
        tk.Button(feedback_frame, text="👍 AI", command=lambda: self.give_feedback("ai_good"), bg="lightgreen", width=8).pack(side=tk.LEFT, padx=2)
        tk.Button(feedback_frame, text="👍 Bake", command=lambda: self.give_feedback("bake_good"), bg="orange", width=8).pack(side=tk.LEFT, padx=2)
        
        # Message console
        self.console = scrolledtext.ScrolledText(
            self.root,
            height=18,
            width=60,
            bg="black",
            fg="green",
            font=("Courier", 9)
        )
        self.console.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)
        
        # Status bar
        self.status_frame = tk.Frame(self.root, relief=tk.SUNKEN, bd=1)
        self.status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.status_label = tk.Label(
            self.status_frame, 
            text="Ready | Mode: General | Actions: 0",
            anchor=tk.W
        )
        self.status_label.pack(side=tk.LEFT, padx=5)
        
    def log(self, message):
        self.console.insert(tk.END, f"{message}\n")
        self.console.see(tk.END)
        
    def update_status(self, status="Ready"):
        feedback_counts = f"👍 U:{len(self.feedback_scores['user_good'])} A:{len(self.feedback_scores['ai_good'])} B:{len(self.feedback_scores['bake_good'])}"
        self.status_label.config(
            text=f"{status} | Mode: {self.current_mode} | Actions: {self.action_count} | {feedback_counts}"
        )
        
    def on_mode_change(self, event=None):
        self.current_mode = self.mode_var.get()
        self.update_status()
        self.log(f"🔄 Switched to {self.current_mode} mode")
        
    def toggle_cooking(self):
        if not self.cooking:
            self.start_cooking()
        else:
            self.stop_cooking()
            
    def start_cooking(self):
        self.cooking = True
        self.cook_btn.config(text="STOP", bg="red")
        self.update_status("Cooking")
        self.log(f"🔥 AI cooking in {self.current_mode} mode...")
        threading.Thread(target=self.ai_loop, daemon=True).start()
        
    def stop_cooking(self):
        self.cooking = False
        self.cook_btn.config(text="COOK", bg="green")
        self.update_status("Ready")
        self.log("⏹️ AI stopped cooking")
        
    def ai_loop(self):
        while self.cooking:
            try:
                # Safety check
                if self.action_count > 100:
                    self.log("🛡️ Safety limit reached (100 actions)")
                    self.stop_cooking()
                    break
                
                # Detect active application
                active_app = self.get_active_app()
                
                # Take screenshot for AI vision
                screenshot = pyautogui.screenshot()
                screenshot_b64 = self.screenshot_to_base64(screenshot)
                
                # Get AI decision with context
                action = self.get_ai_action(active_app, screenshot_b64)
                
                if action and self.is_action_allowed(action):
                    self.last_action = {"app": active_app, "action": action, "mode": self.current_mode}
                    action_str = json.dumps(action) if isinstance(action, dict) else str(action)
                    self.log(f"🤖 [{active_app}] {action_str}")
                    self.execute_action(action)
                    self.action_count += 1
                    self.update_status("Cooking")
                    
                    # Learn pattern (except in Bake mode)
                    if self.current_mode != "Bake":
                        self.learn_pattern(active_app, action)
                    
                time.sleep(3)  # Prevent spam
                
            except Exception as e:
                self.log(f"❌ Error: {e}")
                
    def get_ai_action(self, active_app, screenshot_b64):
        try:
            if self.current_mode == "Bake":
                return self.get_baked_action(active_app)
            
            mode_prompts = {
                "Gaming": "You're playing a game. Respond with JSON action DSL only: {\"type\": \"keypress\", \"key\": \"w\"} or {\"type\": \"click\", \"x\": 400, \"y\": 300}",
                "DAW/Music": "You're in a music production environment. Respond with JSON action DSL only: {\"type\": \"keypress\", \"key\": \"space\"} or {\"type\": \"click\", \"x\": 200, \"y\": 100}",
                "Code Editor": "You're coding. Respond with JSON action DSL only: {\"type\": \"keypress\", \"key\": \"ctrl+s\"} or {\"type\": \"scroll\", \"direction\": \"up\"}",
                "Browser": "You're browsing. Respond with JSON action DSL only: {\"type\": \"scroll\", \"direction\": \"down\"} or {\"type\": \"click\", \"x\": 500, \"y\": 200}",
                "AFK": "You're maintaining activity while user is away. Respond with JSON action DSL only: {\"type\": \"keypress\", \"key\": \"space\"} or {\"type\": \"move\", \"x\": 10, \"y\": 10}",
                "General": "You're controlling a desktop. Respond with JSON action DSL only: {\"type\": \"click\", \"x\": 400, \"y\": 300} or {\"type\": \"keypress\", \"key\": \"enter\"}"
            }
            
            prompt = f"{mode_prompts.get(self.current_mode, mode_prompts['General'])} Active app: {active_app}. ONLY respond with valid JSON action."
            
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "llama3.2",
                    "prompt": prompt,
                    "stream": False
                },
                timeout=15
            )
            
            raw_response = response.json().get("response", "").strip()
            return self.parse_action_dsl(raw_response)
            
        except Exception as e:
            self.log(f"🔌 Ollama connection error: {e}")
            return None
            
    def execute_action(self, action_dsl):
        """Execute structured action DSL"""
        if not isinstance(action_dsl, dict):
            return
            
        action_type = action_dsl.get("type")
        
        try:
            if action_type == "click":
                x, y = action_dsl.get("x", 400), action_dsl.get("y", 300)
                pyautogui.click(x, y)
                
            elif action_type == "keypress":
                key = action_dsl.get("key", "space")
                pyautogui.press(key)
                
            elif action_type == "scroll":
                direction = action_dsl.get("direction", "up")
                amount = action_dsl.get("amount", 3)
                if direction == "up":
                    pyautogui.scroll(amount)
                else:
                    pyautogui.scroll(-amount)
                    
            elif action_type == "move":
                x, y = action_dsl.get("x", 10), action_dsl.get("y", 10)
                pyautogui.moveRel(x, y)
                
        except Exception as e:
            self.log(f"❌ Execution error: {e}")
            
    def get_active_app(self):
        try:
            import win32gui
            hwnd = win32gui.GetForegroundWindow()
            return win32gui.GetWindowText(hwnd)
        except:
            return "Unknown"
            
    def screenshot_to_base64(self, screenshot):
        try:
            # Resize for efficiency
            screenshot = screenshot.resize((400, 300))
            buffer = io.BytesIO()
            screenshot.save(buffer, format='PNG')
            return base64.b64encode(buffer.getvalue()).decode()
        except:
            return None
            
    def is_safe_action(self, action):
        unsafe_keywords = ['delete', 'format', 'shutdown', 'restart', 'rm -rf', 'del *']
        return not any(keyword in action.lower() for keyword in unsafe_keywords)
        
    def learn_pattern(self, app, action):
        if app not in self.learned_patterns:
            self.learned_patterns[app] = []
        self.learned_patterns[app].append(action)
        
        # Keep only last 10 actions per app
        if len(self.learned_patterns[app]) > 10:
            self.learned_patterns[app] = self.learned_patterns[app][-10:]
            
    def get_recent_patterns(self, app):
        if app in self.learned_patterns:
            return self.learned_patterns[app][-5:]
        return []
        
    def get_good_patterns(self) -> Dict[str, List[Dict[str, Any]]]:
        return {
            "user_approved": self.feedback_scores["user_good"][-3:],
            "ai_approved": self.feedback_scores["ai_good"][-3:], 
            "bake_approved": self.feedback_scores["bake_good"][-3:]
        }
        
    def give_feedback(self, feedback_type):
        if self.last_action:
            self.feedback_scores[feedback_type].append(self.last_action)
            feedback_names = {"user_good": "User", "ai_good": "AI", "bake_good": "Bake"}
            action_str = json.dumps(self.last_action['action']) if isinstance(self.last_action['action'], dict) else str(self.last_action['action'])
            self.log(f"👍 {feedback_names[feedback_type]} feedback: {action_str[:50]}...")
            
            # Promote to bake if bake feedback
            if feedback_type == "bake_good":
                self.promote_to_bake(feedback_type)
                
            self.update_status()
            
            # Keep only last 20 of each type
            if len(self.feedback_scores[feedback_type]) > 20:
                self.feedback_scores[feedback_type] = self.feedback_scores[feedback_type][-20:]
    
    def run(self):
        self.log("🚀 AI Desktop Controller ready")
        self.update_status()
        self.root.mainloop()

if __name__ == "__main__":
    app = AIDesktopController()
    app.run()
    def parse_action_dsl(self, raw_response):
        """Parse JSON action DSL from LLM response"""
        try:
            # Extract JSON from response
            json_match = re.search(r'\{[^}]+\}', raw_response)
            if not json_match:
                return None
                
            action_json = json.loads(json_match.group())
            
            # Validate action structure
            if not isinstance(action_json, dict) or "type" not in action_json:
                return None
                
            # Validate against allowlist
            if not self.is_action_allowed(action_json):
                self.log(f"🚫 Action blocked: {action_json}")
                return None
                
            return action_json
            
        except (json.JSONDecodeError, AttributeError):
            self.log(f"⚠️ Failed to parse DSL: {raw_response[:50]}...")
            return None
            
    def is_action_allowed(self, action):
        """Allowlist-based action validation per mode"""
        action_type = action.get("type")
        
        # Mode-specific allowlists
        allowlists = {
            "Gaming": ["keypress", "click", "move"],
            "DAW/Music": ["keypress", "click", "scroll"],
            "Code Editor": ["keypress", "click", "scroll"],
            "Browser": ["click", "scroll", "keypress"],
            "AFK": ["keypress", "move"],
            "Bake": ["keypress", "click", "scroll"],  # Bake uses frozen patterns
            "General": ["keypress", "click", "scroll", "move"]
        }
        
        allowed_actions = allowlists.get(self.current_mode, [])
        
        if action_type not in allowed_actions:
            return False
            
        # Additional validation for specific action types
        if action_type == "keypress":
            key = action.get("key", "")
            # Block dangerous key combinations
            dangerous_keys = ["alt+f4", "ctrl+alt+del", "win+r"]
            return key.lower() not in dangerous_keys
            
        elif action_type == "click":
            # Validate coordinates are reasonable
            x, y = action.get("x", 0), action.get("y", 0)
            screen_w, screen_h = pyautogui.size()
            return 0 <= x <= screen_w and 0 <= y <= screen_h
            
        return True

    def get_baked_action(self, active_app):
        """Bake mode: Execute frozen, trusted patterns only"""
        app_workflows = self.baked_workflows.get(active_app, [])
        
        if not app_workflows:
            self.log(f"🍞 No baked workflows for {active_app}")
            return None
            
        # Simple selection: use most recent baked workflow
        workflow = app_workflows[-1]
        
        # Return next action in sequence
        if "current_step" not in workflow:
            workflow["current_step"] = 0
            
        steps = workflow.get("steps", [])
        if workflow["current_step"] >= len(steps):
            # Workflow complete, reset
            workflow["current_step"] = 0
            
        if steps:
            action = steps[workflow["current_step"]]
            workflow["current_step"] += 1
            return action
            
        return None
        
    def promote_to_bake(self, feedback_type):
        """Promote approved patterns to baked workflows"""
        if feedback_type == "bake_good" and self.last_action:
            app = self.last_action["app"]
            action = self.last_action["action"]
            
            # Create or update baked workflow
            if app not in self.baked_workflows:
                self.baked_workflows[app] = []
                
            # Simple workflow: single action repeated
            workflow = {
                "name": f"Baked_{len(self.baked_workflows[app])}",
                "steps": [action],
                "created": time.time()
            }
            
            self.baked_workflows[app].append(workflow)
            self.log(f"🍞 Promoted to baked workflow: {app}")
            
            # Keep only last 5 workflows per app
            if len(self.baked_workflows[app]) > 5:
                self.baked_workflows[app] = self.baked_workflows[app][-5:]