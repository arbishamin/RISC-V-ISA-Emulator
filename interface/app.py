import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from assembler.assembler import Assembler
from cpu.processor import Processor

class EmulatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("RISC-V ISA Emulator")
        self.root.geometry("800x600")
        
        self.cpu = Processor()
        self.asm = Assembler()
        
        self.setup_ui()

    def setup_ui(self):
        # Top Frame (Controls)
        top_frame = tk.Frame(self.root, pady=10)
        top_frame.pack(fill=tk.X)
        
        tk.Button(top_frame, text="Load .asm File", command=self.load_file).pack(side=tk.LEFT, padx=10)
        tk.Button(top_frame, text="Assemble", command=self.assemble_code).pack(side=tk.LEFT, padx=10)
        tk.Button(top_frame, text="Step", command=self.step_cpu).pack(side=tk.LEFT, padx=10)
        tk.Button(top_frame, text="Run All", command=self.run_cpu).pack(side=tk.LEFT, padx=10)
        tk.Button(top_frame, text="Reset CPU", command=self.reset_cpu).pack(side=tk.LEFT, padx=10)

        # Main Frame
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Left: Assembly Code Editor
        left_frame = tk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tk.Label(left_frame, text="Assembly Code", font=("Arial", 12, "bold")).pack(anchor=tk.W)
        self.code_editor = tk.Text(left_frame, height=20, width=40)
        self.code_editor.pack(fill=tk.BOTH, expand=True)

        # Right: Registers Viewer
        right_frame = tk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10)
        tk.Label(right_frame, text="Registers", font=("Arial", 12, "bold")).pack(anchor=tk.W)
        
        self.reg_tree = ttk.Treeview(right_frame, columns=("Register", "Value"), show="headings", height=15)
        self.reg_tree.heading("Register", text="Register")
        self.reg_tree.heading("Value", text="Value")
        self.reg_tree.pack(fill=tk.Y, expand=True)
        
        self.update_registers()

        # Bottom: Log
        tk.Label(self.root, text="Execution Log", font=("Arial", 12, "bold")).pack(anchor=tk.W, padx=10)
        self.log_area = tk.Text(self.root, height=8, bg="black", fg="lightgreen")
        self.log_area.pack(fill=tk.X, padx=10, pady=(0, 10))

    def log(self, msg):
        self.log_area.insert(tk.END, msg + "\n")
        self.log_area.see(tk.END)

    def update_registers(self):
        for item in self.reg_tree.get_children():
            self.reg_tree.delete(item)
        regs = self.cpu.registers.dump()
        for i in range(32):
            self.reg_tree.insert("", tk.END, values=(f"x{i}", regs[f"x{i}"]))
        self.reg_tree.insert("", tk.END, values=("PC", self.cpu.pc))

    def load_file(self):
        filepath = filedialog.askopenfilename(filetypes=[("Assembly Files", "*.asm")])
        if filepath:
            with open(filepath, 'r') as f:
                self.code_editor.delete(1.0, tk.END)
                self.code_editor.insert(tk.END, f.read())
            self.log(f"Loaded file: {filepath}")

    def assemble_code(self):
        code = self.code_editor.get(1.0, tk.END)
        try:
            machine_code = self.asm.assemble(code)
            self.cpu = Processor() # Reset CPU state
            self.cpu.load_program(machine_code)
            self.log("Assembly successful. Program loaded into memory.")
            self.update_registers()
        except Exception as e:
            self.log(f"Assembly Error: {e}")
            messagebox.showerror("Assembly Error", str(e))

    def step_cpu(self):
        try:
            status = self.cpu.step()
            self.log(f"Step: {status} (PC: {self.cpu.pc})")
            self.update_registers()
        except Exception as e:
            self.log(f"Execution Error: {e}")

    def run_cpu(self):
        self.log("Running program...")
        self.cpu.run()
        self.update_registers()
        self.log("Execution finished.")

    def reset_cpu(self):
        self.cpu = Processor()
        self.update_registers()
        self.log("CPU Reset.")

def start_gui():
    print("Starting GUI window...")
    root = tk.Tk()
    app = EmulatorGUI(root)
    root.mainloop()

if __name__ == "__main__":
    start_gui()