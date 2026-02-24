import csv
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter

# -------------------------------
# Parameters
# -------------------------------
file_name = "trials\cleaned\cleaned_trial2.csv"
px_to_cm = 0.0967
theta = 3.6  # degrees
savgol_window = 5  # must be odd
savgol_poly = 2
num_falls_to_use = 4

# -------------------------------
# Load Data
# -------------------------------
def load_data(file_name, px_to_cm):
    x, y, t = [], [], []
    with open(file_name, "r") as file:
        reader = csv.reader(file)
        next(reader)
        for row in reader:
            x.append(float(row[3]) * px_to_cm)
            y.append(float(row[4]) * px_to_cm)
            t.append(float(row[1]) / 1000)
    return np.array(x), np.array(y), np.array(t)

x, y, t = load_data(file_name, px_to_cm)

# -------------------------------
# Smooth Position
# -------------------------------
y_smooth = savgol_filter(y, window_length=savgol_window, polyorder=savgol_poly)

# -------------------------------
# Compute Velocity
# -------------------------------
vel_y = np.diff(y_smooth) / np.diff(t)
t_mid = (t[:-1] + t[1:]) / 2

# -------------------------------
# Detect Separate Falling Segments
# -------------------------------
falling_mask = vel_y < 0

fall_segments = []
start = None

for i in range(len(falling_mask)):
    if falling_mask[i] and start is None:
        start = i
    elif not falling_mask[i] and start is not None:
        fall_segments.append((start, i))
        start = None

# Handle case if last segment ends at final point
if start is not None:
    fall_segments.append((start, len(falling_mask)))

# -------------------------------
# Use Only First 3 Falls For Calculations
# -------------------------------
segments_to_use = fall_segments[:num_falls_to_use]

t_fall_used = []
vel_fall_used = []

for start, end in segments_to_use:
    t_fall_used.extend(t_mid[start:end])
    vel_fall_used.extend(vel_y[start:end])

t_fall_used = np.array(t_fall_used)
vel_fall_used = np.array(vel_fall_used)

# -------------------------------
# Compute Acceleration (only first 3 falls)
# -------------------------------
acc_y = np.diff(vel_fall_used) / np.diff(t_fall_used)

avg_acc = np.mean(acc_y)
std_acc = np.std(acc_y, ddof=1)
stderr_acc = std_acc / np.sqrt(len(acc_y))

# -------------------------------
# Linear Fit (first 3 falls only)
# -------------------------------
coeffs, cov = np.polyfit(t_fall_used, vel_fall_used, 1, cov=True)
a_fit = coeffs[0]
a_uncertainty = np.sqrt(cov[0][0])

# -------------------------------
# Calculate g
# -------------------------------
theta_rad = np.deg2rad(theta)
g_value = a_fit / np.sin(theta_rad)
g_uncertainty = a_uncertainty / np.sin(theta_rad)

# -------------------------------
# Print Results
# -------------------------------
print("Using First 3 Free Falls Only\n")

print("Acceleration Stats:")
print(f"Average acceleration: {avg_acc:.4f} cm/s²")
print(f"Std acceleration: {std_acc:.4f} cm/s²")
print(f"Standard error: {stderr_acc:.4f} cm/s²\n")

print("Linear Fit Acceleration:")
print(f"a_fit = {a_fit:.6f} ± {a_uncertainty:.6f} cm/s²\n")

print("Calculated g:")
print(f"g = {g_value:.4f} ± {g_uncertainty:.4f} cm/s²")

# -------------------------------
# Plot Position (All Falls Highlighted)
# -------------------------------
plt.figure()
plt.plot(t, y, label="Original Y", alpha=0.4)
plt.plot(t, y_smooth, label="Smoothed Y", linewidth=2)

# Plot ALL falling segments
for i, (start, end) in enumerate(fall_segments):
    color = "red" if i < num_falls_to_use else "orange"
    plt.scatter(t_mid[start:end], 
                y_smooth[start:end], 
                color=color, 
                s=10)

plt.xlabel("Time (s)")
plt.ylabel("Position (cm)")
plt.title("All Falling Portions (First 3 Used for Calculation)")
plt.legend()
plt.show()

# -------------------------------
# Plot Acceleration (Used Data Only)
# -------------------------------
plt.figure()
plt.plot(acc_y)
plt.axhline(avg_acc, linestyle="--")
plt.title("Acceleration (First 3 Falls Only)")
plt.xlabel("Index")
plt.ylabel("Acceleration (cm/s²)")
plt.show()
