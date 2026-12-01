import time
import json
import joblib
import torch
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List

app = FastAPI(title="GridFlowX Battery Health Monitoring API", version="2.0.0-PROD")

# Load model singletons into memory
SCALER_BUNDLE = joblib.load('/content/drive/MyDrive/Ai-ML Training/Gridflowx/Battery Health Monitoring Agent/exports/scalers/scaler_battery_v1.pkl')
MODEL = torch.jit.load('/content/drive/MyDrive/Ai-ML Training/Gridflowx/Battery Health Monitoring Agent/exports/weights/battery_lstm_v1_traced.pt')
MODEL.eval()

FEAT_SCALER = SCALER_BUNDLE['feature_scaler']
TARG_SCALER = SCALER_BUNDLE['target_scaler']

class CycleTelemetry(BaseModel):
    voltage_mean_v: float = Field(..., ge=2.0, le=4.5)
    voltage_min_v: float = Field(..., ge=1.8, le=4.5)
    current_mean_a: float = Field(..., ge=0.0, le=10.0)
    temp_max_c: float = Field(..., ge=-20.0, le=85.0)
    temp_rise_c: float = Field(..., ge=0.0, le=40.0)
    delta_v_ir: float = Field(..., ge=0.01, le=1.0)
    duration_min: float = Field(..., ge=5.0, le=300.0)
    energy_wh: float = Field(..., ge=0.5, le=15.0)

class BatteryWindowPayload(BaseModel):
    device_id: str = "GFX-BATT-01"
    sequence: List[CycleTelemetry] = Field(..., min_items=10, max_items=10)

@app.post("/api/v1/ai/battery-health-diagnose")
def diagnose_battery(payload: BatteryWindowPayload):
    t0 = time.perf_counter()

    matrix = []
    for item in payload.sequence:
        matrix.append([
            item.voltage_mean_v, item.voltage_min_v, item.current_mean_a,
            item.temp_max_c, item.temp_rise_c, item.delta_v_ir,
            item.duration_min, item.energy_wh
        ])

    scaled_window = FEAT_SCALER.transform(np.array(matrix)).reshape(1, 10, 8)

    with torch.no_grad():
        preds_norm = MODEL(torch.tensor(scaled_window, dtype=torch.float32)).numpy()

    preds_phys = TARG_SCALER.inverse_transform(preds_norm)[0]
    soh_pct = float(np.clip(preds_phys[0], 0.0, 100.0))
    esr_mohm = float(preds_phys[1])
    rul_cycles = int(max(0, round(preds_phys[2])))

    # Hardware Protection Envelope
    status = "HEALTHY"
    action = "MAINTAIN_NORMAL_CYCLING"

    latest_temp = payload.sequence[-1].temp_max_c
    if latest_temp > 55.0:
      status = "CRITICAL_THERMAL_EXCURSION"
      action = "OPEN_RELAY_3_CLAMP_CHARGE_CURRENT_ZERO"
    elif soh_pct <= 70.0:
      status = "END_OF_LIFE_REACHED"
      action = "DERATE_MAX_DISCHARGE_SCHEDULE_REPLACEMENT"
    elif esr_mohm > 120.0:
      status = "HIGH_INTERNAL_IMPEDANCE"
      action = "RESTRICT_HIGH_C_RATE_CHARGING"

    latency = (time.perf_counter() - t0) * 1000.0

    return {
        "device_id": payload.device_id,
        "health_prognostics": {
            "state_of_health_pct": round(soh_pct, 2),
            "internal_resistance_mohm": round(esr_mohm, 2),
            "remaining_useful_life_cycles": rul_cycles,
            "capacity_fading_pct": round(100.0 - soh_pct, 2)
        },
        "safety_envelope": {
            "status": status,
            "recommended_mitigation": action
        },
        "inference_latency_ms": round(latency, 2)
    }
