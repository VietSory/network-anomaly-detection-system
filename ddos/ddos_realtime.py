import socket
import struct
import numpy as np
import joblib
import os
import sys
from datetime import datetime

# Thêm đường dẫn để import được file send_mail.py
sys.path.append('../apachelog')
try:
    from send_mail import send_alert_email
except ImportError:
    print("[Warning] Không tìm thấy file send_mail.py.")
    def send_alert_email(**kwargs): print("[Mock] Email sent."); return True

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
from tensorflow.keras.models import load_model

# --- CẤU HÌNH ---
MODEL_FILE = "../model/ae_ddos.keras"
SCALER_FILE = "../model/scaler_ddos.pkl"
THRESH_FILE = "../model/threshold_ddos.npy"
UDP_PORT = 9995

# --- CẤU HÌNH EMAIL ---
SENDER_EMAIL = "vietpno3@gmail.com"
SENDER_PASSWORD = ""
RECIPIENT_EMAIL = "nampno3@gmail.com"

print("[Init] Loading model & scaler...")
model = load_model(MODEL_FILE, compile=False)
scaler = joblib.load(SCALER_FILE)
threshold = float(np.load(THRESH_FILE))
print(f"[Init] Threshold={threshold:.4f}")

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", UDP_PORT))
print(f"[DDoS Monitor] Listening UDP port {UDP_PORT}...")

# --- BIẾN TRẠNG THÁI ---
suspicion_score = 0
ALERT_TRIGGER = 500  
email_sent_count = 0
MAX_EMAIL_LIMIT = 10 

def parse_record(data):
    # Chuyển bytes sang IP string
    src_ip = socket.inet_ntoa(data[0:4])
    dst_ip = socket.inet_ntoa(data[4:8])
    
    dPkts = struct.unpack("!I", data[16:20])[0]
    dOctets = struct.unpack("!I", data[20:24])[0]
    srcPort = struct.unpack("!H", data[32:34])[0]
    dstPort = struct.unpack("!H", data[34:36])[0]
    prot = data[37]
    
    # Trả về full data
    return [src_ip, dst_ip, srcPort, dstPort, prot, dPkts, dOctets]

try:
    while True:
        pkt, addr = sock.recvfrom(65535)
        if len(pkt) < 24: continue

        version, count = struct.unpack("!HH", pkt[:4])
        if version != 5: continue

        batch_full = []     # Chứa cả IP (để log/mail)
        batch_features = [] # CHỈ chứa số (để đưa vào AI)

        offset = 24
        for _ in range(count):
            if offset + 48 > len(pkt): break
            rec = pkt[offset : offset + 48]
            
            # row = [SrcIP, DstIP, SrcPort, DstPort, Prot, Pkts, Bytes]
            row = parse_record(rec)
            
            batch_full.append(row)
            # CẮT BỎ IP: Lấy từ index 2 trở đi (SrcPort, DstPort, Prot, Pkts, Bytes)
            # Đây là bước quan trọng để tránh lỗi "String to Float"
            batch_features.append(row[2:]) 
            
            offset += 48

        if not batch_full: continue

        # 1. AI PREDICTION (Dùng batch_features chỉ chứa số)
        X_batch = np.array(batch_features)
        # Giờ X_batch chỉ toàn số, Scaler sẽ chạy ngon lành
        X_scaled = scaler.transform(X_batch)
        recons = model.predict(X_scaled, verbose=0)
        mses = np.mean(np.square(X_scaled - recons), axis=1)

        # 2. LOGIC CẢNH BÁO
        for i, mse in enumerate(mses):
            # Lấy lại thông tin đầy đủ từ batch_full
            attacker_ip = batch_full[i][0]
            target_ip = batch_full[i][1]
            src_port = batch_full[i][2]  # Lấy từ batch_full cho chính xác index
            dst_port = batch_full[i][3]
            pkts = batch_full[i][5]
            bytes_val = batch_full[i][6]

            is_bad_packet = False
            reason = ""

            # Kiểm tra điều kiện
            if mse > threshold:
                is_bad_packet = True
                reason = f"High MSE ({mse:.4f})"
            elif bytes_val > 1000:
                is_bad_packet = True
                reason = f"Large Packet Size ({bytes_val})"

            # Tính điểm nghi ngờ
            if is_bad_packet:
                suspicion_score += 1
            else:
                suspicion_score = max(0, suspicion_score - 1)

            # --- QUYẾT ĐỊNH ---
            if suspicion_score > ALERT_TRIGGER:
                suspicion_score = min(550, suspicion_score) # Cap max score

                print(f"🚨 [ALERT] DDoS Attack! IP={attacker_ip} -> {target_ip}:{dst_port} | {reason}")

                # GỬI EMAIL
                if email_sent_count < MAX_EMAIL_LIMIT:
                    current_time = datetime.now().strftime("%d/%b/%Y:%H:%M:%S +0700")
                    
                    ddos_info_map = {
                        'ip': attacker_ip,
                        'path': f"{target_ip}:{dst_port} (UDP)",
                        'datetime': current_time,
                        'method': "UDP Flood",
                        'status': "CRITICAL ALERT",
                        'size': bytes_val,
                        'referrer': "System: NetFlow Monitor",
                        'user_agent': f"Your server is being ddos Reason: Many packets was sent to your server from strange ip make your server slow and crash.Please check your server now!"
                    }

                    try:
                        success = send_alert_email(
                            sender_email=SENDER_EMAIL,
                            sender_password=SENDER_PASSWORD,
                            recipient_email=RECIPIENT_EMAIL,
                            log_info=ddos_info_map,
                            recon_error=float(mse)
                        )
                        if success:
                            email_sent_count += 1
                            print(f"   📧 Sent Email ({email_sent_count}/{MAX_EMAIL_LIMIT})")
                    except Exception as e:
                        print(f"   [Error sending mail] {e}")

            else:
                # Reset bộ đếm mail nếu hết tấn công
                if suspicion_score == 0:
                    email_sent_count = 0
                
                # In OK đại diện dòng đầu tiên
                if i == 0:
                    print(f"[OK] MSE={mse:.4f}")

except KeyboardInterrupt:
    print("\n[Stop] Stopped.")
except Exception as e:
    print(f"\n[Error] {e}")
