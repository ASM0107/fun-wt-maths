import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
import math
import re
from sympy import *
from sympy.parsing.sympy_parser import parse_expr
import threading

class GraphicCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("🧮 Advanced Graphic Calculator Pro")
        self.root.geometry("1400x900")
        self.root.configure(bg='#1a1a2e')
        
        # Calculator variables
        self.display_var = tk.StringVar()
        self.display_var.set("0")
        self.current_equation = ""
        self.memory = 0
        self.history = []
        
        # Plot variables
        self.equations = []
        self.colors = ['#e74c3c', '#2ecc71', '#3498db', '#f39c12', '#9b59b6', '#1abc9c', '#e67e22', '#34495e']
        self.current_color_index = 0
        
        # Style configuration
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.configure_styles()
        
        self.setup_ui()
        self.create_plot()
        
    def configure_styles(self):
        """Configure custom styles"""
        self.style.configure('Title.TLabel', 
                           font=('Arial', 18, 'bold'),
                           background='#1a1a2e',
                           foreground='#eee2dc')
        
        self.style.configure('Calc.TButton',
                           font=('Arial', 12, 'bold'),
                           padding=8)
        
        self.style.configure('Function.TButton',
                           font=('Arial', 10, 'bold'),
                           padding=6)
        
        self.style.configure('Plot.TButton',
                           font=('Arial', 11, 'bold'),
                           padding=8)
    
    def setup_ui(self):
        """Setup the main user interface"""
        # Title
        title_frame = tk.Frame(self.root, bg='#1a1a2e', height=50)
        title_frame.pack(fill='x', pady=5)
        title_frame.pack_propagate(False)
        
        title_label = ttk.Label(title_frame, text="🧮 Advanced Graphic Calculator Pro", 
                               style='Title.TLabel')
        title_label.pack(expand=True)
        
        # Main container
        main_frame = tk.Frame(self.root, bg='#1a1a2e')
        main_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Left panel (Calculator)
        self.setup_calculator_panel(main_frame)
        
        # Right panel (Graph)
        self.setup_graph_panel(main_frame)
    
    def setup_calculator_panel(self, parent):
        """Setup the calculator panel"""
        calc_frame = tk.Frame(parent, bg='#16213e', width=500, relief='raised', bd=2)
        calc_frame.pack(side='left', fill='y', padx=(0, 10))
        calc_frame.pack_propagate(False)
        
        # Calculator title
        calc_title = tk.Label(calc_frame, text="🔢 Scientific Calculator", 
                            bg='#16213e', fg='#eee2dc', font=('Arial', 14, 'bold'))
        calc_title.pack(pady=10)
        
        # Display
        display_frame = tk.Frame(calc_frame, bg='#16213e')
        display_frame.pack(fill='x', padx=10, pady=5)
        
        self.display = tk.Entry(display_frame, textvariable=self.display_var, 
                              font=('Courier', 16, 'bold'), 
                              bg='#0f3460', fg='#eee2dc', 
                              justify='right', relief='sunken', bd=3)
        self.display.pack(fill='x', ipady=10)
        
        # Equation input
        eq_frame = tk.Frame(calc_frame, bg='#16213e')
        eq_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(eq_frame, text="📊 Equation to Plot:", bg='#16213e', fg='#eee2dc',
                font=('Arial', 10, 'bold')).pack(anchor='w')
        
        self.equation_var = tk.StringVar()
        self.equation_entry = tk.Entry(eq_frame, textvariable=self.equation_var,
                                     font=('Courier', 12), bg='#0f3460', fg='#eee2dc',
                                     relief='sunken', bd=2)
        self.equation_entry.pack(fill='x', pady=2)
        self.equation_entry.bind('<Return>', lambda e: self.plot_equation())
        
        # Plot controls
        plot_controls = tk.Frame(calc_frame, bg='#16213e')
        plot_controls.pack(fill='x', padx=10, pady=5)
        
        plot_btn = tk.Button(plot_controls, text="📈 Plot", command=self.plot_equation,
                           bg='#2ecc71', fg='white', font=('Arial', 10, 'bold'),
                           relief='flat', padx=15, pady=5)
        plot_btn.pack(side='left', padx=(0, 5))
        
        clear_btn = tk.Button(plot_controls, text="🗑️ Clear All", command=self.clear_plots,
                            bg='#e74c3c', fg='white', font=('Arial', 10, 'bold'),
                            relief='flat', padx=15, pady=5)
        clear_btn.pack(side='left')
        
        # Function buttons (scientific functions)
        self.setup_function_buttons(calc_frame)
        
        # Number and operation buttons
        self.setup_calculator_buttons(calc_frame)
        
        # History panel
        self.setup_history_panel(calc_frame)
    
    def setup_function_buttons(self, parent):
        """Setup scientific function buttons"""
        func_frame = tk.LabelFrame(parent, text="🔬 Scientific Functions", 
                                 bg='#16213e', fg='#eee2dc', font=('Arial', 10, 'bold'))
        func_frame.pack(fill='x', padx=10, pady=5)
        
        # Function button layout
        functions = [
            ['sin(', 'cos(', 'tan(', 'log(', 'ln('],
            ['asin(', 'acos(', 'atan(', 'sqrt(', 'abs('],
            ['exp(', 'x^', 'π', 'e', '!'],
            ['(', ')', 'x', 'y', '→Eq']
        ]
        
        for row in functions:
            frame = tk.Frame(func_frame, bg='#16213e')
            frame.pack(fill='x', pady=2)
            
            for func in row:
                if func == '→Eq':
                    btn = tk.Button(frame, text=func, 
                                  command=lambda: self.transfer_to_equation(),
                                  bg='#f39c12', fg='white', font=('Arial', 8, 'bold'),
                                  relief='flat', width=8, height=1)
                else:
                    btn = tk.Button(frame, text=func, 
                                  command=lambda f=func: self.function_click(f),
                                  bg='#3498db', fg='white', font=('Arial', 8, 'bold'),
                                  relief='flat', width=8, height=1)
                btn.pack(side='left', padx=1, expand=True, fill='x')
    
    def setup_calculator_buttons(self, parent):
        """Setup number and operation buttons"""
        button_frame = tk.Frame(parent, bg='#16213e')
        button_frame.pack(fill='x', padx=10, pady=5)
        
        # Button layout
        buttons = [
            ['C', '±', '%', '÷'],
            ['7', '8', '9', '×'],
            ['4', '5', '6', '-'],
            ['1', '2', '3', '+'],
            ['0', '.', 'Del', '=']
        ]
        
        for row in buttons:
            frame = tk.Frame(button_frame, bg='#16213e')
            frame.pack(fill='x', pady=2)
            
            for btn_text in row:
                if btn_text in ['=']:
                    color = '#e74c3c'
                elif btn_text in ['C', '±', '%', 'Del']:
                    color = '#95a5a6'
                elif btn_text in ['÷', '×', '-', '+']:
                    color = '#f39c12'
                else:
                    color = '#34495e'
                
                btn = tk.Button(frame, text=btn_text,
                              command=lambda t=btn_text: self.button_click(t),
                              bg=color, fg='white', font=('Arial', 12, 'bold'),
                              relief='flat', height=2)
                btn.pack(side='left', expand=True, fill='both', padx=1)
    
    def setup_history_panel(self, parent):
        """Setup calculation history panel"""
        history_frame = tk.LabelFrame(parent, text="📚 History", 
                                    bg='#16213e', fg='#eee2dc', font=('Arial', 10, 'bold'))
        history_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # History listbox with scrollbar
        list_frame = tk.Frame(history_frame, bg='#16213e')
        list_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.history_listbox = tk.Listbox(list_frame, bg='#0f3460', fg='#eee2dc',
                                        font=('Courier', 9), relief='sunken', bd=2)
        scrollbar = tk.Scrollbar(list_frame, orient='vertical', command=self.history_listbox.yview)
        self.history_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.history_listbox.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # History controls
        hist_controls = tk.Frame(history_frame, bg='#16213e')
        hist_controls.pack(fill='x', padx=5, pady=2)
        
        clear_hist_btn = tk.Button(hist_controls, text="Clear History",
                                 command=self.clear_history,
                                 bg='#95a5a6', fg='white', font=('Arial', 8),
                                 relief='flat', padx=10, pady=2)
        clear_hist_btn.pack(side='right')
    
    def setup_graph_panel(self, parent):
        """Setup the graph panel"""
        graph_frame = tk.Frame(parent, bg='#16213e', relief='raised', bd=2)
        graph_frame.pack(side='right', fill='both', expand=True)
        
        # Graph title
        graph_title = tk.Label(graph_frame, text="📊 Graph Plotter", 
                             bg='#16213e', fg='#eee2dc', font=('Arial', 14, 'bold'))
        graph_title.pack(pady=10)
        
        # Graph controls
        controls_frame = tk.Frame(graph_frame, bg='#16213e')
        controls_frame.pack(fill='x', padx=10, pady=5)
        
        # Range controls
        range_frame = tk.Frame(controls_frame, bg='#16213e')
        range_frame.pack(fill='x', pady=5)
        
        tk.Label(range_frame, text="X Range:", bg='#16213e', fg='#eee2dc',
                font=('Arial', 10)).pack(side='left')
        
        self.x_min_var = tk.StringVar(value="-10")
        tk.Entry(range_frame, textvariable=self.x_min_var, width=8,
                bg='#0f3460', fg='#eee2dc', font=('Arial', 9)).pack(side='left', padx=5)
        
        tk.Label(range_frame, text="to", bg='#16213e', fg='#eee2dc',
                font=('Arial', 10)).pack(side='left')
        
        self.x_max_var = tk.StringVar(value="10")
        tk.Entry(range_frame, textvariable=self.x_max_var, width=8,
                bg='#0f3460', fg='#eee2dc', font=('Arial', 9)).pack(side='left', padx=5)
        
        # Y Range
        tk.Label(range_frame, text="  Y Range:", bg='#16213e', fg='#eee2dc',
                font=('Arial', 10)).pack(side='left', padx=(20, 0))
        
        self.y_min_var = tk.StringVar(value="-10")
        tk.Entry(range_frame, textvariable=self.y_min_var, width=8,
                bg='#0f3460', fg='#eee2dc', font=('Arial', 9)).pack(side='left', padx=5)
        
        tk.Label(range_frame, text="to", bg='#16213e', fg='#eee2dc',
                font=('Arial', 10)).pack(side='left')
        
        self.y_max_var = tk.StringVar(value="10")
        tk.Entry(range_frame, textvariable=self.y_max_var, width=8,
                bg='#0f3460', fg='#eee2dc', font=('Arial', 9)).pack(side='left', padx=5)
        
        # Graph options
        options_frame = tk.Frame(controls_frame, bg='#16213e')
        options_frame.pack(fill='x', pady=5)
        
        self.grid_var = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="Grid", variable=self.grid_var,
                      bg='#16213e', fg='#eee2dc', selectcolor='#3498db',
                      command=self.update_plot).pack(side='left')
        
        self.legend_var = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="Legend", variable=self.legend_var,
                      bg='#16213e', fg='#eee2dc', selectcolor='#3498db',
                      command=self.update_plot).pack(side='left', padx=10)
        
        update_btn = tk.Button(options_frame, text="🔄 Update Range",
                             command=self.update_plot,
                             bg='#9b59b6', fg='white', font=('Arial', 9, 'bold'),
                             relief='flat', padx=10, pady=2)
        update_btn.pack(side='right')
        
        # Equation list
        eq_list_frame = tk.LabelFrame(graph_frame, text="📋 Plotted Equations",
                                    bg='#16213e', fg='#eee2dc', font=('Arial', 10, 'bold'))
        eq_list_frame.pack(fill='x', padx=10, pady=5)
        
        self.equation_listbox = tk.Listbox(eq_list_frame, height=4, bg='#0f3460', fg='#eee2dc',
                                         font=('Courier', 9), relief='sunken', bd=2)
        self.equation_listbox.pack(fill='x', padx=5, pady=5)
        
        # Plot area
        self.plot_frame = tk.Frame(graph_frame, bg='#16213e')
        self.plot_frame.pack(fill='both', expand=True, padx=10, pady=5)
    
    def create_plot(self):
        """Create the matplotlib plot"""
        self.fig = Figure(figsize=(10, 8), facecolor='#16213e')
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor('#0f3460')
        
        # Styling
        self.ax.grid(True, alpha=0.3, color='#eee2dc')
        self.ax.set_xlabel('x', color='#eee2dc', fontsize=12)
        self.ax.set_ylabel('y', color='#eee2dc', fontsize=12)
        self.ax.set_title('Function Graphs', color='#eee2dc', fontsize=14, fontweight='bold')
        
        # Set spine colors
        for spine in self.ax.spines.values():
            spine.set_color('#eee2dc')
        
        self.ax.tick_params(colors='#eee2dc')
        
        self.canvas = FigureCanvasTkAgg(self.fig, self.plot_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        
        self.update_plot()
    
    def function_click(self, func):
        """Handle scientific function button clicks"""
        current = self.display_var.get()
        if current == "0":
            current = ""
        
        # Handle special functions
        if func == 'π':
            self.display_var.set(current + str(math.pi))
        elif func == 'e':
            self.display_var.set(current + str(math.e))
        elif func == 'x^':
            self.display_var.set(current + '**')
        else:
            self.display_var.set(current + func)
    
    def button_click(self, btn_text):
        """Handle calculator button clicks"""
        current = self.display_var.get()
        
        if btn_text == 'C':
            self.display_var.set("0")
        elif btn_text == 'Del':
            if len(current) > 1:
                self.display_var.set(current[:-1])
            else:
                self.display_var.set("0")
        elif btn_text == '±':
            if current != "0":
                if current.startswith('-'):
                    self.display_var.set(current[1:])
                else:
                    self.display_var.set('-' + current)
        elif btn_text == '=':
            self.calculate()
        elif btn_text in ['÷', '×', '-', '+', '%']:
            if current == "0":
                current = ""
            symbol = {'÷': '/', '×': '*'}.get(btn_text, btn_text)
            self.display_var.set(current + symbol)
        else:
            if current == "0" and btn_text != '.':
                self.display_var.set(btn_text)
            else:
                self.display_var.set(current + btn_text)
    
    def calculate(self):
        """Perform calculation"""
        try:
            expression = self.display_var.get()
            # Replace display symbols with Python operators
            expression = expression.replace('×', '*').replace('÷', '/')
            
            # Handle scientific functions
            expression = self.prepare_expression(expression)
            
            result = eval(expression)
            self.display_var.set(str(result))
            
            # Add to history
            self.history.append(f"{self.display_var.get()} = {result}")
            self.update_history()
            
        except Exception as e:
            messagebox.showerror("Error", f"Invalid expression: {e}")
            self.display_var.set("Error")
    
    def prepare_expression(self, expr):
        """Prepare expression for evaluation"""
        # Replace math functions
        replacements = {
            'sin(': 'math.sin(',
            'cos(': 'math.cos(',
            'tan(': 'math.tan(',
            'asin(': 'math.asin(',  
            'acos(': 'math.acos(',
            'atan(': 'math.atan(',
            'log(': 'math.log10(',
            'ln(': 'math.log(',
            'sqrt(': 'math.sqrt(',
            'abs(': 'abs(',
            'exp(': 'math.exp(',
            '!': ' # factorial not implemented in this simple version'
        }
        
        for old, new in replacements.items():
            expr = expr.replace(old, new)
        
        return expr
    
    def transfer_to_equation(self):
        """Transfer current display to equation input"""
        self.equation_var.set(self.display_var.get())
    
    def plot_equation(self):
        """Plot the equation"""
        try:
            equation_str = self.equation_var.get().strip()
            if not equation_str:
                messagebox.showwarning("Warning", "Please enter an equation to plot")
                return
            
            # Parse and plot the equation
            self.add_equation_to_plot(equation_str)
            self.update_plot()
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not plot equation: {e}")
    
    def add_equation_to_plot(self, equation_str):
        """Add equation to the plot list"""
        try:
            # Prepare equation for sympy
            equation_processed = self.prepare_equation_for_sympy(equation_str)
            
            # Create the equation entry
            equation_entry = {
                'original': equation_str,
                'processed': equation_processed,
                'color': self.colors[self.current_color_index % len(self.colors)]
            }
            
            self.equations.append(equation_entry)
            self.current_color_index += 1
            
            # Update equation listbox
            self.equation_listbox.insert(tk.END, equation_str)
            
        except Exception as e:
            raise Exception(f"Failed to process equation: {e}")
    
    def prepare_equation_for_sympy(self, equation):
        """Prepare equation for sympy parsing"""
        # Replace common notations
        equation = equation.replace('^', '**')
        equation = equation.replace('ln(', 'log(')
        equation = equation.replace('π', 'pi')
        equation = equation.replace('e', 'E')
        
        return equation
    
    def update_plot(self):
        """Update the plot with all equations"""
        self.ax.clear()
        
        # Set plot styling
        self.ax.set_facecolor('#0f3460')
        self.ax.grid(self.grid_var.get(), alpha=0.3, color='#eee2dc')
        self.ax.set_xlabel('x', color='#eee2dc', fontsize=12)
        self.ax.set_ylabel('y', color='#eee2dc', fontsize=12)
        self.ax.set_title('Function Graphs', color='#eee2dc', fontsize=14, fontweight='bold')
        
        # Set spine colors
        for spine in self.ax.spines.values():
            spine.set_color('#eee2dc')
        self.ax.tick_params(colors='#eee2dc')
        
        # Get plot range
        try:
            x_min = float(self.x_min_var.get())
            x_max = float(self.x_max_var.get())
            y_min = float(self.y_min_var.get())
            y_max = float(self.y_max_var.get())
        except ValueError:
            x_min, x_max = -10, 10
            y_min, y_max = -10, 10
        
        # Plot each equation
        x = np.linspace(x_min, x_max, 1000)
        
        for eq_entry in self.equations:
            try:
                # Use sympy to evaluate the expression
                expr_str = eq_entry['processed']
                x_sym = symbols('x')
                expr = parse_expr(expr_str)
                
                # Convert to numpy function
                f = lambdify(x_sym, expr, 'numpy')
                y = f(x)
                
                # Handle complex numbers and infinities
                y = np.real(y)
                y = np.where(np.isfinite(y), y, np.nan)
                
                self.ax.plot(x, y, color=eq_entry['color'], linewidth=2, 
                           label=eq_entry['original'])
                
            except Exception as e:
                print(f"Error plotting {eq_entry['original']}: {e}")
                continue
        
        # Set limits
        self.ax.set_xlim(x_min, x_max)
        self.ax.set_ylim(y_min, y_max)
        
        # Add legend if requested
        if self.legend_var.get() and self.equations:
            legend = self.ax.legend(facecolor='#16213e', edgecolor='#eee2dc')
            for text in legend.get_texts():
                text.set_color('#eee2dc')
        
        self.canvas.draw()
    
    def clear_plots(self):
        """Clear all plotted equations"""
        self.equations.clear()
        self.equation_listbox.delete(0, tk.END)
        self.current_color_index = 0
        self.update_plot()
    
    def update_history(self):
        """Update the history listbox"""
        self.history_listbox.delete(0, tk.END)
        for item in self.history[-20:]:  # Show last 20 items
            self.history_listbox.insert(tk.END, item)
        self.history_listbox.see(tk.END)  # Scroll to bottom
    
    def clear_history(self):
        """Clear calculation history"""
        self.history.clear()
        self.history_listbox.delete(0, tk.END)

def main():
    root = tk.Tk()
    app = GraphicCalculator(root)
    root.mainloop()

if __name__ == "__main__":
    main()