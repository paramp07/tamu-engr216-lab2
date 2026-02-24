# plotter.py
import matplotlib.pyplot as plt


def _append_trial_to_title(base_title, trial):
    if trial:
        return f"{base_title} — {trial}"
    return base_title


def plot_position(time, x, y, trial=None):
    plt.figure()
    plt.plot(time, x, label="X Position")
    plt.plot(time, y, label="Y Position")
    plt.title(_append_trial_to_title("Position vs Time", trial))
    plt.xlabel("Time (s)")
    plt.ylabel("Position (cm)")
    plt.legend()
    plt.show()


def plot_velocity(t_mid, vel_x, vel_y, trial=None):
    plt.figure()
    plt.plot(t_mid, vel_x, label="X Velocity")
    plt.plot(t_mid, vel_y, label="Y Velocity")
    plt.title(_append_trial_to_title("Velocity vs Time", trial))
    plt.xlabel("Time (s)")
    plt.ylabel("Velocity (cm/s)")
    plt.legend()
    plt.show()


def plot_acceleration(t_mid_mid, acc_y, avg_acc_y, trial=None):
    plt.figure()
    plt.plot(t_mid_mid, acc_y, label="Y Acceleration")
    plt.axhline(avg_acc_y, linestyle="--", label="Average Acceleration")
    plt.title(_append_trial_to_title("Acceleration vs Time", trial))
    plt.xlabel("Time (s)")
    plt.ylabel("Acceleration (cm/s²)")
    plt.legend()
    plt.show()
