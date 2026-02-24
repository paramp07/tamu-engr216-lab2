# motion_utils.py
import csv
import numpy as np

def load_data(file_name, px_to_cm):
    x, y, t = [], [], []
    with open(file_name, "r") as file:
        reader = csv.reader(file)
        next(reader)  # skip header
        for row in reader:
            # Skip rows that are too short or have empty cells
            if len(row) < 5 or row[1] == '' or row[3] == '' or row[4] == '':
                continue
            try:
                x.append(float(row[3]) * px_to_cm)
                y.append(float(row[4]) * px_to_cm)
                t.append(float(row[1]) / 1000)  # ms → s
            except ValueError:
                # Skip rows with non-numeric data
                continue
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
    std = np.std(data, ddof=1)
    stderr = std / np.sqrt(len(data))
    return mean, std, stderr

def calculate_g(acceleration, theta_deg, acc_uncertainty):
    theta_rad = np.deg2rad(theta_deg)
    g = acceleration / np.sin(theta_rad)
    g_uncertainty = acc_uncertainty / np.sin(theta_rad)
    return g, g_uncertainty

def save_to_csv(file_name, time, x, y, vel_x, vel_y, acc_x, acc_y, g_time):
    min_len = len(acc_y)
    export_time = time[:min_len]
    export_x = x[2:2+min_len]
    export_y = y[2:2+min_len]
    export_vel_x = vel_x[1:1+min_len]
    export_vel_y = vel_y[1:1+min_len]
    export_acc_x = acc_x[:min_len]
    export_acc_y = acc_y[:min_len]
    export_g = g_time[:min_len]

    with open(file_name, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Time (s)", "X Position (cm)", "Y Position (cm)",
            "X Velocity (cm/s)", "Y Velocity (cm/s)",
            "X Acceleration (cm/s^2)", "Y Acceleration (cm/s^2)",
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
    print(f"\nData saved to {file_name}")

def get_free_fall_region(time, vel_y, acc_y):
    """
    Returns trimmed time, velocity, and acceleration arrays
    corresponding only to the free-fall phase (before first bounce).

    Assumes falling motion corresponds to vel_y > 0.
    """

    if len(vel_y) == 0:
        return np.array([]), np.array([]), np.array([])

    fall_indices = []

    # Detect continuous falling region
    for i in range(len(vel_y)):
        if vel_y[i] > 0:  # Falling condition
            fall_indices.append(i)
        else:
            if len(fall_indices) > 5:
                # Stop after bounce (only if we already started falling)
                break

    if not fall_indices:
        return np.array([]), np.array([]), np.array([])

    start = fall_indices[0]
    end = fall_indices[-1] + 1

    return time[start:end], vel_y[start:end], acc_y[start:end]