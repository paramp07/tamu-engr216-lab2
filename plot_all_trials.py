"""Plot all cleaned trials on combined, color-coded figures.

This script follows the same processing logic as `main.py` (uses
`motion_utils.load_data`, `compute_velocity`, `compute_acceleration`) and
overlays all trials on the same Position / Velocity / Acceleration plots.

Run: `python plot_all_trials.py`
"""
import os
import re
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm

from motion_utils import load_data, compute_velocity, compute_acceleration
from scipy.signal import savgol_filter, argrelextrema

# Configuration
TRIALS_FOLDER = "trials/cleaned"
PX_TO_CM = 0.0967


def trial_label_from_filename(name):
    m = re.search(r"(\d+)", name)
    return f"Trial {m.group(1)}" if m else name.replace('.csv', '')


def main():
    if not os.path.isdir(TRIALS_FOLDER):
        print(f"Trials folder not found: {TRIALS_FOLDER}")
        return

    files = sorted([f for f in os.listdir(TRIALS_FOLDER) if f.lower().endswith('.csv')])
    if not files:
        print(f"No CSV files found in {TRIALS_FOLDER}")
        return

    n = len(files)
    cmap = plt.get_cmap('tab10' if n <= 10 else 'viridis', n)

    # Prepare combined figures
    plt.figure(figsize=(10, 5))  # Position (Y)
    pos_ax = plt.gca()

    plt.figure(figsize=(10, 5))  # Velocity (Y)
    vel_ax = plt.gca()

    plt.figure(figsize=(10, 5))  # Acceleration (Y)
    acc_ax = plt.gca()

    for i, fname in enumerate(files):
        path = os.path.join(TRIALS_FOLDER, fname)
        x, y, time = load_data(path, PX_TO_CM)

        if len(time) == 0:
            print(f"Skipping empty or invalid file: {fname}")
            continue

        # Align time so each trial starts at t=0
        t0 = time[0]
        time_aligned = time - t0

        # Smooth position (use a safe odd window length)
        wl = 5
        poly = 2
        if wl >= len(y):
            wl = len(y) - 1 if len(y) % 2 == 0 else len(y)
        if wl < 3:
            wl = 3
        if wl % 2 == 0:
            wl += 1

        y_smooth = savgol_filter(y, wl, poly)

        # Detect local minima in the smoothed position -> approximate impact/bounce times
        try:
            min_indices = argrelextrema(y_smooth, np.less)[0]
        except Exception:
            min_indices = np.array([], dtype=int)

        # Optionally include the last point as an impact marker (matches original script)
        if len(min_indices) > 0:
            impact_indices = np.append(min_indices, len(time) - 1)
        else:
            impact_indices = np.array([], dtype=int)

        impact_times = time[impact_indices] if impact_indices.size > 0 else np.array([])

        # Velocity (from smoothed position) aligned to mid-times
        vel_x, t_mid = compute_velocity(x, time)
        vel_y, _ = compute_velocity(y_smooth, time)
        t_mid_aligned = t_mid - t0 if len(t_mid) > 0 else t_mid

        # Acceleration: compute second derivative from smoothed y -> aligned to `time`
        dt = np.mean(np.diff(time)) if len(time) > 1 else 1.0
        try:
            acc_full = savgol_filter(y_smooth, wl, poly, deriv=2, delta=dt)
        except Exception:
            acc_full = np.gradient(np.gradient(y_smooth, time), time)

        # We'll plot acceleration vs time_aligned (same length as `time`)
        t_mid_mid_aligned = time_aligned

        label = trial_label_from_filename(fname)
        color = cmap(i)

        # Position: plot Y position vs aligned time
        plt.figure(1)
        pos_ax.plot(time_aligned, y, label=label, color=color, alpha=0.8)

        # Draw vertical dotted lines at bounce times (one labeled line per trial)
        first_line = True
        for t_imp in impact_times:
            t_imp_aligned = t_imp - t0
            line_label = f"Bounce ({label})" if first_line else None
            pos_ax.axvline(t_imp_aligned, color=color, linestyle=':', alpha=0.6, label=line_label)
            first_line = False

        # Velocity: Y velocity vs t_mid (cm/s)
        if len(t_mid) > 0:
            plt.figure(2)
            vel_ax.plot(t_mid_aligned, vel_y, label=label, color=color, alpha=0.8)
            # vertical bounce lines on velocity plot
            first_line = True
            for t_imp in impact_times:
                t_imp_aligned = t_imp - t0
                line_label = f"Bounce ({label})" if first_line else None
                vel_ax.axvline(t_imp_aligned, color=color, linestyle=':', alpha=0.6, label=line_label)
                first_line = False

        # Compute acceleration exactly as in `calculategwhenfalling.py`:
        # - Use Savitzky-Golay second derivative on the raw `y` array
        # - Divide by 100 to convert from cm/s² -> m/s²
        dt = np.mean(np.diff(time)) if len(time) > 1 else 1.0
        try:
            acc_measured = savgol_filter(y, wl, poly, deriv=2, delta=dt) / 100.0
        except Exception:
            acc_measured = np.gradient(np.gradient(y, time), time) / 100.0

        # Expected acceleration (m/s²) for the incline angle
        g0 = 9.81
        theta_deg = 3.6
        theta_rad = np.deg2rad(theta_deg)
        a_expected = -g0 * np.sin(theta_rad)

        # Plot measured acceleration (m/s²) vs aligned time and expected line
        if len(t_mid_mid_aligned) > 0:
            plt.figure(3)
            acc_ax.plot(t_mid_mid_aligned, acc_measured, label=label, color=color, alpha=0.8)
            acc_ax.axhline(a_expected, color='black', linestyle='--', label='Expected Acceleration')
            # vertical bounce lines on acceleration plot
            first_line = True
            for t_imp in impact_times:
                t_imp_aligned = t_imp - t0
                line_label = f"Bounce ({label})" if first_line else None
                acc_ax.axvline(t_imp_aligned, color=color, linestyle=':', alpha=0.6, label=line_label)
                first_line = False

    # Finalize Position figure
    plt.figure(1)
    pos_ax.set_xlabel('Time (s)')
    pos_ax.set_ylabel('Y Position (cm)')
    pos_ax.set_title('All Trials — Y Position vs Time')
    pos_ax.legend(loc='best', fontsize='small')
    pos_ax.grid(True, alpha=0.3)
    plt.tight_layout()

    # Finalize Velocity figure
    plt.figure(2)
    vel_ax.set_xlabel('Time (s)')
    vel_ax.set_ylabel('Y Velocity (cm/s)')
    vel_ax.set_title('All Trials — Y Velocity vs Time')
    vel_ax.legend(loc='best', fontsize='small')
    vel_ax.grid(True, alpha=0.3)
    plt.tight_layout()

    # Finalize Acceleration figure
    plt.figure(3)
    acc_ax.set_xlabel('Time (s)')
    acc_ax.set_ylabel('Y Acceleration (cm/s²)')
    acc_ax.set_title('All Trials — Y Acceleration vs Time')
    acc_ax.legend(loc='best', fontsize='small')
    acc_ax.grid(True, alpha=0.3)
    plt.tight_layout()

    plt.show()


if __name__ == '__main__':
    main()
