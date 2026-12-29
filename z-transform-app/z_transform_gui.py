"""
Z-Transform GUI Application
A Tkinter-based GUI for computing inverse Z-transforms and visualizing results.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from tkinter import font as tkfont
from sympy import symbols, sympify
from z_transform_tool import run_inverse_z, plot_time_domain

z = symbols('z')

class ZTransformApp(tk.Tk):
    def __init__(self):
        super().__init__()
        
        # Configure main window
        self.title("Z-Transform Inverter")
        self.geometry("800x600")
        self.minsize(600, 450)
        
        # Set default font
        default_font = tkfont.nametofont("TkDefaultFont")
        default_font.configure(size=11)
        self.option_add("*Font", default_font)
        
        # Configure layout
        self.create_widgets()
        self.create_menu()
        
    def create_widgets(self):
        # Main content frame
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Input section
        input_frame = ttk.LabelFrame(main_frame, text="Input Z-Transform Expression", padding="10")
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Expression help label
        help_text = "Enter Z-transform (e.g., (z**2 + 2*z + 3)/((z - 1)*(z - 2)) or 1/(1 - 0.5*z**-1))"
        ttk.Label(input_frame, text=help_text).pack(anchor=tk.W, pady=(0, 5))
        
        # Expression entry with examples dropdown
        entry_frame = ttk.Frame(input_frame)
        entry_frame.pack(fill=tk.X)
        
        self.entry = ttk.Entry(entry_frame, width=60)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Examples dropdown
        example_button = ttk.Button(entry_frame, text="Examples", command=self.show_examples)
        example_button.pack(side=tk.LEFT, padx=(5, 0))
        
        # Compute button
        compute_button = ttk.Button(input_frame, text="Compute Inverse Z-Transform", 
                                   command=self.compute_inverse)
        compute_button.pack(pady=(10, 0))
        
        # Output section
        output_frame = ttk.LabelFrame(main_frame, text="Results", padding="10")
        output_frame.pack(fill=tk.BOTH, expand=True)
        
        # Results text area with scrollbars
        self.output_text = scrolledtext.ScrolledText(output_frame, wrap=tk.WORD, height=12)
        self.output_text.pack(fill=tk.BOTH, expand=True)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = ttk.Label(self, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def create_menu(self):
        menu_bar = tk.Menu(self)
        
        # File menu
        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(label="Exit", command=self.quit)
        menu_bar.add_cascade(label="File", menu=file_menu)
        
        # Help menu
        help_menu = tk.Menu(menu_bar, tearoff=0)
        help_menu.add_command(label="Z-Transform Guide", command=self.show_guide)
        help_menu.add_command(label="About", command=self.show_about)
        menu_bar.add_cascade(label="Help", menu=help_menu)
        
        self.config(menu=menu_bar)
    
    def show_examples(self):
        examples = {
            "Basic: 1/(z-0.5)": "1/(z-0.5)",
            "Basic: z/(z-0.5)": "z/(z-0.5)",
            "Two Poles: 1/((z-0.5)*(z-0.8))": "1/((z-0.5)*(z-0.8))",
            "Cosine: z**2/(z**2 - 2*0.8*z + 1)": "z**2/(z**2 - 2*0.8*z + 1)",
            "Delay: z**(-2)/(1-0.7*z**(-1))": "z**(-2)/(1-0.7*z**(-1))"
        }
        
        example_window = tk.Toplevel(self)
        example_window.title("Example Z-Transforms")
        example_window.geometry("500x300")
        example_window.transient(self)
        example_window.grab_set()
        
        ttk.Label(example_window, text="Select an example to use:").pack(padx=10, pady=10)
        
        for label, expr in examples.items():
            example_frame = ttk.Frame(example_window)
            example_frame.pack(fill=tk.X, padx=10, pady=2)
            
            ttk.Label(example_frame, text=label, width=30, anchor=tk.W).pack(side=tk.LEFT)
            
            use_button = ttk.Button(example_frame, text="Use This", 
                                   command=lambda e=expr: self.use_example(e, example_window))
            use_button.pack(side=tk.RIGHT)
        
        close_button = ttk.Button(example_window, text="Close", command=example_window.destroy)
        close_button.pack(pady=10)
    
    def use_example(self, expr, window):
        self.entry.delete(0, tk.END)
        self.entry.insert(0, expr)
        window.destroy()
    
    def compute_inverse(self):
        expr_str = self.entry.get().strip()
        if not expr_str:
            messagebox.showwarning("Empty Input", "Please enter a Z-transform expression.")
            return
        
        try:
            self.status_var.set("Computing inverse Z-transform...")
            self.update_idletasks()
            
            # Parse the expression
            expr = sympify(expr_str)
            
            # Compute inverse Z-transform
            terms = run_inverse_z(expr)
            
            # Display symbolic results
            self.output_text.delete("1.0", tk.END)
            self.output_text.insert(tk.END, "Inverse Z-Transform Result:\n\n")
            
            # Format and display each term
            for A, a in terms:
                if a == 'impulse':
                    self.output_text.insert(tk.END, f"{A} * δ[n]\n")
                elif a == 'unknown':
                    self.output_text.insert(tk.END, f"Cannot map term: {A}\n")
                elif isinstance(a, str) and a.startswith('impulse_at_'):
                    delay = a.split('_')[-1]
                    self.output_text.insert(tk.END, f"{A} * δ[n-{delay}]\n")
                else:
                    self.output_text.insert(tk.END, f"{A} * ({a})^n * u[n]\n")
            
            # Add summary representation
            self.output_text.insert(tk.END, "\nComplete expression:\nx[n] = ")
            for i, (A, a) in enumerate(terms):
                if a == 'impulse':
                    self.output_text.insert(tk.END, f"{A}δ[n]")
                elif a == 'unknown':
                    self.output_text.insert(tk.END, f"(Unknown term: {A})")
                elif isinstance(a, str) and a.startswith('impulse_at_'):
                    delay = a.split('_')[-1]
                    self.output_text.insert(tk.END, f"{A}δ[n-{delay}]")
                else:
                    self.output_text.insert(tk.END, f"{A}({a})^n u[n]")
                
                if i < len(terms) - 1:
                    self.output_text.insert(tk.END, " + ")
            
            # Plot result
            self.status_var.set("Plotting time domain representation...")
            self.update_idletasks()
            plot_time_domain(terms, N=20)
            
            self.status_var.set("Ready")
        except Exception as e:
            messagebox.showerror("Error", f"Invalid expression or calculation error:\n{e}")
            self.status_var.set("Error occurred")
    
    def show_guide(self):
        guide_window = tk.Toplevel(self)
        guide_window.title("Z-Transform Guide")
        guide_window.geometry("600x500")
        guide_window.transient(self)
        
        text = scrolledtext.ScrolledText(guide_window, wrap=tk.WORD)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        guide_text = """# Z-Transform Guide

## What is the Z-Transform?
The Z-transform converts a discrete-time signal into a complex frequency domain representation. 
It is similar to the Laplace transform for continuous-time signals.

## Basic Z-Transform Pairs
- Unit impulse δ[n]: Z{δ[n]} = 1
- Unit step u[n]: Z{u[n]} = z/(z-1)
- Exponential a^n u[n]: Z{a^n u[n]} = z/(z-a)
- Delayed impulse δ[n-k]: Z{δ[n-k]} = z^(-k)

## Input Syntax
- Use z as the variable
- Use * for multiplication: 3*z
- Use ** for powers: z**2 or z**(-1)
- Fractions: (z+1)/(z-0.5)
- Complex numbers: 1/(z-(0.7+0.3j))

This application computes the inverse Z-transform using partial fraction expansion 
and plots the resulting discrete-time signal.
        """
        
        text.insert(tk.END, guide_text)
        text.configure(state=tk.DISABLED)
        
        close_button = ttk.Button(guide_window, text="Close", command=guide_window.destroy)
        close_button.pack(pady=10)
    
    def show_about(self):
        messagebox.showinfo("About", "Z-Transform Inverter\n\n"
                            "A tool for computing inverse Z-transforms\n"
                            "and visualizing the results in the time domain.")

if __name__ == "__main__":
    app = ZTransformApp()
    app.mainloop()
