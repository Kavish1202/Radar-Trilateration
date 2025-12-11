# radar_3d_visualizer.py – Live 3D Plot from trilateration_log.txt

import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.animation as animation
import pandas as pd

LOG_FILE = "walking_in_circles.txt" # Write the name of the required file

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
sc = ax.scatter([], [], [], c=[], cmap='coolwarm', s=60)

ax.set_xlim(0, 5)
ax.set_ylim(0, 4)
ax.set_zlim(0, 3)
ax.set_xlabel('X (m)')
ax.set_ylabel('Y (m)')
ax.set_zlabel('Z (m)')
ax.set_title("Live Radar Tracking (3D)")

# Update function for animation
def update(frame):
    try:
        df = pd.read_csv(LOG_FILE, sep='\t')
        xs = df['x'].astype(float)
        ys = df['y'].astype(float)
        zs = df['z'].astype(float)
        falls = df['fall'].astype(bool)

        ax.clear()
        ax.set_xlim(0, 5)
        ax.set_ylim(0, 4)
        ax.set_zlim(0, 3)
        ax.set_xlabel('X (m)')
        ax.set_ylabel('Y (m)')
        ax.set_zlabel('Z (m)')
        ax.set_title("Live Radar Tracking (3D)")

        colors = ['red' if fall else 'blue' for fall in falls]
        ax.scatter(xs, ys, zs, c=colors, s=60)

    except Exception as e:
        print("Error updating plot:", e)

ani = animation.FuncAnimation(fig, update, interval=1000)
plt.tight_layout()
plt.show()
