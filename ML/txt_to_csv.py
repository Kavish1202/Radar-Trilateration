# import pandas as pd

# # Read the raw tab-separated data file
# df = pd.read_csv("walking_and_falling.txt", sep="\t")

# # Ensure correct data types
# df['timestamp'] = pd.to_datetime(df['timestamp'])  # DateTime format
# df['x'] = pd.to_numeric(df['x'], errors='coerce')  # Forces invalids to NaN
# df['y'] = pd.to_numeric(df['y'], errors='coerce')
# df['z'] = pd.to_numeric(df['z'], errors='coerce')
# df['fall'] = df['fall'].astype(str)  # Keep it as text ("True"/"False")

# # Save to a clean CSV for Minitab
# df.to_csv("clean_fall_data.csv", index=False)


# import pandas as pd

# # Load the semicolon-separated file with timestamp
# df = pd.read_csv("clean_fall_data.csv", sep=';')

# # Drop the timestamp column
# df = df.drop(columns=['timestamp'])

# # Add dummy radar values
# df.insert(0, 'radar1', 1.0)
# df.insert(1, 'radar2', 1.0)
# df.insert(2, 'radar3', 1.0)

# # Save in the correct format
# df.to_csv("test.csv", index=False)

import pandas as pd

# Load the CSV file
df = pd.read_csv("simulated_mmwave_data.csv")  # replace with actual filename

# Drop radar1, radar2, radar3
df = df.drop(columns=["radar1", "radar2", "radar3"])

# Save the cleaned file
df.to_csv("cleaned_fall_data.csv", index=False)
print("Saved as cleaned_fall_data.csv")
