import os
import sys
import glob

# Ensure stdout handles unicode cleanly
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

print("================================================================================")
print("             GRIDFLOWX AI AGENT PERFORMANCE PLOT MASTER GENERATOR               ")
print("================================================================================")

scripts = [
    ('01: Solar Forecasting Agent (Plots 01-13)', 'scratch/generate_solar_all.py'),
    ('02: Load Demand Forecasting Agent (Plots 14-24)', 'scratch/generate_load_all.py'),
    ('03: Battery Health Monitoring Agent (Plots 25-36)', 'scratch/generate_battery_all.py'),
    ('04: Fault Detection & Diagnostics Agent (Plots 37-50)', 'scratch/generate_fault_all.py'),
    ('05: Energy Management & Decision Agent (Plots 51-66)', 'scratch/generate_energy_all.py'),
    ('06: Cross-Agent & System Benchmark (Plots 67-82)', 'scratch/generate_benchmark_all.py')
]

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

for label, script_path in scripts:
    full_script = os.path.join(base_dir, script_path)
    print(f"\n>>> Executing: {label}...")
    ret = os.system(f'python "{full_script}"')
    if ret != 0:
        print(f"ERROR: Execution failed for {script_path} with exit code {ret}")
        sys.exit(ret)

# Audit generated files
ai_dir = os.path.join(base_dir, 'AI')
subfolders = sorted(os.listdir(ai_dir))

total_plots = 0
print("\n================================================================================")
print("                   GENERATED PUBLICATION PLOT INVENTORY                         ")
print("================================================================================")

for sub in subfolders:
    sub_path = os.path.join(ai_dir, sub)
    if os.path.isdir(sub_path):
        plots = sorted(glob.glob(os.path.join(sub_path, '*.png')))
        total_plots += len(plots)
        print(f"\n📂 Subfolder: AI/{sub}/ ({len(plots)} plots):")
        for p in plots:
            sz_kb = os.path.getsize(p) / 1024.0
            print(f"   ✓ {os.path.basename(p):<65} [{sz_kb:>6.1f} KB]")

print("================================================================================")
print(f"Total High-Resolution 300-DPI Plots Generated: {total_plots} / 82")
print("================================================================================")
