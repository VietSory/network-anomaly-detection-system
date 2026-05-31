import struct, ipaddress, csv, os

RAW_FILE = "../data/raw_flow.log"
CSV_FILE = "../data/processed_flow.csv"
os.makedirs(os.path.dirname(CSV_FILE), exist_ok=True)

records = []

with open(RAW_FILE, "rb") as f:
    while True:
        header = f.read(24)
        if len(header) < 24:
            break
        version, count, *_ = struct.unpack('!HHIIIIBBH', header)
        if version != 5:
            continue
        for _ in range(count):
            rec = f.read(48)
            if len(rec) < 48:
                print("[WARN] Incomplete record skipped")
                break
            src_ip = str(ipaddress.IPv4Address(rec[0:4]))
            dst_ip = str(ipaddress.IPv4Address(rec[4:8]))
            dPkts, dOctets = struct.unpack('!II', rec[16:24])
            srcPort, dstPort = struct.unpack('!HH', rec[32:36])
            prot = rec[37]
            records.append([src_ip, dst_ip, srcPort, dstPort, prot, dPkts, dOctets])

with open(CSV_FILE, "w", newline='') as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(['src_ip','dst_ip','src_port','dst_port','protocol','packets','bytes'])
    writer.writerows(records)

print(f"[parse] OK wrote: {CSV_FILE} total: {len(records)}")

