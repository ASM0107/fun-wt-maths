import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

class Shape3DViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("3D Shape Rotator by Aakash")
        self.root.geometry("1200x800")
        self.root.configure(bg='#2c3e50')
        
        # Animation variables
        self.is_animating = False
        self.animation_thread = None
        self.angle = 0
        self.speed = 5
        self.elevation = 30
        
        # Style configuration
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.configure_styles()
        
        self.setup_ui()
        self.create_plot()
        
    def configure_styles(self):
        """Configure custom styles for the application"""
        self.style.configure('Title.TLabel', 
                           font=('Arial', 16, 'bold'),
                           background='#2c3e50',
                           foreground='#ecf0f1')
        
        self.style.configure('Control.TLabel',
                           font=('Arial', 10),
                           background='#34495e',
                           foreground='#ecf0f1')
        
        self.style.configure('Custom.TButton',
                           font=('Arial', 10, 'bold'),
                           padding=10)
        
        self.style.configure('Status.TLabel',
                           font=('Arial', 9),
                           background='#2c3e50',
                           foreground='#e74c3c')
    
    def setup_ui(self):
        """Setup the user interface"""
        # Main title
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=60)
        title_frame.pack(fill='x', pady=10)
        title_frame.pack_propagate(False)
        
        title_label = ttk.Label(title_frame, text="🎲 3D Shape Rotator 🎲", 
                               style='Title.TLabel')
        title_label.pack(expand=True)
        
        # Main container
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Control panel (left side)
        self.setup_control_panel(main_frame)
        
        # Plot area (right side)
        self.setup_plot_area(main_frame)
        
        # Status bar
        self.setup_status_bar()
    
    def setup_control_panel(self, parent):
        """Setup the control panel"""
        control_frame = tk.Frame(parent, bg='#34495e', width=300)
        control_frame.pack(side='left', fill='y', padx=(0, 10))
        control_frame.pack_propagate(False)
        
        # Shape selection
        shapes_frame = tk.LabelFrame(control_frame, text="🎯 Shape Selection", 
                                   bg='#34495e', fg='#ecf0f1', font=('Arial', 11, 'bold'))
        shapes_frame.pack(fill='x', padx=10, pady=10)
        
        self.shape_var = tk.StringVar(value="Cube")
        shapes = [
            ("🎲 Cube", "Cube"),
            ("⚪ Sphere", "Sphere"),
            ("🍩 Torus", "Torus"),
            ("🌪️ Helix", "Helix"),
            ("🔮 Klein Bottle", "Klein Bottle"),
            ("∞ Möbius Strip", "Möbius Strip"),
            ("📈 Parametric Curves", "Parametric Curves")
        ]
        
        for text, value in shapes:
            rb = tk.Radiobutton(shapes_frame, text=text, variable=self.shape_var,
                              value=value, bg='#34495e', fg='#ecf0f1',
                              selectcolor='#3498db', font=('Arial', 9),
                              command=self.update_shape)
            rb.pack(anchor='w', padx=10, pady=2)
        
        # Animation controls
        anim_frame = tk.LabelFrame(control_frame, text="🎬 Animation Controls",
                                 bg='#34495e', fg='#ecf0f1', font=('Arial', 11, 'bold'))
        anim_frame.pack(fill='x', padx=10, pady=10)
        
        # Speed control
        speed_frame = tk.Frame(anim_frame, bg='#34495e')
        speed_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(speed_frame, text="Speed:", bg='#34495e', fg='#ecf0f1',
                font=('Arial', 9)).pack(side='left')
        
        self.speed_var = tk.DoubleVar(value=5)
        speed_scale = tk.Scale(speed_frame, from_=1, to=20, orient='horizontal',
                             variable=self.speed_var, bg='#34495e', fg='#ecf0f1',
                             troughcolor='#2c3e50', activebackground='#3498db')
        speed_scale.pack(side='right', expand=True, fill='x', padx=(10, 0))
        
        # Elevation control
        elev_frame = tk.Frame(anim_frame, bg='#34495e')
        elev_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(elev_frame, text="Elevation:", bg='#34495e', fg='#ecf0f1',
                font=('Arial', 9)).pack(side='left')
        
        self.elev_var = tk.DoubleVar(value=30)
        elev_scale = tk.Scale(elev_frame, from_=-90, to=90, orient='horizontal',
                            variable=self.elev_var, bg='#34495e', fg='#ecf0f1',
                            troughcolor='#2c3e50', activebackground='#3498db')
        elev_scale.pack(side='right', expand=True, fill='x', padx=(10, 0))
        
        # Control buttons
        button_frame = tk.Frame(anim_frame, bg='#34495e')
        button_frame.pack(fill='x', padx=10, pady=10)
        
        self.start_btn = tk.Button(button_frame, text="▶️ Start", 
                                 command=self.start_animation,
                                 bg='#27ae60', fg='white', font=('Arial', 10, 'bold'),
                                 relief='flat', padx=20, pady=5)
        self.start_btn.pack(side='left', padx=(0, 5))
        
        self.stop_btn = tk.Button(button_frame, text="⏹️ Stop",
                                command=self.stop_animation,
                                bg='#e74c3c', fg='white', font=('Arial', 10, 'bold'),
                                relief='flat', padx=20, pady=5)
        self.stop_btn.pack(side='left', padx=5)
        
        # Visual settings
        visual_frame = tk.LabelFrame(control_frame, text="🎨 Visual Settings",
                                   bg='#34495e', fg='#ecf0f1', font=('Arial', 11, 'bold'))
        visual_frame.pack(fill='x', padx=10, pady=10)
        
        # Color scheme
        tk.Label(visual_frame, text="Color Scheme:", bg='#34495e', fg='#ecf0f1',
                font=('Arial', 9)).pack(anchor='w', padx=10, pady=(10, 0))
        
        self.color_var = tk.StringVar(value="viridis")
        color_combo = ttk.Combobox(visual_frame, textvariable=self.color_var,
                                 values=['viridis', 'plasma', 'coolwarm', 'spring', 'autumn'])
        color_combo.pack(fill='x', padx=10, pady=5)
        color_combo.bind('<<ComboboxSelected>>', lambda e: self.update_shape())
        
        # Grid toggle
        self.grid_var = tk.BooleanVar(value=True)
        grid_check = tk.Checkbutton(visual_frame, text="Show Grid", 
                                  variable=self.grid_var, bg='#34495e', fg='#ecf0f1',
                                  selectcolor='#3498db', font=('Arial', 9),
                                  command=self.toggle_grid)
        grid_check.pack(anchor='w', padx=10, pady=5)
        
        # Info panel
        info_frame = tk.LabelFrame(control_frame, text="ℹ️ Information",
                                 bg='#34495e', fg='#ecf0f1', font=('Arial', 11, 'bold'))
        info_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.info_text = tk.Text(info_frame, height=6, bg='#2c3e50', fg='#ecf0f1',
                               font=('Arial', 8), wrap='word', relief='flat')
        self.info_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Add scrollbar to info text
        scrollbar = tk.Scrollbar(info_frame, orient='vertical', command=self.info_text.yview)
        self.info_text.configure(yscrollcommand=scrollbar.set)
        
    def setup_plot_area(self, parent):
        """Setup the plot area"""
        plot_frame = tk.Frame(parent, bg='#2c3e50')
        plot_frame.pack(side='right', fill='both', expand=True)
        
        # Create matplotlib figure
        self.fig = Figure(figsize=(10, 8), facecolor='#2c3e50')
        self.ax = self.fig.add_subplot(111, projection='3d')
        self.ax.set_facecolor('#34495e')
        
        # Embed in tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, plot_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        
        # Toolbar
        toolbar_frame = tk.Frame(plot_frame, bg='#2c3e50')
        toolbar_frame.pack(fill='x')
        
    def setup_status_bar(self):
        """Setup the status bar"""
        status_frame = tk.Frame(self.root, bg='#2c3e50', height=30)
        status_frame.pack(fill='x', side='bottom')
        status_frame.pack_propagate(False)
        
        self.status_label = ttk.Label(status_frame, text="Ready", style='Status.TLabel')
        self.status_label.pack(side='left', padx=10, pady=5)
        
        # FPS counter
        self.fps_label = ttk.Label(status_frame, text="FPS: 0", style='Status.TLabel')
        self.fps_label.pack(side='right', padx=10, pady=5)
    
    def create_plot(self):
        """Create the initial plot"""
        self.update_shape()
        self.update_info()
    
    def get_shape_data(self, shape_name):
        """Get data for the specified shape"""
        if shape_name == "Cube":
            vertices = np.array([
                [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],
                [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]
            ])
            edges = [
                [0, 1], [1, 2], [2, 3], [3, 0],
                [4, 5], [5, 6], [6, 7], [7, 4],
                [0, 4], [1, 5], [2, 6], [3, 7]
            ]
            return 'wireframe', (vertices, edges)
            
        elif shape_name == "Sphere":
            u = np.linspace(0, 2 * np.pi, 30)
            v = np.linspace(0, np.pi, 20)
            x = np.outer(np.cos(u), np.sin(v))
            y = np.outer(np.sin(u), np.sin(v))
            z = np.outer(np.ones(np.size(u)), np.cos(v))
            return 'surface', (x, y, z)
            
        elif shape_name == "Torus":
            R, r = 3, 1
            u = np.linspace(0, 2 * np.pi, 40)
            v = np.linspace(0, 2 * np.pi, 30)
            u, v = np.meshgrid(u, v)
            x = (R + r * np.cos(v)) * np.cos(u)
            y = (R + r * np.cos(v)) * np.sin(u)
            z = r * np.sin(v)
            return 'surface', (x, y, z)
            
        elif shape_name == "Helix":
            t = np.linspace(0, 6 * np.pi, 300)
            x = np.cos(t)
            y = np.sin(t)
            z = t / 6
            return 'line', (x, y, z)
            
        elif shape_name == "Klein Bottle":
            u = np.linspace(0, 2 * np.pi, 30)
            v = np.linspace(0, 2 * np.pi, 20)
            u, v = np.meshgrid(u, v)
            x = (2 + np.cos(v/2) * np.sin(u) - np.sin(v/2) * np.sin(2*u)) * np.cos(v)
            y = (2 + np.cos(v/2) * np.sin(u) - np.sin(v/2) * np.sin(2*u)) * np.sin(v)
            z = np.sin(v/2) * np.sin(u) + np.cos(v/2) * np.sin(2*u)
            return 'surface', (x, y, z)
            
        elif shape_name == "Möbius Strip":
            u = np.linspace(0, 2 * np.pi, 40)
            v = np.linspace(-0.5, 0.5, 10)
            u, v = np.meshgrid(u, v)
            x = (1 + v * np.cos(u/2)) * np.cos(u)
            y = (1 + v * np.cos(u/2)) * np.sin(u)
            z = v * np.sin(u/2)
            return 'surface', (x, y, z)
            
        elif shape_name == "Parametric Curves":
            theta = np.linspace(-4 * np.pi, 4 * np.pi, 200)
            curves = [
                [np.cos(theta), np.sin(theta), np.zeros_like(theta)],
                [np.zeros_like(theta), np.cos(theta), np.sin(theta)],
                [np.sin(theta), np.zeros_like(theta), np.cos(theta)]
            ]
            return 'curves', curves
    
    def update_shape(self):
        """Update the displayed shape"""
        self.ax.clear()
        shape_name = self.shape_var.get()
        plot_type, data = self.get_shape_data(shape_name)
        
        # Set background and styling
        self.ax.set_facecolor('#34495e')
        self.ax.xaxis.pane.fill = False
        self.ax.yaxis.pane.fill = False
        self.ax.zaxis.pane.fill = False
        
        # Plot based on type
        if plot_type == 'wireframe':
            vertices, edges = data
            for edge in edges:
                points = vertices[edge]
                self.ax.plot3D(*points.T, color='#3498db', linewidth=2)
            self.ax.scatter(*vertices.T, color='#e74c3c', s=50)
            
        elif plot_type == 'surface':
            x, y, z = data
            self.ax.plot_surface(x, y, z, alpha=0.8, cmap=self.color_var.get(),
                               edgecolor='none', linewidth=0, antialiased=True)
            
        elif plot_type == 'line':
            x, y, z = data
            self.ax.plot(x, y, z, color='#e74c3c', linewidth=3)
            
        elif plot_type == 'curves':
            colors = ['#e74c3c', '#2ecc71', '#3498db']
            for i, curve in enumerate(data):
                x, y, z = curve
                self.ax.plot(x, y, z, color=colors[i], linewidth=2, alpha=0.8)
        
        # Styling
        self.ax.set_xlabel('X', color='#ecf0f1', fontsize=10)
        self.ax.set_ylabel('Y', color='#ecf0f1', fontsize=10)
        self.ax.set_zlabel('Z', color='#ecf0f1', fontsize=10)
        self.ax.set_title(f'{shape_name}', color='#ecf0f1', fontsize=14, fontweight='bold')
        
        # Grid
        if self.grid_var.get():
            self.ax.grid(True, alpha=0.3)
        else:
            self.ax.grid(False)
            
        # Set equal aspect ratio
        max_range = 3
        self.ax.set_xlim([-max_range, max_range])
        self.ax.set_ylim([-max_range, max_range])
        self.ax.set_zlim([-max_range, max_range])
        
        self.canvas.draw()
        self.update_info()
    
    def update_info(self):
        """Update the information panel"""
        shape_name = self.shape_var.get()
        info_text = {
            "Cube": "A cube is a 3D solid object with 6 square faces, 8 vertices, and 12 edges. It's one of the five regular polyhedrals.",
            "Sphere": "A sphere is a perfectly round 3D shape. Every point on its surface is equidistant from its center.",
            "Torus": "A torus is a donut-shaped surface generated by revolving a circle around an axis coplanar with the circle.",
            "Helix": "A helix is a 3D curve that winds around a cylinder or cone. DNA has a double helix structure.",
            "Klein Bottle": "A Klein bottle is a mathematical surface with no distinct inside or outside - a non-orientable surface.",
            "Möbius Strip": "A Möbius strip is a surface with only one side and one boundary curve. It's a fascinating topological object.",
            "Parametric Curves": "These are 3D curves defined by parametric equations, creating beautiful intertwined patterns."
        }
        
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(tk.END, info_text.get(shape_name, "No information available."))
    
    def toggle_grid(self):
        """Toggle grid display"""
        self.update_shape()
    
    def start_animation(self):
        """Start the rotation animation"""
        if not self.is_animating:
            self.is_animating = True
            self.start_btn.config(state='disabled')
            self.stop_btn.config(state='normal')
            self.status_label.config(text="Animating...")
            
            self.animation_thread = threading.Thread(target=self.animate)
            self.animation_thread.daemon = True
            self.animation_thread.start()
    
    def stop_animation(self):
        """Stop the rotation animation"""
        self.is_animating = False
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.status_label.config(text="Ready")
    
    def animate(self):
        """Animation loop"""
        fps_counter = 0
        last_time = time.time()
        
        while self.is_animating:
            try:
                self.speed = self.speed_var.get()
                self.elevation = self.elev_var.get()
                
                self.ax.view_init(elev=self.elevation, azim=self.angle)
                self.canvas.draw()
                
                self.angle += self.speed
                if self.angle >= 360:
                    self.angle = 0
                
                # FPS calculation
                fps_counter += 1
                current_time = time.time()
                if current_time - last_time >= 1.0:
                    self.fps_label.config(text=f"FPS: {fps_counter}")
                    fps_counter = 0
                    last_time = current_time
                
                time.sleep(0.05)  # ~20 FPS
                
            except Exception as e:
                print(f"Animation error: {e}")
                break
    
    def on_closing(self):
        """Handle application closing"""
        self.stop_animation()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = Shape3DViewer(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()