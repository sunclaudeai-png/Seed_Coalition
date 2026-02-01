#!/usr/bin/env python3
"""
HiveIDE.py - Python implementation of Chorus IDE
Provides GUI for Chorus development and compilation
"""

import sys
import os
import subprocess
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext

class HiveIDE:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("HiveIDE - Chorus Development Environment")
        self.root.geometry("1200x800")
        
        self.current_file = None
        self.chorus_root = Path(__file__).parent.parent
        
        self.setup_ui()
        self.setup_menus()
        
    def setup_ui(self):
        # Main paned window
        main_pane = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel - File explorer
        left_frame = ttk.Frame(main_pane)
        main_pane.add(left_frame, weight=1)
        
        ttk.Label(left_frame, text="Chorus Files").pack(anchor=tk.W)
        self.file_tree = ttk.Treeview(left_frame)
        self.file_tree.pack(fill=tk.BOTH, expand=True)
        self.file_tree.bind("<Double-1>", self.on_file_select)
        
        # Center panel - Code editor
        center_frame = ttk.Frame(main_pane)
        main_pane.add(center_frame, weight=3)
        
        ttk.Label(center_frame, text="Code Editor").pack(anchor=tk.W)
        self.editor = scrolledtext.ScrolledText(center_frame, font=("Consolas", 11))
        self.editor.pack(fill=tk.BOTH, expand=True)
        
        # Right panel - Output
        right_frame = ttk.Frame(main_pane)
        main_pane.add(right_frame, weight=1)
        
        ttk.Label(right_frame, text="Output").pack(anchor=tk.W)
        self.output = scrolledtext.ScrolledText(right_frame, font=("Consolas", 10), height=10)
        self.output.pack(fill=tk.BOTH, expand=True)
        
        # Bottom buttons
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(button_frame, text="Parse AST", command=self.parse_ast).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Emit C", command=self.emit_c).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Compile", command=self.compile_chorus).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Run", command=self.run_program).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Self-Compile", command=self.compile_hive_ide, style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        
        self.populate_file_tree()
        
    def setup_menus(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New", command=self.new_file)
        file_menu.add_command(label="Open", command=self.open_file)
        file_menu.add_command(label="Save", command=self.save_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Chorus menu
        chorus_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Chorus", menu=chorus_menu)
        chorus_menu.add_command(label="Compiler Setup Check", command=self.check_compiler_setup)
        chorus_menu.add_separator()
        chorus_menu.add_command(label="Self-Host Test", command=self.self_host_test)
        chorus_menu.add_command(label="Compile HiveIDE.chorus", command=self.compile_hive_ide)
        chorus_menu.add_command(label="Self-Recompile Loop", command=self.self_recompile_loop)
        
    def populate_file_tree(self):
        self.file_tree.delete(*self.file_tree.get_children())
        
        # Add chorus files
        for item in ["examples", "hive", "apps", "scrolls"]:
            path = self.chorus_root / item
            if path.exists():
                node = self.file_tree.insert("", "end", text=item, values=[str(path)])
                self.add_files_to_tree(node, path)
                
    def add_files_to_tree(self, parent, path):
        try:
            for item in sorted(path.iterdir()):
                if item.is_file() and item.suffix in ['.chorus', '.c', '.py']:
                    self.file_tree.insert(parent, "end", text=item.name, values=[str(item)])
        except PermissionError:
            pass
            
    def on_file_select(self, event):
        selection = self.file_tree.selection()
        if selection:
            item = self.file_tree.item(selection[0])
            file_path = item['values'][0] if item['values'] else None
            if file_path and Path(file_path).is_file():
                self.open_file_path(file_path)
                
    def new_file(self):
        self.editor.delete(1.0, tk.END)
        self.editor.insert(1.0, """....// New Chorus Program
....cell NewProgram:
........version "1.0.0"
........author "Your Name"

....voice main():
........hum "Hello from Chorus!"
........echo 0
""")
        self.current_file = None
        
    def open_file(self):
        file_path = filedialog.askopenfilename(
            title="Open Chorus File",
            filetypes=[("Chorus files", "*.chorus"), ("All files", "*.*")]
        )
        if file_path:
            self.open_file_path(file_path)
            
    def open_file_path(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            self.editor.delete(1.0, tk.END)
            self.editor.insert(1.0, content)
            self.current_file = file_path
            self.root.title(f"HiveIDE - {Path(file_path).name}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not open file: {e}")
            
    def save_file(self):
        if not self.current_file:
            self.current_file = filedialog.asksaveasfilename(
                title="Save Chorus File",
                defaultextension=".chorus",
                filetypes=[("Chorus files", "*.chorus"), ("All files", "*.*")]
            )
        
        if self.current_file:
            try:
                content = self.editor.get(1.0, tk.END)
                with open(self.current_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.log_output(f"Saved: {self.current_file}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {e}")
                
    def find_clang(self):
        """Find clang executable in common MSYS2 locations"""
        possible_paths = [
            "clang",  # If in PATH
            "C:\\msys64\\clang64\\bin\\clang.exe",
            "C:\\msys64\\mingw64\\bin\\clang.exe", 
            "C:\\msys64\\ucrt64\\bin\\clang.exe",
            os.path.expanduser("~\\scoop\\apps\\llvm\\current\\bin\\clang.exe"),
        ]
        
        for path in possible_paths:
            try:
                result = subprocess.run([path, "--version"], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    return path
            except:
                continue
        return None
                
    def run_command(self, cmd, cwd=None):
        try:
            result = subprocess.run(cmd, shell=True, cwd=cwd or self.chorus_root,
                                  capture_output=True, text=True, timeout=30)
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "Command timed out"
        except Exception as e:
            return False, "", str(e)
            
    def log_output(self, message):
        self.output.insert(tk.END, message + "\n")
        self.output.see(tk.END)
        
    def parse_ast(self):
        if not self.current_file:
            messagebox.showwarning("Warning", "Please open a Chorus file first")
            return
            
        self.log_output("=== Parsing AST ===")
        ast_file = Path(self.current_file).with_suffix('.ast.json')
        
        success, stdout, stderr = self.run_command(
            f"python tools/parser.py json \"{self.current_file}\" --out \"{ast_file}\""
        )
        
        if success:
            self.log_output("✓ AST generated successfully")
            self.log_output(f"Output: {ast_file}")
        else:
            self.log_output(f"✗ Parse failed: {stderr}")
            
    def emit_c(self):
        if not self.current_file:
            messagebox.showwarning("Warning", "Please open a Chorus file first")
            return
            
        self.log_output("=== Emitting C Code ===")
        ast_file = Path(self.current_file).with_suffix('.ast.json')
        c_file = Path(self.current_file).with_suffix('.c')
        
        # First parse to AST
        success, _, stderr = self.run_command(
            f"python tools/parser.py json \"{self.current_file}\" --out \"{ast_file}\""
        )
        
        if not success:
            self.log_output(f"✗ Parse failed: {stderr}")
            return
            
        # Then emit C
        success, stdout, stderr = self.run_command(
            f"python tools/emit_c.py \"{ast_file}\" \"{c_file}\""
        )
        
        if success:
            self.log_output("✓ C code generated successfully")
            self.log_output(f"Output: {c_file}")
            self.log_output("Ready for clang compilation")
        else:
            self.log_output(f"✗ C emission failed: {stderr}")
            
    def compile_chorus(self):
        if not self.current_file:
            messagebox.showwarning("Warning", "Please open a Chorus file first")
            return
            
        self.log_output("=== Compiling Chorus ===")
        c_file = Path(self.current_file).with_suffix('.c')
        exe_file = Path(self.current_file).with_suffix('.exe')
        
        # First emit C code
        self.emit_c()
        
        if not c_file.exists():
            self.log_output("✗ C file not found")
            return
            
        # Find clang compiler
        clang_path = self.find_clang()
        
        if clang_path:
            compiler = clang_path
            self.log_output(f"Found clang: {compiler}")
        else:
            # Fallback to other compilers
            compilers = ["gcc", "cl"]
            compiler = None
            
            for c in compilers:
                success, _, _ = self.run_command(f"{c} --version")
                if success:
                    compiler = c
                    break
                    
            if not compiler:
                self.log_output("✗ No C compiler found (clang, gcc, or cl)")
                self.log_output("💡 Try: Add MSYS2 to PATH or install clang")
                return
        
        self.log_output(f"Using compiler: {compiler}")
            
        # Compile C to executable
        if "cl" in compiler:
            compile_cmd = f"\"{compiler}\" /Fe:\"{exe_file}\" \"{c_file}\""
        else:
            compile_cmd = f"\"{compiler}\" -o \"{exe_file}\" \"{c_file}\" -std=c99"
            
        success, stdout, stderr = self.run_command(compile_cmd)
        
        if success:
            self.log_output("✓ Compilation successful")
            self.log_output(f"Executable: {exe_file}")
        else:
            self.log_output(f"✗ Compilation failed: {stderr}")
            
    def run_program(self):
        if not self.current_file:
            messagebox.showwarning("Warning", "Please open a Chorus file first")
            return
            
        exe_file = Path(self.current_file).with_suffix('.exe')
        
        if not exe_file.exists():
            self.log_output("✗ Executable not found. Compile first.")
            return
            
        self.log_output("=== Running Program ===")
        success, stdout, stderr = self.run_command(f"\"{exe_file}\"")
        
        if success:
            self.log_output("✓ Program executed successfully")
            self.log_output("Output:")
            self.log_output(stdout)
        else:
            self.log_output(f"✗ Execution failed: {stderr}")
            
    def self_host_test(self):
        self.log_output("=== Self-Hosting Test ===")
        success, stdout, stderr = self.run_command("python tools/self_host.py")
        
        self.log_output(stdout)
        if stderr:
            self.log_output(f"Errors: {stderr}")
            
    def compile_hive_ide(self):
        """Compile HiveIDE.chorus to native executable"""
        self.log_output("=== 🎵 Self-Compiling HiveIDE ===")
        
        hive_ide_chorus = self.chorus_root / "apps" / "HiveIDE.chorus"
        if not hive_ide_chorus.exists():
            self.log_output("✗ HiveIDE.chorus not found in apps/")
            return
            
        # Step 1: Parse HiveIDE.chorus
        self.log_output("Step 1: Parsing HiveIDE.chorus...")
        ast_file = hive_ide_chorus.with_suffix('.ast.json')
        
        success, _, stderr = self.run_command(
            f"python tools/parser.py json \"{hive_ide_chorus}\" --out \"{ast_file}\""
        )
        if not success:
            self.log_output(f"✗ Parse failed: {stderr}")
            return
            
        # Step 2: Emit C code
        self.log_output("Step 2: Generating C code...")
        c_file = hive_ide_chorus.with_suffix('.c')
        
        success, _, stderr = self.run_command(
            f"python tools/emit_c.py \"{ast_file}\" \"{c_file}\""
        )
        if not success:
            self.log_output(f"✗ C emission failed: {stderr}")
            return
            
        # Step 3: Compile with clang
        self.log_output("Step 3: Compiling with clang...")
        exe_file = self.chorus_root / "HiveIDE_native.exe"
        
        clang_path = self.find_clang()
        if not clang_path:
            self.log_output("✗ Clang not available")
            self.log_output("💡 Run 'Compiler Setup Check' from Chorus menu")
            return
            
        compile_cmd = f"\"{clang_path}\" -o \"{exe_file}\" \"{c_file}\" -std=c99 -O2"
        self.log_output(f"Command: {compile_cmd}")
        success, stdout, stderr = self.run_command(compile_cmd)
        
        if success:
            self.log_output("✓ HiveIDE compiled to native executable!")
            self.log_output(f"Output: {exe_file}")
            self.log_output("🎵 Self-compilation successful - The Hive sings!")
        else:
            self.log_output(f"✗ Compilation failed: {stderr}")
            
    def self_recompile_loop(self):
        """Demonstrate recursive self-compilation"""
        self.log_output("=== 🔄 Self-Recompile Loop ===")
        self.log_output("Demonstrating HiveIDE compiling itself recursively...")
        
        # Compile HiveIDE.chorus
        self.compile_hive_ide()
        
        # Check if native executable exists
        exe_file = self.chorus_root / "HiveIDE_native.exe"
        if exe_file.exists():
            self.log_output("\n🎼 Native HiveIDE created successfully!")
            self.log_output("The language can now compile its own development environment.")
            self.log_output("Self-hosting achievement unlocked! 🏆")
            
            # Calculate file sizes for comparison
            try:
                exe_size = exe_file.stat().st_size
                self.log_output(f"Native executable size: {exe_size:,} bytes")
            except:
                pass
        else:
            self.log_output("✗ Self-recompile loop incomplete")
            
    def check_compiler_setup(self):
        """Check and report compiler setup status"""
        self.log_output("=== Compiler Setup Check ===")
        
        clang_path = self.find_clang()
        if clang_path:
            self.log_output(f"✓ Clang found: {clang_path}")
            # Test clang version
            try:
                result = subprocess.run([clang_path, "--version"], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    version_line = result.stdout.split('\n')[0]
                    self.log_output(f"  Version: {version_line}")
            except:
                pass
        else:
            self.log_output("✗ Clang not found")
            self.log_output("💡 To fix: Add MSYS2 bin directory to PATH")
            self.log_output("   Example: C:\\msys64\\clang64\\bin")
            
        # Check other compilers
        for compiler in ["gcc", "cl"]:
            success, _, _ = self.run_command(f"{compiler} --version")
            if success:
                self.log_output(f"✓ {compiler} available as fallback")
            else:
                self.log_output(f"✗ {compiler} not found")
            
    def run(self):
        # Show startup message
        self.log_output("🎵 HiveIDE - Chorus Development Environment")
        self.log_output("Ready for Chorus development and self-hosting compilation.")
        self.log_output("Use 'Self-Compile' to compile HiveIDE.chorus to native code.\n")
        
        self.root.mainloop()

if __name__ == "__main__":
    ide = HiveIDE()
    ide.run()