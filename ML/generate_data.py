# import pandas as pd
# import random

# def simulate_data(num_samples=5000, fall_probability=0.3):
#     data = []
#     base_x, base_y, base_z = 1.45, 1.15, 0.74

#     for i in range(num_samples):
#         fall = random.random() < fall_probability

#         if fall:
#             # Make fall data close to no-fall data: hard to separate
#             r1 = round(random.uniform(0.8, 1.5), 3)
#             r2 = round(random.uniform(0.6, 1.0), 3)
#             r3 = round(random.uniform(0.6, 1.0), 3)
#             x = round(base_x + random.uniform(-0.03, 0.03), 2)
#             y = round(base_y + random.uniform(-0.03, 0.03), 2)
#             z = round(base_z + random.uniform(-0.05, -0.01), 2)  # slightly lower
#         else:
#             r1 = round(random.uniform(0.7, 1.4), 3)
#             r2 = round(random.uniform(0.6, 1.0), 3)
#             r3 = round(random.uniform(0.6, 1.0), 3)
#             x = round(base_x + random.uniform(-0.03, 0.03), 2)
#             y = round(base_y + random.uniform(-0.03, 0.03), 2)
#             z = round(base_z + random.uniform(-0.02, 0.02), 2)

#         data.append([r1, r2, r3, x, y, z, int(fall)])  # cast fall to int

#     return pd.DataFrame(data, columns=['radar1', 'radar2', 'radar3', 'x', 'y', 'z', 'fall'])

# # Generate and save the dataset
# df = simulate_data()
# df.to_csv("simulated_mmwave_data.csv", index=False)
# print("✅ Simulated data saved to 'simulated_mmwave_data.csv'")


import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_movement_data(start_time, duration_seconds, include_fall=False):
    data = []
    timestamp = start_time

    for _ in range(duration_seconds):
        for _ in range(3):  # 3 readings per second
            x = round(np.random.normal(1.2, 0.2), 2)
            y = round(np.random.normal(1.0, 0.2), 2)
            z = round(np.random.normal(1.0, 0.1), 2)
            fall = 0

            # Simulate 2% of non-falls with z <= 0.4 (to add ambiguity)
            if z < 0.4 and np.random.rand() < 0.02:
                fall = 0

            data.append([timestamp.strftime('%Y-%m-%d %H:%M:%S'), x, y, z, fall])
        timestamp += timedelta(seconds=1)

    if include_fall:
        for i in range(8):  # simulate a fall transition
            if i < 3:
                z = round(np.random.uniform(0.6, 0.8), 2)  # approaching ground
            else:
                z = round(np.random.uniform(0.35, 0.5), 2)  # overlapping region
            x = round(np.random.normal(1.0, 0.2), 2)
            y = round(np.random.normal(1.0, 0.2), 2)
            fall = int(z <= 0.45)
            data.append([timestamp.strftime('%Y-%m-%d %H:%M:%S'), x, y, z, fall])
            timestamp += timedelta(seconds=1)

    return data

# Build the dataset
all_data = []
current_time = datetime(2025, 5, 10, 12, 0, 0)
fall_count = 0
target_rows = 10000
desired_falls = int(target_rows * 0.03)

while len(all_data) < target_rows:
    include_fall = fall_count < desired_falls
    session = generate_movement_data(current_time, duration_seconds=20, include_fall=include_fall)
    current_time += timedelta(minutes=1)

    if include_fall:
        fall_count += sum(1 for row in session if row[-1] == 1)

    all_data.extend(session)

# Convert to DataFrame and trim
df = pd.DataFrame(all_data[:target_rows], columns=["timestamp", "x", "y", "z", "fall"])

# Add jitter to simulate sensor noise
df['x'] += np.random.normal(0, 0.05, size=len(df))
df['y'] += np.random.normal(0, 0.05, size=len(df))
df['z'] += np.random.normal(0, 0.03, size=len(df))

# Randomly flip 1.5% of fall labels to simulate mislabeling
num_to_flip = int(len(df) * 0.015)
flip_indices = df.sample(n=num_to_flip, random_state=42).index
df.loc[flip_indices, 'fall'] = 1 - df.loc[flip_indices, 'fall']

# Save to CSV
df.to_csv("simulated.csv", index=False, float_format="%.2f")
print("Dataset saved as 'simulated.csv'")
