# Run this script to generate sample IoT data:

import pandas as pd
import numpy as np
from datetime import datetime, timedelta



np.random.seed(42)

n = 288  # 24 hours at 5-min intervals

timestamps = [datetime(2026, 4, 20) + timedelta(minutes=5*i) for i in range(n)]

temperatures = 22 + 5*np.sin(np.linspace(0, 2*np.pi, n)) + np.random.normal(0, 0.5, n)

humidities = 60 + 10*np.cos(np.linspace(0, 2*np.pi, n)) + np.random.normal(0, 2, n)

# Inject anomaly
temperatures[100] = 45.0

df = pd.DataFrame({'timestamp': timestamps, 'temperature': temperatures.round(2), 'humidity': humidities.round(2)})
df.to_csv('data/sample_data.csv', index=False)
print(f"Generated {n} rows of IoT sensor data")

