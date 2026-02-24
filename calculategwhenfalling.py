import csv
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter

# -------------------------------
# Parameters
# -------------------------------
file_name = "trials\cleaned\cleaned_trial4.csv"
px_to_cm = 0.0967
theta = 3.6  # degrees
savgol_window = 5
savgol_poly = 2
num_falls_to_use = 3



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
y_smooth = savgol_filter(y, savgol_window, savgol_poly)

# -------------------------------
# Compute Velocity (for fall detection only)
# -------------------------------
vel = np.gradient(y_smooth, t)

falling_mask = vel < 0

# -------------------------------
# Detect Separate Falling Segments
# -------------------------------
fall_segments = []
start = None

for i in range(len(falling_mask)):
    if falling_mask[i] and start is None:
        start = i
    elif not falling_mask[i] and start is not None:
        fall_segments.append((start, i))
        start = None

if start is not None:
    fall_segments.append((start, len(falling_mask)))

# -------------------------------
# Quadratic Fit on First 3 Falls
# -------------------------------
theta_rad = np.deg2rad(theta)

g_values = []
g_uncertainties = []

for i, (start, end) in enumerate(fall_segments[:num_falls_to_use]):

    t_segment = t[start:end]
    y_segment = y_smooth[start:end]

    # Shift time to improve numerical stability
    t0 = t_segment[0]
    t_segment = t_segment - t0

    # Quadratic fit
    coeffs, cov = np.polyfit(t_segment, y_segment, 2, cov=True)
    A = coeffs[0]

    # Acceleration
    a = 2 * A
    a_uncertainty = 2 * np.sqrt(cov[0][0])

    # g calculation
    g = a / np.sin(theta_rad)
    g_unc = a_uncertainty / np.sin(theta_rad)

    g_values.append(g)
    g_uncertainties.append(g_unc)

# g in m/s²
g0 = 9.81
a_expected = -g0 * np.sin(theta_rad)  # negative down
v_expected = np.zeros_like(t)
v_prev = 0
t_prev = t[0]

from scipy.signal import argrelextrema

# Find local minima (bounces)
min_indices = argrelextrema(y_smooth, np.less)[0]

# Include last point to finish the array
impact_indices = np.append(min_indices, len(t)-1)

r =.8  # loses 10% energy each bounce

for idx in impact_indices:
    i_start = np.searchsorted(t, t_prev)
    i_end = idx + 1
    t_segment = t[i_start:i_end]
    
    # Linear acceleration for this segment
    v_expected[i_start:i_end] = v_prev + a_expected * (t_segment - t_prev)
    
    # Bounce: reverse velocity and reduce magnitude
    v_prev = -r * v_expected[i_end-1]  # <-- restitution applied here
    t_prev = t[i_end-1]



# -------------------------------
# Final Statistics
# -------------------------------
g_values = np.array(g_values)

g_mean = np.mean(g_values)
g_std = np.std(g_values, ddof=1)
g_stderr = g_std / np.sqrt(len(g_values))

# -------------------------------
# Compare to True g
# -------------------------------
g_true = 9.81  # m/s²

g_exp_m_s2 = g_values / 100  # convert cm/s² → m/s²

abs_errors = np.abs(g_exp_m_s2 - g_true)
percent_errors = abs_errors / g_true * 100
rmse = np.sqrt(np.mean((g_exp_m_s2 - g_true)**2))

print("\nComparison to True g (9.81 m/s²):")
for i, e in enumerate(abs_errors):
    print(f"Fall {i+1}: Absolute Error = {e:.4f} m/s², Percent Error = {percent_errors[i]:.2f} %")

print(f"\nMean Absolute Error = {np.mean(abs_errors):.4f} m/s²")
print(f"Mean Percent Error = {np.mean(percent_errors):.2f} %")
print(f"RMSE = {rmse:.4f} m/s²")


# -------------------------------
# Print Results
# -------------------------------

print("Quadratic Fit Method (First 3 Falls)\n")

for i, g in enumerate(g_values):
    g_m_s2 = abs(g) / 100  # convert cm/s² → m/s² and make positive
    print(f"Fall {i+1}: g = {g_m_s2:.4f} m/s²")

print("\nFinal Result:")
g_mean_m_s2 = abs(g_mean) / 100
g_std_m_s2 = g_std / 100  # std deviation stays positive anyway
g_stderr_m_s2 = g_stderr / 100

print(f"Mean g = {g_mean_m_s2:.4f} m/s²")
print(f"Std Dev = {g_std_m_s2:.4f} m/s²")
print(f"Standard Error = {g_stderr_m_s2:.4f} m/s²")




# -------------------------------
# Plot All Falling Segments (Position)
# -------------------------------
plt.figure()
plt.plot(t, y, alpha=0.3, label="Original Position")
plt.plot(t, y_smooth, label="Smoothed Position")

for i, (start, end) in enumerate(fall_segments):
    color = "red" if i < num_falls_to_use else "orange"
    plt.scatter(t[start:end], y_smooth[start:end], s=10, color=color)

plt.xlabel("Time (s)")
plt.ylabel("Position (cm)")
plt.title("All Falling Portions (First 3 Used for g)")
plt.legend()
plt.show()

# -------------------------------
# Plot Velocity
# -------------------------------
plt.figure()
plt.plot(t, vel, label="Velocity (y-direction)")

for i, (start, end) in enumerate(fall_segments):
    color = "red" if i < num_falls_to_use else "orange"
    plt.plot(t[start:end], vel[start:end], color=color)

plt.axhline(0, color="black", linestyle="--", alpha=0.5)
plt.xlabel("Time (s)")
plt.ylabel("Velocity (cm/s)")
plt.title("Velocity vs Time (Falling Portions Highlighted)")
plt.legend()
plt.show()

# -------------------------------
# Plot Convergence of g (First Fall)
# -------------------------------
if len(fall_segments) > 0:
    start, end = fall_segments[0]
    t_segment_full = t[start:end]
    y_segment_full = y_smooth[start:end]

    g_running = []
    t_running = []

    for k in range(5, len(t_segment_full)):  # minimum points for quadratic fit
        t_sub = t_segment_full[:k]
        y_sub = y_segment_full[:k]
        t0 = t_sub[0]
        t_sub = t_sub - t0

        coeffs = np.polyfit(t_sub, y_sub, 2)
        A = coeffs[0]
        a = 2 * A
        g_val = abs(a / np.sin(theta_rad)) / 100  # m/s², positive
        g_running.append(g_val)
        t_running.append(t_segment_full[k])

    plt.figure()
    plt.plot(t_running, g_running, label="Running g Estimate")
    plt.axhline(g_mean_m_s2, linestyle='--', color='black', label="Mean g (First 3 Falls)")
    plt.xlabel("Time (s)")
    plt.ylabel("Estimated g (m/s²)")
    plt.title("Convergence of g Over Time (First Fall)")
    plt.legend()
    plt.show()



plt.figure()
plt.plot(t, vel / 100, label="Measured Velocity (m/s)")  # convert from cm/s to m/s
plt.plot(t, v_expected, linestyle="--", color="black", label="Expected Velocity with Bounces")
plt.axhline(0, color="grey", linestyle="--", alpha=0.5)
plt.xlabel("Time (s)")
plt.ylabel("Velocity (m/s)")
plt.title("Measured vs Expected Velocity (With Bounces)")
plt.legend()
plt.show()

# Compute measured acceleration (optional, using Savitzky–Golay)
dt = np.mean(np.diff(t))
acc = savgol_filter(y, window_length=savgol_window, polyorder=savgol_poly, deriv=2, delta=dt) / 100  # m/s²

plt.figure()
plt.plot(t, acc, label="Measured Acceleration")
plt.axhline(a_expected, color="black", linestyle="--", label="Expected Acceleration")
plt.xlabel("Time (s)")
plt.ylabel("Acceleration (m/s²)")
plt.title("Measured vs Expected Acceleration")
plt.legend()
plt.show()
