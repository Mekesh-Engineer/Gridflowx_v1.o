import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns
from scipy import stats

# Reconfigure stdout for utf-8
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

# Ensure target directories exist
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'AI'))
SUBDIRS = [
    '01_Solar_Forecasting_Agent',
    '02_Load_Demand_Forecasting_Agent',
    '03_Battery_Health_State_Estimation_Agent',
    '04_Fault_Detection_Diagnostics_Agent',
    '05_Energy_Management_Decision_Agent',
    '06_Cross_Agent_Benchmark'
]

for d in SUBDIRS:
    os.makedirs(os.path.join(BASE_DIR, d), exist_ok=True)

print(f"Target directories initialized in: {BASE_DIR}")
