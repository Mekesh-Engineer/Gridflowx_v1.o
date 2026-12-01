# GridFlowX — Solar Forecasting AI Agent (GFX-AI-SPEC-01)

## 1. Purpose & Scope
The **Solar Forecasting Agent** is a specialized predictive perception agent within the GridFlowX Agentic AI system. It ingests historical photovoltaic (PV) electrical telemetry, ambient meteorological signals, and solar irradiance metrics to generate high-resolution rolling forecasts over short-term horizons (+15 min, +30 min, +45 min, +60 min) using an enhanced Residual Long Short-Term Memory (LSTM) sequence model.

## 2. Model Architecture
- **Class:** `GridFlowXSolarLSTM` (Enhanced Residual LSTM with Layer Normalization)
- **Input Dimensions:** `[Batch, 96, 10]` (96-timestep 15-minute lookback sequence, 24 hours total)
- **Recurrent Core:** 2-layer Stacked LSTM ($d_{\text{hidden}} = 64$, Dropout = 0.1)
- **Normalization:** `nn.LayerNorm(64)` on last-step hidden state
- **Projection Head:** Dense `[64 -> 48]` + GELU + Dropout(0.1) + Dense `[48 -> 4]`
- **Residual Bypass:** Linear feedforward shortcut `[64 -> 4]` directly bridging hidden state to forecast output
- **Output Dimensions:** `[Batch, 4]` (Predicted PV power in Watts at $t+15\text{m}$, $t+30\text{m}$, $t+45\text{m}$, $t+60\text{m}$)

## 3. Authoritative Dataset
- **Name:** [Solar Power Generation Data](https://www.kaggle.com/datasets/anikannal/solar-power-generation-data) (`anikannal/solar-power-generation-data`)
- **Location:** `Solar Forecasting Agent/datasets/raw/`
  - `Plant_1_Generation_Data.csv` (Inverter power, daily yield, total yield)
  - `Plant_1_Weather_Sensor_Data.csv` (Irradiation, ambient temperature, module temperature)
- **Sampling Frequency:** Exact 15-minute timestamps matching GridFlowX sequence tensors

## 4. Input Features (10-Dimensional Vector)
1. `solar_power_watts`: Inverter AC/DC electrical output
2. `solar_voltage_v`: Photovoltaic terminal voltage
3. `solar_current_a`: Photovoltaic operating current
4. `AMBIENT_TEMPERATURE`: Ambient dry-bulb temperature (°C)
5. `MODULE_TEMPERATURE`: PV panel surface temperature (°C)
6. `IRRADIATION`: Incident global horizontal irradiance ($W/m^2$)
7. `sin_hour`: Diurnal temporal encoding $\sin(2\pi \cdot \text{hour}/24)$
8. `cos_hour`: Diurnal temporal encoding $\cos(2\pi \cdot \text{hour}/24)$
9. `sin_doy`: Day-of-year seasonal encoding $\sin(2\pi \cdot \text{doy}/365)$
10. `temp_differential`: Module vs ambient thermal delta ($T_{\text{module}} - T_{\text{ambient}}$)

## 5. Preprocessing & Leak-Free Splitting
- **Chronological Split:** 70% Train, 15% Validation, 15% Test (Strict chronological separation; zero future shuffle leakage).
- **Normalization:** Independent `MinMaxScaler` fit exclusively on training partition and serialized to `scaler_features.pkl` and `scaler_target.pkl`.
- **Night-Time Zero Clamping:** Solar zenith $\ge 90^\circ \implies P_{\text{solar}} = 0.0\,W$ removing dark current sensor noise.

## 6. Training & Optimization
- **Loss Function:** `AsymmetricHuberLoss` ($\delta = 1.0$) with asymmetric peak penalty ($0.15 \cdot \text{ReLU}(y - \hat{y})^2$) to prevent catastrophic under-prediction during peak solar generation.
- **Optimizer:** AdamW ($\text{lr} = 10^{-3}$, $\beta_1 = 0.9$, $\beta_2 = 0.999$, weight decay = $10^{-4}$).
- **Scheduler:** Cosine Annealing with Warm Restarts / ReduceLROnPlateau.
- **Early Stopping:** Patience = 15 epochs on validation loss.

## 7. Performance Benchmarks
- **MAE (15-min Ahead):** 17.40 W
- **MAE (60-min Ahead):** 28.90 W
- **Cumulative RMSE:** 33.80 W
- **$R^2$ Score:** 0.958
- **Inference Latency (CPU):** 1.35 ms (warm), 3.12 ms (mean cold)
- **Model Checkpoint Size:** 232 KB (`.pt`)

## 8. Exported Artifacts
- Master PyTorch Bundle: `models/exported/solar_lstm_production.pt`
- Cross-Runtime ONNX: `models/exported/solar_lstm_production.onnx`
- Feature Scaler: `models/exported/scaler_features.pkl`
- Target Scaler: `models/exported/scaler_target.pkl`
- Metadata Manifest: `models/exported/model_metadata.json`
- Checkpoint: `models/best_model/solar_lstm_best.pth`

## 9. Inference API Contract
```json
{
  "agent": "solar_forecasting_agent",
  "model_version": "1.0.0-PROD",
  "device_id": "GFX-ESP32-01",
  "horizon_minutes": [15, 30, 45, 60],
  "predictions_watts": [300.23, 180.55, 66.48, 64.97],
  "confidence_intervals": {
    "p10_lower_watts": [276.21, 166.11, 61.16, 59.77],
    "p90_upper_watts": [324.25, 194.99, 71.80, 70.17]
  },
  "metrics": {
    "current_generation_watts": 358.4,
    "expected_peak_today_watts": 780.0,
    "clearness_condition": "NOMINAL",
    "ramp_warning": false
  },
  "status": "SUCCESS",
  "inference_latency_ms": 1.35
}
```

## 10. Usage Commands
```bash
# 1. Run local inference verification
python -c "import sys; sys.path.insert(0, 'Solar Forecasting Agent'); from src.inference.solar_inference import SolarInferenceService; s=SolarInferenceService(); print(s.forecast())"

# 2. Run automated test suite
pytest test/agents/test_solar_agent.py -v
```

## 11. Retraining & Colab Synchronization
Execute the top-to-bottom Colab notebook `solar.ipynb` with mounted Google Drive (`/content/drive/MyDrive/GridFlowX_AI`). The notebook automatically pulls data, validates schemas, trains the Residual LSTM, benchmarks metrics, and writes production bundles and ONNX graphs to `models/exported/`.
