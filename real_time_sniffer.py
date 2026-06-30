import time
import joblib
import pandas as pd
import csv  # ⬅️ Added for logging
from datetime import datetime  # ⬅️ Added for timestamp
from scapy.all import sniff
from scapy.layers.inet import IP    # Add this line to import the IP layer
from utils.preprocess import preprocess_packet
from tensorflow.keras.models import load_model

# Load the trained model and scaler
model = load_model("models/hybrid_model.h5")
scaler = joblib.load("models/scaler.save")

# Function to log to CSV
def log_prediction(src_ip, dst_ip, protocol, length, prediction_label):
    with open('anomaly_log.csv', 'a', newline='') as log_file:
        log_writer = csv.writer(log_file)
        if log_file.tell() == 0:
            log_writer.writerow(['Timestamp', 'Source IP', 'Destination IP', 'Protocol', 'Length', 'Prediction'])
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_writer.writerow([timestamp, src_ip, dst_ip, protocol, length, prediction_label])

# Function to handle a single packet
def handle_packet(packet):
    # Ensure the packet has an IP layer
    print(packet.summary())  # Debugging line to print packet info
    if packet.haslayer(IP):
        # Preprocess packet using preprocess_packet function
         packet_data = preprocess_packet(packet)

         if packet_data:
             #Prepare data for prediction
             packet_df = pd.DataFrame([packet_data])

             # Normalize the packet data
             packet_scaled = scaler.transform(packet_df)

             # Reshape for model input
             packet_scaled_reshaped = packet_scaled.reshape(packet_scaled.shape[0], packet_scaled.shape[1], 1)

             # Predict if the packet is normal or anomaly
             prediction = model.predict(packet_scaled_reshaped)
             prediction_label = 'Anomaly' if prediction[0][0] > 0.5 else 'Normal'

             print(f"[{prediction_label}] Packet: {packet_data}")

             # Extract info for logging
             src_ip = packet[IP].src
             dst_ip = packet[IP].dst
             protocol = packet[IP].proto
             length = len(packet)

             # Log result to CSV
             log_prediction(src_ip, dst_ip, protocol, length, prediction_label)

            

# Capture live traffic (you may need administrative/root privileges)
def capture_traffic():
    print("[*] Starting packet capture... Press Ctrl+C to stop.")
    sniff(prn=handle_packet, store=0, iface="Wi-Fi")  # Captures packets indefinitely

if __name__ == "__main__":
    capture_traffic()

    

    