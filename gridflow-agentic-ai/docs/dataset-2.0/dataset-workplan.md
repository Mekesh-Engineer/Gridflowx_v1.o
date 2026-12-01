# 📋 GridFlowX Custom Hardware AI Dataset Work Plan & Architecture Specification
## Master Engineering Work Plan for Sensor Data Acquisition, IoT Ingestion, Feature Engineering, Labeling, and Production Dataset Generation for the Five GridFlowX Agentic AI Models

---

**Document ID:** `GFX-DATASET-PLAN-2.0`  
**Classification:** Master Data Engineering, Embedded Telemetry & AI Dataset Blueprint  
**Version:** `2.0.0-PROD`  
**Status:** Approved for Implementation  
**Target Repository:** `E:\Projects\Full Stack Project\2026\gridflowx\gridflow-agentic-ai`  
**Target Output Path:** `docs/dataset-2.0/dataset-workplan.md`  
**Hardware Baseline:** Espressif ESP32-WROOM-32E (Dual-Core 240 MHz) + ATmega2560 Auxiliary Coprocessor + 8-Channel Optocoupled SPDT Relay Matrix  
**Target Compute Environment:** AMD Ryzen 7 5825U (16 GB RAM) / Google Colab Pro (GPU Training Acceleration)  
**Database Engines:** TimescaleDB 2.14 (PostgreSQL 16) · Redis 7.2 · Apache Parquet (ZSTD Columnar Lake)  

---

## Table of Contents

1. [Dataset Objectives, Scope & Master Principles](#1-dataset-objectives-scope--master-principles)
2. [The Five AI Agents & Empirical Training Requirements Summary](#2-the-five-ai-agents--empirical-training-requirements-summary)
3. [Existing Model Implementations, Algorithms & Verified Architectures](#3-existing-model-implementations-algorithms--verified-architectures)
4. [Current ESP32 Telemetry Schema & Critical Gap Analysis](#4-current-esp32-telemetry-schema--critical-gap-analysis)
5. [Hardware Sensor-to-Dataset Mapping Matrix](#5-hardware-sensor-to-dataset-mapping-matrix)
6. [Required Raw Telemetry Variables Specification](#6-required-raw-telemetry-variables-specification)
7. [Derived & Domain-Engineered Features](#7-derived--domain-engineered-features)
8. [Missing Telemetry & Hardware Sensor Expansion Requirements](#8-missing-telemetry--hardware-sensor-expansion-requirements)
9. [Sampling Frequency & Timing Synchronization Requirements](#9-sampling-frequency--timing-synchronization-requirements)
10. [Historical Data & Lookback Window Requirements](#10-historical-data--lookback-window-requirements)
11. [Canonical GridFlowX Telemetry Schema (Grid-Independent)](#11-canonical-gridflowx-telemetry-schema-grid-independent)
12. [Agent-Specific Dataset Schemas & Tensor Dimensions](#12-agent-specific-dataset-schemas--tensor-dimensions)
13. [Data Labeling & Ground-Truth Acquisition Strategy](#13-data-labeling--ground-truth-acquisition-strategy)
14. [Normal-Operation vs. Fault-Condition Data Collection](#14-normal-operation-vs-fault-condition-data-collection)
15. [High-Fidelity Synthetic Data Generation Requirements](#15-high-fidelity-synthetic-data-generation-requirements)
16. [Data Preprocessing, Resampling & Cleaning Pipeline](#16-data-preprocessing-resampling--cleaning-pipeline)
17. [Outlier Rejection, Missing Data & Sensor Failure Handling](#17-outlier-rejection-missing-data--sensor-failure-handling)
18. [Normalization, Per-Unit (p.u.) & Dimensionless Representation](#18-normalization-per-unit-pu--dimensionless-representation)
19. [Train / Validation / Test Partitioning & Splitting Strategy](#19-train--validation--test-partitioning--splitting-strategy)
20. [Dataset Balancing, Replay Buffers & Augmentation Techniques](#20-dataset-balancing-replay-buffers--augmentation-techniques)
21. [Data Quality Validation, Physical Laws & Integrity Checks](#21-data-quality-validation-physical-laws--integrity-checks)
22. [Dataset Versioning, DVC Lineage & Metadata Manifests](#22-dataset-versioning-dvc-lineage--metadata-manifests)
23. [Recommended Database & Data Lake Architecture (TimescaleDB / Redis / Parquet)](#23-recommended-database--data-lake-architecture-timescaledb--redis--parquet)
24. [Storage Formats & Serialization Standards (Parquet, JSONL, Arrow)](#24-storage-formats--serialization-standards-parquet-jsonl-arrow)
25. [Data Collection Milestones, Execution Phases & Schedule](#25-data-collection-milestones-execution-phases--schedule)
26. [Minimum & Target Dataset Sizes per AI Agent](#26-minimum--target-dataset-sizes-per-ai-agent)
27. [Model Retraining, Drift Monitoring & Continuous Learning Pipeline](#27-model-retraining-drift-monitoring--continuous-learning-pipeline)
28. [End-to-End Hardware → IoT → Backend → Dataset → AI Pipeline Architecture](#28-end-to-end-hardware--iot--backend--dataset--ai-pipeline-architecture)
29. [Grid-Independent & Multi-Microgrid Generalization Strategy](#29-grid-independent--multi-microgrid-generalization-strategy)
30. [Master Implementation Checklist & Deliverables](#30-master-implementation-checklist--deliverables)

---

## 1. Dataset Objectives, Scope & Master Principles

### 1.1 Core Objectives
The primary objective of the **GridFlowX 2.0 Dataset Work Plan** is to establish a rigorous, automated, and repeatable engineering process to collect, validate, clean, augment, and structure real-world hardware telemetry from the **ESP32 Edge Microgrid Controller** into **enterprise-grade training and evaluation datasets** for all five GridFlowX AI agents.

```mermaid
graph LR
    HW["Physical Microgrid Bench<br/>(ESP32 + Sensors + Relays)"] -->|"1. Ingest"| INGEST["Edge & Backend Ingestion<br/>(100Hz Safety / 1Hz JSON)"]
    INGEST -->|"2. Validate"| QC["Physics Validation & Cleaning<br/>(Ohm's & Kirchhoff's Laws)"]
    QC -->|"3. Transform"| FE["Per-Unit Scaling & Feature Engine<br/>(Solar Geometry, Cycle Integrals)"]
    FE -->|"4. Build"| DS["Multi-Agent Dataset Lake<br/>(5 Dedicated Tensor Partitions)"]
    DS -->|"5. Train"| MODELS["PyTorch 2.x Neural Models<br/>(Colab / Ryzen 7 CPU Inference)"]
    MODELS -->|"6. Actuate"| CONTROL["Closed-Loop Relay Dispatch<br/>(60ms Dead-Time Failsafe)"]
```

### 1.2 Data Taxonomy & Classification Framework
To ensure complete technical clarity throughout this document, all data entities are strictly categorized into one of six mutually exclusive classes:

1. **Directly Measured Data ($\mathcal{D}_{\text{meas}}$):** Raw electrical, thermal, or physical quantities captured directly by hardware transducers (e.g., analog voltage divider ADC readings, ACS712 current readings, DS18B20 1-Wire digital temperature values, optocoupler digital state readings).
2. **Calculated / Derived Data ($\mathcal{D}_{\text{calc}}$):** Deterministic mathematical transformations of raw measurements computed via known physical or electrical formulas (e.g., $P = V \times I$, standard deviation of bus ripple $\sigma(V_{\text{bus}})$, solar hour angles $\sin(2\pi h/24)$, net power imbalance $P_{\text{pv}} - P_{\text{load}}$).
3. **AI-Generated / Inferred Data ($\mathcal{D}_{\text{ai}}$):** Stochastic outputs, predictive vectors, or decision classes produced by machine learning models during live execution (e.g., $\hat{P}_{\text{solar}}(t+15\text{m})$, predicted battery SoH %, diagnosed fault class ID, optimal relay bitmasks).
4. **Simulated Data ($\mathcal{D}_{\text{sim}}$):** Multi-node cyber-physical state trajectories generated by deterministic numerical models (e.g., OpenDSS power flow simulations, PyBaMM electrochemical cell models, PVsyst solar clear-sky models).
5. **Synthetic Data ($\mathcal{D}_{\text{synth}}$):** Artificial data generated via statistical perturbation, generative modeling, or physics-based anomaly injection algorithms (e.g., SMOTE oversampled electrical fault transients, Gaussian sensor noise injection, thermal runaway runaway temperature ramp profiles).
6. **Ground-Truth Labels ($\mathcal{D}_{\text{truth}}$):** Empirically verified target variables obtained through offline calibration, controlled laboratory instruments, run-to-failure benchmarks, or explicit manual fault injection switches (e.g., 0.1C Coulomb counting capacity measurements, electrochemical impedance spectroscopy $R_{\text{ESR}}$, known physical fault switches).

---

## 2. The Five AI Agents & Empirical Training Requirements Summary

The table below summarizes the verified model implementations, algorithmic paradigms, input/output shapes, and dataset requirements across all five specialized AI agents.

| Agent # | Agent Name | Production Model Class | Algorithmic Paradigm | Lookback & Sampling | Input Tensor / Vector | Target Output Dimension | Primary Ground-Truth Dataset | Target Accuracy / Metrics |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| **1** | **Solar Forecasting Agent** | `GridFlowXSolarLSTM` | 2-Layer Residual LSTM + LayerNorm | 24 Hours ($96 \times 15\text{m}$) | $\mathbf{X} \in \mathbb{R}^{B \times 96 \times 10}$ | $\mathbf{Y} \in \mathbb{R}^{B \times 4}$ (Watts at $+15, 30, 45, 60\text{m}$) | Kaggle Gandikota Plant 1 Solar & Weather | $R^2 \ge 0.950$, $\text{MAE} \le 15\text{W}$, $\text{Tol-Acc} \ge 94\%$ |
| **2** | **Load Demand Forecasting Agent** | `LoadLSTMForecaster` | Horizon-Aware Residual Multi-Channel LSTM | 24 Hours ($96 \times 15\text{m}$) | $\mathbf{X} \in \mathbb{R}^{B \times 96 \times 8}$ | $\mathbf{Y} \in \mathbb{R}^{B \times 4 \times 5}$ (4 horizons $\times 5$ load tiers) | UCI Individual Household Electric Consumption | $R^2 \ge 0.950$, $\text{WAPE} \ge 98\%$, $\text{MAE} \le 18\text{W}$ |
| **3** | **Battery Health Monitoring Agent** | `GridFlowXBatteryPrognosticsNet` | Bidirectional GRU + Decoupled Multi-Task Heads | 10 Consecutive Cycles | $\mathbf{X} \in \mathbb{R}^{B \times 10 \times 8}$ | $\mathbf{Y} \in \mathbb{R}^{B \times 3}$ ($\text{SoH}\%, R_{\text{esr}}, \text{RUL}$) | NASA Ames B0005 Aging Dataset + Synthetic Cells | $\text{SoH MAE} \le 3.5\%$, $\text{ESR MAE} \le 6.0\,m\Omega$ |
| **4** | **Fault Detection & Diagnostics Agent** | `FaultDiagnosticNet` | Deep Residual Dual-Head Anomaly & Classifier | 1-Second Snapshot (100Hz edge $\sigma$) | $\mathbf{x} \in \mathbb{R}^{B \times 10}$ | $y_{\text{anom}} \in [0, 1]$, $y_{\text{cls}} \in \{0..7\}$ | UCI Smart Grid Stability + Physics Injections | Accuracy $\ge 99.0\%$, $\text{ROC-AUC} \ge 0.99$, Recall $100\%$ |
| **5** | **Energy Management & Decision Agent** | `GridFlowXEnergyDecisionNet` | Deep Residual Multi-Task Mode & Dispatch Regressor | 15-Minute Decision Step | $\mathbf{x} \in \mathbb{R}^{B \times 14}$ | Mode $\in \{0..4\}$, Setpoints $[P_{\text{batt}}, P_{\text{grid}}, R_{\text{shed}}]$ | ENTSO-E 4-Year Hourly Energy & Spot Prices | Mode Acc $\ge 99.0\%$, $P_{\text{batt}}\,\text{MAE} \le 0.10\text{kW}$ |

---

## 3. Existing Model Implementations, Algorithms & Verified Architectures

### 3.1 Solar Forecasting Agent (`GridFlowXSolarLSTM`)
- **Source Code:** [`Solar Forecasting Agent/src/models/solar_lstm.py`](file:///e:/Projects/Full%20Stack%20Project/2026/gridflowx/gridflow-agentic-ai/Solar%20Forecasting%20Agent/src/models/solar_lstm.py#L12-L65)
- **Mathematical Formulation:**
  $$\mathbf{h}_t, \mathbf{c}_t = \text{LSTM}(\mathbf{x}_t, \mathbf{h}_{t-1}, \mathbf{c}_{t-1})$$
  $$\mathbf{z} = \text{LayerNorm}(\mathbf{h}_{96}^{(2)})$$
  $$\hat{\mathbf{y}}_{\text{dense}} = \mathbf{W}_2 \cdot \text{Dropout}(\text{GELU}(\mathbf{W}_1 \mathbf{z} + \mathbf{b}_1)) + \mathbf{b}_2$$
  $$\hat{\mathbf{y}}_{\text{solar}} = \hat{\mathbf{y}}_{\text{dense}} + \mathbf{W}_{\text{res}} \mathbf{z}$$
- **Loss Function:** `AsymmetricHuberLoss(delta=1.0, penalty=0.15)`
  $$\mathcal{L}_{\text{solar}} = \text{Huber}(y, \hat{y}) + 0.15 \cdot \text{mean}\left( \max(0, \hat{y} - y)^2 \right)$$
- **Verified Hyperparameters:** Input Dim: 10, Hidden Dim: 64, Layers: 2, Dropout: 0.10, Output Dim: 4, LR: $1.5 \times 10^{-3}$, Optimizer: AdamW, Weight Decay: $1 \times 10^{-4}$.

### 3.2 Load Demand Forecasting Agent (`LoadLSTMForecaster`)
- **Source Code:** [`Load Demand Forecasting AI Agent/load_demand.ipynb`](file:///e:/Projects/Full%20Stack%20Project/2026/gridflowx/gridflow-agentic-ai/Load%20Demand%20Forecasting%20AI%20Agent/load_demand.ipynb)
- **Architecture Details:**
  - 2-layer LSTM (`input_dim=8`, `hidden_dim=64`, `dropout=0.05`)
  - Horizon context concatenation: $[\mathbf{h}_{96}^{(2)} \,\|\, \mathbf{y}_{t-1}^{(1..5)} \,\|\, \sin(2\pi h/24) \,\|\, \cos(2\pi h/24)] = 71\text{ dims}$
  - Non-linear projection: `Linear(71, 128)` $\rightarrow$ `GELU()` $\rightarrow$ `Linear(128, 20)` $\rightarrow$ Reshaped to $[B, 4, 5]$
  - Direct residual target bypass adding $\mathbf{y}_{t-1}$ across all 4 forward steps.
- **Loss Function:** `PrecisionLoadLoss`
  $$\mathcal{L}_{\text{load}} = \text{SmoothL1}(\hat{\mathbf{Y}}, \mathbf{Y}) + 0.15 \cdot \left( \sigma(\hat{\mathbf{Y}}_{\text{total}}) - \sigma(\mathbf{Y}_{\text{total}}) \right)^2$$

### 3.3 Battery Health Monitoring Agent (`GridFlowXBatteryPrognosticsNet`)
- **Source Code:** [`Battery Health Monitoring Agent/Battery Health Monitoring Agent.ipynb`](file:///e:/Projects/Full%20Stack%20Project/2026/gridflowx/gridflow-agentic-ai/Battery%20Health%20Monitoring%20Agent/Battery%20Health%20Monitoring%20Agent.ipynb)
- **Architecture Details:**
  - 1-layer Bidirectional GRU (`in_dim=8`, `hidden_dim=32`, `batch_first=True`) $\rightarrow 64\text{ dim}$ output
  - `nn.LayerNorm(64)`
  - Three independent prediction heads:
    1. SoH Head: `Linear(64, 24) -> GELU -> Dropout(0.15) -> Linear(24, 1)` ($\text{SoH} \in [0, 100\%]$)
    2. ESR Head: `Linear(64, 24) -> GELU -> Dropout(0.15) -> Linear(24, 1)` ($R_{\text{ESR}} \in [0, 250\,m\Omega]$)
    3. RUL Head: `Linear(64, 24) -> GELU -> Dropout(0.15) -> Linear(24, 1)` ($\text{RUL} \in [0, 500\text{ cycles}]$)
- **Loss Function:**
  $$\mathcal{L}_{\text{batt}} = 1.0 \cdot \text{SmoothL1}(\hat{\text{SoH}}, \text{SoH}) + 0.5 \cdot \text{SmoothL1}(\hat{R}_{\text{esr}}, R_{\text{esr}}) + 0.2 \cdot \text{SmoothL1}(\hat{\text{RUL}}, \text{RUL})$$

### 3.4 Fault Detection & Diagnostics Agent (`FaultDiagnosticNet`)
- **Source Code:** [`Fault Detection & Diagnostics Agent/fault.ipynb`](file:///e:/Projects/Full%20Stack%20Project/2026/gridflowx/gridflow-agentic-ai/Fault%20Detection%20&%20Diagnostics%20Agent/fault.ipynb)
- **Architecture Details:**
  - Encoder: `Linear(10, 128) -> LayerNorm -> GELU`
  - Deep Residual Trunk: $2 \times$ `ResidualBlock` (Linear(128, 128) + LayerNorm + GELU + Dropout(0.10) + Linear(128, 128) + Identity Skip)
  - Head 1 (Anomaly Score): `Linear(128, 32) -> GELU -> Linear(32, 1) -> Sigmoid` ($s(x) \in [0, 1]$)
  - Head 2 (8-Class Classifier): `Linear(128, 64) -> GELU -> Dropout(0.10) -> Linear(64, 8)` (Logits)
- **Loss Function:**
  $$\mathcal{L}_{\text{fault}} = \text{CrossEntropy}(\hat{\mathbf{z}}_{\text{cls}}, y_{\text{cls}}) + 1.2 \cdot \text{BCEWithLogits}(\hat{z}_{\text{anom}}, y_{\text{anom}})$$

### 3.5 Energy Management & Decision Agent (`GridFlowXEnergyDecisionNet`)
- **Source Code:** [`Energy Management & Decision Agent/Energy Management & Decision Agent.ipynb`](file:///e:/Projects/Full%20Stack%20Project/2026/gridflowx/gridflow-agentic-ai/Energy%20Management%20&%20Decision%20Agent/Energy%20Management%20&%20Decision%20Agent.ipynb)
- **Architecture Details:**
  - Encoder: `Linear(14, 128) -> LayerNorm -> GELU`
  - Deep Residual Trunk: $2 \times$ `ResidualLinearBlock` (128-dim width with LayerNorm and GELU)
  - Mode Classifier Head: `Linear(128, 64) -> GELU -> Linear(64, 5)` (5 discrete dispatch modes)
  - Continuous Dispatch Regressor Head: `Linear(128, 64) -> GELU -> Linear(64, 3)` ($P_{\text{batt}}, P_{\text{grid}}, R_{\text{shed}}$)
- **Loss Function:**
  $$\mathcal{L}_{\text{energy}} = \text{CrossEntropy}(\hat{\mathbf{z}}_{\text{mode}}, y_{\text{mode}}) + 1.5 \cdot \text{SmoothL1}(\hat{\mathbf{p}}_{\text{setpoints}}, \mathbf{p}_{\text{setpoints}})$$

---

## 4. Current ESP32 Telemetry Schema & Critical Gap Analysis

### 4.1 Field-by-Field Analysis of Current JSON Payload

```json
{
  "deviceId": "GFX-ESP32-MASTER-01",
  "timestamp": "2026-10-02T11:26:48.120Z",
  "sequenceNumber": 14285,
  "solarVoltageV": 18.4,
  "solarCurrentA": 18.6,
  "solarPowerW": 342.5,
  "gridVoltageV": 230.2,
  "gridFrequencyHz": 50.0,
  "gridPowerW": 0.0,
  "batteryVoltageV": 12.8,
  "batteryCurrentA": -3.2,
  "batterySoc": 74.5,
  "batterySoh": 98.2,
  "batteryTempC": 31.5,
  "dcBusVoltageV": 12.15,
  "totalLoadPowerW": 48.2,
  "relayStates": [true, true, false, true, false, true, false, true],
  "core0FailsafeActive": false
}
```

### 4.2 Comprehensive Gap Analysis Against Model Input Requirements

| Telemetry Field in Current JSON | Physical Sensor / Origin | Quality / Validity Status | Missing Features Required by AI Models | Model Blocked / Affected | Required Remediation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `solarVoltageV`, `solarCurrentA`, `solarPowerW` | Divider (GPIO 34) + ACS712 (GPIO 35) | Measured & Validated | Missing: `irradiance_ghi_wm2`, `module_temp_c`, `ambient_temp_c` | **Solar Forecasting LSTM** | Add BH1750 irradiance sensor and PV module DS18B20 probe |
| `gridVoltageV`, `gridFrequencyHz`, `gridPowerW` | Optocoupler (GPIO 39) | Partial (Only binary presence on prototype) | Missing: Real AC RMS Voltage, True Active/Reactive Power, Grid Tariff | **Energy Management & Fault Detector** | Integrate PZEM-004T AC meter and backend dynamic tariff API |
| `batteryVoltageV`, `batteryCurrentA`, `batterySoc`, `batteryTempC` | Divider (GPIO 36) + ACS712 (GPIO 33) + DS18B20 | Measured & Validated | Missing: `delta_v_ir` (Ohmic drop), `energy_wh`, `duration_min`, $T_{\text{rise}}$ | **Battery Health Prognostics Net** | Implement edge 100Hz IR step-detector and cycle integrator |
| `dcBusVoltageV` | Divider on common rail | Static Average Only | Missing: High-frequency RMS ripple $\sigma(V_{\text{bus}})$ | **Fault Diagnostic Net** | Compute 100-sample standard deviation in FreeRTOS Core 0 |
| `totalLoadPowerW` | ACS712 on common load rail | Aggregate Only | Missing: Per-tier load powers $P_{\text{tier1}}, P_{\text{tier2}}, P_{\text{tier3}}, P_{\text{tier4}}$ | **Load Demand LSTM & Energy Decision** | Add INA219 current sensors on individual relay load rails |
| `relayStates` | Commanded GPIO output bits | Open-Loop Commanded | Missing: Auxiliary contact feedback states, $R_{\text{consistency}}$ | **Fault Diagnostic Net** | Add optoisolated contact feedback lines to detect relay welding |

---

## 5. Hardware Sensor-to-Dataset Mapping Matrix

```mermaid
flowchart LR
    subgraph SENSORS ["Physical Sensor Array"]
        V_PV["Solar Voltage Divider (GPIO 34)"]
        I_PV["Solar ACS712 Sensor (GPIO 35)"]
        V_BAT["Battery Voltage Divider (GPIO 36)"]
        I_BAT["Battery ACS712 Sensor (GPIO 33)"]
        T_SENS["DS18B20 1-Wire Array (GPIO 4)"]
        GRID_OPT["Grid Mains Optocoupler (GPIO 39)"]
        IRR_OPT["BH1750 Irradiance I2C (GPIO 21/22)"]
        INA_TIER["INA219 Multi-Channel Load Shunts"]
    end

    subgraph ESP32 ["ESP32 Edge Processing"]
        ADC_CORE["Core 0: 100Hz Fast Safety Sampling"]
        DSP_CORE["Core 1: Moving Avg + Ripple σ(V) + IR Step"]
    end

    subgraph DATASET ["Canonical Telemetry Tensors"]
        DS_SOLAR["Solar Dataset: [N, 96, 10]"]
        DS_LOAD["Load Dataset: [N, 96, 8]"]
        DS_BATT["Battery Dataset: [N, 10, 8]"]
        DS_FAULT["Fault Dataset: [N, 10]"]
        DS_ENERGY["Energy Dataset: [N, 14]"]
    end

    V_PV --> ADC_CORE
    I_PV --> ADC_CORE
    V_BAT --> ADC_CORE
    I_BAT --> ADC_CORE
    T_SENS --> DSP_CORE
    GRID_OPT --> ADC_CORE
    IRR_OPT --> DSP_CORE
    INA_TIER --> DSP_CORE

    ADC_CORE --> DSP_CORE
    DSP_CORE --> DS_SOLAR
    DSP_CORE --> DS_LOAD
    DSP_CORE --> DS_BATT
    DSP_CORE --> DS_FAULT
    DSP_CORE --> DS_ENERGY
```

| Sensor / Hardware Channel | ESP32 Pinout & Bus | Measured Range | Quantization & Precision | Target Telemetry Variable | Target AI Models |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Solar Voltage Divider** ($10\text{k}\Omega / 3.7\text{k}\Omega$) | `GPIO 34` (`ADC1_CH6`) | $0.0 - 20.0\text{V DC}$ | 12-bit ADC ($\pm 4.88\text{mV}$) | `solar_voltage_v` | Solar Forecaster, Fault Detector |
| **Solar Current Shunt** (ACS712-05B) | `GPIO 35` (`ADC1_CH7`) | $-5.0 - +5.0\text{A DC}$ | $185\text{mV/A}$ ($\pm 2.6\text{mA}$) | `solar_current_a`, `solar_power_w` | Solar Forecaster, Fault Detector, Energy Decision |
| **Battery Voltage Divider** ($10\text{k}\Omega / 3.7\text{k}\Omega$) | `GPIO 36` (`ADC1_CH0`) | $0.0 - 20.0\text{V DC}$ | 12-bit ADC ($\pm 4.88\text{mV}$) | `battery_voltage_v`, `delta_v_ir` | Battery Health, Fault Detector, Energy Decision |
| **Battery Current Shunt** (ACS712-05B) | `GPIO 33` (`ADC1_CH5`) | $-5.0 - +5.0\text{A DC}$ | $185\text{mV/A}$ ($\pm 2.6\text{mA}$) | `battery_current_a`, `energy_wh` | Battery Health, Fault Detector, Energy Decision |
| **AC Mains Optocoupler** (PC817 / H11AA1) | `GPIO 39` (`ADC1_CH3`) | Binary ($0\text{V} / 3.3\text{V}$) | 1-bit Digital Presence | `grid_availability` | Energy Decision, Fault Detector |
| **DS18B20 Battery Probe** | `GPIO 4` (`1-Wire`) | $-55 - +125^\circ\text{C}$ | 12-bit Digital ($\pm 0.0625^\circ\text{C}$) | `battery_temp_c`, $T_{\text{rise}}$ | Battery Health, Fault Detector, Energy Decision |
| **DS18B20 Heatsink Probe** | `GPIO 4` (`1-Wire`, ID #2) | $-55 - +125^\circ\text{C}$ | 12-bit Digital ($\pm 0.0625^\circ\text{C}$) | `heatsink_temp_c` | Fault Detector (Inverter Overload) |
| **DS18B20 PV Panel Probe** *(Required Expansion)* | `GPIO 4` (`1-Wire`, ID #3) | $-55 - +125^\circ\text{C}$ | 12-bit Digital ($\pm 0.0625^\circ\text{C}$) | `module_temp_c` | Solar Forecaster (Thermal Derating) |
| **BH1750 Solar Irradiance** *(Required Expansion)* | `GPIO 21/22` ($I^2C$, `0x23`) | $1 - 65,535\text{ Lux}$ ($\approx 0 - 1200\,\text{W/m}^2$) | 16-bit Digital ($\pm 1\text{ Lux}$) | `irradiance_ghi_wm2` | Solar Forecaster (Cloud/Shading Disambiguation) |
| **INA219 Tier Load Shunts** *(Required Expansion)* | `GPIO 21/22` ($I^2C$, `0x40-0x43`) | $0.0 - 26.0\text{V}, 0 - 3.2\text{A}$ | 12-bit Digital ($\pm 0.8\text{mA}$) | `tier1_w`, `tier2_w`, `tier3_w`, `tier4_w` | Load Forecaster, Energy Decision |

---

## 6. Required Raw Telemetry Variables Specification

All raw telemetry variables transmitted from the physical layer must conform to strict physical bounds, engineering units, and data validation tolerances:

```mermaid
classDiagram
    class RawTelemetryRecord {
        +String device_id
        +Timestamp timestamp_utc
        +UInt32 sequence_number
        +Float solar_voltage_v [0.0 - 25.0]
        +Float solar_current_a [0.0 - 10.0]
        +Float battery_voltage_v [8.0 - 16.0]
        +Float battery_current_a [-10.0 - +10.0]
        +Float battery_temp_c [-20.0 - +85.0]
        +Float heatsink_temp_c [-20.0 - +120.0]
        +Float module_temp_c [-20.0 - +100.0]
        +Float ambient_temp_c [-30.0 - +60.0]
        +Float irradiance_ghi_wm2 [0.0 - 1400.0]
        +Float grid_voltage_rms [0.0 - 265.0]
        +Float grid_frequency_hz [45.0 - 65.0]
        +Float total_load_power_w [0.0 - 250.0]
        +Float tier1_power_w [0.0 - 50.0]
        +Float tier2_power_w [0.0 - 100.0]
        +Float tier3_power_w [0.0 - 100.0]
        +Float tier4_power_w [0.0 - 100.0]
        +Boolean relay_commanded[8]
        +Boolean relay_feedback[8]
        +Boolean core0_failsafe_active
    }
```

---

## 7. Derived & Domain-Engineered Features

To maximize neural convergence and preserve physical laws during machine learning training, the backend pipeline calculates the following derived features:

### 7.1 Solar & Meteorological Geometry Features
1. **Diurnal Solar Sine & Cosine Encodings:**
   $$\text{sin\_hour} = \sin\left(\frac{2\pi \cdot \text{hour}_{\text{UTC}}}{24.0}\right), \quad \text{cos\_hour} = \cos\left(\frac{2\pi \cdot \text{hour}_{\text{UTC}}}{24.0}\right)$$
2. **Annual Seasonal Sine Encoding:**
   $$\text{sin\_doy} = \sin\left(\frac{2\pi \cdot \text{day\_of\_year}}{365.25}\right)$$
3. **Photovoltaic Thermal Differential ($\Delta T_{\text{pv}}$):**
   $$\Delta T_{\text{pv}} = T_{\text{module}} - T_{\text{ambient}}$$
4. **Atmospheric Clearness Index ($K_t$):**
   $$K_t = \frac{G_{\text{measured}}}{G_{\text{extraterrestrial}} \cdot \cos(\theta_z)}$$

### 7.2 Electrochemical & Battery Health Features
1. **Ohmic Voltage Drop Step ($\Delta V_{\text{ir}}$):**
   $$\Delta V_{\text{ir}} = V_{\text{batt}}(t_{\text{pre-discharge}}) - V_{\text{batt}}(t_{\text{post-switch}})$$
2. **Estimated Internal Equivalent Series Resistance ($R_{\text{ESR}}$):**
   $$R_{\text{ESR}} = \frac{\Delta V_{\text{ir}}}{|I_{\text{discharge\_step}}|}$$
3. **Cycle Thermal Excursion ($\Delta T_{\text{rise}}$):**
   $$\Delta T_{\text{rise}} = T_{\text{batt,peak}} - T_{\text{batt,start}}$$
4. **Integrated Cycle Watt-Hours ($E_{\text{wh}}$):**
   $$E_{\text{wh}} = \int_{0}^{t_{\text{cutoff}}} V_{\text{batt}}(t) \cdot |I_{\text{batt}}(t)| \, dt$$

### 7.3 Grid & Power Electronics Features
1. **DC Bus High-Frequency Ripple Voltage ($\sigma(V_{\text{bus}})$):**
   $$\sigma(V_{\text{bus}}) = \sqrt{\frac{1}{K}\sum_{k=1}^K (V_{\text{bus}, k} - \bar{V}_{\text{bus}})^2} \quad (K=100\text{ samples at } 100\text{Hz})$$
2. **Net Power Imbalance ($P_{\text{net}}$):**
   $$P_{\text{net}} = P_{\text{solar}} - P_{\text{load,total}}$$
3. **Relay Contact Consistency Flag ($R_{\text{mismatch}}$):**
   $$R_{\text{mismatch}} = \bigvee_{i=1}^8 \left( \text{RelayCommanded}_i \oplus \text{RelayFeedback}_i \right)$$

---

## 8. Missing Telemetry & Hardware Sensor Expansion Requirements

To transition from the current bench prototype to an enterprise-grade AI data collection platform, the following hardware sensor expansions are required:

```mermaid
flowchart TD
    ESP["ESP32 Microcontroller Node"]
    
    subgraph EXPANSION ["Mandatory Hardware Expansion Modules"]
        M1["1. I2C BH1750 Ambient Light / Irradiance Sensor (GPIO 21/22)"]
        M2["2. DS18B20 Waterproof Thermal Probe on Solar Panel Underside"]
        M3["3. I2C Quad INA219 Current / Power Shunt Board (Load Tiers 1-4)"]
        M4["4. PZEM-004T AC Energy & Power Meter (UART2 GPIO 16/17)"]
        M5["5. 8-Channel Optocoupled Relay Contact Feedback Return Lines"]
    end

    ESP --- M1
    ESP --- M2
    ESP --- M3
    ESP --- M4
    ESP --- M5
```

### Sensor Expansion Implementation Schedule:
1. **BH1750 Ambient Light Sensor:** Connected via shared $I^2C$ bus (`GPIO 21` SDA, `GPIO 22` SCL) at address `0x23`. Provides solar irradiance proxy ($0–1200\,\text{W/m}^2$).
2. **PV Module DS18B20 Probe:** Added to the existing 1-Wire bus on `GPIO 4` with unique 64-bit ROM ID. Measures cell temperature for thermal derating modeling.
3. **Quad INA219 Load Shunt Board:** Connected to $I^2C$ bus at addresses `0x40`, `0x41`, `0x44`, `0x45`. Measures individual currents for Load Tiers 1, 2, 3, and 4.
4. **PZEM-004T AC Power Meter:** Connected via hardware UART2 (`GPIO 16` RX, `GPIO 17` TX). Accurately measures Utility Grid AC RMS Voltage ($80–260\text{V}$), Current ($0–100\text{A}$), Active Power ($0–22\text{kW}$), and Frequency ($45–65\text{Hz}$).
5. **Relay Contact Feedback Buffers:** Auxiliary contact lines routed through optocouplers (PC817) to digital input shift registers (74HC165 via SPI) to detect welded relay contacts.

---

## 9. Sampling Frequency & Timing Synchronization Requirements

```mermaid
timeline
    title GridFlowX Multi-Tier Temporal Sampling Hierarchy
    10 ms (100 Hz) : Core 0 Hard Real-Time Safety Interrupt Loop : Overvoltage & Overcurrent Checks : DC Bus Fast Sample Buffer
    1000 ms (1 Hz) : Core 1 Ingestion Stream : Sensor Moving Averages : Instantaneous Fault Diagnostic Snapshots
    15 Minutes : Continuous TimescaleDB Aggregation : Sliding Window Tensor Generation : Solar & Load LSTM Inference : Energy Management Dispatch
    Per Battery Cycle : End-of-Discharge Event Trigger : Battery Health Prognostics Net Inference : Coulombic Calibration
```

### Time Synchronization Protocol (NTP + Monotonic Clocks)
1. **Network Time Protocol (NTP):** ESP32 synchronizes with `pool.ntp.org` at boot and resynchronizes hourly over WiFi.
2. **Sub-Millisecond Monotonic Timestamps:** Every telemetry JSON payload includes `timestamp_utc` (ISO-8601 UTC with millisecond precision) and `sequence_number` (monotonic integer $0 \dots 2^{32}-1$).
3. **Out-of-Order Packet Buffer:** Backend ingestion holds a 3-second sliding reordering buffer to ensure monotonic time alignment before committing to TimescaleDB hypertables.

---

## 10. Historical Data & Lookback Window Requirements

| AI Agent | Temporal Resolution | Lookback Window Length ($L$) | Lookback Duration | Forward Forecast Horizon ($H$) | Forward Horizon Duration | Input Tensor Shape |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Solar Forecaster** | 15 Minutes | 96 Steps | 24.0 Hours | 4 Steps | 60 Minutes (+15, +30, +45, +60m) | $[B, 96, 10]$ |
| **Load Forecaster** | 15 Minutes | 96 Steps | 24.0 Hours | 4 Steps | 60 Minutes (+15, +30, +45, +60m) | $[B, 96, 8]$ |
| **Battery Health Agent** | Full Discharge Cycle | 10 Cycles | $\approx 10 - 30\text{ Days}$ | 1 Step Ahead | Next Cycle ($\text{SoH}, R_{\text{esr}}, \text{RUL}$) | $[B, 10, 8]$ |
| **Fault Diagnostic Agent** | Instantaneous Snapshot | 1 Step (+ 100Hz ripple) | 1.0 Second | Instantaneous | Current Snapshot State | $[B, 10]$ |
| **Energy Decision Agent** | 15 Minutes | 1 Step (Markovian State) | 15 Minutes | 1 Step Ahead | Next 15-Minute Control Actions | $[B, 14]$ |

---

## 11. Canonical GridFlowX Telemetry Schema (Grid-Independent)

Below is the complete, canonical JSON telemetry payload that must be transmitted by the ESP32 IoT controller and ingested by the backend:

```json
{
  "header": {
    "deviceId": "GFX-ESP32-MASTER-01",
    "microgridId": "MG-BENCH-PROTOTYPE-01",
    "timestamp": "2026-10-03T12:30:00.000Z",
    "sequenceNumber": 48291,
    "operatingMode": "AUTO_AI",
    "firmwareVersion": "4.2.0-PROD"
  },
  "solar": {
    "voltageV": 18.25,
    "currentA": 4.82,
    "powerW": 87.97,
    "powerPu": 0.8797,
    "moduleTempC": 34.2,
    "dailyYieldWh": 412.5,
    "mpptStatus": "TRACKING"
  },
  "battery": {
    "voltageV": 12.65,
    "currentA": -2.15,
    "powerW": -27.20,
    "socPct": 82.4,
    "sohPct": 96.8,
    "esrMohm": 42.5,
    "cellTempC": 28.4,
    "deltaVIr": 0.091,
    "cycleCount": 142,
    "operatingState": "CHARGING"
  },
  "grid": {
    "voltageV": 231.4,
    "frequencyHz": 50.02,
    "powerW": 0.0,
    "powerFactor": 0.98,
    "available": true,
    "spotTariffUsdKwh": 0.285
  },
  "dcBus": {
    "voltageV": 12.45,
    "rippleVpp": 0.125,
    "heatsinkTempC": 38.6
  },
  "loads": {
    "totalPowerW": 60.5,
    "tier1CriticalW": 14.8,
    "tier2HighW": 18.2,
    "tier3MediumW": 27.5,
    "tier4LowW": 0.0
  },
  "relays": {
    "commanded": [true, false, true, true, true, true, false, true],
    "feedback": [true, false, true, true, true, true, false, true],
    "consistency": true
  },
  "environment": {
    "ambientTempC": 26.5,
    "irradianceGhiWm2": 680.5,
    "relativeHumidityPct": 45.0,
    "cloudCoverPct": 15.0
  },
  "safety": {
    "core0FailsafeActive": false,
    "emergencyStopTripped": false,
    "activeAlarms": []
  },
  "quality": {
    "sensorHealthMask": 0,
    "dataValid": true
  }
}
```

---

## 12. Agent-Specific Dataset Schemas & Tensor Dimensions

```mermaid
graph TD
    CANON["Canonical Ingested Stream (TimescaleDB)"]

    CANON -->|"Sliding 96-step Window (15-min)"| DS1["1. Solar Forecaster Dataset<br/>X: [N, 96, 10] -> Y: [N, 4]"]
    CANON -->|"Multi-Channel 96-step Window (15-min)"| DS2["2. Load Forecaster Dataset<br/>X: [N, 96, 8] -> Y: [N, 4, 5]"]
    CANON -->|"10-Cycle Aggregator (End-of-Discharge)"| DS3["3. Battery Health Dataset<br/>X: [N, 10, 8] -> Y: [N, 3]"]
    CANON -->|"1-Second Instantaneous Snapshot"| DS4["4. Fault Diagnostic Dataset<br/>X: [N, 10] -> Y: [N, 1] + [N, 8]"]
    CANON -->|"15-Minute State-Action-Reward"| DS5["5. Energy Decision Dataset<br/>X: [N, 14] -> Y: [N, 5] + [N, 3]"]
```

### 12.1 Detailed Input / Output Feature Specifications

#### 1. Solar Forecasting Agent Tensor Definition
- **Input Matrix $\mathbf{X}_t \in \mathbb{R}^{96 \times 10}$:**
  1. `solar_power_watts`: Scaled active solar power in Watts.
  2. `solar_voltage_v`: Photovoltaic DC voltage.
  3. `solar_current_a`: Photovoltaic DC current.
  4. `ambient_temp_c`: Ambient air temperature in °C.
  5. `module_temp_c`: PV panel back-surface temperature in °C.
  6. `irradiance_ghi_wm2`: Global Horizontal Irradiance in $\text{kW/m}^2$.
  7. `sin_hour`: $\sin(2\pi \cdot \text{hour} / 24)$.
  8. `cos_hour`: $\cos(2\pi \cdot \text{hour} / 24)$.
  9. `sin_doy`: $\sin(2\pi \cdot \text{day\_of\_year} / 365.25)$.
  10. `temp_differential`: $T_{\text{module}} - T_{\text{ambient}}$ in °C.
- **Target Vector $\mathbf{Y}_t \in \mathbb{R}^4$:** $[P_{\text{solar}}(t+15\text{m}), P_{\text{solar}}(t+30\text{m}), P_{\text{solar}}(t+45\text{m}), P_{\text{solar}}(t+60\text{m})]$.

#### 2. Load Demand Forecasting Agent Tensor Definition
- **Input Matrix $\mathbf{X}_t \in \mathbb{R}^{96 \times 8}$:**
  1. `total_load_w`: Total facility aggregate active power in Watts.
  2. `tier1_critical_w`: Priority Tier 1 uninterruptible load in Watts.
  3. `tier2_high_w`: Priority Tier 2 essential load in Watts.
  4. `tier3_medium_w`: Priority Tier 3 medium load in Watts.
  5. `tier4_low_w`: Priority Tier 4 sheddable load in Watts.
  6. `grid_voltage_v`: AC mains RMS voltage.
  7. `sin_hour`: $\sin(2\pi \cdot \text{hour} / 24)$.
  8. `cos_hour`: $\cos(2\pi \cdot \text{hour} / 24)$.
- **Target Tensor $\mathbf{Y}_t \in \mathbb{R}^{4 \times 5}$:**
  Multi-horizon priority load matrix: $[\hat{P}_{\text{total}}, \hat{P}_{\text{tier1}}, \hat{P}_{\text{tier2}}, \hat{P}_{\text{tier3}}, \hat{P}_{\text{tier4}}]_{k \in \{+15\text{m}, +30\text{m}, +45\text{m}, +60\text{m}\}}$.

#### 3. Battery Health Monitoring Agent Tensor Definition
- **Input Matrix $\mathbf{X}_k \in \mathbb{R}^{10 \times 8}$ (Across 10 Consecutive Discharge Cycles):**
  1. `voltage_mean_v`: Mean discharge voltage.
  2. `voltage_min_v`: Cutoff voltage at end of discharge.
  3. `current_mean_a`: Average discharge current.
  4. `temp_max_c`: Maximum cell temperature reached.
  5. `temp_rise_c`: Temperature rise $\Delta T = T_{\text{peak}} - T_{\text{start}}$.
  6. `delta_v_ir`: Initial Ohmic voltage drop step $\Delta V_{\text{ir}}$.
  7. `duration_min`: Total cycle discharge time in minutes.
  8. `energy_wh`: Integrated energy delivered $\int V \cdot I \, dt$.
- **Target Vector $\mathbf{Y}_k \in \mathbb{R}^3$:** $[\text{SoH}\%, R_{\text{esr}}\,(m\Omega), \text{RUL}\,(\text{cycles})]$.

#### 4. Fault Detection & Diagnostics Agent Vector Definition
- **Input Vector $\mathbf{x} \in \mathbb{R}^{10}$:**
  $[V_{\text{pv}}, I_{\text{pv}}, V_{\text{batt}}, I_{\text{batt}}, T_{\text{batt}}, T_{\text{heatsink}}, P_{\text{load}}, \sigma(V_{\text{bus}}), V_{\text{grid}}, R_{\text{mismatch}}]$.
- **Target Outputs:**
  1. Anomaly Flag: $y_{\text{anom}} \in \{0, 1\}$.
  2. Fault Class ID: $y_{\text{cls}} \in \{0, 1, 2, 3, 4, 5, 6, 7\}$.

#### 5. Energy Management & Decision Agent Vector Definition
- **Input Vector $\mathbf{x} \in \mathbb{R}^{14}$:**
  $[P_{\text{pv}}, P_{\text{load}}, C_{\text{tariff}}, T_{\text{amb}}, \text{SoC}, V_{\text{batt}}, T_{\text{batt}}, G_{\text{avail}}, P_{\text{net}}, \sin\left(\frac{2\pi h}{24}\right), \cos\left(\frac{2\pi h}{24}\right), P_{\text{tier1}}, P_{\text{tier2}}, P_{\text{tier3}}]$.
- **Target Outputs:**
  1. Discrete Supervisory Mode: $y_{\text{mode}} \in \{0, 1, 2, 3, 4\}$.
  2. Continuous Setpoints: $[P_{\text{batt}}\,\text{kW}, P_{\text{grid}}\,\text{kW}, R_{\text{shed}}\,\%]$.

---

## 13. Data Labeling & Ground-Truth Acquisition Strategy

```mermaid
graph TD
    subgraph S1["Solar Ground Truth"]
        S_ACT["Actual Sensor Power at t+15m, 30m, 45m, 60m<br/>(Recorded by Downstream Ingestion)"]
    end

    subgraph S2["Load Ground Truth"]
        L_ACT["Actual Sub-Tier Load Powers at t+15m, 30m, 45m, 60m<br/>(Recorded by INA219 Shunts)"]
    end

    subgraph S3["Battery Ground Truth"]
        B_CC["0.1C Coulomb Counting Full Discharge<br/>(Monthly Calibration Cycle -> True SoH %)"]
        B_EIS["AC Impedance Spectroscopy / Step Response<br/>(Milliohm Meter -> True ESR mΩ)"]
    end

    subgraph S4["Fault Ground Truth"]
        F_SW["Physical Fault Injection Switches & Relays<br/>(Deterministic Ground-Truth Class ID 0-7)"]
    end

    subgraph S5["Energy Ground Truth"]
        E_OPT["Offline Mixed-Integer Linear Program (MILP)<br/>(Global Cost-Optimal Dispatch Trajectory)"]
    end
```

### Ground-Truth Acquisition Protocols:
1. **Autoregressive Time-Series Ground Truth (Solar & Load):** Ground-truth target values for time $t+k$ are acquired automatically by buffering the live stream and performing exact timestamp joins ($t_{\text{target}} = t_{\text{origin}} + k$).
2. **Battery Health Ground Truth:**
   - *True SoH %:* Obtained via automated monthly baseline calibration runs: discharge battery at constant $0.1\text{C}$ from $100\%$ SoC down to $11.0\text{V}$ cutoff. Integrated Ampere-hours determine actual capacity: $\text{SoH}_{\text{true}} = Q_{\text{meas}} / Q_{\text{rated}} \times 100\%$.
   - *True Internal Resistance ($R_{\text{ESR}}$):* Measured via programmed 1.0A current pulse step response: $R_{\text{ESR}} = \Delta V / 1.0\text{A}$.
3. **Electrical Fault Ground Truth:** Generated via hardware testbench fault injection switches:
   - *Shading:* Controllable optical filter placed over solar array.
   - *Relay Weld:* Manual hardware toggle bypassing Relay 8 contact.
   - *Capacitor Aging:* Switch disconnecting bulk electrolytic capacitor bank, introducing high AC ripple.
   - *Grid Sag:* Autotransformer (Variac) dropping AC voltage to $160\text{V RMS}$.
4. **Energy Management Ground Truth:** Generated via an offline global Mixed-Integer Linear Programming (MILP) solver executing over the 24-hour historical window with known tariff schedules, minimizing total utility cost while enforcing battery longevity constraints.

---

## 14. Normal-Operation vs. Fault-Condition Data Collection

```mermaid
pie title Target Dataset Distribution for Robust AI Training
    "Normal Baseload Operation (Class 0)" : 75
    "PV Shading & Dirt Degradation (Class 1)" : 4
    "Battery Thermal Stress & Runaway (Class 2)" : 3
    "DC Bus Capacitor Ripple Wear (Class 3)" : 4
    "Relay Contact Weld Failure (Class 4)" : 3
    "Current Sensor Drift (Class 5)" : 4
    "AC Grid Voltage Sag & Blackout (Class 6)" : 4
    "Inverter Thermal Overload (Class 7)" : 3
```

### Data Collection Protocol:
- **Normal Operation Collection (75% of Total Dataset):** Uninterrupted continuous hardware operation across varying seasons, cloud transitions, daily load schedules, and battery cycling.
- **Staged Fault Injections (25% of Total Dataset):** Executed during scheduled engineering test windows using the testbench fault injection harness with automated time-stamped ground-truth labeling.

---

## 15. High-Fidelity Synthetic Data Generation Requirements

To ensure models generalize to severe operating conditions without destroying physical hardware, the dataset builder incorporates high-fidelity synthetic data generation:

```mermaid
flowchart LR
    REAL["Real Hardware Telemetry Stream"] --> SYNTH_ENG["GridFlowX Synthetic Augmentation Engine"]
    
    subgraph TECHNIQUES ["Physics-Informed Synthetic Techniques"]
        T1["1. Gaussian Sensor Noise Injection (±2% σ)"]
        T2["2. Thermal Runaway Arrhenius Ramping (dT/dt > 2°C/min)"]
        T3["3. Extreme Grid Harmonics & Voltage Collapse (140V-180V)"]
        T4["4. Fast Cloud Transient Step Drops (-80% in 15 sec)"]
        T5["5. SMOTE Feature Space Balancing for Rare Faults"]
    end

    SYNTH_ENG --- T1
    SYNTH_ENG --- T2
    SYNTH_ENG --- T3
    SYNTH_ENG --- T4
    SYNTH_ENG --- T5

    TECHNIQUES --> OUT_DS["Enriched Master Training Dataset"]
```

---

## 16. Data Preprocessing, Resampling & Cleaning Pipeline

```mermaid
flowchart TD
    RAW_STREAM["Raw 1Hz Telemetry Ingested into TimescaleDB"] --> DOWNSAMP["1. Resampling & Downsampling\n(15-Minute Median Aggregation)"]
    DOWNSAMP --> RANGE_VAL["2. Physical Range Validation & Clamping\n(Reject Negative Voltage/Power)"]
    RANGE_VAL --> MONO_CHK["3. Timestamp Monotonicity & Reordering\n(Eliminate Clock Jitter)"]
    MONO_CHK --> IMPUTE["4. Missing Data Imputation\n(Linear Interpolation for Gaps < 1h)"]
    IMPUTE --> FEAT_TRANS["5. Domain Feature Engineering\n(Solar Geometry, Cycle Integrals, p.u. Scaling)"]
    FEAT_TRANS --> CLEAN_LAKE["Clean Feature Store (Parquet Data Lake)"]
```

### Preprocessing Execution Details:
1. **Resampling:** High-frequency $1\text{Hz}$ streams are aggregated into uniform $15\text{ minute}$ timesteps using rolling medians (to eliminate single-sample electrical spikes).
2. **Missing Value Imputation:**
   - Gaps $\le 4$ timesteps (1 hour): Replaced via linear interpolation.
   - Gaps $> 4$ timesteps: Marked as segmented boundary breaks; windows crossing large gaps are discarded to prevent sequence corruption.
3. **Temporal Alignment:** All timestamps are normalized to UTC epoch timestamps.

---

## 17. Outlier Rejection, Missing Data & Sensor Failure Handling

```mermaid
flowchart TD
    SAMPLE["Incoming Telemetry Feature x_i"] --> Z_SCORE{"Z-Score Outlier Test:\n|x_i - μ| > 3.5 σ ?"}
    Z_SCORE -- Yes --> SPIKE{"Is it a Physical Transient?\n(e.g., Relay Switch / Fault)"}
    SPIKE -- No --> REJECT["Flag as Outlier & Apply Hampel Filter"]
    SPIKE -- Yes --> KEEP["Preserve Transient with Fault Flag"]
    Z_SCORE -- No --> PASS["Pass to Validation Pipeline"]

    REJECT --> SENS_FAIL{"Sensor Signal Flatlined\nor Disconnected (NaN / 0V)?"}
    SENS_FAIL -- Yes --> SENS_EST["Activate Software Estimator\n(P = V * I / Kalman Filter)"]
```

### Sensor Failure Fallback Matrix:
- **Voltage Divider ADC Failure:** Fallback to software open-circuit voltage estimator based on solar irradiance and module temperature.
- **ACS712 Current Sensor Drift:** Detected when $\int I \, dt$ deviates by $>10\%$ from known battery Coulomb counting; trigger automatic software offset recalibration.
- **DS18B20 1-Wire Disconnect:** Software clamps to maximum safe ambient temperature ($45^\circ\text{C}$) and flags operator alarm.

---

## 18. Normalization, Per-Unit (p.u.) & Dimensionless Representation

To decouple neural network weights from specific hardware scale, all electrical variables are converted to dimensionless Per-Unit ($\text{p.u.}$) values before tensor assembly:

$$\text{Value}_{\text{pu}} = \frac{\text{Value}_{\text{actual}}}{\text{Value}_{\text{base}}}$$

| Physical Variable | Hardware Prototype Base Value | Commercial System Base Value | Per-Unit Formula | Dimensionless Range |
| :--- | :---: | :---: | :--- | :---: |
| **Solar Power ($P_{\text{solar}}$)** | $100.0\text{ W}$ | $10,000.0\text{ W}$ | $P_{\text{pu}} = P_{\text{solar}} / P_{\text{solar,base}}$ | $[0.0, 1.2\text{ p.u.}]$ |
| **Solar Voltage ($V_{\text{solar}}$)** | $18.0\text{ V}$ | $600.0\text{ V}$ | $V_{\text{pu}} = V_{\text{solar}} / V_{\text{solar,base}}$ | $[0.0, 1.3\text{ p.u.}]$ |
| **Battery Voltage ($V_{\text{batt}}$)** | $12.0\text{ V}$ | $48.0\text{ V}$ | $V_{\text{pu}} = V_{\text{batt}} / V_{\text{batt,base}}$ | $[0.8, 1.25\text{ p.u.}]$ |
| **Battery Current ($I_{\text{batt}}$)** | $5.0\text{ A}$ | $100.0\text{ A}$ | $I_{\text{crate}} = I_{\text{batt}} / Q_{\text{nominal\_Ah}}$ | $[-1.0, +1.0\text{ C-rate}]$ |
| **Load Power ($P_{\text{load}}$)** | $60.0\text{ W}$ | $8,000.0\text{ W}$ | $P_{\text{pu}} = P_{\text{load}} / P_{\text{load,base}}$ | $[0.0, 1.5\text{ p.u.}]$ |
| **Grid Voltage ($V_{\text{grid}}$)** | $230.0\text{ V}$ | $230.0\text{ V}$ | $V_{\text{pu}} = V_{\text{grid}} / 230.0\text{ V}$ | $[0.7, 1.2\text{ p.u.}]$ |

---

## 19. Train / Validation / Test Partitioning & Splitting Strategy

```mermaid
graph LR
    subgraph SPLIT_TIME["Time-Series Models (Solar, Load, Energy)"]
        T_TR["Training Partition: 70%<br/>(Chronological Months 1-8)"]
        T_VAL["Validation Partition: 15%<br/>(Chronological Months 9-10)"]
        T_TE["Held-Out Test Partition: 15%<br/>(Chronological Months 11-12)"]
        T_TR --> T_VAL --> T_TE
    end

    subgraph SPLIT_BATT["Battery Aging Model (NASA / Real Cells)"]
        B_TR["Training Cells: 75%<br/>(Cells B0005, B0006 + Synth)"]
        B_VAL["Validation: 12.5%"]
        B_TE["Held-Out Knee-Point Cell: 12.5%<br/>(Cell B0018 Complete Lifecycle)"]
        B_TR --> B_VAL --> B_TE
    end

    subgraph SPLIT_FAULT["Fault Diagnostic Model"]
        F_TR["Stratified Training: 70%<br/>(Balanced Fault Classes)"]
        F_VAL["Validation: 15%"]
        F_TE["Stress / OOD Test: 15%<br/>(Extreme Thermal Injections)"]
        F_TR --> F_VAL --> F_TE
    end
```

### Partitioning Rules:
1. **Strict Chronological Splitting for Forecasting Models:** Random shuffling is strictly prohibited on time-series datasets to prevent future-data leakage.
2. **Knee-Point Held-Out Testing for Battery Health:** Evaluated on complete, unseen cell degradation lifecycles to prove capacity regeneration tracking.
3. **Out-of-Distribution (OOD) Stress Partition for Fault Detection:** Evaluated against extreme thermal ambient conditions ($>50^\circ\text{C}$) to guarantee zero false negatives during emergency states.

---

## 20. Dataset Balancing, Replay Buffers & Augmentation Techniques

| AI Agent | Raw Class / Data Distribution | Imbalance Mitigation Technique | Balanced Target Dataset |
| :--- | :--- | :--- | :--- |
| **Solar Forecaster** | Night hours comprise 50% of data (Zero generation) | Daytime masking + Solar zenith thresholding ($\theta_z < 85^\circ$) | Active solar generation samples ($N \ge 35,000$) |
| **Load Forecaster** | Baseload dominates; extreme surges are $<2\%$ | Gaussian jitter on appliance switching steps ($\pm 5\%$) | Preserved sharp non-linear demand spikes ($N \ge 35,000$) |
| **Battery Health Agent** | Linear degradation 90%; knee-point failure 10% | Synthetic SEI acceleration profiles + cycle interpolation | 500 Run-to-failure cycles across multiple C-rates |
| **Fault Diagnostic Agent** | Nominal operation 98%; faults comprise 2% | SMOTE + Physics-based synthetic fault generation | 80% Nominal ($52,000$), 20% Balanced Faults ($13,000$) |
| **Energy Decision Agent** | Connected grid mode 85%; Islanded mode 15% | Gymnasium environment simulation replay buffer | 140,000 Balanced 15-minute operational transitions |

---

## 21. Data Quality Validation, Physical Laws & Integrity Checks

All ingested telemetry must pass a 4-stage physics-informed validation filter before being committed to production dataset partitions:

```mermaid
flowchart TD
    IN_PKT["Ingested Telemetry Record"] --> C1{"Check 1: Electrical Joule Consistency\n|P_solar - (V_solar * I_solar)| <= 0.05 P + 0.5W?"}
    C1 -- Fail --> DISCARD1["Reject Record / Flag Current Sensor Drift"]
    C1 -- Pass --> C2{"Check 2: Kirchhoff Power Balance\n|P_pv + P_grid + P_batt_dis - P_load - P_batt_chg| <= P_loss?"}
    C2 -- Fail --> DISCARD2["Flag Power Imbalance Anomaly"]
    C2 -- Pass --> C3{"Check 3: First Law of Thermodynamics\nModule Temp >= Ambient Temp during daylight?"}
    C3 -- Fail --> DISCARD3["Flag Temperature Probe Inversion"]
    C3 -- Pass --> C4{"Check 4: Battery SoC Monotonicity\n|ΔSoC| < 0.2% during zero-current rest?"}
    C4 -- Fail --> DISCARD4["Flag Battery Gauge Drift"]
    C4 -- Pass --> COMMIT["Commit to Canonical Dataset Lake"]
```

---

## 22. Dataset Versioning, DVC Lineage & Metadata Manifests

To ensure complete reproducibility in compliance with enterprise MLOps standards, all datasets are managed using **Data Version Control (DVC)** with Git commit tagging.

```json
{
  "datasetManifest": {
    "datasetId": "GFX-DATASET-2.0-PROD",
    "version": "2.0.0",
    "createdAt": "2026-10-03T14:00:00Z",
    "dvcCommitHash": "e86549b2569d41fa971cce72",
    "hardwareBenchId": "GFX-HW-BENCH-01",
    "partitions": {
      "solar": {
        "parquetFile": "data/processed/solar_v2.parquet",
        "sampleCount": 35064,
        "featuresCount": 10,
        "checksumSha256": "a3f8c7912b4e8912..."
      },
      "load": {
        "parquetFile": "data/processed/load_v2.parquet",
        "sampleCount": 35064,
        "featuresCount": 8,
        "checksumSha256": "b8921df6504a7812..."
      },
      "battery": {
        "parquetFile": "data/processed/battery_v2.parquet",
        "cycleCount": 520,
        "featuresCount": 8,
        "checksumSha256": "c71049210aafe914..."
      },
      "fault": {
        "parquetFile": "data/processed/fault_v2.parquet",
        "sampleCount": 65000,
        "classesCount": 8,
        "checksumSha256": "d901842b109c8942..."
      },
      "energy": {
        "parquetFile": "data/processed/energy_v2.parquet",
        "sampleCount": 140256,
        "modesCount": 5,
        "checksumSha256": "e119482bfca10948..."
      }
    }
  }
}
```

---

## 23. Recommended Database & Data Lake Architecture (TimescaleDB / Redis / Parquet)

```mermaid
flowchart TD
    subgraph INGESTION ["High-Throughput Ingestion"]
        ESP32["ESP32 Edge Device"] -->|"WebSocket Stream (1Hz)"| FASTAPI["FastAPI WebSocket Ingestion Server"]
        FASTAPI --> REDIS["Redis 7.2 In-Memory Ring Buffer\n(Latest 120s @ 1Hz)"]
    end

    subgraph WARM ["Warm Operational Store"]
        REDIS -->|"Micro-Batch Flush (Every 10s)"| TSCALE["TimescaleDB / PostgreSQL 16\n(Raw Telemetry Hypertables)"]
        TSCALE --> MAT_VIEW["Materialized Continuous Aggregates\n(15-Minute Rollups)"]
    end

    subgraph COLD ["Cold Analytical AI Data Lake"]
        MAT_VIEW -->|"Daily Parquet Exporter"| S3_LAKE["Local / Cloud Data Lake\n(Partitioned Apache Parquet / ZSTD)"]
        S3_LAKE --> DVC["DVC Dataset Versioning Engine"]
        DVC --> PYTORCH["PyTorch DataLoader Pipeline"]
    end
```

### TimescaleDB Hypertable DDL Schema Definition:
```sql
CREATE TABLE raw_telemetry (
    recorded_at TIMESTAMPTZ NOT NULL,
    device_id VARCHAR(32) NOT NULL,
    sequence_number BIGINT NOT NULL,
    solar_voltage REAL,
    solar_current REAL,
    solar_power REAL,
    battery_voltage REAL,
    battery_current REAL,
    battery_soc REAL,
    battery_temp REAL,
    grid_voltage REAL,
    grid_frequency REAL,
    total_load_power REAL,
    tier1_power REAL,
    tier2_power REAL,
    tier3_power REAL,
    tier4_power REAL,
    dc_bus_voltage REAL,
    dc_bus_ripple REAL,
    heatsink_temp REAL,
    module_temp REAL,
    ambient_temp REAL,
    irradiance_ghi REAL,
    relay_commanded INT,
    relay_feedback INT,
    failsafe_active BOOLEAN
);

-- Convert to TimescaleDB hypertable with 1-day chunk intervals
SELECT create_hypertable('raw_telemetry', 'recorded_at', chunk_time_interval => INTERVAL '1 day');

-- Create 15-Minute Continuous Aggregate for AI Model Tensors
CREATE MATERIALIZED VIEW telemetry_15min
WITH (timescaledb.continuous) AS
SELECT
    time_bucket('15 minutes', recorded_at) AS bucket,
    device_id,
    AVG(solar_voltage) AS solar_voltage_mean,
    AVG(solar_current) AS solar_current_mean,
    AVG(solar_power) AS solar_power_mean,
    AVG(battery_voltage) AS battery_voltage_mean,
    AVG(battery_current) AS battery_current_mean,
    AVG(battery_soc) AS battery_soc_mean,
    AVG(battery_temp) AS battery_temp_mean,
    AVG(total_load_power) AS total_load_power_mean,
    AVG(tier1_power) AS tier1_power_mean,
    AVG(tier2_power) AS tier2_power_mean,
    AVG(tier3_power) AS tier3_power_mean,
    AVG(tier4_power) AS tier4_power_mean,
    AVG(heatsink_temp) AS heatsink_temp_mean,
    AVG(module_temp) AS module_temp_mean,
    AVG(ambient_temp) AS ambient_temp_mean,
    AVG(irradiance_ghi) AS irradiance_ghi_mean,
    MAX(dc_bus_ripple) AS dc_bus_ripple_max
FROM raw_telemetry
GROUP BY bucket, device_id;
```

---

## 24. Storage Formats & Serialization Standards (Parquet, JSONL, Arrow)

1. **Apache Parquet (Primary Training Format):** Columnar storage with **Zstandard (ZSTD)** compression. Achieves a $10:1$ compression ratio over raw CSV while offering $15\times$ faster read speeds directly into PyTorch tensors via PyArrow.
2. **JSON Lines (`.jsonl`) (Streaming Ingestion & API Log Format):** Used for real-time WebSocket messaging and inference payload logging.
3. **Apache Arrow IPC (`.feather`) (In-Memory Inter-Process Communication):** Used for zero-copy memory transfer between FastAPI background workers and PyTorch inference runners.

---

## 25. Data Collection Milestones, Execution Phases & Schedule

```mermaid
gantt
    title GridFlowX Custom AI Dataset Implementation Schedule
    dateFormat  YYYY-MM-DD
    section Phase 1: Hardware Expansion
    Install BH1750 & Module DS18B20 Probes       :p1_1, 2026-10-05, 7d
    Install INA219 Quad Shunts & Relay Feedback  :p1_2, 2026-10-12, 7d
    ESP32 FreeRTOS Firmware v4.2 Deployment       :p1_3, 2026-10-19, 5d
    section Phase 2: Ingestion & Pipeline
    Deploy TimescaleDB Hypertables & Rollups     :p2_1, 2026-10-24, 6d
    Deploy Redis Ring Buffer & WebSocket Gateway :p2_2, 2026-10-30, 5d
    Automated Physics Validation Filters          :p2_3, 2026-11-04, 5d
    section Phase 3: Hardware Data Collection
    Baseline Continuous Operational Telemetry   :p3_1, 2026-11-09, 30d
    Controlled Fault Injection Harness Runs      :p3_2, 2026-11-20, 15d
    Battery 0.1C Coulomb Counting Calibrations  :p3_3, 2026-11-15, 25d
    section Phase 4: Model Retraining
    Build DVC-Versioned Production Parquet Lakes :p4_1, 2026-12-10, 5d
    Retrain 5 PyTorch Agent Models on Colab      :p4_2, 2026-12-15, 10d
    Benchmarking & Hardware-in-the-Loop Deploy  :p4_3, 2026-12-25, 7d
```

---

## 26. Minimum & Target Dataset Sizes per AI Agent

| AI Agent | Minimum Viable Dataset Size | Target Production Dataset Size | Estimated Collection Duration (Single Bench) | Multi-Bench Acceleration (5 Benches) |
| :--- | :--- | :--- | :--- | :--- |
| **Solar Forecaster** | $8,760\text{ Steps}$ (90 Days continuous) | $35,040\text{ Steps}$ (365 Days complete seasonal cycle) | 12 Months | **2.4 Months** |
| **Load Forecaster** | $5,840\text{ Steps}$ (60 Days continuous) | $17,520\text{ Steps}$ (180 Days weekday/weekend patterns) | 6 Months | **1.2 Months** |
| **Battery Health Agent** | $150\text{ Complete Cycles}$ | $500\text{ Complete Run-to-Failure Cycles}$ | 8 Months (Accelerated Cycling) | **1.6 Months** |
| **Fault Diagnostic Agent** | $10,000\text{ Samples}$ ($1,000$ per class) | $65,000\text{ Samples}$ ($52\text{k}$ Nominal, $13\text{k}$ Faults) | 1 Month (Staged Injections) | **6 Days** |
| **Energy Decision Agent** | $8,760\text{ Steps}$ (90 Days hourly transitions) | $140,256\text{ Steps}$ (365 Days 15-minute transitions) | 12 Months | **2.4 Months** |

---

## 27. Model Retraining, Drift Monitoring & Continuous Learning Pipeline

```mermaid
flowchart TD
    PROD_STREAM["Production Telemetry Stream"] --> DRIFT_DET["Evidently AI / Population Stability Index (PSI) Drift Monitor"]
    DRIFT_DET --> DRIFT_TEST{"Data Drift Detected?\n(PSI > 0.20 or Loss Degradation > 15%)"}
    
    DRIFT_TEST -- No --> LOG["Log Inference Telemetry to Cold Storage"]
    DRIFT_TEST -- Yes --> TRIGGER["Trigger Automated Retraining Pipeline (Airflow)"]
    
    TRIGGER --> NEW_DATA["Extract Latest 90 Days Enriched Parquet Dataset"]
    NEW_DATA --> RETRAIN["Fine-Tune PyTorch Backbones on GPU Worker"]
    RETRAIN --> BENCH_AUDIT["Automated Regression & Safety Audit Gate"]
    
    BENCH_AUDIT --> PASS{"Passes Benchmark & Failsafe Latency < 5ms?"}
    PASS -- Yes --> DEPLOY["Hot-Swap Model Weights (.pt / JIT) via FastAPI Registry"]
    PASS -- No --> ALERT["Alert MLOps Engineer & Revert to Fallback Baseline"]
```

---

## 28. End-to-End Hardware → IoT → Backend → Dataset → AI Pipeline Architecture

```mermaid
sequenceDiagram
    autonumber
    participant HW as ESP32 Master Node (Sensors & Relays)
    participant WS as FastAPI WebSocket Server
    participant REDIS as Redis In-Memory Ring Buffer
    participant DB as TimescaleDB / Parquet Lake
    participant AIRFLOW as Dataset Builder (DVC / PyArrow)
    participant AI as PyTorch Multi-Agent Inference Engine
    participant APP as Next.js Web Dashboard

    HW->>WS: Send Canonical 1Hz Telemetry JSON
    WS->>REDIS: Push to 120s Sliding Buffer
    WS->>DB: Micro-Batch Commit to raw_telemetry Hypertable
    DB->>AIRFLOW: Continuous 15-Min Aggregate Aggregation
    AIRFLOW->>AI: Feed Sliding Window Tensor ([96, 10], [96, 8], etc.)
    AI->>AI: Execute Sub-5ms CPU Neural Forward Passes
    AI->>WS: Return Dispatched Mode, Setpoints & Diagnostics
    WS->>HW: Transmit Actuator Control JSON (Relays & Charge Current)
    WS->>APP: Broadcast Live Telemetry & AI Forecasts via WebSockets
```

---

## 29. Grid-Independent & Multi-Microgrid Generalization Strategy

To ensure that machine learning models trained on the GridFlowX dataset can be deployed across heterogeneous microgrid configurations (e.g., residential $5\text{kW}$, commercial $50\text{kW}$, industrial $500\text{kW}$, or different battery chemistries), the data architecture enforces:

```mermaid
classDiagram
    class MicrogridSiteProfile {
        +String microgrid_id
        +String topology_type [DC_COUPLED, AC_COUPLED, HYBRID]
        +Float pv_rated_capacity_w
        +Float battery_nominal_voltage_v
        +Float battery_capacity_ah
        +String battery_chemistry [LFP, NMC, LEAD_ACID]
        +Float grid_nominal_voltage_rms
        +Float grid_frequency_nominal_hz
        +Float max_inverter_rating_w
        +Float tier1_critical_rating_w
        +Float tier2_high_rating_w
        +Float tier3_medium_rating_w
        +Float tier4_low_rating_w
    }
```

### Universal Model Portability Principles:
1. **Dimensionless Feature Encoding:** Models process only normalized per-unit ($\text{p.u.}$) generation, C-rate battery currents, and fractional load shedding ratios.
2. **Transfer Learning via Feature Adapters:** Base recurrent representations (e.g., diurnal solar curves, appliance switching signatures) remain fixed; only the final linear regression/classification heads are fine-tuned using few-shot calibration ($14\text{ days}$) on new site installations.
3. **Chemistry-Independent Degradation Modeling:** Battery prognostics scale degradation relative to manufacturer-rated cycle life curves stored in the `MicrogridSiteProfile` metadata.

---

## 30. Master Implementation Checklist & Deliverables

### Phase 1: Hardware & Embedded Sensor Integration
- [ ] Install BH1750 $I^2C$ ambient light/irradiance sensor on `GPIO 21/22`.
- [ ] Mount secondary DS18B20 waterproof temperature probe on the PV panel underside.
- [ ] Install Quad INA219 current/power measurement board across Load Tiers 1–4.
- [ ] Connect PZEM-004T AC meter to UART2 (`GPIO 16/17`) for high-precision grid measurements.
- [ ] Wire optocoupled relay auxiliary contact feedback lines to detect contact welding.
- [ ] Update ESP32 FreeRTOS firmware to v4.2.0-PROD with the canonical JSON telemetry serializer.

### Phase 2: Ingestion, Database & Feature Engineering
- [ ] Configure FastAPI WebSocket ingestion endpoint (`/api/v1/telemetry/stream`).
- [ ] Deploy Redis 7.2 in-memory ring buffer for low-latency live window queries.
- [ ] Initialize TimescaleDB 2.14 `raw_telemetry` hypertables and continuous 15-minute rollups.
- [ ] Implement 4-stage physics-informed validation filters (Ohm's law, Kirchhoff balance).
- [ ] Implement automated DVC-versioned Parquet exporter scripts.

### Phase 3: Dataset Generation & Multi-Agent Model Training
- [ ] Collect 30 days of continuous multi-season baseline hardware telemetry.
- [ ] Execute controlled fault injection test suite (Classes 1–7) with ground-truth logs.
- [ ] Perform monthly 0.1C Coulomb counting calibration cycles for true battery SoH % ground truth.
- [ ] Generate five DVC-versioned production dataset partitions (`solar_v2.parquet`, `load_v2.parquet`, `battery_v2.parquet`, `fault_v2.parquet`, `energy_v2.parquet`).
- [ ] Retrain and benchmark all five PyTorch agent models (`GridFlowXSolarLSTM`, `LoadLSTMForecaster`, `GridFlowXBatteryPrognosticsNet`, `FaultDiagnosticNet`, `GridFlowXEnergyDecisionNet`).
- [ ] Export TorchScript JIT (`.pt`) and ONNX (`.onnx`) production artifacts.
- [ ] Deploy closed-loop hardware actuation with the FreeRTOS Core 0 safety envelope.

---

**Master Document Approval:**  
*GridFlowX AI Systems Architecture & Embedded Engineering Group*  
*Classification: Master Engineering Reference · Ready for Production Execution*
