import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

ROOT_PATH = r"C:\users\greg\documents\work\projects\The Vale™\Seed™"
SUPPORTED_EXT = (".py", ".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".log")

# ----------------------------
# Core App
# ----------------------------

class ValeConsole(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Vale Console")
        self.geometry("1400x900")

        self.current_file = None

        self._build_layout()
        self._populate_tree()

    # ----------------------------
    # Layout
    # ----------------------------

    def _build_layout(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # Explorer
        self.tree = ttk.Treeview(self)
        self.tree.heading("#0", text="Seed™")
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        self.tree.grid(row=0, column=0, sticky="ns")

        # Editor
        editor_frame = ttk.Frame(self)
        editor_frame.grid(row=0, column=1, sticky="nsew")
        editor_frame.rowconfigure(0, weight=1)
        editor_frame.columnconfigure(0, weight=1)

        self.editor = tk.Text(
            editor_frame,
            wrap="none",
            undo=True,
            font=("Consolas", 11)
        )
        self.editor.grid(row=0, column=0, sticky="nsew")

        # Inspector
        self.inspector = tk.Text(
            self,
            width=30,
            state="disabled",
            background="#1e1e1e",
            foreground="#cccccc"
        )
        self.inspector.grid(row=0, column=2, sticky="ns")

        # Bottom console
        self.console = tk.Text(
            self,
            height=8,
            background="#111111",
            foreground="#aaaaaa",
            state="disabled"
        )
        self.console.grid(row=1, column=0, columnspan=3, sticky="ew")

        # Menu
        self._build_menu()

    def _build_menu(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Open File", command=self._open_file_dialog)
        file_menu.add_command(label="Save", command=self._save_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.quit)

        menubar.add_cascade(label="File", menu=file_menu)
        self.config(menu=menubar)

    # ----------------------------
    # File Explorer
    # ----------------------------

    def _populate_tree(self):
        self.tree.delete(*self.tree.get_children())
        self._insert_node("", ROOT_PATH)

    def _insert_node(self, parent, path):
        name = os.path.basename(path)
        node = self.tree.insert(parent, "end", text=name, open=False, values=[path])

        if os.path.isdir(path):
            for item in sorted(os.listdir(path)):
                full = os.path.join(path, item)
                if os.path.isdir(full) or full.endswith(SUPPORTED_EXT):
                    self._insert_node(node, full)

    def _on_tree_select(self, event):
        item = self.tree.focus()
        path = self._get_item_path(item)

        if path and os.path.isfile(path):
            self._open_file(path)

    def _get_item_path(self, item):
        try:
            parent = self.tree.parent(item)
            parts = [self.tree.item(item, "text")]
            while parent:
                parts.insert(0, self.tree.item(parent, "text"))
                parent = self.tree.parent(parent)
            return os.path.join(*parts)
        except Exception:
            return None

    # ----------------------------
    # File Ops
    # ----------------------------

    def _open_file(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                self.editor.delete("1.0", tk.END)
                self.editor.insert(tk.END, f.read())
            self.current_file = path
            self._log(f"Opened: {path}")
            self._update_inspector(path)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _open_file_dialog(self):
        path = filedialog.askopenfilename(initialdir=ROOT_PATH)
        if path:
            self._open_file(path)

    def _save_file(self):
        if not self.current_file:
            return
        try:
            with open(self.current_file, "w", encoding="utf-8") as f:
                f.write(self.editor.get("1.0", tk.END))
            self._log(f"Saved: {self.current_file}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ----------------------------
    # Inspector / Console
    # ----------------------------

    def _update_inspector(self, path):
        self.inspector.config(state="normal")
        self.inspector.delete("1.0", tk.END)
        self.inspector.insert(tk.END, f"Path:\n{path}\n\n")
        self.inspector.insert(tk.END, f"Size:\n{os.path.getsize(path)} bytes\n")
        self.inspector.config(state="disabled")

    def _log(self, msg):
        self.console.config(state="normal")
        self.console.insert(tk.END, msg + "\n")
        self.console.see(tk.END)
        self.console.config(state="disabled")


# ----------------------------
# Run
# ----------------------------

if __name__ == "__main__":
    app = ValeConsole()
    app.mainloop()
