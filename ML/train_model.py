import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from xgboost import XGBClassifier
import joblib

df = pd.read_csv("simulated.csv")
df['timestamp'] = pd.to_datetime(df['timestamp'])
df = df.sort_values(by='timestamp').reset_index(drop=True)

flip_fraction = 0.01
nonfall_indices = df[df['fall'] == 0].sample(frac=flip_fraction, random_state=42).index
df.loc[nonfall_indices, 'fall'] = 1

df['z_t'] = df['z']
df['z_t-1'] = df['z'].shift(1)
df['z_t-2'] = df['z'].shift(2)

df['delta_z_t'] = df['z'].diff()
df['delta_z_t-1'] = df['delta_z_t'].shift(1)

df['dx'] = df['x'].diff()
df['dy'] = df['y'].diff()
df['dz'] = df['z'].diff()
df['velocity'] = np.sqrt(df['dx']**2 + df['dy']**2 + df['dz']**2)

df['is_dropping_fast'] = (df['delta_z_t'] < -0.3).astype(int)
df['z_std_3'] = df['z'].rolling(3).std().fillna(0)

df = df.dropna().reset_index(drop=True)

features = df[['z_t-1', 'z_t', 'delta_z_t', 'velocity', 'z_std_3']]  
target = df['fall'].astype(int)

X_train, X_val, y_train, y_val = train_test_split(features, target, test_size=0.2, random_state=42)

model = XGBClassifier(
    min_child_weight=1,
    gamma=0.1,
    use_label_encoder=False,
    eval_metric='logloss',
    random_state=42
)
model.fit(X_train, y_train)

y_proba = model.predict_proba(X_val)
threshold = 0.30 
y_pred = (y_proba[:, 1] >= threshold).astype(int)

print("Classification Report:")
print(classification_report(y_val, y_pred))

print("\nPrediction probabilities (first 10 rows):")
for i in range(10):
    actual = y_val.iloc[i]
    predicted = y_pred[i]
    print(f"Sample {i+1}: Actual={actual}, Predicted={predicted}, No Fall={y_proba[i][0]:.2f}, Fall={y_proba[i][1]:.2f}")

joblib.dump(model, "fall_detector_model_final.pkl")
print("Model saved as 'fall_detector_model_final.pkl'")
