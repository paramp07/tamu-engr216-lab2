import os
import re
import numpy as np
from motion_utils import load_data, compute_velocity, compute_acceleration, compute_stats, calculate_g, save_to_csv
from plotter import plot_position, plot_velocity, plot_acceleration
from datareport import save_markdown_report

# ------------------- Parameters -------------------
TRIALS_FOLDER = "trials/cleaned"
PX_TO_CM = 0.0967
THETA = 3.6
OUTPUT_FOLDER = "processed"
RESULTS_FOLDER = "results"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

# ------------------- Function to Process One File -------------------
def process_file(file_path):
    file_name = os.path.basename(file_path)
    print(f"\nProcessing: {file_name}")

    # Derive a short trial label (e.g. "Trial 1") from the filename when possible
    m = re.search(r"(\d+)", file_name)
    trial_label = f"Trial {m.group(1)}" if m else file_name.replace('.csv', '')

    # Load data
    x, y, time = load_data(file_path, PX_TO_CM)

    # Compute velocity and acceleration
    vel_x, t_mid = compute_velocity(x, time)
    vel_y, _ = compute_velocity(y, time)
    acc_x, t_mid_mid = compute_acceleration(vel_x, t_mid)
    acc_y, _ = compute_acceleration(vel_y, t_mid)

    # Stats and g
    avg_acc_y, std_acc_y, stderr_acc_y = compute_stats(acc_y)
    g_value, g_uncertainty = calculate_g(avg_acc_y, THETA, stderr_acc_y)

    # Export CSV
    g_time = acc_y / np.sin(np.deg2rad(THETA))
    output_file = os.path.join(OUTPUT_FOLDER, f"processed_{file_name}")
    save_to_csv(output_file, time, x, y, vel_x, vel_y, acc_x, acc_y, g_time)

    # Plots
    plot_position(time, x, y, trial=trial_label)
    plot_velocity(t_mid, vel_x, vel_y, trial=trial_label)
    plot_acceleration(t_mid_mid, acc_y, avg_acc_y, trial=trial_label)

    # Linear fit for velocity vs time
    if len(t_mid) >= 2:
        coeffs, cov = np.polyfit(t_mid, vel_y, 1, cov=True)
        a_fit = coeffs[0]
        a_uncertainty = np.sqrt(cov[0][0])
    else:
        a_fit = None
        a_uncertainty = None

    # Save individual Markdown report
    save_markdown_report(
        file_name=file_name,
        output_folder=RESULTS_FOLDER,
        avg_acc_y=avg_acc_y,
        stderr_acc_y=stderr_acc_y,
        a_fit=a_fit,
        a_uncertainty=a_uncertainty,
        g_value=g_value,
        g_uncertainty=g_uncertainty,
        std_acc_y=std_acc_y,
        processed_csv=output_file
    )

    # Return key metrics for multi-trial stats
    return {
        "file": file_name,
        "avg_acc_y": avg_acc_y,
        "g_value": g_value
    }

# ------------------- Process All CSVs -------------------
csv_files = [f for f in os.listdir(TRIALS_FOLDER) if f.lower().endswith(".csv")]

if not csv_files:
    print(f"No CSV files found in {TRIALS_FOLDER}")
else:
    all_results = []
    for csv_file in csv_files:
        result = process_file(os.path.join(TRIALS_FOLDER, csv_file))
        all_results.append(result)

    # ------------------- Multi-Trial Statistics -------------------
    if all_results:
        avg_acc_y_vals = np.array([r["avg_acc_y"] for r in all_results])
        g_vals = np.array([r["g_value"] for r in all_results])

        mean_acc_y = np.mean(avg_acc_y_vals)
        std_acc_y = np.std(avg_acc_y_vals, ddof=1)
        stderr_acc_y = std_acc_y / np.sqrt(len(avg_acc_y_vals))

        mean_g = np.mean(g_vals)
        std_g = np.std(g_vals, ddof=1)
        stderr_g = std_g / np.sqrt(len(g_vals))

        # Print summary
        print("\n===== Multi-Trial Statistics =====")
        print(f"Number of trials: {len(all_results)}")
        print(f"Average Y Acceleration: {mean_acc_y:.4f} ± {stderr_acc_y:.4f} cm/s² (std={std_acc_y:.4f})")
        print(f"Calculated g: {mean_g:.4f} ± {stderr_g:.4f} cm/s² (std={std_g:.4f})")

        # Save multi-trial summary Markdown
        summary_md = os.path.join(RESULTS_FOLDER, "multi_trial_summary.md")
        with open(summary_md, "w") as f:
            f.write("# Multi-Trial Summary\n\n")
            f.write(f"Number of trials: {len(all_results)}\n\n")
            f.write(f"**Average Y Acceleration:** {mean_acc_y:.4f} ± {stderr_acc_y:.4f} cm/s² (std={std_acc_y:.4f})\n\n")
            f.write(f"**Calculated g:** {mean_g:.4f} ± {stderr_g:.4f} cm/s² (std={std_g:.4f})\n\n")

        print(f"Multi-trial summary saved to: {summary_md}")
