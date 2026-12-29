import matplotlib.pyplot as plt
import numpy as np
import matplotlib.animation as animation

# Grid setup
x = np.linspace(-2, 2, 800)
y = np.linspace(-2, 2, 800)
X, Y = np.meshgrid(x, y)

# Define the figure
fig, ax = plt.subplots(figsize=(6, 6))
ax.set_aspect('equal')

# Update function for animation
def update(frame):
    ax.clear()
    ax.set_title('Animating: $(x^2 + y^2 - 1)^3 = x^2 y^3$')
    ax.set_xlabel('x')
    ax.set_ylabel('y')
    ax.grid(True)
    scale = 1 + 0.1 * np.sin(frame / 10)
    F = (scale * (X**2 + Y**2 - 1))**3 - X**2 * Y**3
    ax.contour(X, Y, F, levels=[0], colors='red')

# Create the animation
ani = animation.FuncAnimation(fig, update, frames=60, interval=100)

# Save or display
ani.save("heart_curve_animation.gif", writer="pillow")
