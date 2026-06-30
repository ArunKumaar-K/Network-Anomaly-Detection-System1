Hybrid Deep Learning-Based Network Anomaly Detection System
Project Overview:

This project involves the development of a Network Anomaly Detection System using a hybrid deep learning model (LSTM, CNN, and Autoencoder) to detect both known and zero-day network threats. The system uses real-time network packet analysis and provides an interactive dashboard to monitor anomalies and view logs.

Key Features:

Real-time Packet Capture: Captures live network traffic and analyzes packets.

Deep Learning Model:
 Utilizes an LSTM-CNN-Autoencoder hybrid model for accurate anomaly detection.

Real-time Dashboard: Displays real-time traffic analysis and logs using Flask and Chart.js.

Logs Anomalies: Anomalies and predictions are logged to a CSV file (anomaly_log.csv).

Web Interface: Provides a user-friendly interface to visualize traffic distribution and logs.

Technologies Used:

Python (Flask, TensorFlow, Scapy, Pandas, joblib)

HTML / CSS / JavaScript (for real-time visualization)

Chart.js (for pie charts and real-time updates)

SQLite (for storing any required user data in the future)

SQLAlchemy (for ORM database management)

Flask-SQLAlchemy (for backend database handling)

Setup Instructions:

1. Clone the Repository
bash
Copy code
git clone https://github.com/yourusername/network-anomaly-detection.git
cd network-anomaly-detection

2. Install Dependencies
Install the required dependencies using pip:

bash
Copy code
pip install -r requirements.txt

The requirements.txt file should include:

nginx
Copy code
flask
flask_sqlalchemy
pandas
tensorflow
scapy
joblib
chart.js
3. Running the Application
Start the real-time packet sniffer by running:

bash
Copy code
python real_time_sniffer.py
Start the Flask Web Application:

bash
Copy code
python app.py
Open a browser and navigate to:

arduino
Copy code
http://localhost:5000
4. Real-time Dashboard
The dashboard shows:

Live Anomaly Logs: View logs of network traffic and anomaly predictions.

Traffic Distribution Chart: Pie chart that visualizes normal vs anomalous traffic.

5. Database Setup (Optional for future authentication)
To implement user authentication, set up SQLite database:

Run Flask migration commands to create the database (if using Flask-SQLAlchemy).

Use /register and /login endpoints for handling users.

Directory Structure
bash
Copy code
network-anomaly-detection/
├── app.py                # Main Flask application
├── real_time_sniffer.py  # Real-time packet capture and anomaly detection
├── templates/
│   └── index.html        # Dashboard front-end (HTML, JS, CSS)
├── models/
│   ├── hybrid_model.h5   # Deep learning model file
│   └── scaler.save       # Scaler file for data preprocessing
├── anomaly_log.csv       # Logs of detected anomalies
├── requirements.txt      # Python dependencies
└── README.md             # Project documentation (this file)
How It Works
Network Packet Capture: The system uses the scapy library to capture live network traffic and inspect packets.

Anomaly Detection: Captured packets are preprocessed and passed through a deep learning model for classification. If a packet is classified as anomalous, it is logged.

Real-time Updates: A Flask web server handles front-end requests and serves real-time data to the user interface.

Log Display: Logs are updated every 3 seconds, and traffic distribution is refreshed every 5 seconds.

Future Enhancements
User Authentication: Implement user registration and login functionality using Flask-SQLAlchemy for secure access to the dashboard.

Alerting System: Integrate email/SMS alerts when anomalies are detected.

Machine Learning Optimization: Improve the model accuracy and adapt the system for a wider range of network traffic data.

License

# Network Anomaly Detection System

## Overview

This project detects malicious and normal network traffic using Machine Learning.

## Features

- Real-time packet capture
- Feature extraction
- Machine Learning prediction
- Dashboard
- Alert generation
- Traffic visualization

## Technologies

- Python
- Flask
- Scikit-Learn
- Pandas
- NumPy
- HTML
- CSS
- JavaScript

## Dataset

CICIDS2017

## Folder Structure

```
Network-Anomaly-Detection-System
│
├── app.py
├── model
├── templates
├── static
├── dataset
├── README.md
```

## Installation

```bash
git clone <repo url>
cd Network-Anomaly-Detection-System
pip install -r requirements.txt
python app.py
```

## Author

Arun K

ArunKumaar-KREADME.md

Network-Anomaly-Detection-System