import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# Generate polar coordinates
theta = np.linspace(0, 2 * np.pi, 200)
r = 1 - np.sin(theta)

# Set up the polar plot
fig, ax = plt.subplots(subplot_kw={'projection': 'polar'}, figsize=(6, 6))
ax.set_title("Tracing the Cardioid: $r = 1 - \sin\\theta$", va='bottom')
ax.set_rticks([0.5, 1.0, 1.5, 2.0])  # Optional: add radial ticks

# Create line and tracing point
line, = ax.plot([], [], lw=2, color='blue')
point, = ax.plot([], [], 'ro')  # red dot

# Initialization function
def init():
    line.set_data([], [])
    point.set_data([], [])
    return line, point

# Animation update function
def animate(i):
    line.set_data(theta[:i], r[:i])
    point.set_data([theta[i-1]], [r[i-1]])  # Must be lists!
    return line, point

# Create the animation
ani = animation.FuncAnimation(
    fig, animate, init_func=init,
    frames=len(theta), interval=30, blit=True
)

# Save as GIF using Pillow
ani.save("cardioid_tracing_heart.gif", writer='pillow', fps=30)

print("✅ GIF saved successfully as 'cardioid_tracing.gif'")
