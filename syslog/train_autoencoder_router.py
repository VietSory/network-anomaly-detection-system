import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense
from tensorflow.keras.optimizers import Adam
import joblib

# Load processed router log
df = pd.read_csv('../data/processed_router_log_encoded.csv')

feature_cols = ['host_enc', 'device_enc', 'event_code_enc', 'seq', 'hour']
X = df[feature_cols].fillna(0)

# Scale dữ liệu
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)
joblib.dump(scaler, '../model/scaler_router.pkl')

# Split train/test
X_train, X_test = train_test_split(X_scaled, test_size=0.2, random_state=42)

# Build autoencoder
input_dim = X_train.shape[1]
input_layer = Input(shape=(input_dim,))
encoded = Dense(32, activation='relu')(input_layer)
encoded = Dense(16, activation='relu')(encoded)
decoded = Dense(32, activation='relu')(encoded)
decoded = Dense(input_dim, activation='linear')(decoded)

autoencoder = Model(inputs=input_layer, outputs=decoded)
autoencoder.compile(optimizer=Adam(0.001), loss='mse')

autoencoder.fit(X_train, X_train, epochs=50, batch_size=16, validation_data=(X_test, X_test))
autoencoder.save('../model/autoencoder_router.keras')
X_train_pred = autoencoder.predict(X_train)
mse_train = np.mean(np.power(X_train - X_train_pred, 2), axis=1)

# Lấy ngưỡng là phân vị thứ 95 (95% dữ liệu được coi là bình thường)
threshold = np.percentile(mse_train, 95)
joblib.dump(threshold, '../model/reconstruction_router_threshold.pkl')
print(f"[✔] Đã lưu Threshold ({threshold}) vào model/reconstruction_router_threshold.pkl")
print("[✔] Autoencoder router đã train xong và lưu vào model/")
