import time
import pandas as pd
import numpy as np
import joblib
from router_parser import parse_router_log
from tensorflow.keras.models import load_model
from sklearn.preprocessing import MinMaxScaler
from send_mail import send_alert_email   # <-- thêm import

LOG_PATH = '/var/log/network_logs/merged_syslog.log'

# Load resources
LABEL_ENCODERS = joblib.load('../model/label_encoders_router.pkl')
SCALER = joblib.load('../model/scaler_router.pkl')
AUTOENCODER = load_model('../model/autoencoder_router.keras')
RECON_THRESHOLD = joblib.load('../model/reconstruction_router_threshold.pkl')  # threshold float
#RECON_THRESHOLD = 0.00000000000000005
print("Threshold:", RECON_THRESHOLD)
FEATURE_COLS = ['host', 'device', 'event_code', 'seq', 'hour']

# ============================
# Email cấu hình (THÊM MỚI)
# ============================
SENDER_EMAIL = "vietpno3@gmail.com"
SENDER_PASSWORD = ""   # App password
RECIPIENT_EMAIL = "nampno3@gmail.com"


def follow_log_file(file_path):
    with open(file_path, 'r') as f:
        f.seek(0, 2)
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.1)
                continue
            yield line.strip()


def encode_features(df: pd.DataFrame) -> pd.DataFrame:
    for col in ['host', 'device', 'event_code']:
        le = LABEL_ENCODERS[col]
        df[col+'_enc'] = df[col].map(lambda x: le.transform([x])[0] if x in le.classes_ else -1)
    return df


def detect_anomaly(df: pd.DataFrame):
    X = df[['host_enc', 'device_enc', 'event_code_enc', 'seq', 'hour']].fillna(0)
    X_scaled = SCALER.transform(X)
    X_pred = AUTOENCODER.predict(X_scaled, verbose=0)
    mse = np.mean(np.power(X_scaled - X_pred, 2), axis=1)
    df['anomaly'] = mse > RECON_THRESHOLD
    df['recon_error'] = mse   # THÊM để gửi email
    return df


def realtime_monitor_router(log_path):
    print("[Router] Đang giám sát real-time...")

    for line in follow_log_file(log_path):
        try:
            parsed = parse_router_log(line)
            required_keys = ['host', 'device', 'event_code', 'seq', 'hour', 'message']
            if not all(k in parsed for k in required_keys):
                print(f"[Parser SKIP] Missing keys in line: {line}")
                continue

            df = pd.DataFrame([parsed])
            df = encode_features(df)
            df = detect_anomaly(df)

            for _, row in df.iterrows():
                status = "ANOMALY" if row['anomaly'] else "Normal"

                print(f"[{status}] {row['timestamp_iso']} | {row['host']} | {row['device']} | {row['event_code']} | {row['message']}")

                # ======================================
                # GỬI EMAIL KHI PHÁT HIỆN BẤT THƯỜNG
                # ======================================
                if row['anomaly']:
                    log_info = {
                        "timestamp": row['timestamp_iso'],
                        "host": row['host'],
                        "device": row['device'],
                        "event_code": row['event_code'],
                        "message": row['message']
                    }

                    send_alert_email(
                        sender_email=SENDER_EMAIL,
                        sender_password=SENDER_PASSWORD,
                        recipient_email=RECIPIENT_EMAIL,
                        log_info=log_info,
                        recon_error=row['recon_error']
                    )

        except Exception as e:
            print(f"[Parser ERROR] {e}")


if __name__ == '__main__':
    realtime_monitor_router(LOG_PATH)
