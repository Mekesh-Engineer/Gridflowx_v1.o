from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import torch
import joblib
import json
import numpy as np
import time

app = FastAPI(title="GridFlowX Energy Management & Decision Agent API", version="2.0.0-PROD")

# Load Production Singletons into Memory
SCALER = joblib.load('exports/scalers/scaler_energy_v1.pkl')
MODEL = torch.jit.load('exports/weights/energy_decision_agent_v1_traced.pt')
MODEL.eval()

with open('metadata/model_registry_energy.json', 'r') as f:
    MANIFEST = json.load(f)

TAXONOMY = MANIFEST['decision_modes']

class TelemetryPayload(BaseModel):
    device_id: str = "GFX-EDGE-01"
    solar_pv_kw: float = Field(..., ge=0.0, le=50.0)
    facility_load_kw: float = Field(..., ge=0.0, le=50.0)
    grid_tariff_usd_kwh: float = Field(..., ge=0.0, le=2.0)
    ambient_temp_c: float = Field(..., ge=-20.0, le=60.0)
    battery_soc: float = Field(..., ge=0.0, le=1.0)
    battery_voltage_v: float = Field(..., ge=30.0, le=70.0)
    battery_temp_c: float = Field(..., ge=-20.0, le=80.0)
    grid_availability: float = Field(..., ge=0.0, le=1.0)
    load_tier1_critical_kw: float = Field(..., ge=0.0)
    load_tier2_essential_kw: float = Field(..., ge=0.0)
    load_tier3_sheddable_kw: float = Field(..., ge=0.0)

@app.post("/api/v1/ai/energy-dispatch")
def compute_energy_dispatch(data: TelemetryPayload):
    t_start = time.perf_counter()
    
    # 1. Feature Assembly
    net_imbalance = data.solar_pv_kw - data.facility_load_kw
    current_hour = (time.gmtime().tm_hour + time.gmtime().tm_min / 60.0)
    hour_sin = np.sin(2 * np.pi * current_hour / 24.0)
    hour_cos = np.cos(2 * np.pi * current_hour / 24.0)
    
    raw_vec = [
        data.solar_pv_kw, data.facility_load_kw, data.grid_tariff_usd_kwh,
        data.ambient_temp_c, data.battery_soc, data.battery_voltage_v,
        data.battery_temp_c, data.grid_availability, net_imbalance,
        hour_sin, hour_cos, data.load_tier1_critical_kw,
        data.load_tier2_essential_kw, data.load_tier3_sheddable_kw
    ]
    
    # 2. Neural Decision Inference
    scaled_vec = SCALER.transform(np.array(raw_vec).reshape(1, -1))
    with torch.no_grad():
        mode_logits, setpoints = MODEL(torch.tensor(scaled_vec, dtype=torch.float32))
        mode_id = int(torch.argmax(mode_logits, dim=1).item())
        p_batt_prop, p_grid_prop, r_shed_prop = setpoints[0].numpy()
        
    # 3. Deterministic Safety Envelope Interlock (Hardware Protection)
    safe_p_batt = float(p_batt_prop)
    safe_r_shed = float(np.clip(r_shed_prop, 0.0, 0.65))
    safety_status = "SAFE_OPTIMAL_DISPATCH"
    
    if data.battery_temp_c > 50.0:
        safe_p_batt = 0.0
        safety_status = "SAFETY_TRIP: BATTERY_THERMAL_LIMIT_EXCEEDED"
    elif data.battery_soc <= 0.15 and safe_p_batt > 0:
        safe_p_batt = 0.0
        safety_status = "SAFETY_TRIP: MINIMUM_RESERVE_SOC_PROTECTED"
    elif data.battery_soc >= 0.95 and safe_p_batt < 0:
        safe_p_batt = 0.0
        safety_status = "SAFETY_TRIP: OVERCHARGE_PROTECTED"
        
    p_grid_calc = float(data.facility_load_kw * (1.0 - safe_r_shed) - data.solar_pv_kw - safe_p_batt)
    safe_p_grid = p_grid_calc if data.grid_availability > 0.5 else 0.0
    
    latency = (time.perf_counter() - t_start) * 1000.0
    
    return {
        "decision_mode_id": mode_id,
        "mode_name": TAXONOMY[str(mode_id)]['mode_name'],
        "recommended_action": TAXONOMY[str(mode_id)]['description'],
        "dispatch_setpoints": {
            "battery_power_kw": round(safe_p_batt, 3),
            "grid_exchange_kw": round(safe_p_grid, 3),
            "load_shedding_ratio": round(safe_r_shed, 4)
        },
        "safety_envelope": {
            "interlock_status": safety_status,
            "tier1_power_protected_kw": round(data.load_tier1_critical_kw, 3)
        },
        "inference_latency_ms": round(latency, 2)
    }
