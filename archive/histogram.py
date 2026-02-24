import csv
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm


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


# -------------------------------
# Main Parameters
# -------------------------------

file_name = "trials\cleaned\cleaned_trial1.csv"
px_to_cm = 0.0967
theta = 3.7  # degrees


# -------------------------------
# Process Data
# -------------------------------

x, y, time = load_data(file_name, px_to_cm)

# Velocity
vel_y = np.diff(y) / np.diff(time)
t_mid = (time[:-1] + time[1:]) / 2

# Acceleration (numerical second derivative)
acc_y = np.diff(vel_y) / np.diff(t_mid)
t_mid_mid = (t_mid[:-1] + t_mid[1:]) / 2

# Instantaneous gravity over time
g_time = acc_y / np.sin(np.deg2rad(theta))


# -------------------------------
# Linear Fit to Velocity
# -------------------------------

coeffs = np.polyfit(t_mid, vel_y, 1)
a_fit = coeffs[0]
vel_fit = np.polyval(coeffs, t_mid)

residuals = vel_y - vel_fit
mean_res = np.mean(residuals)
std_res = np.std(residuals, ddof=1)


# -------------------------------
# Velocity + Fit Plot
# -------------------------------

plt.figure()
plt.plot(t_mid, vel_y, label="Measured Velocity")
plt.plot(t_mid, vel_fit, linestyle="--", label="Linear Fit")
plt.xlabel("Time (s)")
plt.ylabel("Velocity (cm/s)")
plt.title("Velocity vs Time")
plt.legend()
plt.show()


# -------------------------------
# Histogram: Velocity
# -------------------------------

plt.figure()
plt.hist(vel_y, bins=15, edgecolor='black')
plt.title("Histogram of Velocity")
plt.xlabel("Velocity (cm/s)")
plt.ylabel("Frequency")
plt.show()


# -------------------------------
# Histogram: Acceleration
# -------------------------------

plt.figure()
plt.hist(acc_y, bins=15, edgecolor='black')
plt.title("Histogram of Acceleration")
plt.xlabel("Acceleration (cm/s²)")
plt.ylabel("Frequency")
plt.show()


# -------------------------------
# Histogram: Residuals
# -------------------------------

plt.figure()
count, bins, ignored = plt.hist(residuals, bins=15, density=True, edgecolor='black')
best_fit = norm.pdf(bins, mean_res, std_res)
plt.plot(bins, best_fit)
plt.axvline(mean_res, linestyle="--", label="Mean")
plt.title("Histogram of Velocity Residuals")
plt.xlabel("Residual (cm/s)")
plt.ylabel("Probability Density")
plt.legend()
plt.show()


# -------------------------------
# Gravity vs Time Plot
# -------------------------------

plt.figure()
plt.plot(t_mid_mid, g_time)
plt.axhline(np.mean(g_time), linestyle="--", label="Average g")
plt.xlabel("Time (s)")
plt.ylabel("g (cm/s²)")
plt.title("Gravity vs Time")
plt.legend()
plt.show()


# -------------------------------
# Histogram: Gravity
# -------------------------------

plt.figure()
plt.hist(g_time, bins=15, edgecolor='black')
plt.title("Histogram of Calculated g")
plt.xlabel("g (cm/s²)")
plt.ylabel("Frequency")
plt.show()


# -------------------------------
# Output
# -------------------------------

print("Acceleration from Linear Fit:")
print(f"{a_fit:.4f} cm/s²")

print("\nAverage Instantaneous g:")
print(f"{np.mean(g_time):.4f} cm/s²")

print("\nResidual Standard Deviation:")
print(f"{std_res:.4f} cm/s")
