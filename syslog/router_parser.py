import re
import pandas as pd

def parse_router_log(log_line: str) -> dict:
    """
    Parse Cisco IOS syslog line from rsyslog into structured fields.
    Works with logs like:
    2025-11-17T18:00:12.354830+00:00 r1 27: R1: *Nov 17 18:00:11.823: %LINK-5-CHANGED: Interface FastEthernet1/0, changed state to administratively down
    """

    pattern = (
        r'(?P<timestamp_iso>\S+)\s+'                         # 2025-11-17T18:00:12.354830+00:00
        r'(?P<host>[A-Za-z0-9._-]+)\s+'                      # r1
        r'(?P<seq>\d+):\s+'                                  # 27:
        r'(?P<device>[A-Za-z0-9/_-]+):\s+'                   # R1:
        r'\*(?P<cisco_timestamp>[A-Za-z]+\s+\d+\s+\d+:\d+:\d+\.\d+):\s+'  # *Nov 17 18:00:11.823:
        r'(?P<event_code>%[A-Za-z0-9_-]+-\d+-[A-Za-z]+):\s+' # %LINK-5-CHANGED:
        r'(?P<message>.+)$'                                  # Interface FastEthernet1/0, changed state...
    )

    match = re.match(pattern, log_line)
    if not match:
        raise ValueError(f"[Parser ERROR] Router log không khớp regex: {log_line}")

    data = match.groupdict()

    # Convert timestamp
    data['timestamp_iso'] = pd.to_datetime(data['timestamp_iso'], errors='coerce')
    data['seq'] = int(data['seq'])
    data['hour'] = data['timestamp_iso'].hour if not pd.isna(data['timestamp_iso']) else None

    return data


# Quick manual test
if __name__ == "__main__":
    test_line = "2025-11-17T18:00:12.354830+00:00 r1 27: R1: *Nov 17 18:00:11.823: %LINK-5-CHANGED: Interface FastEthernet1/0, changed state to administratively down"

    print(parse_router_log(test_line))
