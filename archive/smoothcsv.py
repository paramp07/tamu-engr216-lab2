import csv
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter

# -------------------------------
# Parameters
# -------------------------------
file_name = "lab2.csv"
px_to_cm = 0.0967
theta = 3.6  # degrees
savgol_window = 5  # must be odd
savgol_poly = 2

# -------------------------------
# Load Data
# -------------------------------
def load_data(file_name, px_to_cm):
    x, y, t = [], [], []
    with open(file_name, "r") as file:
        reader = csv.reader(file)
        next(reader)  # skip header
        for row in reader:
            x.append(float(row[3]) * px_to_cm)
            y.append(float(row[4]) * px_to_cm)
            t.append(float(row[1]) / 1000)  # ms -> s
    return np.array(x), np.array(y), np.array(t)

x, y, t = load_data(file_name, px_to_cm)

# -------------------------------
# Smooth Position
# -------------------------------
y_smooth = savgol_filter(y, window_length=savgol_window, polyorder=savgol_poly)

# -------------------------------
# Compute Velocity & Acceleration
# -------------------------------
vel_y = np.diff(y_smooth) / np.diff(t)
t_mid = (t[:-1] + t[1:]) / 2

acc_y = np.diff(vel_y) / np.diff(t_mid)
t_mid_mid = (t_mid[:-1] + t_mid[1:]) / 2

# -------------------------------
# Compute Statistics
# -------------------------------
avg_acc_y = np.mean(acc_y)
std_acc_y = np.std(acc_y, ddof=1)
stderr_acc_y = std_acc_y / np.sqrt(len(acc_y))

# -------------------------------
# Linear Fit for Acceleration (optional, more robust)
# -------------------------------
coeffs, cov = np.polyfit(t_mid, vel_y, 1, cov=True)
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
print("Smoothed Acceleration Stats:")
print(f"Average acceleration (cm/s²): {avg_acc_y:.4f}")
print(f"Std acceleration: {std_acc_y:.4f}")
print(f"Standard error: {stderr_acc_y:.4f}\n")

print("Linear Fit Acceleration:")
print(f"a_fit = {a_fit:.6f} ± {a_uncertainty:.6f} cm/s²\n")

print("Calculated g:")
print(f"g = {g_value:.4f} ± {g_uncertainty:.4f} cm/s²")

# -------------------------------
# Optional Plots
# -------------------------------
plt.figure()
plt.plot(t, y, label="Original Y Position", alpha=0.5)
plt.plot(t, y_smooth, label="Smoothed Y Position", linewidth=2)
plt.xlabel("Time (s)")
plt.ylabel("Position (cm)")
plt.title("Y Position vs Time (Smoothed)")
plt.legend()
plt.show()

plt.figure()
plt.plot(t_mid_mid, acc_y, label="Smoothed Acceleration")
plt.axhline(np.mean(acc_y), linestyle="--", color="r", label="Mean Acceleration")
plt.xlabel("Time (s)")
plt.ylabel("Acceleration (cm/s²)")
plt.title("Acceleration vs Time (Smoothed)")
plt.legend()
plt.show()
