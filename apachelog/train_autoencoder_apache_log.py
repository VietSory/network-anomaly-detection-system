#!/usr/bin/env python
# coding: utf-8

# In[19]:


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib
import tensorflow as tf
from sklearn.preprocessing import LabelEncoder, MinMaxScaler
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense


# 

# In[20]:


# 1. Đọc và xử lý dữ liệu
df = pd.read_csv('/home/viet/Logs-Anomaly-Detection/data/processed_access_log.csv')  # Dùng / cho path tương thích Unix & Windows
df['datetime'] = pd.to_datetime(df['datetime'], format='%d/%b/%Y:%H:%M:%S %z', errors='coerce', utc=True
)
df = df.dropna(subset=['datetime'])  # Bỏ dòng không parse được
df['hour'] = df['datetime'].dt.hour

# 2. Mã hóa các cột
label_encoders = {}
for col in ['ip', 'method', 'path', 'referrer', 'user_agent']:
    le = LabelEncoder()
    df[col] = df[col].astype(str)
    df[col + '_enc'] = le.fit_transform(df[col])
    label_encoders[col] = le

# 3. Chọn đặc trưng đầu vào
feature_columns = ['ip_enc', 'method_enc', 'path_enc', 'status', 'size', 'referrer_enc', 'user_agent_enc', 'hour']
features = df[feature_columns]

# 4. Chuẩn hóa
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(features)

# 5. Xây mô hình Autoencoder
input_dim = X_scaled.shape[1]
input_layer = Input(shape=(input_dim,))
encoded = Dense(16, activation='relu')(input_layer)
encoded = Dense(8, activation='relu')(encoded)
decoded = Dense(16, activation='relu')(encoded)
output_layer = Dense(input_dim, activation='sigmoid')(decoded)

autoencoder = Model(inputs=input_layer, outputs=output_layer)
autoencoder.compile(optimizer='adam', loss='mse')

# 6. Huấn luyện mô hình
history = autoencoder.fit(
    X_scaled, X_scaled,
    epochs=100,
    batch_size=32,
    shuffle=True,
    validation_split=0.1,
    verbose=1
)

# 7. Dự đoán và đánh giá lỗi
reconstructions = autoencoder.predict(X_scaled)
reconstruction_errors = tf.keras.losses.mse(X_scaled, reconstructions).numpy()

# 8. Ngưỡng phát hiện bất thường
threshold = reconstruction_errors.mean() + 2 * reconstruction_errors.std()
df['reconstruction_error'] = reconstruction_errors
df['anomaly'] = df['reconstruction_error'] > threshold

# 9. In kết quả
anomalies = df[df['anomaly']]
print("✅ Số dòng bất thường phát hiện:", len(anomalies))
print(anomalies[['ip', 'datetime', 'method', 'path', 'status', 'size', 'reconstruction_error']])

# 10. Lưu mô hình và preprocessing
autoencoder.save('/home/viet/Logs-Anomaly-Detection/model/autoencoder_model.keras')
joblib.dump(scaler, '/home/viet/Logs-Anomaly-Detection/model/scaler.pkl')
joblib.dump(label_encoders, '/home/viet/Logs-Anomaly-Detection/model/label_encoders.pkl')
joblib.dump(threshold, '/home/viet/Logs-Anomaly-Detection/model/reconstruction_threshold.pkl')

# 11. Vẽ biểu đồ reconstruction error
plt.figure(figsize=(12, 6))
plt.plot(df['reconstruction_error'], label='Reconstruction Error')
plt.axhline(threshold, color='red', linestyle='--', label=f'Threshold = {threshold:.4f}')
plt.title('Biểu đồ lỗi tái tạo (Reconstruction Error)')
plt.xlabel('Dòng log')
plt.ylabel('Mức lỗi')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig('/home/viet/Logs-Anomaly-Detection/model/reconstruction_error_plot.png')
plt.show()


# In[ ]:





# In[ ]:




