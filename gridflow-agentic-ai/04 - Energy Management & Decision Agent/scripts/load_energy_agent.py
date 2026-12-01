import torch
import joblib
import json
import numpy as np

def load_gridflowx_energy_agent(weights_path, scaler_path, manifest_path):
    with open(manifest_path, 'r') as f:
        meta = json.load(f)
    scaler = joblib.load(scaler_path)
    model = torch.jit.load(weights_path)
    model.eval()
    return model, scaler, meta

if __name__ == '__main__':
    print('Testing GridFlowX Energy Agent Standalone Loader...')
    model, scaler, meta = load_gridflowx_energy_agent(
        '/content/drive/MyDrive/Ai-ML Training/Gridflowx/Energy Management & Decision Agent/exports/weights/energy_decision_agent_v1_traced.pt',
        '/content/drive/MyDrive/Ai-ML Training/Gridflowx/Energy Management & Decision Agent/exports/scalers/scaler_energy_v1.pkl',
        '/content/drive/MyDrive/Ai-ML Training/Gridflowx/Energy Management & Decision Agent/metadata/model_registry_energy.json'
    )
    print(f"Loaded Agent: {meta['agent_name']} (v{meta['version']})")
    sample_input = np.array([[6.5, 3.2, 0.42, 28.0, 0.70, 50.2, 29.5, 1.0, 3.3, 0.25, 0.96, 1.1, 1.0, 1.1]])
    scaled = scaler.transform(sample_input)
    with torch.no_grad():
        mode_logits, setpoints = model(torch.tensor(scaled, dtype=torch.float32))
        mode_id = int(torch.argmax(mode_logits, dim=1).item())
        p_batt, p_grid, r_shed = setpoints[0].numpy()
    print(f"Predicted Mode: {meta['decision_modes'][str(mode_id)]['mode_name']}")
    print(f"Dispatched Setpoints -> P_batt: {p_batt:.2f} kW, P_grid: {p_grid:.2f} kW, Shed Ratio: {r_shed:.2%}")
