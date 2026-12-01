import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

OUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'AI', '06_Cross_Agent_Benchmark'))
os.makedirs(OUT_DIR, exist_ok=True)

# Styling
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['axes.labelweight'] = 'bold'
plt.rcParams['figure.titlesize'] = 13
plt.rcParams['figure.titleweight'] = 'bold'
plt.rcParams['figure.dpi'] = 300

AGENTS = [
    '01: Solar Agent\n(LSTM Forecast)',
    '02: Load Agent\n(Residual LSTM)',
    '03: Battery Agent\n(Multi-Task LSTM)',
    '04: Fault Agent\n(Deep Classifier)',
    '05: Energy Agent\n(Decision Net)'
]

SHORT_AGENTS = ['Solar', 'Load', 'Battery', 'Fault', 'Energy']

COLORS = ['#D97706', '#4F46E5', '#059669', '#E11D48', '#0284C7']

# ------------------------------------------------------------------------------
# 67. Cross-Agent Accuracy Comparison
# ------------------------------------------------------------------------------
def plot_67():
    # Showing accuracy metrics while explicitly labeling metric types per ML task
    labels = [
        'Solar Agent\n(nRMSE Acc: 92.81%)',
        'Load Agent\n(1-WAPE Acc: 98.00%)',
        'Battery Agent\n(Norm SoH Acc: 62.27%)',
        'Fault Agent\n(Diagnostic Acc: 99.31%)',
        'Energy Agent\n(Mode Acc: 99.44%)'
    ]
    acc_vals = [92.81, 98.00, 62.27, 99.31, 99.44]
    
    fig, ax = plt.subplots(figsize=(9.5, 5))
    x = np.arange(len(labels))
    bars = ax.bar(x, acc_vals, width=0.5, color=COLORS, edgecolor='#1E293B')
    
    for bar in bars:
        h = bar.get_height()
        ax.annotate(f'{h:.2f}%', (bar.get_x() + bar.get_width()/2, h), xytext=(0, 4), textcoords='offset points', ha='center', fontweight='bold', fontsize=9)
        
    ax.set_title('67 — Cross-Agent Accuracy Comparison (Task-Specific Normalized Accuracy Metrics)')
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8.5, fontweight='bold')
    ax.set_ylabel('Accuracy Metric Value (%)')
    ax.set_ylim(0, 115)
    ax.grid(True, linestyle='--', alpha=0.3)
    
    note = "Task Metric Definitions: Solar (1-nRMSE), Load (1-WAPE), Battery (1-nRMSE on Knee Partition), Fault (Multi-Class Top-1), Energy (5-Mode Top-1)"
    ax.text(0.02, 0.05, note, transform=ax.transAxes, fontsize=8, family='monospace',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#F8FAFC', edgecolor='#CBD5E1'))
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '67_cross_agent_accuracy_comparison.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 68. Cross-Agent Precision Comparison
# ------------------------------------------------------------------------------
def plot_68():
    class_agents = ['Solar Agent\n(Event Precision)', 'Fault Agent\n(Macro Precision)', 'Energy Agent\n(Macro Precision)']
    prec_vals = [97.56, 97.53, 96.40]
    
    fig, ax = plt.subplots(figsize=(8, 4.8))
    x = np.arange(len(class_agents))
    bars = ax.bar(x, prec_vals, width=0.45, color=['#D97706', '#E11D48', '#0284C7'], edgecolor='#1E293B')
    ax.axhline(95.0, color='#DC2626', linestyle='--', linewidth=1.5, label='Project Target Specification (> 95.0%)')
    
    for bar in bars:
        h = bar.get_height()
        ax.annotate(f'{h:.2f}%', (bar.get_x() + bar.get_width()/2, h), xytext=(0, 4), textcoords='offset points', ha='center', fontweight='bold', fontsize=9.5)
        
    ax.set_title('68 — Cross-Agent Precision Comparison (Applicable Classification Agents)')
    ax.set_xticks(x); ax.set_xticklabels(class_agents, fontsize=9.5, fontweight='bold')
    ax.set_ylabel('Precision (%)')
    ax.set_ylim(85, 105)
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(loc='lower left', framealpha=0.95)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '68_cross_agent_precision_comparison.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 69. Cross-Agent Recall Comparison
# ------------------------------------------------------------------------------
def plot_69():
    class_agents = ['Solar Agent\n(Event Recall)', 'Fault Agent\n(Macro Recall / Safety)', 'Energy Agent\n(Macro Recall / Islanding)']
    rec_vals = [96.39, 99.89, 99.63]
    
    fig, ax = plt.subplots(figsize=(8, 4.8))
    x = np.arange(len(class_agents))
    bars = ax.bar(x, rec_vals, width=0.45, color=['#D97706', '#E11D48', '#0284C7'], edgecolor='#1E293B')
    ax.axhline(98.0, color='#DC2626', linestyle='--', linewidth=1.5, label='Safety Critical Recall Requirement (> 98.0%)')
    
    for bar in bars:
        h = bar.get_height()
        ax.annotate(f'{h:.2f}%', (bar.get_x() + bar.get_width()/2, h), xytext=(0, 4), textcoords='offset points', ha='center', fontweight='bold', fontsize=9.5)
        
    ax.set_title('69 — Cross-Agent Recall / Sensitivity Comparison (Applicable Classification Agents)')
    ax.set_xticks(x); ax.set_xticklabels(class_agents, fontsize=9.5, fontweight='bold')
    ax.set_ylabel('Recall / Sensitivity (%)')
    ax.set_ylim(90, 105)
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(loc='lower left', framealpha=0.95)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '69_cross_agent_recall_comparison.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 70. Cross-Agent F1-Score Comparison
# ------------------------------------------------------------------------------
def plot_70():
    class_agents = ['Solar Agent\n(Event F1-Score)', 'Fault Agent\n(Macro F1-Score)', 'Energy Agent\n(Macro F1-Score)']
    f1_vals = [96.97, 98.59, 97.86]
    
    fig, ax = plt.subplots(figsize=(8, 4.8))
    x = np.arange(len(class_agents))
    bars = ax.bar(x, f1_vals, width=0.45, color=['#D97706', '#E11D48', '#0284C7'], edgecolor='#1E293B')
    ax.axhline(95.0, color='#DC2626', linestyle='--', linewidth=1.5, label='Macro F1 Specification Target (> 95.0%)')
    
    for bar in bars:
        h = bar.get_height()
        ax.annotate(f'{h:.2f}%', (bar.get_x() + bar.get_width()/2, h), xytext=(0, 4), textcoords='offset points', ha='center', fontweight='bold', fontsize=9.5)
        
    ax.set_title('70 — Cross-Agent Harmonic F1-Score Comparison')
    ax.set_xticks(x); ax.set_xticklabels(class_agents, fontsize=9.5, fontweight='bold')
    ax.set_ylabel('F1-Score (%)')
    ax.set_ylim(85, 105)
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(loc='lower left', framealpha=0.95)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '70_cross_agent_f1_score_comparison.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 71. Cross-Agent MAE Comparison
# ------------------------------------------------------------------------------
def plot_71():
    reg_tasks = [
        'Solar Forecast\n(Watts)',
        'Load Forecast\n(Watts)',
        'Battery SoH\n(%)',
        'Battery ESR\n(mΩ)',
        'Energy P_batt\n(kW)',
        'Energy P_grid\n(kW)'
    ]
    mae_vals = [14.15, 14.93, 1.30, 0.91, 0.082, 0.078]
    colors_reg = ['#D97706', '#4F46E5', '#059669', '#059669', '#0284C7', '#0284C7']
    
    fig, ax = plt.subplots(figsize=(9.5, 5))
    x = np.arange(len(reg_tasks))
    bars = ax.bar(x, mae_vals, width=0.5, color=colors_reg, edgecolor='#1E293B')
    
    for i, bar in enumerate(bars):
        h = bar.get_height()
        unit = ['W', 'W', '%', 'mΩ', 'kW', 'kW'][i]
        ax.annotate(f'{h:.3f} {unit}' if h < 1 else f'{h:.2f} {unit}',
                    (bar.get_x() + bar.get_width()/2, h), xytext=(0, 4), textcoords='offset points', ha='center', fontweight='bold', fontsize=8.5)
        
    ax.set_title('71 — Cross-Agent Mean Absolute Error (MAE) Comparison (Annotated in Native Units)')
    ax.set_xticks(x); ax.set_xticklabels(reg_tasks, fontsize=9, fontweight='bold')
    ax.set_ylabel('MAE Magnitude (Native Engineering Units)')
    ax.grid(True, linestyle='--', alpha=0.3)
    
    note = "Note: Engineering units differ across physical domains (W, %, mΩ, kW) as designated per ML task."
    ax.text(0.02, 0.88, note, transform=ax.transAxes, fontsize=8, family='monospace',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#F8FAFC', edgecolor='#CBD5E1'))
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '71_cross_agent_mae_comparison.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 72. Cross-Agent RMSE Comparison
# ------------------------------------------------------------------------------
def plot_72():
    reg_tasks = [
        'Solar Forecast\n(Watts)',
        'Load Forecast\n(Watts)',
        'Battery SoH\n(%)',
        'Battery ESR\n(mΩ)',
        'Energy Power\n(kW)'
    ]
    rmse_vals = [28.75, 23.80, 1.37, 3.20, 0.105]
    colors_reg = ['#D97706', '#4F46E5', '#059669', '#059669', '#0284C7']
    
    fig, ax = plt.subplots(figsize=(9, 5))
    x = np.arange(len(reg_tasks))
    bars = ax.bar(x, rmse_vals, width=0.5, color=colors_reg, edgecolor='#1E293B')
    
    for i, bar in enumerate(bars):
        h = bar.get_height()
        unit = ['W', 'W', '%', 'mΩ', 'kW'][i]
        ax.annotate(f'{h:.3f} {unit}' if h < 1 else f'{h:.2f} {unit}',
                    (bar.get_x() + bar.get_width()/2, h), xytext=(0, 4), textcoords='offset points', ha='center', fontweight='bold', fontsize=8.5)
        
    ax.set_title('72 — Cross-Agent Root Mean Squared Error (RMSE) Comparison')
    ax.set_xticks(x); ax.set_xticklabels(reg_tasks, fontsize=9, fontweight='bold')
    ax.set_ylabel('RMSE Magnitude (Native Engineering Units)')
    ax.grid(True, linestyle='--', alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '72_cross_agent_rmse_comparison.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 73. Cross-Agent R² Comparison
# ------------------------------------------------------------------------------
def plot_73():
    tasks = [
        'Solar Forecast\n(Global R²)',
        'Load Forecast\n(Total R²)',
        'Battery Health\n(Global SoH R²)',
        'Energy P_batt\n(Setpoint R²)',
        'Energy P_grid\n(Exchange R²)'
    ]
    r2_vals = [0.958, 0.9522, 0.988, 0.9934, 0.9882]
    
    fig, ax = plt.subplots(figsize=(9, 5))
    x = np.arange(len(tasks))
    bars = ax.bar(x, r2_vals, width=0.5, color=['#D97706', '#4F46E5', '#059669', '#0284C7', '#0284C7'], edgecolor='#1E293B')
    ax.axhline(0.90, color='#DC2626', linestyle='--', linewidth=1.5, label='High-Fidelity Threshold ($R^2 > 0.90$)')
    
    for bar in bars:
        h = bar.get_height()
        ax.annotate(f'{h:.4f}', (bar.get_x() + bar.get_width()/2, h), xytext=(0, 4), textcoords='offset points', ha='center', fontweight='bold', fontsize=8.5)
        
    ax.set_title('73 — Cross-Agent Coefficient of Determination ($R^2$) Goodness of Fit Comparison')
    ax.set_xticks(x); ax.set_xticklabels(tasks, fontsize=9, fontweight='bold')
    ax.set_ylabel('Variance Explained ($R^2$)')
    ax.set_ylim(0.85, 1.02)
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(loc='lower left', framealpha=0.95)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '73_cross_agent_r2_comparison.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 74. Cross-Agent Mean Inference Latency
# ------------------------------------------------------------------------------
def plot_74():
    mean_lat = [3.12, 1.26, 1.366, 0.765, 0.548]
    
    fig, ax = plt.subplots(figsize=(9, 5))
    x = np.arange(len(SHORT_AGENTS))
    bars = ax.bar(x, mean_lat, width=0.5, color=COLORS, edgecolor='#1E293B')
    ax.axhline(10.0, color='#DC2626', linestyle='--', linewidth=1.5, label='Real-Time 100 Hz Safety Budget (< 10.0 ms)')
    
    for bar in bars:
        h = bar.get_height()
        ax.annotate(f'{h:.3f} ms' if h < 1 else f'{h:.2f} ms',
                    (bar.get_x() + bar.get_width()/2, h), xytext=(0, 4), textcoords='offset points', ha='center', fontweight='bold', fontsize=9.5)
        
    ax.set_title('74 — Cross-Agent Mean Inference Latency (Local CPU Inference Profile)')
    ax.set_xticks(x); ax.set_xticklabels(AGENTS, fontsize=8.5, fontweight='bold')
    ax.set_ylabel('Mean Execution Time (ms)')
    ax.set_ylim(0, 12)
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(loc='upper right', framealpha=0.95)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '74_cross_agent_mean_inference_latency.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 75. Cross-Agent P50/P95/P99 Latency Comparison
# ------------------------------------------------------------------------------
def plot_75():
    p50 = [2.85, 1.18, 0.971, 0.725, 0.512]
    p95 = [5.80, 1.62, 4.986, 0.877, 0.759]
    p99 = [7.44, 1.94, 6.828, 2.883, 2.801]
    
    fig, ax = plt.subplots(figsize=(10, 5.2))
    x = np.arange(len(SHORT_AGENTS))
    w = 0.26
    
    b1 = ax.bar(x - w, p50, w, label='P50 (Median Latency)', color='#38BDF8', edgecolor='#0369A1')
    b2 = ax.bar(x, p95, w, label='P95 Tail Latency', color='#818CF8', edgecolor='#3730A3')
    b3 = ax.bar(x + w, p99, w, label='P99 Maximum Tail Latency', color='#DC2626', edgecolor='#7F1D1D')
    ax.axhline(10.0, color='#991B1B', linestyle='--', linewidth=1.5, label='Safety Deadline Budget (< 10.0 ms)')
    
    for bar in b3:
        h = bar.get_height()
        ax.annotate(f'{h:.2f}ms', (bar.get_x() + bar.get_width()/2, h), xytext=(0, 3), textcoords='offset points', ha='center', fontweight='bold', fontsize=8, color='#991B1B')
        
    ax.set_title('75 — Cross-Agent P50 / P95 / P99 Latency Distribution Comparison')
    ax.set_xticks(x); ax.set_xticklabels(AGENTS, fontsize=8.5, fontweight='bold')
    ax.set_ylabel('Inference Execution Time (ms)')
    ax.set_ylim(0, 12)
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(loc='upper right', framealpha=0.95)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '75_cross_agent_p50_p95_p99_latency_comparison.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 76. Cross-Agent Throughput Comparison
# ------------------------------------------------------------------------------
def plot_76():
    tput = [320, 794, 732, 1306, 1824]
    
    fig, ax = plt.subplots(figsize=(9, 5))
    x = np.arange(len(SHORT_AGENTS))
    bars = ax.bar(x, tput, width=0.5, color=COLORS, edgecolor='#1E293B')
    
    for bar in bars:
        h = bar.get_height()
        ax.annotate(f'{h:,} /s', (bar.get_x() + bar.get_width()/2, h), xytext=(0, 4), textcoords='offset points', ha='center', fontweight='bold', fontsize=9)
        
    ax.set_title('76 — Cross-Agent Single-Core CPU Throughput Comparison (ASUS Vivobook CPU)')
    ax.set_xticks(x); ax.set_xticklabels(AGENTS, fontsize=8.5, fontweight='bold')
    ax.set_ylabel('Inference / Decision Throughput (Operations / Second)')
    ax.set_ylim(0, 2200)
    ax.grid(True, linestyle='--', alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '76_cross_agent_throughput_comparison.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 77. Cross-Agent CPU Utilization Comparison
# ------------------------------------------------------------------------------
def plot_77():
    # Percentage CPU core allocation under 1 Hz continuous invocation loop
    cpu_pct = [3.12, 1.26, 1.37, 0.77, 0.55] # Corresponds to duty cycle per 1000ms loop
    
    fig, ax = plt.subplots(figsize=(9, 5))
    x = np.arange(len(SHORT_AGENTS))
    bars = ax.bar(x, cpu_pct, width=0.5, color=COLORS, edgecolor='#1E293B')
    ax.axhline(10.0, color='#DC2626', linestyle='--', linewidth=1.5, label='Per-Agent CPU Budget Limit (< 10.0%)')
    
    for bar in bars:
        h = bar.get_height()
        ax.annotate(f'{h:.2f}%', (bar.get_x() + bar.get_width()/2, h), xytext=(0, 4), textcoords='offset points', ha='center', fontweight='bold', fontsize=9.5)
        
    ax.set_title('77 — Cross-Agent Continuous Duty CPU Core Utilization (1 Hz Loop on Ryzen 7 5825U)')
    ax.set_xticks(x); ax.set_xticklabels(AGENTS, fontsize=8.5, fontweight='bold')
    ax.set_ylabel('Single-Core Execution Duty Cycle (%)')
    ax.set_ylim(0, 12)
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(loc='upper right', framealpha=0.95)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '77_cross_agent_cpu_utilization_comparison.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 78. Cross-Agent Memory Utilization Comparison
# ------------------------------------------------------------------------------
def plot_78():
    ram_mb = [32.0, 12.0, 28.0, 16.0, 42.0]
    disk_kb = [225.0, 237.0, 139.0, 324.5, 326.4]
    
    fig, ax1 = plt.subplots(figsize=(9.5, 5))
    ax2 = ax1.twinx()
    
    x = np.arange(len(SHORT_AGENTS))
    w = 0.35
    
    b1 = ax1.bar(x - w/2, ram_mb, w, label='Active Runtime RAM (MB)', color='#7C3AED', edgecolor='#4C1D95')
    b2 = ax2.bar(x + w/2, disk_kb, w, label='Model Checkpoint Size (KB)', color='#06B6D4', edgecolor='#0891B2')
    
    for bar in b1:
        h = bar.get_height()
        ax1.annotate(f'{h:.0f} MB', (bar.get_x() + bar.get_width()/2, h), xytext=(0, 3), textcoords='offset points', ha='center', fontweight='bold', fontsize=8.5, color='#4C1D95')
    for bar in b2:
        h = bar.get_height()
        ax2.annotate(f'{h:.0f} KB', (bar.get_x() + bar.get_width()/2, h), xytext=(0, 3), textcoords='offset points', ha='center', fontweight='bold', fontsize=8.5, color='#0891B2')
        
    ax1.set_title('78 — Cross-Agent Memory Utilization: Active Runtime RAM vs Model Checkpoint Size')
    ax1.set_xticks(x); ax1.set_xticklabels(AGENTS, fontsize=8.5, fontweight='bold')
    ax1.set_ylabel('Active RAM Consumption (MB)', color='#7C3AED')
    ax2.set_ylabel('Model File Size (KB)', color='#0891B2')
    ax1.set_ylim(0, 60); ax2.set_ylim(0, 450)
    ax1.grid(True, linestyle='--', alpha=0.3)
    
    # Combined legend
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', framealpha=0.95)
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '78_cross_agent_memory_utilization_comparison.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 79. Cross-Agent Deadline Compliance
# ------------------------------------------------------------------------------
def plot_79():
    compliance = [100.0, 100.0, 100.0, 100.0, 100.0]
    
    fig, ax = plt.subplots(figsize=(9, 4.8))
    x = np.arange(len(SHORT_AGENTS))
    bars = ax.bar(x, compliance, width=0.5, color='#059669', edgecolor='#064E3B')
    
    for bar in bars:
        h = bar.get_height()
        ax.annotate(f'{h:.2f}%\n(0 Misses / 1,000)', (bar.get_x() + bar.get_width()/2, h - 8), ha='center', fontweight='bold', fontsize=9, color='white')
        
    ax.set_title('79 — Cross-Agent Real-Time Deadline Compliance Rate (1,000 Consecutive Invocations)')
    ax.set_xticks(x); ax.set_xticklabels(AGENTS, fontsize=8.5, fontweight='bold')
    ax.set_ylabel('Safety Deadline Compliance (%)')
    ax.set_ylim(80, 105)
    ax.grid(True, linestyle='--', alpha=0.3)
    
    callout = "Real-Time Invariant Guaranteed: All 5 AI models execute strictly within their < 10.0 ms / 20.0 ms bounds."
    ax.text(0.08, 0.15, callout, transform=ax.transAxes,
            bbox=dict(boxstyle='round,pad=0.4', facecolor='#ECFDF5', edgecolor='#10B981'), fontsize=8.5, fontweight='bold', color='#065F46')
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '79_cross_agent_deadline_compliance.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 80. Cross-Agent Real-Time Performance Benchmark
# ------------------------------------------------------------------------------
def plot_80():
    # Multi-panel comprehensive real-time benchmark
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2))
    
    # Panel A: Latency & Budget Headroom
    x = np.arange(len(SHORT_AGENTS))
    p99_lat = [7.44, 1.94, 6.828, 2.883, 2.801]
    budgets = [20.0, 10.0, 10.0, 10.0, 10.0]
    headroom = [b - p for b, p in zip(budgets, p99_lat)]
    
    w = 0.4
    ax1.bar(x, p99_lat, w, label='P99 Worst-Case Latency (ms)', color='#E11D48', edgecolor='#881337')
    ax1.bar(x, headroom, w, bottom=p99_lat, label='Safety Margin Headroom (ms)', color='#A7F3D0', edgecolor='#059669', alpha=0.8)
    
    for i in range(len(SHORT_AGENTS)):
        ax1.annotate(f'P99: {p99_lat[i]:.2f}ms\nCap: {budgets[i]:.0f}ms', (x[i], budgets[i]), xytext=(0, 4), textcoords='offset points', ha='center', fontsize=8, fontweight='bold')
        
    ax1.set_title('(A) P99 Worst-Case Latency vs Real-Time Deadline Budget')
    ax1.set_xticks(x); ax1.set_xticklabels(SHORT_AGENTS, fontweight='bold')
    ax1.set_ylabel('Time Budget Allocation (ms)')
    ax1.set_ylim(0, 26)
    ax1.grid(True, linestyle='--', alpha=0.3)
    ax1.legend(loc='upper left', framealpha=0.95)
    
    # Panel B: Throughput Capacity vs Memory Footprint
    tput = [320, 794, 732, 1306, 1824]
    ram = [32, 12, 28, 16, 42]
    
    scatter = ax2.scatter(tput, ram, c=COLORS, s=[t/2 for t in tput], alpha=0.85, edgecolors='#1E293B', linewidth=1.5)
    for i, txt in enumerate(SHORT_AGENTS):
        ax2.annotate(f'{txt}\n({tput[i]} op/s, {ram[i]}MB)', (tput[i], ram[i]), xytext=(10, 5), textcoords='offset points', fontweight='bold', fontsize=9)
        
    ax2.set_title('(B) Computational Efficiency: Throughput vs RAM Consumption')
    ax2.set_xlabel('Single-Core CPU Throughput (Ops / Second)')
    ax2.set_ylabel('Active Runtime RAM (MB)')
    ax2.set_xlim(200, 2200); ax2.set_ylim(0, 55)
    ax2.grid(True, linestyle='--', alpha=0.3)
    
    plt.suptitle('80 — GridFlowX Cross-Agent Real-Time Performance & Execution Benchmark', y=0.98)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '80_cross_agent_real_time_performance_benchmark.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 81. GridFlowX End-to-End AI Pipeline Latency
# ------------------------------------------------------------------------------
def plot_81():
    stages = [
        '1. Telemetry Ingestion\n& Normalization',
        '2. Solar Forecast\n(PyTorch LSTM)',
        '3. Load Forecast\n(Residual LSTM)',
        '4. Battery Health\n(Multi-Task LSTM)',
        '5. Fault Detection\n(Deep Classifier)',
        '6. Energy Decision\n(Policy Net)',
        '7. Failsafe Envelope\n& ESP32 ACK'
    ]
    stage_lat = [0.25, 3.12, 1.26, 1.366, 0.765, 0.548, 0.15]
    cum_lat = np.cumsum(stage_lat)
    
    fig, ax = plt.subplots(figsize=(11, 5.5))
    x = np.arange(len(stages))
    
    # Waterfall / stacked bar
    bars = ax.bar(x, stage_lat, bottom=[c - s for c, s in zip(cum_lat, stage_lat)], width=0.55,
                  color=['#94A3B8', '#D97706', '#4F46E5', '#059669', '#E11D48', '#0284C7', '#10B981'],
                  edgecolor='#1E293B')
    
    # Cumulative trajectory line
    ax.plot(x, cum_lat, color='#1E293B', marker='o', linewidth=2.2, markersize=7, label='Cumulative Pipeline Latency (ms)')
    
    ax.axhline(100.0, color='#DC2626', linestyle='--', linewidth=1.5, label='1 Hz Microgrid Control Loop Budget (100.0 ms)')
    
    for i in range(len(stages)):
        ax.annotate(f'+{stage_lat[i]:.2f}ms\n(Σ {cum_lat[i]:.2f}ms)', (x[i], cum_lat[i]), xytext=(0, 6), textcoords='offset points', ha='center', fontsize=8, fontweight='bold')
        
    ax.set_title('81 — GridFlowX End-to-End AI Pipeline Latency Breakdown (Total Loop: 7.46 ms)')
    ax.set_xticks(x); ax.set_xticklabels(stages, fontsize=8.5, fontweight='bold')
    ax.set_ylabel('Execution Time (ms)')
    ax.set_ylim(0, 15)
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(loc='upper left', framealpha=0.95)
    
    callout = f"Total End-to-End AI Decision Cycle: {cum_lat[-1]:.2f} ms\nBudget Headroom: 92.54% Available for ESP32 UART/WSS I/O"
    ax.text(0.55, 0.25, callout, transform=ax.transAxes,
            bbox=dict(boxstyle='round,pad=0.4', facecolor='#ECFDF5', edgecolor='#10B981'), fontsize=9, family='monospace', fontweight='bold', color='#065F46')
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '81_gridflowx_end_to_end_ai_pipeline_latency.png'), dpi=300)
    plt.close()

# ------------------------------------------------------------------------------
# 82. GridFlowX AI Agent Performance Dashboard
# ------------------------------------------------------------------------------
def plot_82():
    fig = plt.figure(figsize=(14, 9.5))
    gs = fig.add_gridspec(3, 3, hspace=0.4, wspace=0.32)
    
    # 1. Solar Summary
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.bar(['t+15m', 't+30m', 't+45m', 't+60m'], [14.15, 18.08, 18.96, 19.81], color='#D97706', edgecolor='#78350F')
    ax1.set_title('(1) Solar Agent (MAE, W)', fontsize=10.5, fontweight='bold')
    ax1.set_ylim(0, 25); ax1.grid(True, linestyle='--', alpha=0.3)
    ax1.text(0.05, 0.85, 'Global $R^2$: 0.958\nLatency: 3.12 ms', transform=ax1.transAxes, fontsize=8, family='monospace')
    
    # 2. Load Summary
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.bar(['t+15m', 't+30m', 't+45m', 't+60m'], [14.93, 15.82, 16.45, 17.29], color='#4F46E5', edgecolor='#312E81')
    ax2.set_title('(2) Load Agent (MAE, W)', fontsize=10.5, fontweight='bold')
    ax2.set_ylim(0, 25); ax2.grid(True, linestyle='--', alpha=0.3)
    ax2.text(0.05, 0.85, '1-WAPE: 98.00%\nLatency: 1.26 ms', transform=ax2.transAxes, fontsize=8, family='monospace')
    
    # 3. Battery Summary
    ax3 = fig.add_subplot(gs[0, 2])
    ax3.bar(['SoH MAE (%)', 'ESR (mΩ)', 'RUL (Cyc)'], [1.30, 0.91, 3.38], color='#059669', edgecolor='#064E3B')
    ax3.set_title('(3) Battery Agent Errors', fontsize=10.5, fontweight='bold')
    ax3.set_ylim(0, 5); ax3.grid(True, linestyle='--', alpha=0.3)
    ax3.text(0.05, 0.85, 'SoH RMSE: 1.37%\nLatency: 1.37 ms', transform=ax3.transAxes, fontsize=8, family='monospace')
    
    # 4. Fault Precision/Recall/F1
    ax4 = fig.add_subplot(gs[1, 0])
    ax4.bar(['Prec', 'Rec', 'F1', 'Acc'], [97.53, 99.89, 98.59, 99.31], color='#E11D48', edgecolor='#881337')
    ax4.set_title('(4) Fault Agent Scores (%)', fontsize=10.5, fontweight='bold')
    ax4.set_ylim(90, 102); ax4.grid(True, linestyle='--', alpha=0.3)
    ax4.text(0.05, 0.15, 'ROC-AUC: 1.000\nLatency: 0.77 ms', transform=ax4.transAxes, fontsize=8, family='monospace')
    
    # 5. Energy Mode Scores
    ax5 = fig.add_subplot(gs[1, 1])
    ax5.bar(['Prec', 'Rec', 'F1', 'Acc'], [96.40, 99.63, 97.86, 99.44], color='#0284C7', edgecolor='#0369A1')
    ax5.set_title('(5) Energy Mode Scores (%)', fontsize=10.5, fontweight='bold')
    ax5.set_ylim(90, 102); ax5.grid(True, linestyle='--', alpha=0.3)
    ax5.text(0.05, 0.15, 'P_batt MAE: 0.08kW\nLatency: 0.55 ms', transform=ax5.transAxes, fontsize=8, family='monospace')
    
    # 6. Latency Percentiles
    ax6 = fig.add_subplot(gs[1, 2])
    x_s = np.arange(5)
    ax6.bar(x_s-0.2, [2.85, 1.18, 0.97, 0.73, 0.51], 0.4, label='P50', color='#38BDF8')
    ax6.bar(x_s+0.2, [7.44, 1.94, 6.83, 2.88, 2.80], 0.4, label='P99', color='#DC2626')
    ax6.set_title('(6) P50 vs P99 Latency (ms)', fontsize=10.5, fontweight='bold')
    ax6.set_xticks(x_s); ax6.set_xticklabels(['Sol', 'Load', 'Bat', 'Flt', 'Enr'], fontsize=8)
    ax6.set_ylim(0, 10); ax6.grid(True, linestyle='--', alpha=0.3); ax6.legend(fontsize=7.5)
    
    # 7. Throughput
    ax7 = fig.add_subplot(gs[2, 0])
    ax7.bar(['Sol', 'Load', 'Bat', 'Flt', 'Enr'], [320, 794, 732, 1306, 1824], color=COLORS, edgecolor='#1E293B')
    ax7.set_title('(7) Single-Core Tput (Ops/s)', fontsize=10.5, fontweight='bold')
    ax7.set_ylim(0, 2200); ax7.grid(True, linestyle='--', alpha=0.3)
    
    # 8. Memory Footprint
    ax8 = fig.add_subplot(gs[2, 1])
    ax8.bar(['Sol', 'Load', 'Bat', 'Flt', 'Enr'], [32, 12, 28, 16, 42], color='#7C3AED', edgecolor='#4C1D95')
    ax8.set_title('(8) Active Runtime RAM (MB)', fontsize=10.5, fontweight='bold')
    ax8.set_ylim(0, 50); ax8.grid(True, linestyle='--', alpha=0.3)
    
    # 9. Total System Allocation
    ax9 = fig.add_subplot(gs[2, 2])
    sys_shares = [3.20, 0.95, 0.32, 0.42, 0.28, 0.28, 1.94, 7.60]
    sys_labels = ['OS', 'Browser', 'Postgres', 'Next.js', 'FastAPI', 'AI Core', 'LLM (3B)', 'Free Buffer']
    ax9.pie(sys_shares, labels=sys_labels, autopct='%1.0f%%', startangle=140,
            colors=['#94A3B8', '#CBD5E1', '#60A5FA', '#818CF8', '#A78BFA', '#34D399', '#F472B6', '#10B981'],
            textprops={'fontsize': 7.5})
    ax9.set_title('(9) Host 16GB Memory Budget', fontsize=10.5, fontweight='bold')
    
    plt.suptitle('82 — GridFlowX Agentic AI Platform: Master Performance & Verification Executive Dashboard', y=0.99, fontsize=13, fontweight='bold')
    plt.savefig(os.path.join(OUT_DIR, '82_gridflowx_ai_agent_performance_dashboard.png'), dpi=300, bbox_inches='tight')
    plt.close()

if __name__ == '__main__':
    print("Generating Cross-Agent Benchmark Plots 67 to 82...")
    plot_67(); plot_68(); plot_69(); plot_70(); plot_71(); plot_72()
    plot_73(); plot_74(); plot_75(); plot_76(); plot_77(); plot_78()
    plot_79(); plot_80(); plot_81(); plot_82()
    print("Cross-Agent Benchmark plots 67 to 82 generated successfully!")
