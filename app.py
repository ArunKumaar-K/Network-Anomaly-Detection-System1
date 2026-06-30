from flask import Flask, render_template, jsonify
import pandas as pd

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route("/get_logs")
def get_logs():
    try:
        df = pd.read_csv("anomaly_log.csv")
        logs = df.tail(50).to_dict(orient="records")
        return jsonify(logs)
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/data")
def data():
    try:
        df = pd.read_csv("anomaly_log.csv")
        normal_count = len(df[df["Prediction"] == "Normal"])
        anomaly_count = len(df[df["Prediction"] == "Anomaly"])
        total = normal_count + anomaly_count

        if total == 0:
            return jsonify({"normal_traffic": 0, "anomalous_traffic": 0})

        return jsonify({
            "normal_traffic": round((normal_count / total) * 100, 2),
            "anomalous_traffic": round((anomaly_count / total) * 100, 2)
        })
    except Exception as e:
        return jsonify({"error": str(e)})

# ✅ NEW REAL-TIME GRAPH DATA ENDPOINT
@app.route("/live_traffic_data")
def live_traffic_data():
    try:
        df = pd.read_csv("anomaly_log.csv")
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])
        df['minute'] = df['Timestamp'].dt.strftime('%H:%M')

        grouped = df.groupby(['minute', 'Prediction']).size().unstack(fill_value=0)
        grouped = grouped.tail(20).reset_index()

        data = {
            "labels": grouped['minute'].tolist(),
            "normal": grouped.get('Normal', pd.Series([0]*len(grouped))).tolist(),
            "anomaly": grouped.get('Anomaly', pd.Series([0]*len(grouped))).tolist()
        }
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)})

# Run the Flask app
if __name__ == "__main__":
    app.run(debug=True)
