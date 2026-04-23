"""
Cloud LLM Service - Simulates LLM-based task and code generation
for the LEI (LLM-assisted Edge Intelligence) framework demonstrator.
In production, this would call OLLAMA or OpenAI API.
"""

from flask import Flask, request, jsonify
import json

app = Flask(__name__)

# Simulated LLM responses for task and code generation
TASK_TEMPLATES = {
    "temp_humidity": [
        {"task_id": "t1", "name": "compute_heat_index",
         "description": "Compute heat index from temperature and humidity"},
        {"task_id": "t2", "name": "detect_anomalies",
         "description": "Detect anomalous temperature spikes using z-score"},
        {"task_id": "t3", "name": "daily_statistics",
         "description": "Compute daily min/max/mean for temperature and humidity"}
    ]


}





CODE_TEMPLATES = {

    "compute_heat_index": '''

import pandas as pd
import math

def compute_heat_index(df):
    results = []
    for _, row in df.iterrows():
        T = row['temperature']
        R = row['humidity']

        # Rothfusz regression formula
        HI = (-42.379 + 2.04901523*T + 10.14333127*R
              - 0.22475541*T*R - 0.00683783*T*T
              - 0.05481717*R*R + 0.00122874*T*T*R
              + 0.00085282*T*R*R - 0.00000199*T*T*R*R)

        results.append({"timestamp": str(row["timestamp"]), "heat_index": round(HI, 2)})
    return results

df = pd.read_csv("/app/data/sample_data.csv", parse_dates=["timestamp"])
output = compute_heat_index(df)
print("Heat Index Results:", output[:3])
''',

    "detect_anomalies": '''

import pandas as pd
import numpy as np

def detect_anomalies(df, threshold=2.5):
    mean_t = df['temperature'].mean()
    std_t = df['temperature'].std()
    df['z_score'] = (df['temperature'] - mean_t) / std_t
    anomalies = df[df['z_score'].abs() > threshold]
    return anomalies[['timestamp', 'temperature', 'z_score']].to_dict('records')

df = pd.read_csv("/app/data/sample_data.csv", parse_dates=["timestamp"])
anomalies = detect_anomalies(df)
print(f"Detected {len(anomalies)} anomalies:", anomalies)
''',


    "daily_statistics": '''

import pandas as pd

def daily_statistics(df):
    df['date'] = pd.to_datetime(df['timestamp']).dt.date
    stats = df.groupby('date').agg(
        temp_min=('temperature', 'min'),
        temp_max=('temperature', 'max'),
        temp_mean=('temperature', 'mean'),
        humidity_mean=('humidity', 'mean')
    ).reset_index()

    return stats.to_dict('records')

df = pd.read_csv("/app/data/sample_data.csv", parse_dates=["timestamp"])
stats = daily_statistics(df)
print("Daily Statistics:", stats)
'''
}





@app.route('/generate_tasks', methods=['POST'])
def generate_tasks():
    """Simulate LLM task generation based on data type and context."""
    payload = request.json
    data_type = payload.get('data_type', 'temp_humidity')
    resource_stats = payload.get('resource_stats', {})

    # Simulate resource-aware task filtering
    tasks = TASK_TEMPLATES.get(data_type, TASK_TEMPLATES['temp_humidity'])
    cpu_load = resource_stats.get('cpu_percent', 0)

    if cpu_load > 80:
        tasks = tasks[:1]  # Reduce tasks under high load

    return jsonify({"status": "success", "tasks": tasks})

@app.route('/generate_code', methods=['POST'])
def generate_code():
    """Simulate LLM code generation for a given task."""
    payload = request.json
    task_name = payload.get('task_name', '')
    code = CODE_TEMPLATES.get(task_name, 
        f'print("Task {task_name}: No template available")')

    return jsonify({"status": "success", "task_name": task_name, "code": code})


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "cloud-llm-simulator"})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
