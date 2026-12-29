import matplotlib.pyplot as plt
import numpy as np

# Define theta from 0 to 2*pi
theta = np.linspace(0, 2 * np.pi, 1000)

# Define the polar function
r = 1 - np.sin(theta)

# Plot the polar curve
plt.figure(figsize=(6, 6))
ax = plt.subplot(111, projection='polar')
ax.plot(theta, r, label=r"$r = 1 - \sin\theta$", color='red')
ax.set_title("Polar Plot of $r = 1 - \sin\\theta$", va='bottom')
ax.legend(loc='upper right')
plt.show()