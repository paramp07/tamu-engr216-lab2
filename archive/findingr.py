import csv
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter, argrelextrema
import glob

# -------------------------------
# Parameters
# -------------------------------
px_to_cm = 0.0967          # pixels → cm
savgol_window = 5          # smoothing window (must be odd)
savgol_poly = 2            # smoothing polynomial order
theta = 3.6                # incline angle in degrees
r_restitution = 0.9        # optional: energy loss at bounce (0 < r <= 1)

# List of CSV trial files (adjust path/glob as needed)
trial_files = glob.glob(r"trials\cleaned\*.csv")  # raw string for Windows paths

# -------------------------------
# Utility Functions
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

def compute_velocity(y_smooth, t):
    return np.gradient(y_smooth, t)

def expected_velocity(y_smooth, t, theta_rad, r=1.0):
    """Compute expected velocity with bounces and energy loss."""
    a_expected = -9.81 * np.sin(theta_rad)  # negative down
    v_expected = np.zeros_like(t)
    v_prev = 0
    t_prev = t[0]
    
    # Find local minima (bounces)
    min_indices = argrelextrema(y_smooth, np.less)[0]
    impact_indices = np.append(min_indices, len(t)-1)
    
    for idx in impact_indices:
        i_start = np.searchsorted(t, t_prev)
        i_end = idx + 1
        t_segment = t[i_start:i_end]
        v_expected[i_start:i_end] = v_prev + a_expected * (t_segment - t_prev)
        
        # Flip velocity and apply restitution
        v_prev = -r * v_expected[i_end-1]
        t_prev = t[i_end-1]
    
    return v_expected

# -------------------------------
# Plot each trial separately
# -------------------------------
theta_rad = np.deg2rad(theta)

for trial_idx, file_name in enumerate(trial_files):
    x, y, t = load_data(file_name, px_to_cm)
    y_smooth = savgol_filter(y, savgol_window, savgol_poly)
    vel_measured = compute_velocity(y_smooth, t) / 100.0  # convert cm/s → m/s
    
    vel_expected = expected_velocity(y_smooth, t, theta_rad, r=.82)
    
    # Plot
    plt.figure(figsize=(8,5))
    plt.plot(t, vel_measured, label="Measured Velocity", color="blue")
    plt.plot(t, vel_expected, linestyle="--", label="Expected Velocity", color="red")
    plt.axhline(0, color="grey", linestyle="--", alpha=0.5)
    plt.xlabel("Time (s)")
    plt.ylabel("Velocity (m/s)")
    plt.title(f"Trial {trial_idx+1}: Measured vs Expected Velocity")
    plt.legend()
    plt.grid(True)
    plt.show()
