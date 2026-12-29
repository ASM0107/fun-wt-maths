import matplotlib.pyplot as plt
import numpy as np

# Create a grid of x and y values
x = np.linspace(-2, 2, 800)
y = np.linspace(-2, 2, 800)
X, Y = np.meshgrid(x, y)

# Define the implicit equation of the heart curve
F = (X**2 + Y**2 - 1)**3 - X**2 * Y**3

# Plot the curve
plt.figure(figsize=(6, 6))
plt.contour(X, Y, F, levels=[0], colors='red')
plt.title(r'Curve: $(x^2 + y^2 - 1)^3 = x^2 y^3$')
plt.xlabel('x')
plt.ylabel('y')
plt.grid(True)
plt.axis('equal')
plt.show()
