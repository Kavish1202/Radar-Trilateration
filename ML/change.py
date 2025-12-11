import pandas as pd

# Load file (auto-detect tab or comma separator)
df = pd.read_csv("combined.csv", sep=None, engine='python')

# Normalize and convert 'fall' column
df['fall'] = df['fall'].astype(str).str.strip().str.lower().map({'false': 0, 'true': 1})

# Drop rows where 'fall' could not be mapped
df = df.dropna(subset=['fall'])

# Convert safely to int
df['fall'] = df['fall'].astype(int)

# Save cleaned version
df.to_csv("combined_clean.csv", index=False)
print("Saved cleaned version as 'combined_clean.csv'")
