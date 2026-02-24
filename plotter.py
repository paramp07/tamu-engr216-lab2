# plotter.py
import matplotlib.pyplot as plt

def plot_position(time, x, y):
    plt.figure()
    plt.plot(time, x, label="X Position")
    plt.plot(time, y, label="Y Position")
    plt.title("Position vs Time")
    plt.xlabel("Time (s)")
    plt.ylabel("Position (cm)")
    plt.legend()
    plt.show()

def plot_velocity(t_mid, vel_x, vel_y):
    plt.figure()
    plt.plot(t_mid, vel_x, label="X Velocity")
    plt.plot(t_mid, vel_y, label="Y Velocity")
    plt.title("Velocity vs Time")
    plt.xlabel("Time (s)")
    plt.ylabel("Velocity (cm/s)")
    plt.legend()
    plt.show()

def plot_acceleration(t_mid_mid, acc_y, avg_acc_y):
    plt.figure()
    plt.plot(t_mid_mid, acc_y, label="Y Acceleration")
    plt.axhline(avg_acc_y, linestyle="--", label="Average Acceleration")
    plt.title("Acceleration vs Time")
    plt.xlabel("Time (s)")
    plt.ylabel("Acceleration (cm/s²)")
    plt.legend()
    plt.show()
