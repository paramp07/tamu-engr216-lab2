import csv
import numpy as np
import matplotlib.pyplot as plt


# -------------------------------
# Utility Functions
# -------------------------------

def load_data(file_name, px_to_cm):
    x, y, t = [], [], []

    with open(file_name, "r") as file:
        reader = csv.reader(file)
        next(reader)  # Skip header

        for row in reader:
            x.append(float(row[3]) * px_to_cm)
            y.append(float(row[4]) * px_to_cm)
            t.append(float(row[1]) / 1000)  # ms → s

    return np.array(x), np.array(y), np.array(t)


def compute_velocity(position, time):
    v = np.diff(position) / np.diff(time)
    t_mid = (time[:-1] + time[1:]) / 2
    return v, t_mid


def compute_acceleration(velocity, time_mid):
    a = np.diff(velocity) / np.diff(time_mid)
    t_mid_mid = (time_mid[:-1] + time_mid[1:]) / 2
    return a, t_mid_mid


def compute_stats(data):
    mean = np.mean(data)
    std = np.std(data, ddof=1)          # Sample standard deviation
    stderr = std / np.sqrt(len(data))  # Standard error
    return mean, std, stderr


def calculate_g(acceleration, theta_deg, acc_uncertainty):
    theta_rad = np.deg2rad(theta_deg)
    g = acceleration / np.sin(theta_rad)
    g_uncertainty = acc_uncertainty / np.sin(theta_rad)
    return g, g_uncertainty


# -------------------------------
# Main Parameters
# -------------------------------

file_name = "lab2.csv"
px_to_cm = 0.0967
theta = 3.6  # degrees


# -------------------------------
# Data Processing
# -------------------------------

x, y, time = load_data(file_name, px_to_cm)

vel_x, t_mid = compute_velocity(x, time)
vel_y, _ = compute_velocity(y, time)

acc_x, t_mid_mid = compute_acceleration(vel_x, t_mid)
acc_y, _ = compute_acceleration(vel_y, t_mid)

avg_acc_y, std_acc_y, stderr_acc_y = compute_stats(acc_y)

g_value, g_uncertainty = calculate_g(avg_acc_y, theta, stderr_acc_y)


# -------------------------------
# Plot Position
# -------------------------------

# -------------------------------
# Prepare Data For Export
# -------------------------------

g_time = acc_y / np.sin(np.deg2rad(theta))

min_len = len(acc_y)

export_time = t_mid_mid[:min_len]
export_x = x[2:2+min_len]
export_y = y[2:2+min_len]
export_vel_x = vel_x[1:1+min_len]
export_vel_y = vel_y[1:1+min_len]
export_acc_x = acc_x[:min_len]
export_acc_y = acc_y[:min_len]
export_g = g_time[:min_len]

# -------------------------------
# Save To CSV (Rounded)
# -------------------------------

output_file = "processed_motion_data.csv"

with open(output_file, "w", newline="") as f:
    writer = csv.writer(f)

    writer.writerow([
        "Time (s)",
        "X Position (cm)",
        "Y Position (cm)",
        "X Velocity (cm/s)",
        "Y Velocity (cm/s)",
        "X Acceleration (cm/s^2)",
        "Y Acceleration (cm/s^2)",
        "Instantaneous g (cm/s^2)"
    ])

    for i in range(min_len):
        writer.writerow([
            round(export_time[i], 3),
            round(export_x[i], 3),
            round(export_y[i], 3),
            round(export_vel_x[i], 3),
            round(export_vel_y[i], 3),
            round(export_acc_x[i], 3),
            round(export_acc_y[i], 3),
            round(export_g[i], 3)
        ])

print(f"\nData saved to {output_file}")


plt.figure()
plt.plot(time, x, label="X Position")
plt.plot(time, y, label="Y Position")
plt.title("Position vs Time")
plt.xlabel("Time (s)")
plt.ylabel("Position (cm)")
plt.legend()
plt.show()


# -------------------------------
# Plot Velocity
# -------------------------------

plt.figure()
plt.plot(t_mid, vel_x, label="X Velocity")
plt.plot(t_mid, vel_y, label="Y Velocity")
plt.title("Velocity vs Time")
plt.xlabel("Time (s)")
plt.ylabel("Velocity (cm/s)")
plt.legend()
plt.show()


# -------------------------------
# Plot Acceleration
# -------------------------------

plt.figure()
plt.plot(t_mid_mid, acc_y, label="Y Acceleration")
plt.axhline(avg_acc_y, linestyle="--", label="Average Acceleration")
plt.title("Acceleration vs Time")
plt.xlabel("Time (s)")
plt.ylabel("Acceleration (cm/s²)")
plt.legend()
plt.show()


# -------------------------------
# Results
# -------------------------------

# Linear fit of Y-velocity vs time to get acceleration (slope)
if len(t_mid) >= 2 and len(vel_y) >= 2 and len(t_mid) == len(vel_y):
    coeffs, cov = np.polyfit(t_mid, vel_y, 1, cov=True)
    a_fit = coeffs[0]
    a_uncertainty = np.sqrt(cov[0][0])
else:
    coeffs = None
    cov = None
    a_fit = None
    a_uncertainty = None

print("Average Y Acceleration:")
print(f"{avg_acc_y:.4f} ± {stderr_acc_y:.4f} cm/s²")

if a_fit is not None:
    print("\nLinear-fit Y-acceleration (slope of vel_y vs time):")
    print(f"a_fit = {a_fit:.6f} ± {a_uncertainty:.6f} cm/s²")
else:
    print("\nNot enough data to perform linear fit on vel_y vs t_mid")

print("\nCalculated g:")
print(f"{g_value:.4f} ± {g_uncertainty:.4f} cm/s²")

print("\nStandard Deviation of Acceleration:")
print(f"{std_acc_y:.4f} cm/s²")

