import time
import json
import joblib
import torch
import torch.nn.functional as F
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from pathlib import Path

app = FastAPI(title="GridFlowX Fault Detection Service", version="2.0.0-PROD")

# Load artifacts into memory
MODEL_PATH = Path("exports/weights/fault_detector_v1_traced.pt")
SCALER_PATH = Path("exports/scalers/scaler_fault_v1.pkl")

scaler = joblib.load(SCALER_PATH)
model = torch.jit.load(str(MODEL_PATH))
model.eval()

TAXONOMY = {
    0: ("NORMAL_OPERATION", "NONE", "Normal operation."),
    1: ("PHOTOVOLTAIC_SHADING_DIRT", "LOW", "Adjust MPPT point; schedule cleaning."),
    2: ("BATTERY_THERMAL_RUNAWAY", "CRITICAL", "Open Relay 3; clamp charging current to 0A."),
    3: ("DC_BUS_CAPACITOR_WEAR", "HIGH", "Inhibit high inrush inductive switching."),
    4: ("RELAY_CONTACT_WELD", "CRITICAL", "Trip master contactor Relay 8 immediately."),
    5: ("CURRENT_SENSOR_DRIFT", "MEDIUM", "Fallback to software estimator; flag recalibration."),
    6: ("AC_GRID_VOLTAGE_SAG", "HIGH", "Open Relay 2; enter autonomous islanded mode."),
    7: ("INVERTER_OVERLOAD", "HIGH", "Shed Tier 4 and Tier 3 loads immediately.")
}

class TelemetryPayload(BaseModel):
    device_id: str = "GFX-ESP32-01"
    solar_voltage: float = Field(..., ge=0.0, le=50.0)
    solar_current: float = Field(..., ge=0.0, le=20.0)
    battery_voltage: float = Field(..., ge=8.0, le=20.0)
    battery_current: float = Field(..., ge=-25.0, le=25.0)
    battery_temp: float = Field(..., ge=-20.0, le=100.0)
    heatsink_temp: float = Field(..., ge=-20.0, le=120.0)
    load_total_power: float = Field(..., ge=0.0, le=3500.0)
    dc_bus_ripple: float = Field(..., ge=0.0, le=5.0)
    grid_voltage: float = Field(..., ge=0.0, le=320.0)
    relay_consistency: float = Field(..., ge=0.0, le=1.0)

@app.post("/api/v1/ai/fault-diagnose")
def diagnose_telemetry(data: TelemetryPayload):
    t0 = time.perf_counter()
    raw = [
        data.solar_voltage, data.solar_current, data.battery_voltage,
        data.battery_current, data.battery_temp, data.heatsink_temp,
        data.load_total_power, data.dc_bus_ripple, data.grid_voltage,
        data.relay_consistency
    ]

    # 1. Deterministic Failsafe Envelope (FreeRTOS Core 0 Parity)
    if data.battery_temp > 55.0:
        cid, sev, act = 2, "CRITICAL", TAXONOMY[2][2]
    elif data.heatsink_temp > 85.0:
        cid, sev, act = 7, "HIGH", TAXONOMY[7][2]
    elif data.relay_consistency >= 1.0:
        cid, sev, act = 4, "CRITICAL", TAXONOMY[4][2]
    elif data.grid_voltage < 180.0:
        cid, sev, act = 6, "HIGH", TAXONOMY[6][2]
    elif data.dc_bus_ripple > 1.0:
        cid, sev, act = 3, "HIGH", TAXONOMY[3][2]
    else:
        # 2. PyTorch Neural Diagnostic Inference
        scaled = scaler.transform(np.array(raw).reshape(1, -1))
        with torch.no_grad():
            logits_cls, logits_anom = model(torch.tensor(scaled, dtype=torch.float32))
            prob_anom = torch.sigmoid(logits_anom).item()

        if prob_anom >= 0.50:
            cid = int(torch.argmax(logits_cls, dim=1).item())
            sev, act = TAXONOMY[cid][1], TAXONOMY[cid][2]
        else:
            cid, sev, act = 0, "NONE", TAXONOMY[0][2]

    latency = (time.perf_counter() - t0) * 1000.0
    return {
        "status": "FAULT_CONFIRMED" if cid != 0 else "NOMINAL",
        "anomaly_score": round(prob_anom if 'prob_anom' in locals() else 1.0, 4),
        "fault_class_id": cid,
        "fault_type": TAXONOMY[cid][0],
        "severity": sev,
        "recommended_action": act,
        "inference_latency_ms": round(latency, 2)
    }
