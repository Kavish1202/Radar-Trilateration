import joblib
import pandas as pd
import numpy as np


model = joblib.load("fall_detector_model_final.pkl")

df_test = pd.read_csv("combined.csv")
df_test['timestamp'] = pd.to_datetime(df_test['timestamp'])
df_test = df_test.sort_values(by='timestamp').reset_index(drop=True)

df_test['z_t'] = df_test['z']
df_test['z_t-1'] = df_test['z'].shift(1)
df_test['delta_z_t'] = df_test['z'].diff()
df_test['dx'] = df_test['x'].diff()
df_test['dy'] = df_test['y'].diff()
df_test['dz'] = df_test['z'].diff()
df_test['velocity'] = np.sqrt(df_test['dx']**2 + df_test['dy']**2 + df_test['dz']**2)
df_test['z_std_3'] = df_test['z'].rolling(3).std().fillna(0)

df_test = df_test.dropna().reset_index(drop=True)

X_test = df_test[['z_t-1', 'z_t', 'delta_z_t', 'velocity', 'z_std_3']]
y_test = df_test['fall']


threshold = 0.30 
y_proba = model.predict_proba(X_test)
y_pred = (y_proba[:, 1] >= threshold).astype(int)

from sklearn.metrics import classification_report
print("Evaluation on combined.csv:")
print(classification_report(y_test, y_pred))

df_test['predicted_fall'] = y_pred
df_test['fall_probability'] = y_proba[:, 1]
df_test.to_csv("combined_predictions.csv", index=False)
print("Predictions saved to combined_predictions.csv")
