import pandas as pd
from router_parser import parse_router_log
import joblib
from sklearn.preprocessing import LabelEncoder

def preprocess_router_file(input_path, output_path_csv, output_le_path):
    logs = []

    with open(input_path, 'r') as f:
        for line in f:
            try:
                parsed = parse_router_log(line.strip())
                logs.append(parsed)
            except Exception:
                continue

    df = pd.DataFrame(logs)

    # Tạo LabelEncoders cho các cột categorical
    le_dict = {}
    for col in ['host', 'device', 'event_code']:
        le = LabelEncoder()
        df[col + '_enc'] = le.fit_transform(df[col])
        le_dict[col] = le

    # Lưu LabelEncoders để dùng cho realtime
    joblib.dump(le_dict, output_le_path)

    # Lưu file CSV đã encode
    df.to_csv(output_path_csv, index=False)
    print("[✔] Saved processed router log to:", output_path_csv)
    print("[✔] Saved router LabelEncoders to:", output_le_path)


if __name__ == '__main__':
    preprocess_router_file(
        input_path='/var/log/network_logs/merged_syslog.log',
        output_path_csv='/home/viet/Logs-Anomaly-Detection/data/processed_router_log_encoded.csv',
        output_le_path='/home/viet/Logs-Anomaly-Detection/model/label_encoders_router.pkl'
    )
