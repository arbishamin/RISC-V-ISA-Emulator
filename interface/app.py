"""Desktop CPU dashboard for the sequential RV32I teaching simulator."""
from collections import deque
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from assembler.assembler import Assembler
from assembler.disassembler import disassemble
from cpu.processor import Processor, REGISTER_ALU, IMMEDIATE_ALU, LOADS, STORES, BRANCHES
from config import MEMORY_SIZE
from interface.learning import LearningView
import re

ROOT = Path(__file__).resolve().parent.parent
BG, CARD, EDGE = "#101521", "#1b2333", "#303c50"
INK, MUTED, TEAL, BLUE = "#e8eef9", "#a2b1c8", "#51d5bd", "#72aaff"
MONO = ("Consolas", 10)


class EmulatorGUI:
    def __init__(self, root):
        self.root = root
        root.title("RV32 Architecture Lab")
        width = min(1440, root.winfo_screenwidth() - 36)
        height = min(850, root.winfo_screenheight() - 85)
        root.geometry(f"{width}x{height}")
        root.minsize(1000, 620)
        root.configure(bg=BG)
        self.cpu, self.asm = Processor(), Assembler()
        self.codes, self.lines, self.breakpoints = [], [], set()
        self.dirty, self.active, self.token = True, False, 0
        self.animation = 0
        self.path = None
        self.history = deque(maxlen=200)
        self.pending = deque(maxlen=200)
        self.examples = sorted((ROOT / "examples").glob("*.asm"))
        self.state = tk.StringVar(value="Ready")
        self.pc = tk.StringVar(value="0x00000000")
        self.speed = tk.IntVar(value=65)
        self.address = tk.StringVar(value="0x200")
        self.example = tk.StringVar(value=self.examples[0].stem if self.examples else "")
        self._styles()
        self._build()
        if self.examples:
            self.load_example()
        self.refresh()
        root.bind("<F5>", lambda e: self.run())
        root.bind("<F10>", lambda e: self.step())
        root.bind("<Escape>", lambda e: self.pause())
        root.protocol("WM_DELETE_WINDOW", self.close)

    def _styles(self):
        s = ttk.Style(self.root)
        s.theme_use("clam")
        s.configure(".", background=BG, foreground=INK, font=("Segoe UI", 10))
        s.configure("Card.TFrame", background=CARD)
        s.configure("Card.TLabel", background=CARD, foreground=INK)
        s.configure("Hint.TLabel", background=CARD, foreground=MUTED, font=("Segoe UI", 9))
        s.configure("Title.TLabel", font=("Segoe UI", 20, "bold"))
        s.configure("Section.TLabel", background=CARD, font=("Segoe UI", 11, "bold"))
        s.configure("Stage.TLabel", background=EDGE, foreground=TEAL, padding=(8, 6),
                    font=("Segoe UI", 10, "bold"))
        s.configure("Active.Stage.TLabel", background=TEAL, foreground=BG)
        s.configure("TButton", background=EDGE, padding=(10, 7))
        s.map("TButton", background=[("active", "#425570")])
        s.configure("Run.TButton", background=TEAL, foreground=BG)
        s.map("Run.TButton", background=[("active", "#82e4d3")])
        s.configure("Treeview", background=CARD, fieldbackground=CARD, foreground=INK,
                    rowheight=23, font=MONO)
        s.configure("Treeview.Heading", background=EDGE, foreground=MUTED, font=("Segoe UI", 9, "bold"))
        s.map("Treeview", background=[("selected", "#315574")])
        s.configure("TNotebook", background=CARD)
        s.configure("TNotebook.Tab", background=EDGE, padding=(9, 5))
        s.map("TNotebook.Tab", background=[("selected", CARD)])
        s.configure("TCombobox", fieldbackground=CARD, background=EDGE, foreground=INK,
                    arrowcolor=INK)
        s.map("TCombobox", fieldbackground=[("readonly", CARD)], foreground=[("readonly", INK)])
        s.configure("Horizontal.TScale", background=BG, troughcolor=EDGE)

    def card(self, parent, title):
        frame = ttk.Frame(parent, style="Card.TFrame", padding=10)
        ttk.Label(frame, text=title, style="Section.TLabel").pack(anchor="w", pady=(0, 8))
        return frame

    def tree(self, parent, cols, widths, height=8):
        box = ttk.Frame(parent, style="Card.TFrame")
        box.pack(fill="both", expand=True)
        tree = ttk.Treeview(box, columns=cols, show="headings", height=height)
        for col, width in zip(cols, widths):
            tree.heading(col, text=col)
            tree.column(col, width=width, minwidth=32, anchor="center")
        scroll = ttk.Scrollbar(box, command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        tree.pack(fill="both", expand=True)
        tree.tag_configure("current", background="#28554f")
        return tree

    def _build(self):
        self.pages = ttk.Notebook(self.root)
        self.pages.pack(fill="both", expand=True)
        self.dashboard = ttk.Frame(self.pages)
        self.pages.add(self.dashboard, text="Dashboard")
        head = ttk.Frame(self.dashboard, padding=(16, 10))
        head.pack(fill="x")
        ttk.Label(head, text="RV32 Architecture Lab", style="Title.TLabel").pack(side="left")
        ttk.Label(head, text="   /   Sequential ISA simulator", foreground=MUTED).pack(side="left")
        ttk.Label(head, textvariable=self.state, foreground=TEAL).pack(side="right")
        ttk.Label(head, textvariable=self.pc, font=MONO).pack(side="right", padx=18)
        bar = ttk.Frame(self.dashboard, padding=(16, 2, 16, 10))
        bar.pack(fill="x")
        for title, fn, style in [("Assemble", self.assemble, "TButton"), ("Run  F5", self.run, "Run.TButton"),
                                 ("Step  F10", self.step, "TButton"), ("Pause", self.pause, "TButton"),
                                 ("Reset", self.reset, "TButton"), ("Clear", self.clear, "TButton")]:
            ttk.Button(bar, text=title, command=fn, style=style).pack(side="left", padx=(0, 5))
        ttk.Label(bar, text="Speed", foreground=MUTED).pack(side="right")
        ttk.Scale(bar, from_=1, to=100, variable=self.speed, length=95).pack(side="right", padx=6)
        ttk.Button(bar, text="Load example", command=self.load_example).pack(side="right", padx=5)
        ttk.Combobox(bar, textvariable=self.example, state="readonly", width=12,
                     values=[p.stem for p in self.examples]).pack(side="right")
        body = ttk.Frame(self.dashboard, padding=(12, 0, 12, 8))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=4, uniform="cols", minsize=315)
        body.columnconfigure(1, weight=5, uniform="cols", minsize=390)
        body.columnconfigure(2, weight=3, uniform="cols", minsize=230)
        body.rowconfigure(0, weight=1)
        left = ttk.Frame(body)
        mid = ttk.Frame(body)
        right = ttk.Frame(body)
        for i, frame in enumerate((left, mid, right)):
            frame.grid(row=0, column=i, sticky="nsew", padx=4)
        editor = self.card(left, "01  Assembly editor")
        editor.pack(fill="both", expand=True, pady=(0, 7))
        tools = ttk.Frame(editor, style="Card.TFrame")
        tools.pack(fill="x", pady=(0, 5))
        ttk.Button(tools, text="Open", command=self.open_file).pack(side="left")
        ttk.Button(tools, text="Save", command=self.save_file).pack(side="left", padx=4)
        self.source = tk.Text(editor, bg=BG, fg=INK, insertbackground=TEAL, font=MONO, height=10,
                              relief="flat", padx=8, pady=8, undo=True, wrap="none")
        self.source.pack(fill="both", expand=True)
        self.source.tag_configure("current", background="#28554f")
        self.source.bind("<<Modified>>", self.modified)
        machine = self.card(left, "02  Machine code")
        machine.pack(side="bottom", fill="x", before=editor)
        ttk.Label(machine, text="Double-click a row for a breakpoint", style="Hint.TLabel").pack(anchor="w")
        self.listing = self.tree(machine, ("BP", "PC", "Hex", "Decoded"), (32, 65, 80, 145), 5)
        self.listing.bind("<Double-1>", self.breakpoint)
        self.listing.bind("<<TreeviewSelect>>", self.show_binary)
        self.binary = tk.StringVar(value="Select a word to view binary")
        ttk.Label(machine, textvariable=self.binary, style="Hint.TLabel", font=MONO,
                  wraplength=300).pack(anchor="w", pady=(5, 0))
        ttk.Button(machine, text="Export machine code", command=self.export_code).pack(anchor="w", pady=(4, 0))
        stages = self.card(mid, "03  CPU execution cycle")
        stages.pack(fill="x", pady=(0, 7))
        ttk.Label(stages, text="Last committed instruction  ·  sequential stages", style="Hint.TLabel").pack(anchor="w")
        self.stage_values = []
        self.stage_labels = []
        for title in ("FETCH", "DECODE", "EXECUTE", "WRITE BACK"):
            row = ttk.Frame(stages, style="Card.TFrame")
            row.pack(fill="x", pady=3)
            label = ttk.Label(row, text=title, style="Stage.TLabel", width=12)
            label.pack(side="left")
            self.stage_labels.append(label)
            var = tk.StringVar(value="—")
            self.stage_values.append(var)
            ttk.Label(row, textvariable=var, style="Card.TLabel", font=MONO,
                      wraplength=260).pack(side="left", padx=8)
        statecard = self.card(mid, "04  Machine state")
        statecard.pack(fill="both", expand=True)
        tabs = ttk.Notebook(statecard)
        tabs.pack(fill="both", expand=True)
        regs, mem, trace = [ttk.Frame(tabs, style="Card.TFrame", padding=6) for _ in range(3)]
        for page, title in [(regs, "Registers"), (mem, "Memory"), (trace, "Trace")]:
            tabs.add(page, text=title)
        self.regs = self.tree(regs, ("Register", "Value", "Hex"), (75, 100, 100))
        memrow = ttk.Frame(mem, style="Card.TFrame")
        memrow.pack(fill="x", pady=(0, 5))
        ttk.Label(memrow, text="Address", style="Card.TLabel").pack(side="left")
        ttk.Entry(memrow, textvariable=self.address, width=10).pack(side="left", padx=5)
        ttk.Button(memrow, text="Go", command=self.memory_view).pack(side="left")
        self.memory = self.tree(mem, ("Address", "Hex word", "Signed", "Access"), (75, 85, 75, 65))
        self.trace = self.tree(trace, ("Step", "PC", "Instruction", "Next PC"), (55, 75, 100, 75))
        stats = self.card(right, "05  Execution statistics")
        stats.pack(fill="x", pady=(0, 7))
        self.stats = self.tree(stats, ("Metric", "Value"), (145, 55), 7)
        details = self.card(right, "06  Control unit / ALU")
        details.pack(fill="x", pady=(0, 7))
        self.details = tk.StringVar(value="No instruction executed")
        ttk.Label(details, textvariable=self.details, style="Card.TLabel", font=MONO,
                  justify="left", wraplength=220).pack(anchor="w")
        log = self.card(right, "07  Event log")
        log.pack(fill="both", expand=True)
        self.logbox = tk.Text(log, bg=BG, fg=MUTED, font=MONO, relief="flat", height=5,
                              wrap="word", state="disabled")
        self.logbox.pack(fill="both", expand=True)
        self.learning = LearningView(self.pages, self.step)
        self.pages.add(self.learning.frame, text="Learn CPU")

    def log(self, msg):
        self.logbox.configure(state="normal")
        self.logbox.insert("end", msg + "\n")
        self.logbox.see("end")
        self.logbox.configure(state="disabled")

    def modified(self, event=None):
        if self.source.edit_modified():
            self.source.tag_remove("error", "1.0", "end")
            self.dirty, self.active = True, False
            self.state.set("Source changed · assemble")
            self.source.edit_modified(False)

    def set_source(self, text):
        self.active, self.dirty = False, True
        self.source.delete("1.0", "end")
        self.source.insert("1.0", text)
        self.source.edit_modified(False)
        self.state.set("Source loaded · assemble")

    def load_example(self):
        path = ROOT / "examples" / (self.example.get() + ".asm")
        if path.is_file():
            self.set_source(path.read_text(encoding="utf-8"))
            self.path = None
            self.log("Loaded " + path.name)

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[("Assembly", "*.asm"), ("All files", "*.*")])
        if path:
            try:
                self.set_source(Path(path).read_text(encoding="utf-8"))
                self.path = Path(path)
            except OSError as exc:
                messagebox.showerror("Open", str(exc))

    def save_file(self):
        path = filedialog.asksaveasfilename(defaultextension=".asm", initialfile=self.path.name if self.path else "program.asm")
        if path:
            try:
                Path(path).write_text(self.source.get("1.0", "end-1c"), encoding="utf-8")
                self.path = Path(path)
            except OSError as exc:
                messagebox.showerror("Save", str(exc))

    def export_code(self):
        if self.dirty or not self.codes:
            self.state.set("Assemble before exporting")
            return
        path = filedialog.asksaveasfilename(defaultextension=".hex", filetypes=[
            ("Hexadecimal words", "*.hex"), ("Binary words", "*.bin.txt")])
        if path:
            try:
                binary = path.lower().endswith(".bin.txt")
                Path(path).write_text("".join((f"{word:032b}" if binary else f"{word:08X}") + "\n"
                                               for word in self.codes), encoding="utf-8")
                self.log("Exported " + Path(path).name)
            except OSError as exc:
                messagebox.showerror("Export", str(exc))

    def clear(self):
        self.set_source("")
        self.path = None
        self.codes, self.lines = [], []
        self.breakpoints.clear()
        self.reset()

    def assemble(self):
        self.active = False
        try:
            codes = self.asm.assemble(self.source.get("1.0", "end-1c"))
            if not codes:
                raise ValueError("Enter at least one instruction.")
            self.codes, self.lines = codes, self.asm.source_lines[:]
            self.breakpoints.clear()
            self.dirty = False
            self.reset()
            self.state.set("Program loaded")
            self.log(f"Assembled {len(codes)} instructions.")
        except Exception as exc:
            self.dirty = True
            self.state.set("Assembly failed")
            self.log(str(exc))
            match = re.search(r"Line (\d+)", str(exc))
            if match:
                self.source.tag_remove("error", "1.0", "end")
                self.source.tag_configure("error", background="#65333d")
                line = int(match[1])
                self.source.tag_add("error", f"{line}.0", f"{line}.end")
                self.source.see(f"{line}.0")
            messagebox.showerror("Assembly error", str(exc))

    def reset(self):
        self.active = False
        self.animation += 1
        for label in self.stage_labels:
            label.configure(style="Stage.TLabel")
        self.learning.animation += 1
        self.learning.active_node = None
        self.cpu = Processor()
        if not self.dirty:
            self.cpu.load_program(self.codes)
        self.history.clear()
        self.pending.clear()
        self.listing.delete(*self.listing.get_children())
        if not self.dirty:
            for i, word in enumerate(self.codes):
                self.listing.insert("", "end", iid=str(i * 4), values=(
                    "●" if i * 4 in self.breakpoints else "", f"{i * 4:04X}", f"{word:08X}", disassemble(word)))
        self.binary.set("Select a word to view binary")
        self.learning.cpu = self.cpu
        self.learning.set_program(self.codes if not self.dirty else [])
        self.state.set("Reset" if not self.dirty else "Assemble to begin")
        self.refresh()

    def ready(self):
        if self.dirty or not self.codes:
            self.state.set("Assemble to begin")
            return False
        return True

    def execute(self):
        try:
            result = self.cpu.step()
            if result == "End of program":
                self.active = False
                self.state.set("Finished")
                self.log(f"Finished · {self.cpu.instructions} instructions")
                return False
            c = self.cpu.last_cycle
            self.pending.append((self.cpu.instructions, f"{c['pc']:08X}", c["decoded"]["mnemonic"],
                                 f"{c['next_pc']:08X}"))
            return True
        except Exception as exc:
            self.active = False
            self.state.set("Execution error")
            self.log(str(exc))
            return False

    def step(self):
        if self.active or not self.ready():
            return
        executed = self.execute()
        if executed:
            self.state.set("Stepped")
        self.refresh()
        if executed:
            self.animate_stages()
            if self.pages.select() == str(self.learning.frame):
                self.learning.replay()

    def animate_stages(self):
        """Replay explanatory stages after a committed step."""
        self.animation += 1
        token = self.animation
        def show(index):
            if token != self.animation:
                return
            for i, label in enumerate(self.stage_labels):
                label.configure(style="Active.Stage.TLabel" if i == index else "Stage.TLabel")
            if index < len(self.stage_labels):
                self.root.after(350, lambda: show(index + 1))
        show(0)

    def run(self):
        if self.active or not self.ready():
            return
        self.animation += 1
        self.learning.animation += 1
        self.learning.active_node = None
        self.learning.draw()
        for label in self.stage_labels:
            label.configure(style="Stage.TLabel")
        self.skip = self.cpu.pc if self.state.get() == "Breakpoint" else None
        self.active = True
        self.token += 1
        self.state.set("Running")
        self.root.after(1, lambda t=self.token: self.tick(t))

    def tick(self, token):
        if not self.active or token != self.token:
            return
        speed = self.speed.get()
        for _ in range(1 + speed // 4):
            if self.cpu.pc in self.breakpoints and self.cpu.pc != self.skip:
                self.active = False
                self.state.set("Breakpoint")
                self.log(f"Breakpoint at {self.cpu.pc:#x}")
                break
            self.skip = None
            if self.cpu.instructions >= 100000:
                self.active = False
                self.state.set("Execution limit")
                break
            if not self.execute():
                break
        self.refresh()
        if self.active:
            self.root.after(max(10, 260 - speed * 2), lambda: self.tick(token))

    def pause(self):
        if self.active:
            self.active = False
            self.state.set("Paused")
            self.refresh()

    def breakpoint(self, event):
        item = self.listing.identify_row(event.y)
        if item:
            pc = int(item)
            if pc in self.breakpoints:
                self.breakpoints.remove(pc)
            else:
                self.breakpoints.add(pc)
            values = list(self.listing.item(item, "values"))
            values[0] = "●" if pc in self.breakpoints else ""
            self.listing.item(item, values=values)

    def show_binary(self, event=None):
        selected = self.listing.selection()
        if selected:
            word = self.codes[int(selected[0]) // 4]
            self.binary.set(" ".join(f"{word:032b}"[i:i+4] for i in range(0, 32, 4)))

    def memory_view(self):
        try:
            start = int(self.address.get(), 0)
            if start < 0 or start >= MEMORY_SIZE or start % 4:
                raise ValueError
        except ValueError:
            self.state.set("Use an aligned address within memory")
            return
        self.memory.delete(*self.memory.get_children())
        access = self.cpu.memory.last_access
        for addr in range(start, min(start + 64, MEMORY_SIZE), 4):
            val = self.cpu.memory.read_word(addr)
            action = access[0] if access and addr <= access[1] < addr + 4 else ""
            self.memory.insert("", "end", values=(f"{addr:04X}", f"{val & 0xffffffff:08X}", val, action))

    def refresh(self):
        c = self.cpu.last_cycle
        self.learning.update(self.cpu)
        self.pc.set(f"PC  0x{self.cpu.pc:08X}")
        self.regs.delete(*self.regs.get_children())
        for name, value in self.cpu.registers.dump().items():
            self.regs.insert("", "end", values=(name, value, f"{value & 0xffffffff:08X}"))
        self.memory_view()
        self.source.tag_remove("current", "1.0", "end")
        for item in self.listing.get_children():
            self.listing.item(item, tags=("current",) if int(item) == self.cpu.pc else ())
        if not self.dirty and self.cpu.pc // 4 < len(self.lines) and self.cpu.pc >= 0:
            line = self.lines[self.cpu.pc // 4]
            self.source.tag_add("current", f"{line}.0", f"{line}.end")
            if self.listing.exists(str(self.cpu.pc)):
                self.listing.see(str(self.cpu.pc))
        while self.pending:
            self.history.append(self.pending.popleft())
        self.trace.delete(*self.trace.get_children())
        for row in self.history:
            self.trace.insert("", "end", values=row)
        if self.trace.get_children():
            self.trace.see(self.trace.get_children()[-1])
        self.stats.delete(*self.stats.get_children())
        metrics = [("Instructions", self.cpu.instructions),
                   ("ALU instructions", sum(self.cpu.counts[x] for x in REGISTER_ALU | set(IMMEDIATE_ALU))),
                   ("Loads", self.cpu.reads), ("Stores", self.cpu.writes),
                   ("Branches", sum(self.cpu.counts[x] for x in BRANCHES)),
                   ("Jumps", self.cpu.counts["JAL"] + self.cpu.counts["JALR"]),
                   ("Taken transfers", self.cpu.taken_branches)]
        for row in metrics:
            self.stats.insert("", "end", values=row)
        if not c:
            for var in self.stage_values:
                var.set("—")
            self.details.set("No instruction executed")
            return
        d, word = c["decoded"], c["word"]
        self.stage_values[0].set(f"{c['pc']:08X}  ·  {word:08X}")
        self.stage_values[1].set(disassemble(word))
        self.stage_values[2].set(" · ".join(map(str, c["alu"])) if c["alu"] else "Jump / link")
        self.stage_values[3].set(f"x{c['writeback'][0]} ← {c['writeback'][1]}" if c["writeback"]
                                 else (str(c["memory"]) if c["memory"] else "PC updated"))
        self.details.set(f"Op      {d['mnemonic']}\nOpcode  {word & 0x7f:07b}\n"
                         f"funct3  {(word >> 12) & 7:03b}\n"
                         f"bits31:25 {(word >> 25) & 0x7f:07b}\n"
                         f"ALU     {c['alu'][0] if c['alu'] else '—'}\n"
                         f"Next PC {c['next_pc']:08X}")

    def close(self):
        self.active = False
        self.root.destroy()


def start_gui():
    root = tk.Tk()
    EmulatorGUI(root)
    root.mainloop()
