import numpy as np
import pandas as pd
from scapy.all import sniff, IP, TCP, UDP
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense
from tensorflow.keras import regularizers
from collections import deque, defaultdict
import time
import threading
import tkinter as tk
from tkinter import font

# --- Feature Extraction Utilities ---
flow_stats = defaultdict(lambda: {'bytes': 0, 'packets': 0, 'start': None, 'last': None})

def extract_features(packet):
    # Basic header features
    src_ip = packet[IP].src if IP in packet else '0.0.0.0'
    dst_ip = packet[IP].dst if IP in packet else '0.0.0.0'
    proto = packet[IP].proto if IP in packet else 0
    pkt_len = len(packet)
    src_port = packet[TCP].sport if TCP in packet else (packet[UDP].sport if UDP in packet else 0)
    dst_port = packet[TCP].dport if TCP in packet else (packet[UDP].dport if UDP in packet else 0)
    flags = int(packet[TCP].flags) if TCP in packet else 0
    ttl = int(packet[IP].ttl) if IP in packet else 0

    # Flow key and time features
    flow_key = (src_ip, dst_ip, src_port, dst_port, proto)
    now = time.time()
    stats = flow_stats[flow_key]
    if stats['start'] is None:
        stats['start'] = now
    stats['last'] = now
    stats['bytes'] += pkt_len
    stats['packets'] += 1
    duration = stats['last'] - stats['start'] if stats['last'] and stats['start'] else 0
    bytes_per_sec = stats['bytes'] / duration if duration > 0 else 0
    pkts_per_sec = stats['packets'] / duration if duration > 0 else 0

    # Time-series behavior
    if 'sizes' not in stats:
        stats['sizes'] = deque(maxlen=10)
    stats['sizes'].append(pkt_len)
    avg_pkt_size = np.mean(stats['sizes']) if stats['sizes'] else pkt_len

    # Feature vector
    features = [
        pkt_len, ttl, proto, flags, src_port, dst_port,
        duration, bytes_per_sec, pkts_per_sec, avg_pkt_size
    ]
    
    # Display info
    display_info = {
        'src_ip': src_ip, 'dst_ip': dst_ip, 
        'src_port': src_port, 'dst_port': dst_port,
        'proto': proto, 'pkt_len': pkt_len, 
        'ttl': ttl, 'flags': flags,
        'duration': duration, 'bytes/sec': bytes_per_sec, 
        'pkts/sec': pkts_per_sec, 'avg_pkt_size': avg_pkt_size
    }
    return features, display_info

# --- Autoencoder Model ---
def build_autoencoder(input_dim):
    input_layer = Input(shape=(input_dim,))
    encoded = Dense(16, activation="relu", activity_regularizer=regularizers.l1(1e-5))(input_layer)
    encoded = Dense(8, activation="relu")(encoded)
    decoded = Dense(16, activation="relu")(encoded)
    output_layer = Dense(input_dim, activation="linear")(decoded)
    autoencoder = Model(inputs=input_layer, outputs=output_layer)
    autoencoder.compile(optimizer='adam', loss='mse')
    return autoencoder

# --- Data Collection ---
def collect_normal_packets(n=50):
    print("\n" + "="*60)
    print("🛠️  TRAINING MODE: Collecting Normal Traffic Patterns".center(60))
    print("="*60 + "\n")
    features = []
    def collect(pkt):
        feat, _ = extract_features(pkt)
        if sum(feat) > 0:
            features.append(feat)
        return len(features) >= n
    sniff(prn=collect, stop_filter=lambda x: len(features) >= n, count=0)
    return np.array(features)

# --- Training ---
def train_autoencoder(autoencoder, X_train):
    print("\n" + "="*60)
    print("🧠 AI MODEL TRAINING IN PROGRESS".center(60))
    print("="*60 + "\n")
    autoencoder.fit(X_train, X_train, epochs=12, batch_size=32, shuffle=True, verbose=1)
    reconstructions = autoencoder.predict(X_train)
    mse = np.mean(np.power(X_train - reconstructions, 2), axis=1)
    threshold = np.percentile(mse, 99)
    print("\n" + "="*60)
    print(f"✅ TRAINING COMPLETE: Anomaly Threshold = {threshold:.5f}".center(60))
    print("="*60 + "\n")
    return threshold

# --- Enhanced GUI with Styling ---
class CyberSentryWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🚨 ANOMALY ANALYSER: Network Anomaly Command Center")
        self.root.configure(bg='#0a0a1a')
        
        # Title Frame
        title_frame = tk.Frame(self.root, bg='#0a0a1a')
        title_frame.pack(pady=10)
        tk.Label(title_frame, text="🚨 ANOMALY ANALYSER", font=("Courier", 18, 'bold'), 
                fg='#00ff00', bg='#0a0a1a').pack()
        tk.Label(title_frame, text="REAL-TIME NETWORK ANOMALY DETECTION", 
                font=("Courier", 12), fg='#00ffff', bg='#0a0a1a').pack()
        
        # Display Area
        self.text = tk.Text(self.root, height=20, width=110, font=("Consolas", 10),
                          bg='#0a0a1a', fg='#00ff00', insertbackground='#00ff00')
        self.text.pack(padx=20, pady=10)
        
        # Status Bar
        self.status = tk.Label(self.root, text="🟢 OPERATIONAL: Monitoring Network Traffic", 
                             font=("Courier", 10), fg='#00ff00', bg='#0a0a1a')
        self.status.pack(pady=10)
        
        self.queue = deque(maxlen=20)
        self.update_window()

    def update_window(self):
        self.text.delete('1.0', tk.END)
        for line in list(self.queue)[-15:]:
            if "ANOMALY" in line:
                self.text.insert(tk.END, line + '\n', 'ANOMALY')
            else:
                self.text.insert(tk.END, line + '\n', 'NORMAL')
        self.text.tag_config('ANOMALY', foreground='#ff0000')
        self.text.tag_config('NORMAL', foreground='#00ff00')
        self.root.after(50, self.update_window)

    def add_info(self, info):
        self.queue.append(info)

    def start(self):
        self.root.mainloop()

# --- Real-time Detection with Visual Enhancements ---
class AnomalyDetector:
    def __init__(self, autoencoder, threshold, gui_window):
        self.autoencoder = autoencoder
        self.threshold = threshold
        self.gui_window = gui_window

    def process_packet(self, packet):
        feat, disp = extract_features(packet)
        if sum(feat) == 0:
            return
        x = np.array(feat).reshape(1, -1)
        recon = self.autoencoder.predict(x, verbose=0)
        mse = np.mean(np.power(x - recon, 2))
        anomaly = mse > self.threshold

        info = (f"{'🚨 ANOMALY DETECTED' if anomaly else '🟢 Normal':20} | "
                f"SRC: {disp['src_ip']:15}:{disp['src_port']:<5} → "
                f"DST: {disp['dst_ip']:15}:{disp['dst_port']:<5} | "
                f"PROTO: {disp['proto']:<3} SIZE: {disp['pkt_len']:<4} "
                f"TTL: {disp['ttl']:<3} FLAGS: {disp['flags']:<4} | "
                f"DUR: {disp['duration']:.2f}s | "
                f"BPS: {disp['bytes/sec']:7.1f} PPS: {disp['pkts/sec']:5.1f} | "
                f"MSE: {mse:.4f}")
        self.gui_window.add_info(info)

# --- Main Execution ---
if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 INITIALIZING ANOMALY ANALYSER NETWORK GUARDIAN".center(60))
    print("="*60 + "\n")
    
    # Step 1: Data Collection
    X_train = collect_normal_packets(n=50)
    
    # Step 2: Build and Train Autoencoder
    autoencoder = build_autoencoder(X_train.shape[1])
    threshold = train_autoencoder(autoencoder, X_train)
    
    # Step 3: Launch GUI and Real-time Detection
    gui = CyberSentryWindow()
    detector = AnomalyDetector(autoencoder, threshold, gui)
    sniff_thread = threading.Thread(target=lambda: sniff(prn=detector.process_packet, store=0), daemon=True)
    sniff_thread.start()
    gui.start()
