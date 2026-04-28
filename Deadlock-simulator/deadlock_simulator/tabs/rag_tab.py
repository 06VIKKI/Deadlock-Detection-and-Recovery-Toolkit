import tkinter as tk
from tkinter import ttk, messagebox
from deadlock_simulator.core.rag_logic import RAGLogic
from deadlock_simulator.theme.theme_manager import theme_manager


class RAGTab:
    def __init__(self, parent):
        theme = theme_manager.get()

        self.frame = tk.Frame(parent, bg=theme["bg"])
        self.logic = RAGLogic()

        self.process_count = 0
        self.resource_count = 0

        # Layout
        self.left = tk.Frame(self.frame, bg=theme["bg"])
        self.left.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        self.right = tk.Frame(self.frame, bg=theme["bg"], width=320)
        self.right.pack(side="right", fill="y", padx=10, pady=10)

        # Canvas
        self.canvas = tk.Canvas(self.left, bg=theme["canvas"], highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.create_toolbar()
        self.create_info_panel()

    # -------------------------------------------------
    # 🎯 Toolbar (Professional Controls)
    # -------------------------------------------------
    def create_toolbar(self):
        bar = tk.Frame(self.left, bg="#2d2d2d", height=50)
        bar.pack(fill="x", pady=(0, 8))

        def btn(text, cmd):
            return tk.Button(
                bar,
                text=text,
                command=cmd,
                bg="#3a3a3a",
                fg="white",
                activebackground="#505050",
                relief="flat",
                padx=8,
                pady=4
            )

        btn("➕ Process", self.add_process).pack(side="left", padx=4)
        btn("➕ Resource", self.add_resource).pack(side="left", padx=4)

        self.pvar = tk.StringVar()
        self.rvar = tk.StringVar()

        self.pmenu = ttk.Combobox(bar, textvariable=self.pvar, width=6)
        self.rmenu = ttk.Combobox(bar, textvariable=self.rvar, width=6)
        self.pmenu.pack(side="left", padx=6)
        self.rmenu.pack(side="left", padx=6)

        btn("Request", self.request).pack(side="left", padx=4)
        btn("Allocate", self.allocate).pack(side="left", padx=4)

        btn("🧹 Clear", self.clear).pack(side="right", padx=4)
        btn("⚠ Check Deadlock", self.check_deadlock).pack(side="right", padx=4)

    # -------------------------------------------------
    # 📊 Right Panel (Advanced UI)
    # -------------------------------------------------
    def create_info_panel(self):
        theme = theme_manager.get()

        tk.Label(
            self.right,
            text="Deadlock Analyzer",
            font=("Segoe UI", 14, "bold"),
            bg=theme["bg"],
            fg="white"
        ).pack(pady=8)

        # Explanation Card
        self.explain_box = self.create_card("Explanation")

        # Solutions Card
        self.solution_box = self.create_card("Solutions")

    def create_card(self, title):
        frame = tk.Frame(self.right, bg="#2d2d2d")
        frame.pack(fill="x", pady=6)

        tk.Label(frame, text=title, bg="#2d2d2d", fg="#4fc3f7").pack(anchor="w", padx=6)

        text = tk.Text(
            frame,
            height=10,
            bg="#1e1e1e",
            fg="white",
            wrap="word",
            relief="flat"
        )
        text.pack(fill="both", padx=6, pady=4)

        return text

    # -------------------------------------------------
    # 🔹 Node Creation (Improved spacing)
    # -------------------------------------------------
    def add_process(self):
        self.process_count += 1
        name = f"P{self.process_count}"
        x, y = 120, 100 + self.process_count * 80

        self.logic.add_process(name, (x, y))
        self.draw_node("P", name, x, y)
        self.update_menu()

    def add_resource(self):
        self.resource_count += 1
        name = f"R{self.resource_count}"
        x, y = 420, 100 + self.resource_count * 80

        self.logic.add_resource(name, (x, y))
        self.draw_node("R", name, x, y)
        self.update_menu()

    def draw_node(self, typ, name, x, y):
        if typ == "P":
            self.canvas.create_oval(x-25, y-25, x+25, y+25, fill="#4CAF50")
        else:
            self.canvas.create_rectangle(x-25, y-25, x+25, y+25, fill="#2196F3")

        self.canvas.create_text(x, y, text=name, fill="white")

    def update_menu(self):
        items = list(self.logic.nodes.keys())
        self.pmenu["values"] = [i for i in items if i.startswith("P")]
        self.rmenu["values"] = [i for i in items if i.startswith("R")]

    # -------------------------------------------------
    # 🔗 Edges
    # -------------------------------------------------
    def request(self):
        p, r = self.pvar.get(), self.rvar.get()
        if not p or not r:
            messagebox.showwarning("Error", "Select process and resource")
            return

        x1, y1 = self.logic.nodes[p]
        x2, y2 = self.logic.nodes[r]

        self.canvas.create_line(x1, y1, x2, y2, arrow=tk.LAST)
        self.logic.add_request(p, r)

    def allocate(self):
        p, r = self.pvar.get(), self.rvar.get()
        if not p or not r:
            messagebox.showwarning("Error", "Select process and resource")
            return

        x1, y1 = self.logic.nodes[r]
        x2, y2 = self.logic.nodes[p]

        self.canvas.create_line(x1, y1, x2, y2, arrow=tk.LAST, fill="#ff5252")
        self.logic.add_allocation(r, p)

    # -------------------------------------------------
    # 🚨 Deadlock Check (Advanced Output)
    # -------------------------------------------------
    def check_deadlock(self):
        cycle = self.logic.find_cycle()

        self.explain_box.delete("1.0", tk.END)
        self.solution_box.delete("1.0", tk.END)

        if not cycle:
            messagebox.showinfo("System Safe", "✅ No Deadlock Found")
            self.explain_box.insert("1.0", "System is SAFE.\nNo circular wait.")
            return

        explanation = self.logic.explain_deadlock(cycle)
        solutions = self.logic.suggest_solutions(cycle)

        self.explain_box.insert("1.0", explanation)

        for i, s in enumerate(solutions, 1):
            self.solution_box.insert(tk.END, f"{i}. {s}\n")

        messagebox.showerror(
            "⚠ Deadlock Detected",
            f"Cycle: {' → '.join(cycle)}\n\nCheck right panel."
        )

    # -------------------------------------------------
    # 🧹 Clear Everything
    # -------------------------------------------------
    def clear(self):
        self.logic.clear()
        self.canvas.delete("all")

        self.process_count = 0
        self.resource_count = 0

        self.explain_box.delete("1.0", tk.END)
        self.solution_box.delete("1.0", tk.END)



class RAGTab:
    def __init__(self, parent):
        theme = theme_manager.get()

        self.frame = tk.Frame(parent, bg=theme["bg"])
        self.logic = RAGLogic()
        self.process_count = 0
        self.resource_count = 0

        self.left = tk.Frame(self.frame, bg=theme["bg"])
        self.left.pack(side="left", fill="both", expand=True)

        self.right = tk.Frame(self.frame, bg=theme["bg"], width=300)
        self.right.pack(side="right", fill="y")

        self.canvas = tk.Canvas(self.left, bg=theme["canvas"])
        self.canvas.pack(fill="both", expand=True)

        self.create_controls()
        self.create_info_panel()

    # -------------------------------
    def create_controls(self):
        bar = tk.Frame(self.left)
        bar.pack(fill="x")

        tk.Button(bar, text="Add Process", command=self.add_process).pack(side="left")
        tk.Button(bar, text="Add Resource", command=self.add_resource).pack(side="left")

        self.pvar = tk.StringVar()
        self.rvar = tk.StringVar()

        self.pmenu = ttk.Combobox(bar, textvariable=self.pvar, width=5)
        self.rmenu = ttk.Combobox(bar, textvariable=self.rvar, width=5)

        self.pmenu.pack(side="left")
        self.rmenu.pack(side="left")

        tk.Button(bar, text="Request", command=self.request).pack(side="left")
        tk.Button(bar, text="Allocate", command=self.allocate).pack(side="left")

        tk.Button(bar, text="Check Deadlock", command=self.check_deadlock).pack(side="right")

        tk.Button(bar, text="Input Mode", command=self.open_input_window).pack(side="right")

    # -------------------------------
    def create_info_panel(self):
        theme = theme_manager.get()

        tk.Label(self.right, text="Explanation", bg=theme["bg"], fg="white").pack()
        self.explain_box = tk.Text(self.right, height=12)
        self.explain_box.pack()

        tk.Label(self.right, text="Solutions", bg=theme["bg"], fg="white").pack()
        self.solution_box = tk.Text(self.right, height=12)
        self.solution_box.pack()

    # -------------------------------
    def add_process(self):
        self.process_count += 1
        name = f"P{self.process_count}"
        x, y = 120, 100 + self.process_count * 80

        self.logic.add_process(name, (x, y))
        self.canvas.create_oval(x-25, y-25, x+25, y+25, fill="green")
        self.canvas.create_text(x, y, text=name)

        self.update_menu()

    def add_resource(self):
        self.resource_count += 1
        name = f"R{self.resource_count}"
        x, y = 400, 100 + self.resource_count * 80

        self.logic.add_resource(name, (x, y))
        self.canvas.create_rectangle(x-25, y-25, x+25, y+25, fill="blue")
        self.canvas.create_text(x, y, text=name)

        self.update_menu()

    def update_menu(self):
        items = list(self.logic.nodes.keys())
        self.pmenu["values"] = [i for i in items if i.startswith("P")]
        self.rmenu["values"] = [i for i in items if i.startswith("R")]

    # -------------------------------
    def request(self):
        p = self.pvar.get()
        r = self.rvar.get()

        x1, y1 = self.logic.nodes[p]
        x2, y2 = self.logic.nodes[r]

        self.canvas.create_line(x1, y1, x2, y2, arrow=tk.LAST)
        self.logic.add_request(p, r)

    def allocate(self):
        p = self.pvar.get()
        r = self.rvar.get()

        x1, y1 = self.logic.nodes[r]
        x2, y2 = self.logic.nodes[p]

        self.canvas.create_line(x1, y1, x2, y2, arrow=tk.LAST, fill="red")
        self.logic.add_allocation(r, p)

    # -------------------------------
    def check_deadlock(self):
        cycle = self.logic.find_cycle()

        self.explain_box.delete("1.0", tk.END)
        self.solution_box.delete("1.0", tk.END)

        if not cycle:
            messagebox.showinfo("Safe", "No Deadlock")
            return

        explanation = self.logic.explain_deadlock(cycle)
        solutions = self.logic.suggest_solutions(cycle)

        self.explain_box.insert("1.0", explanation)

        for i, s in enumerate(solutions, 1):
            self.solution_box.insert(tk.END, f"{i}. {s}\n")

        messagebox.showerror("Deadlock", f"Deadlock detected:\n{' → '.join(cycle)}")

    # -------------------------------
    def open_input_window(self):
        win = tk.Toplevel(self.frame)
        win.title("Input Mode")

        text = tk.Text(win, height=10)
        text.pack()

        output = tk.Text(win, height=10)
        output.pack()

        def run():
            self.logic.load_from_text(text.get("1.0", tk.END))
            cycle = self.logic.find_cycle()

            output.delete("1.0", tk.END)

            if not cycle:
                output.insert("1.0", "Safe")
                return

            output.insert("1.0", "Deadlock:\n" + " → ".join(cycle))

        tk.Button(win, text="Run", command=run).pack()