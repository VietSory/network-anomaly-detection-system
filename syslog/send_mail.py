import smtplib
from email.mime.text import MIMEText

def send_alert_email(sender_email, sender_password, recipient_email, log_info, recon_error):
    try:
        # ===========================
        # PHÂN LOẠI LOG
        # ===========================
        if "ip" in log_info:
            # --- Apache ---
            subject = "[ALERT] Apache Log Anomaly Detected"
            body = (
                f"Apache anomaly detected!\n\n"
                f"IP: {log_info.get('ip')}\n"
                f"Path: {log_info.get('path')}\n"
                f"Method: {log_info.get('method')}\n"
                f"Status: {log_info.get('status')}\n"
                f"Time: {log_info.get('datetime')}\n"
                f"Reconstruction Error: {recon_error:.5f}\n"
            )

        else:
            # --- Router ---
            subject = "[ALERT] Router Log Anomaly Detected"
            body = (
                f"Router anomaly detected!\n\n"
                f"Timestamp: {log_info.get('timestamp')}\n"
                f"Host: {log_info.get('host')}\n"
                f"Device: {log_info.get('device')}\n"
                f"Event: {log_info.get('event_code')}\n"
                f"Message: {log_info.get('message')}\n"
                f"Reconstruction Error: {recon_error:.5f}\n"
            )

        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = sender_email
        msg['To'] = recipient_email

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, recipient_email, msg.as_string())
        server.quit()

        print("[EMAIL] Thông báo đã được gửi thành công!")

    except Exception as e:
        print(f"Lỗi khi gửi email: {e}")
