import pandas as pd
import glob
import os

# Use full path with raw string (note the 'r' prefix)
folder_path = r"D:\Thesis\ML\text_files"

# Match all .txt files in that folder
txt_files = glob.glob(os.path.join(folder_path, "*.txt"))

print("Found files:", txt_files)

if not txt_files:
    raise ValueError("No .txt files found!")

# Combine all text files into one DataFrame
combined_df = pd.concat([pd.read_csv(f) for f in txt_files], ignore_index=True)

# Save the combined data
combined_df.to_csv("combined.csv", index=False)
print("Saved: combined_unseen_data.csv")
