"""Interactive architecture diagram, lessons, bit inspector and viva notes."""
import tkinter as tk
from tkinter import ttk
from interface.bit_inspector import describe_word
from assembler.disassembler import disassemble

BG, CARD, EDGE = "#101521", "#1b2333", "#303c50"
INK, MUTED, TEAL, BLUE = "#e8eef9", "#a2b1c8", "#51d5bd", "#72aaff"

COMPONENTS = {
    "PC": ("Program counter", "The PC holds the address of the next instruction to fetch. Most instructions advance it by 4 bytes. Branches and jumps can select another address."),
    "Instruction memory": ("Instruction memory", "Fetch reads a 32-bit word at the PC. In this simulator, instructions and data share the same 4 KiB memory."),
    "Control unit": ("Control unit", "The decoder reads the opcode and other fields to identify the operation and its operands."),
    "Register file": ("Register file", "The CPU has 32 registers, x0 through x31. Instructions read source registers and may write a destination. x0 always reads as zero."),
    "ALU": ("Arithmetic logic unit", "The ALU performs arithmetic, bit operations and comparisons. It also calculates addresses for loads and stores."),
    "Data memory": ("Data memory", "Loads read data from an address. Stores write bytes, halfwords or words. This view shares its backing memory with instructions."),
    "Write back": ("Write back", "An instruction can write its result to a destination register. Stores and branches do not write a general-purpose register."),
}
NODES = {
    "PC": (25, 28, 165, 83), "Instruction memory": (220, 28, 400, 83),
    "Control unit": (474, 28, 654, 83), "Register file": (220, 137, 400, 192),
    "ALU": (474, 137, 654, 192), "Data memory": (474, 246, 654, 301),
    "Write back": (220, 246, 400, 301),
}
EDGES = [
    (165, 55, 220, 55), (400, 55, 474, 55),
    (564, 83, 564, 108, 310, 108, 310, 137),
    (400, 164, 474, 164), (564, 192, 564, 246),
    (474, 273, 400, 273), (310, 246, 310, 192),
    (474, 181, 438, 181, 438, 230, 382, 230, 382, 246),
]
LESSONS = [
    ("1 · Architecture", "A CPU reads instructions and changes its state. Registers hold small working values. Memory holds bytes. The PC points to the next instruction.\n\nTry it: load arithmetic, assemble, and step once. Watch x1 and PC."),
    ("2 · RISC-V", "An ISA defines the instructions a processor understands. RV32I uses 32-bit registers and 32-bit base instructions. This simulator implements a subset.\n\nTry it: select a machine-code row and inspect its fields in Bits."),
    ("3 · Assembly", "Assembly names operations and registers. ADDI adds an immediate to a register. ADD combines two registers.\n\nTry it: change 10 to 12 in the arithmetic example, assemble again, and run."),
    ("4 · Assembler", "The assembler parses operands, resolves labels and encodes each instruction into a word. Branch offsets are relative to the current PC.\n\nTry it: load loops and inspect the branch's decoded offset."),
    ("5 · Components", "The control unit identifies the operation. Registers supply operands. The ALU computes a result or address. Memory handles loads and stores. Write back updates a register when needed.\n\nTry it: click each block in the diagram."),
    ("6 · Execution", "Each step fetches, decodes and executes one instruction, then commits its changes. The stage display explains that completed instruction.\n\nTry it: step through a branch and compare the previous and next PC."),
    ("7 · Project", "The assembler lives in assembler/, CPU components in cpu/, and the dashboard in interface/. The tests/ folder checks behavior.\n\nTry it: run the factorial example and inspect the trace and x2."),
]
VIVA = [
    ("What is an ISA?", "An instruction set architecture defines the software-visible instructions, registers and behavior of a processor."),
    ("What does x0 do?", "x0 always reads as zero. Writes to x0 are ignored."),
    ("What is the PC?", "The program counter holds the address of the next instruction to fetch."),
    ("What does the ALU do?", "It performs arithmetic, logic, shifts and comparisons, and helps calculate addresses."),
    ("What is a branch?", "A branch compares operands and may change the next PC to a PC-relative target."),
    ("What is sign extension?", "It copies the sign bit into the upper bits so a smaller signed value keeps its value in a 32-bit register."),
    ("What does the assembler do?", "It converts assembly instructions into machine words and resolves labels."),
    ("Is this a pipeline?", "This simulator executes instructions sequentially. The stage display explains each committed instruction."),
    ("How is memory organized?", "The simulator uses 4 KiB of shared little-endian byte-addressable memory for code and data."),
    ("How do you verify it?", "Use known encodings, unit tests and example programs. Inspect registers, memory and trace against expected results."),
]


class LearningView:
    def __init__(self, parent, step):
        self.frame = ttk.Frame(parent, padding=14)
        self.step = step
        self.selected = "PC"
        self.active_node = None
        self.animation = 0
        self.cpu = None
        self.codes = []
        self.last_word = None
        self.example = tk.StringVar(value="")
        self.title = tk.StringVar()
        self.explanation = tk.StringVar()
        self.bit_summary = tk.StringVar(value="Assemble a program on the dashboard to inspect a word.")
        self.lesson_text = tk.StringVar()
        self.viva_text = tk.StringVar()
        self._build()
        self.select_node("PC")
        self.lesson_list.selection_set(0)
        self.viva_list.selection_set(0)
        self.show_lesson()
        self.show_viva()

    def _build(self):
        ttk.Label(self.frame, text="Learn CPU", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self.frame, text="Explore the architecture and follow your program one instruction at a time.",
                  foreground=MUTED).pack(anchor="w", pady=(0, 12))
        body = ttk.Frame(self.frame)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)
        left = ttk.Frame(body, style="Card.TFrame", padding=12)
        right = ttk.Frame(body, style="Card.TFrame", padding=12)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        right.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        ttk.Label(left, text="CPU architecture", style="Section.TLabel").pack(anchor="w")
        ttk.Label(left, text="Select any block to explore it. Arrows show conceptual data and control paths.",
                  style="Hint.TLabel", wraplength=550).pack(anchor="w", pady=(2, 6))
        self.canvas = tk.Canvas(left, bg=BG, height=300, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.draw())
        for name in NODES:
            self.canvas.tag_bind(name, "<Button-1>", lambda e, n=name: self.click_node(n))
            self.canvas.tag_bind(name, "<Enter>", lambda e: self.canvas.configure(cursor="hand2"))
            self.canvas.tag_bind(name, "<Leave>", lambda e: self.canvas.configure(cursor=""))
        title = ttk.Label(left, textvariable=self.title, style="Section.TLabel")
        explanation = ttk.Label(left, textvariable=self.explanation, style="Card.TLabel", wraplength=580,
                                justify="left")
        example = ttk.Label(left, textvariable=self.example, style="Hint.TLabel", wraplength=580, justify="left")
        actions = ttk.Frame(left, style="Card.TFrame")
        actions.pack(side="bottom", fill="x", pady=(4, 0), before=self.canvas)
        example.pack(side="bottom", anchor="w", pady=6, before=self.canvas)
        explanation.pack(side="bottom", anchor="w", before=self.canvas)
        title.pack(side="bottom", anchor="w", pady=(10, 3), before=self.canvas)
        ttk.Button(actions, text="Step program", command=self.step).pack(side="left")
        ttk.Button(actions, text="Replay flow", command=self.replay).pack(side="left", padx=6)
        tabs = ttk.Notebook(right)
        tabs.pack(fill="both", expand=True)
        lessons, bits, viva = [ttk.Frame(tabs, style="Card.TFrame", padding=8) for _ in range(3)]
        for page, name in [(lessons, "Lessons"), (bits, "Bits"), (viva, "Viva")]:
            tabs.add(page, text=name)
        self.lesson_list = self._list(lessons, [x[0] for x in LESSONS], self.show_lesson, 7)
        ttk.Label(lessons, textvariable=self.lesson_text, style="Card.TLabel", wraplength=360,
                  justify="left").pack(anchor="w", pady=12)
        ttk.Label(bits, text="Instruction word", style="Section.TLabel").pack(anchor="w")
        self.words = ttk.Combobox(bits, state="readonly")
        self.words.pack(fill="x", pady=6)
        self.words.bind("<<ComboboxSelected>>", lambda e: self.show_bits())
        ttk.Label(bits, textvariable=self.bit_summary, style="Hint.TLabel", wraplength=360,
                  justify="left").pack(anchor="w", pady=6)
        self.fields = ttk.Treeview(bits, columns=("Field", "Bits", "Value"), show="headings", height=8)
        for col, width in [("Field", 130), ("Bits", 55), ("Value", 120)]:
            self.fields.heading(col, text=col)
            self.fields.column(col, width=width, minwidth=45)
        self.fields.pack(fill="x")
        self.field_help = tk.StringVar()
        self.fields.bind("<<TreeviewSelect>>", self.field_detail)
        ttk.Label(bits, textvariable=self.field_help, style="Card.TLabel", wraplength=360,
                  justify="left").pack(anchor="w", pady=8)
        self.viva_list = self._list(viva, [x[0] for x in VIVA], self.show_viva, 10)
        ttk.Label(viva, textvariable=self.viva_text, style="Card.TLabel", wraplength=360,
                  justify="left").pack(anchor="w", pady=12)

    def _list(self, parent, labels, callback, height):
        box = tk.Listbox(parent, bg=BG, fg=INK, selectbackground="#315574", font=("Segoe UI", 10),
                         height=height, relief="flat", exportselection=False)
        for label in labels:
            box.insert("end", label)
        box.pack(fill="x")
        box.bind("<<ListboxSelect>>", lambda e: callback())
        return box

    def show_lesson(self):
        choice = self.lesson_list.curselection()
        if choice:
            self.lesson_text.set(LESSONS[choice[0]][1])

    def show_viva(self):
        choice = self.viva_list.curselection()
        if choice:
            self.viva_text.set(VIVA[choice[0]][1])

    def draw(self):
        c = self.canvas
        c.delete("all")
        sx = max(c.winfo_width(), 1) / 680
        sy = max(c.winfo_height(), 1) / 328
        for edge in EDGES:
            coords = [v * (sx if i % 2 == 0 else sy) for i, v in enumerate(edge)]
            c.create_line(*coords, fill="#60738d", width=2, arrow="last", arrowshape=(8, 10, 4))
        for name, (x1, y1, x2, y2) in NODES.items():
            color = "#28554f" if name in (self.selected, self.active_node) else EDGE
            c.create_rectangle(x1*sx, y1*sy, x2*sx, y2*sy, fill=color,
                               outline=TEAL if name == self.selected else "#52627b", width=2, tags=(name,))
            c.create_text((x1+x2)*sx/2, (y1+y2)*sy/2, text=name, fill=INK,
                          font=("Segoe UI", 10, "bold"), tags=(name,))

    def select_node(self, name):
        self.selected = name
        title, explanation = COMPONENTS[name]
        self.title.set(title)
        self.explanation.set(explanation)
        self.update_example()
        self.draw()

    def click_node(self, name):
        self.animation += 1
        self.active_node = None
        self.select_node(name)

    def update_example(self):
        c = self.cpu.last_cycle if self.cpu else None
        if self.selected == "PC" and self.cpu:
            self.example.set(f"Next PC: 0x{self.cpu.pc:08X}" +
                             (f"  ·  Last PC: 0x{c['pc']:08X}" if c else ""))
        elif not c:
            self.example.set("Step a program to see live values here.")
        elif self.selected == "Instruction memory":
            self.example.set(f"Fetched word: 0x{c['word']:08X}")
        elif self.selected == "Control unit":
            self.example.set("Decoded: " + c["decoded"]["mnemonic"])
        elif self.selected == "ALU":
            self.example.set("ALU: " + (" · ".join(map(str, c["alu"])) if c["alu"] else "No operation"))
        elif self.selected == "Data memory":
            self.example.set("Access: " + (str(c["memory"]) if c["memory"] else "None for this instruction"))
        elif self.selected == "Write back":
            self.example.set("Register write: " + (str(c["writeback"]) if c["writeback"] else "None"))
        else:
            self.example.set("Current sources: " + ", ".join(f"x{i}={v}" for i, v in
                             enumerate(self.cpu.registers.dump().values()) if i in
                             (c["decoded"].get("rs1"), c["decoded"].get("rs2"))))

    def set_program(self, codes):
        self.codes = list(codes)
        self.words["values"] = ["Follow execution"] + [
            f"{i*4:04X} · {disassemble(word)}" for i, word in enumerate(codes)]
        self.words.current(0)
        self.last_word = None
        self.show_bits()

    def update(self, cpu):
        self.cpu = cpu
        self.update_example()
        if self.words.current() <= 0:
            self.show_bits()

    def show_bits(self):
        index = self.words.current()
        cycle = self.cpu.last_cycle if self.cpu else None
        word = (self.codes[index-1] if index > 0 else
                cycle["word"] if cycle else self.codes[0] if self.codes else None)
        if word == self.last_word and word is not None:
            return
        self.last_word = word
        self.fields.delete(*self.fields.get_children())
        self.field_help.set("")
        if word is None:
            self.bit_summary.set("Assemble a program on the dashboard to inspect a word.")
            return
        decoded, fields = describe_word(word)
        self.bit_summary.set(f"{decoded['mnemonic']}  ·  0x{word:08X}\n{word:032b}" +
                             (f"\nImmediate: {decoded['imm']}" if "imm" in decoded else ""))
        for field, bits, value, help_text in fields:
            self.fields.insert("", "end", values=(field, bits, value), tags=(help_text,))
        self.field_help.set("Select a field to see its purpose.")

    def field_detail(self, event=None):
        selected = self.fields.selection()
        if selected:
            self.field_help.set(" · ".join(self.fields.item(selected[0], "tags")))

    def replay(self):
        if not self.cpu or not self.cpu.last_cycle:
            self.example.set("Step a program first, then replay its flow.")
            return
        self.animation += 1
        token = self.animation
        cycle = self.cpu.last_cycle
        path = ["PC", "Instruction memory", "Control unit"]
        if "rs1" in cycle["decoded"] or "rs2" in cycle["decoded"]:
            path.append("Register file")
        if cycle["alu"]:
            path.append("ALU")
        if cycle["memory"]:
            path.append("Data memory")
        if cycle["writeback"]:
            path.append("Write back")
        path.append("PC")
        def advance(i):
            if token != self.animation or not self.frame.winfo_exists():
                return
            if i == len(path):
                self.active_node = None
                self.draw()
                return
            self.active_node = path[i]
            self.select_node(path[i])
            self.frame.after(450, lambda: advance(i+1))
        advance(0)
