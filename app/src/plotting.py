"""
Plotting utilities for motion analysis visualization.
"""
import matplotlib.pyplot as plt
import numpy as np
import os


def plot_position(time, x, y, title="Position vs Time", save_path=None):
    """Plot position components vs time."""
    plt.figure(figsize=(10, 5))
    plt.plot(time, x, label="X Position", alpha=0.7)
    plt.plot(time, y, label="Y Position", alpha=0.7)
    plt.xlabel("Time (s)", fontsize=12)
    plt.ylabel("Position (cm)", fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved plot: {save_path}")
    else:
        plt.show()
    plt.close()


def plot_velocity(time, vel_x, vel_y, title="Velocity vs Time", save_path=None):
    """Plot velocity components vs time."""
    plt.figure(figsize=(10, 5))
    plt.plot(time, vel_x, label="X Velocity", alpha=0.7)
    plt.plot(time, vel_y, label="Y Velocity", alpha=0.7)
    plt.axhline(0, color='gray', linestyle='--', alpha=0.5)
    plt.xlabel("Time (s)", fontsize=12)
    plt.ylabel("Velocity (cm/s)", fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved plot: {save_path}")
    else:
        plt.show()
    plt.close()


def plot_acceleration(time, acc_y, avg_acc=None, title="Acceleration vs Time", save_path=None):
    """Plot acceleration vs time."""
    plt.figure(figsize=(10, 5))
    plt.plot(time, acc_y, label="Y Acceleration", alpha=0.7, color='blue')
    
    if avg_acc is not None:
        plt.axhline(avg_acc, linestyle='--', color='red', 
                   label=f"Average: {avg_acc:.4f} cm/s²", linewidth=2)
    
    plt.xlabel("Time (s)", fontsize=12)
    plt.ylabel("Acceleration (cm/s²)", fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved plot: {save_path}")
    else:
        plt.show()
    plt.close()


def plot_falls_highlighted(time, position, velocity, fall_segments, num_falls_used=None,
                          title="Falling Segments", save_path=None):
    """Plot position with falling segments highlighted."""
    plt.figure(figsize=(12, 6))
    plt.plot(time, position, label="Position", linewidth=2, alpha=0.7)
    
    # Highlight fall segments
    for i, (start, end) in enumerate(fall_segments):
        if num_falls_used and i >= num_falls_used:
            color = 'orange'
            label = 'Unused Falls' if i == num_falls_used else None
        else:
            color = 'red'
            label = 'Used Falls' if i == 0 else None
        
        plt.scatter(time[start:end], position[start:end], 
                   color=color, s=20, alpha=0.6, label=label)
    
    plt.xlabel("Time (s)", fontsize=12)
    plt.ylabel("Position (cm)", fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved plot: {save_path}")
    else:
        plt.show()
    plt.close()


def plot_g_convergence(time, g_values, expected_g=9.81, title="g Convergence", save_path=None):
    """Plot how g estimate converges over time."""
    plt.figure(figsize=(10, 5))
    
    # Convert to m/s² if needed
    if np.nanmean(np.abs(g_values)) > 100:
        g_plot = g_values / 100
        ylabel = "Estimated g (m/s²)"
    else:
        g_plot = g_values
        ylabel = "Estimated g (m/s²)"
    
    plt.plot(time, g_plot, label="Running g Estimate", linewidth=2, color='blue')
    plt.axhline(expected_g, color='red', linestyle='--', linewidth=2, 
               label=f"Expected g = {expected_g} m/s²")
    
    plt.xlabel("Time (s)", fontsize=12)
    plt.ylabel(ylabel, fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved plot: {save_path}")
    else:
        plt.show()
    plt.close()


def plot_multi_trial_comparison(results_list, expected_g=9.81,
                                title="Multi-Trial g Comparison", save_path=None):
    """Plot g values from multiple trials for comparison."""
    plt.figure(figsize=(12, 6))

    colors = ['blue', 'green', 'orange', 'purple', 'brown', 'pink', 'gray', 'olive']

    for i, result in enumerate(results_list):
        color = colors[i % len(colors)]
        trial_name = result.get('trial_name', f'Trial {i+1}')

        # Get time and g values
        if 'g_time' in result and 'g_values' in result:
            time = result['g_time']
            g_vals = result['g_values']

            # Convert to m/s² if needed
            if np.nanmean(np.abs(g_vals)) > 100:
                g_vals = g_vals / 100

            # Align to start at t=0
            if len(time) > 0:
                time_aligned = time - time[0]
                plt.plot(time_aligned, g_vals, label=trial_name,
                        color=color, alpha=0.7, linewidth=2)

    plt.axhline(expected_g, color='red', linestyle='--', linewidth=2.5,
               label=f"Expected g = {expected_g} m/s²")

    plt.xlabel("Time (s)", fontsize=12)
    plt.ylabel("Estimated g (m/s²)", fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.legend(loc='best')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved plot: {save_path}")
    else:
        plt.show()
    plt.close()


def plot_g_bar_chart(results_list, expected_g=9.81, title="g Values by Trial", save_path=None):
    """Create bar chart comparing g values across trials."""
    trial_names = [r.get('trial_name', f'Trial {i+1}') for i, r in enumerate(results_list)]
    g_means = [r.get('g_mean_ms2', np.nan) for r in results_list]
    g_errors = [r.get('g_stderr_ms2', 0) for r in results_list]

    plt.figure(figsize=(10, 6))
    x_pos = np.arange(len(trial_names))

    plt.bar(x_pos, g_means, yerr=g_errors, capsize=5, alpha=0.7,
           color='steelblue', edgecolor='black')
    plt.axhline(expected_g, color='red', linestyle='--', linewidth=2,
               label=f"Expected g = {expected_g} m/s²")

    plt.xlabel("Trial", fontsize=12)
    plt.ylabel("g (m/s²)", fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.xticks(x_pos, trial_names, rotation=45, ha='right')
    plt.legend()
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved plot: {save_path}")
    else:
        plt.show()
    plt.close()
