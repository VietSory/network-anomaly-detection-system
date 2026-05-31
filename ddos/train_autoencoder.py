import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from tensorflow.keras import models, layers
import joblib
import os

CSV_FILE = "../data/processed_flow.csv"
MODEL_FILE = "../model/ae_ddos.keras"
SCALER_FILE = "../model/scaler_ddos.pkl"
THRESH_FILE = "../model/threshold_ddos.npy"

os.makedirs("../model", exist_ok=True)

# Load data
df = pd.read_csv(CSV_FILE)

# 5 feature numeric
features = ["src_port", "dst_port", "protocol", "packets", "bytes"]
X = df[features].values

# Normalize (FULL SCALER, not mean only)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
joblib.dump(scaler, SCALER_FILE)

input_dim = X_scaled.shape[1]

# Autoencoder model
model = models.Sequential([
    layers.Input(shape=(input_dim,)),
    layers.Dense(8, activation="relu"),
    layers.Dense(4, activation="relu"),
    layers.Dense(8, activation="relu"),
    layers.Dense(input_dim, activation="linear")
])

model.compile(optimizer='adam', loss='mse')
model.fit(X_scaled, X_scaled, epochs=30, batch_size=64, verbose=1)

# Save model
model.save(MODEL_FILE)

# Compute threshold dynamically
recon = model.predict(X_scaled)
mse = np.mean(np.square(X_scaled - recon), axis=1)

threshold = np.mean(mse) + 3 * np.std(mse)  # 3-sigma rule
np.save(THRESH_FILE, threshold)

print(f"[TRAIN] OK model saved, threshold={threshold}")

