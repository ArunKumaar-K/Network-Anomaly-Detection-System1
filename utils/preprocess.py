from scapy.layers.inet import IP, TCP, UDP
import pandas as pd
import socket
import struct

# Convert IP to numeric format
def ip_to_int(ip):
    try:
        return struct.unpack("!I", socket.inet_aton(ip))[0]
    except:
        return 0

# Convert protocol to a fixed set of numbers (TCP=6, UDP=17, etc.)
def clean_protocol(proto):
    return int(proto) if str(proto).isdigit() else 0

# Load and preprocess the data
def preprocess_live_data(filepath='data/live_traffic.csv'):
    try:
        df = pd.read_csv(filepath)

        # Convert categorical features
        df['src_ip'] = df['src_ip'].apply(ip_to_int)
        df['dst_ip'] = df['dst_ip'].apply(ip_to_int)
        df['protocol'] = df['protocol'].apply(clean_protocol)

        # Fill NaNs
        df = df.fillna(0)

        # Drop timestamp (not useful for model input)
        df.drop(columns=['timestamp'], inplace=True, errors='ignore')

        return df
    except Exception as e:
        print(f"[ERROR] Preprocessing failed: {e}")
        return pd.DataFrame()
def preprocess_packet(packet):
    if IP in packet:
        ip_layer = packet[IP]
        src_ip = ip_to_int(ip_layer.src)
        dst_ip = ip_to_int(ip_layer.dst)
        length = len(packet)
        proto = ip_layer.proto

        src_port = dst_port = 0
        if TCP in packet or UDP in packet:
            src_port = packet.sport
            dst_port = packet.dport

        return {
            "src_ip": src_ip,
            "dst_ip": dst_ip,
            "src_port": src_port,
            "dst_port": dst_port,
            "protocol": proto,
            "length": length
        }
    return None
