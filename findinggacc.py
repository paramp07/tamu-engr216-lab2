import csv
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter
import glob
import os

# -------------------------------
# Parameters
# -------------------------------
trials_folder = r"trials\cleaned"
px_to_cm = 0.0967
theta = 3.6  # degrees
savgol_window = 5
savgol_poly = 2
g_true = 9.81  # m/s²
outlier_threshold = 20  # maximum g allowed (m/s²)
smooth_window = 7  # optional Savitzky–Golay window for smoothing

# -------------------------------
# Load Data
# -------------------------------
def load_data(file_name, px_to_cm):
    x, y, t = [], [], []
    with open(file_name, "r") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            x.append(float(row[3]) * px_to_cm)
            y.append(float(row[4]) * px_to_cm)
            t.append(float(row[1]) / 1000)
    return np.array(x), np.array(y), np.array(t)

# -------------------------------
# Process a single trial
# -------------------------------
def process_trial(file_name, px_to_cm, theta, savgol_window, savgol_poly, outlier_threshold, smooth_window):
    x, y, t = load_data(file_name, px_to_cm)

    # Smooth Position
    y_smooth = savgol_filter(y, savgol_window, savgol_poly)

    # Select first fall
    vel = np.gradient(y_smooth, t)
    fall_mask = vel < 0

    start = None
    end = None
    for i in range(len(fall_mask)):
        if fall_mask[i] and start is None:
            start = i
        elif not fall_mask[i] and start is not None:
            end = i
            break
    if end is None:
        end = len(fall_mask)

    t_fall = t[start:end]
    y_fall = y_smooth[start:end]

    # Compute running g (quadratic fit)
    theta_rad = np.deg2rad(theta)
    g_running = []
    t_running = []

    for k in range(5, len(t_fall)):
        t_sub = t_fall[:k] - t_fall[0]  # shift time
        y_sub = y_fall[:k]

        coeffs = np.polyfit(t_sub, y_sub, 2)
        a = 2 * coeffs[0]  # acceleration in cm/s²
        g_val = abs(a / np.sin(theta_rad)) / 100  # convert to m/s²
        g_running.append(g_val)
        t_running.append(t_fall[k])

    g_running = np.array(g_running)
    t_running = np.array(t_running)

    # Remove outliers
    g_clean = np.where(g_running > outlier_threshold, np.nan, g_running)

    # Optional: smooth the remaining curve
    if len(g_clean) >= smooth_window:
        g_clean = savgol_filter(np.nan_to_num(g_clean, nan=np.nanmean(g_clean)),
                                window_length=smooth_window, polyorder=2)

    # Align time to start at 0
    t_aligned = t_running - t_running[0]

    return t_aligned, g_clean

# -------------------------------
# Get all trial files
# -------------------------------
trial_files = sorted(glob.glob(os.path.join(trials_folder, "cleaned_trial*.csv")))

if not trial_files:
    print(f"No trial files found in {trials_folder}")
    exit()

print(f"Found {len(trial_files)} trial files:")
for f in trial_files:
    print(f"  - {os.path.basename(f)}")

# -------------------------------
# Process all trials
# -------------------------------
all_results = []
for file_name in trial_files:
    trial_name = os.path.basename(file_name).replace("cleaned_", "").replace(".csv", "")
    print(f"\nProcessing {trial_name}...")

    t_running, g_clean = process_trial(file_name, px_to_cm, theta, savgol_window,
                                       savgol_poly, outlier_threshold, smooth_window)

    all_results.append({
        'name': trial_name,
        'time': t_running,
        'g_values': g_clean
    })

    # Calculate statistics for this trial
    abs_errors = np.abs(g_clean - g_true)
    percent_errors = abs_errors / g_true * 100
    rmse = np.sqrt(np.mean(abs_errors**2))

    print(f"  Mean g = {np.mean(g_clean):.4f} m/s²")
    print(f"  Mean Absolute Error = {np.mean(abs_errors):.4f} m/s²")
    print(f"  Mean Percent Error = {np.mean(percent_errors):.2f} %")
    print(f"  RMSE = {rmse:.4f} m/s²")

# -------------------------------
# Plot all trials against expected g
# -------------------------------
plt.figure(figsize=(12, 6))

colors = ['blue', 'green', 'orange', 'purple', 'brown', 'pink', 'gray', 'olive']

for i, result in enumerate(all_results):
    color = colors[i % len(colors)]
    plt.plot(result['time'], result['g_values'],
             label=result['name'], color=color, alpha=0.7, linewidth=2)

plt.axhline(g_true, color="red", linestyle="--", linewidth=2.5, label="Expected g (9.81 m/s²)")
plt.xlabel("Time (s)", fontsize=12)
plt.ylabel("Estimated g (m/s²)", fontsize=12)
plt.title("All Trials: Experimental g vs Expected g", fontsize=14, fontweight='bold')
plt.legend(loc='best')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()
