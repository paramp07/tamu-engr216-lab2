import os
import re
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

from motion_utils import load_data, compute_velocity, compute_acceleration, compute_stats, calculate_g

# Parameters (match main.py)
TRIALS_FOLDER = "trials/cleaned"
PX_TO_CM = 0.0967
THETA = 3.6  # degrees
RESULTS_FOLDER = "results"
os.makedirs(RESULTS_FOLDER, exist_ok=True)

def trial_label_from_filename(name):
    m = re.search(r"(\d+)", name)
    return int(m.group(1)) if m else None

def process_trial(path):
    file_name = os.path.basename(path)
    x, y, time = load_data(path, PX_TO_CM)

    # velocity & acceleration (same approach as main.py)
    vel_x, t_mid = compute_velocity(x, time)
    vel_y, _ = compute_velocity(y, time)
    acc_x, t_mid_mid = compute_acceleration(vel_x, t_mid)
    acc_y, _ = compute_acceleration(vel_y, t_mid)

    # stats and g (motion_utils returns accel in cm/s^2)
    avg_acc_y, std_acc_y, stderr_acc_y = compute_stats(acc_y)
    g_value_cm, g_uncertainty_cm = calculate_g(avg_acc_y, THETA, stderr_acc_y)

    # --- Calculate accel & g using only first 3 falling segments (from calculategwhenfalling.py)
    theta_rad = np.deg2rad(THETA)
    # Smooth y using same parameters as calculategwhenfalling
    savgol_window = 5
    savgol_poly = 2
    wl = savgol_window
    if wl >= len(y):
        wl = len(y) - 1 if len(y) % 2 == 0 else len(y)
    if wl < 3:
        wl = 3
    if wl % 2 == 0:
        wl += 1

    try:
        y_smooth = savgol_filter(y, wl, savgol_poly)
    except Exception:
        y_smooth = y

    # velocity for falling detection
    vel = np.gradient(y_smooth, time) if len(time) > 1 else np.array([])
    falling_mask = vel < 0 if vel.size > 0 else np.array([])

    # find contiguous fall segments
    fall_segments = []
    start = None
    for i in range(len(falling_mask)):
        if falling_mask[i] and start is None:
            start = i
        elif (not falling_mask[i]) and start is not None:
            fall_segments.append((start, i))
            start = None
    if start is not None:
        fall_segments.append((start, len(falling_mask)))

    # analyze first 3 falls
    g_values = []
    a_values = []
    num_falls_to_use = 3
    for (start_i, end_i) in fall_segments[:num_falls_to_use]:
        t_seg = time[start_i:end_i]
        y_seg = y_smooth[start_i:end_i]
        if len(t_seg) < 3:
            continue
        t0 = t_seg[0]
        t_rel = t_seg - t0
        coeffs, cov = np.polyfit(t_rel, y_seg, 2, cov=True)
        A = coeffs[0]
        a = 2 * A  # in cm/s^2
        a_unc = 2 * np.sqrt(cov[0][0]) if cov is not None else 0.0
        g_val = a / np.sin(theta_rad)
        g_unc = a_unc / np.sin(theta_rad)
        a_values.append(a)
        g_values.append(g_val)

    if len(a_values) > 0:
        a_mean_cm = np.mean(a_values)
        g_mean_cm = np.mean(g_values)
        # convert to m/s^2 and take absolute as in original script
        a_mean_m_s2 = abs(a_mean_cm) / 100.0
        g_mean_m_s2 = abs(g_mean_cm) / 100.0
    else:
        a_mean_m_s2 = np.nan
        g_mean_m_s2 = np.nan

    return {
        "file": file_name,
        "trial_num": trial_label_from_filename(file_name),
        "angle_deg": THETA,
        "measured_acc_m_s2": avg_acc_y / 100.0,        # convert cm/s^2 -> m/s^2
        "measured_acc_std_m_s2": std_acc_y / 100.0,
        "calculated_g_m_s2": g_value_cm / 100.0,      # convert cm/s^2 -> m/s^2
        "calculated_g_unc_m_s2": g_uncertainty_cm / 100.0
        ,"falls_measured_a__m_s2": a_mean_m_s2,
        "falls_calculated_g__m_s2": g_mean_m_s2
    }

def main():
    files = [f for f in os.listdir(TRIALS_FOLDER) if f.lower().endswith(".csv")]
    if not files:
        print(f"No CSV files found in {TRIALS_FOLDER}")
        return

    rows = []
    for f in files:
        rows.append(process_trial(os.path.join(TRIALS_FOLDER, f)))

    df = pd.DataFrame(rows)
    # sort by trial number when available
    if df["trial_num"].notnull().any():
        df = df.sort_values(by=["trial_num"]).reset_index(drop=True)

    # Create combined falls-based summary column
    def _fmt_pair(a, g):
        try:
            if np.isnan(a) or np.isnan(g):
                return ""
        except Exception:
            pass
        return f"a={a:.4f}, g={g:.4f}"

    df['falls_summary'] = df.apply(lambda r: _fmt_pair(r.get('falls_measured_a__m_s2', np.nan), r.get('falls_calculated_g__m_s2', np.nan)), axis=1)

    # Table 1: Experimental Trials Summary
    table1 = df[[
        "trial_num", "angle_deg", "measured_acc_m_s2", "calculated_g_m_s2", 'falls_summary'
    ]].rename(columns={
        "trial_num": "Trial #",
        "angle_deg": "Angle θ (deg)",
        "measured_acc_m_s2": "Measured Accel a (m/s^2)",
        "calculated_g_m_s2": "Calculated g (m/s^2)",
        'falls_summary': "Falls (first 3): a (m/s^2), g (m/s^2)"
    })

    csv_t1 = os.path.join(RESULTS_FOLDER, "experimental_trials_summary.csv")
    md_t1 = os.path.join(RESULTS_FOLDER, "experimental_trials_summary.md")
    table1.to_csv(csv_t1, index=False)
    def _df_to_markdown(df):
        # Lightweight markdown table writer (avoids tabulate dependency)
        cols = list(df.columns)
        lines = []
        header = "| " + " | ".join(cols) + " |\n"
        sep = "| " + " | ".join(["---"] * len(cols)) + " |\n"
        lines.append(header)
        lines.append(sep)
        for _, row in df.iterrows():
            vals = [str(row[c]) for c in cols]
            lines.append("| " + " | ".join(vals) + " |\n")
        return "".join(lines)

    with open(md_t1, "w", encoding='utf-8') as f:
        f.write("# 2. Experimental Trials Summary\n\n")
        try:
            f.write(table1.to_markdown(index=False))
        except Exception:
            f.write(_df_to_markdown(table1))

    # Table 2: Final Results & Comparison
    mean_g = df["calculated_g_m_s2"].mean()
    std_g = df["calculated_g_m_s2"].std(ddof=1)
    stderr_g = std_g / np.sqrt(len(df))

    table2 = pd.DataFrame([
        {"Parameter": "Mean Calculated g (m/s^2)", "Value": f"{mean_g:.4f}", "Uncertainty (±)": f"{stderr_g:.4f}"},
        {"Parameter": "Std Dev of g (m/s^2)", "Value": f"{std_g:.4f}", "Uncertainty (±)": ""},
        {"Parameter": "Number of trials", "Value": f"{len(df)}", "Uncertainty (±)": ""}
    ])

    csv_t2 = os.path.join(RESULTS_FOLDER, "final_results_comparison.csv")
    md_t2 = os.path.join(RESULTS_FOLDER, "final_results_comparison.md")
    table2.to_csv(csv_t2, index=False)
    with open(md_t2, "w", encoding='utf-8') as f:
        f.write("# Final Results & Comparison\n\n")
        try:
            f.write(table2.to_markdown(index=False))
        except Exception:
            f.write(_df_to_markdown(table2))

    print(f"Saved: {csv_t1}, {md_t1}")
    print(f"Saved: {csv_t2}, {md_t2}")

    # ---------- Display tables in console (clean Unicode box style) ----------
    def _render_table_unicode(df, title=None, float_fmt="{:.4f}"):
        # Convert all values to strings with formatting for floats
        cols = list(df.columns)
        rows = []
        for _, r in df.iterrows():
            row = []
            for c in cols:
                v = r[c]
                if pd.isna(v):
                    s = ""
                elif isinstance(v, (float, np.floating)):
                    s = float_fmt.format(v)
                else:
                    s = str(v)
                row.append(s)
            rows.append(row)

        # compute column widths
        col_widths = [max(len(str(h)), max((len(row[i]) for row in rows), default=0)) for i, h in enumerate(cols)]

        # box drawing chars
        tl, tr, bl, br = '┌', '┐', '└', '┘'
        h, v, t_j, b_j, m_j = '─', '│', '┬', '┴', '┼'

        # top border
        top = tl + t_j.join(h * (w + 2) for w in col_widths) + tr
        # header
        header_cells = [f" {cols[i].ljust(col_widths[i])} " for i in range(len(cols))]
        header = v + v.join(header_cells) + v
        # sep
        sep = '├' + m_j.join(h * (w + 2) for w in col_widths) + '┤'
        # rows
        row_lines = []
        for row in rows:
            cells = [f" {row[i].ljust(col_widths[i])} " for i in range(len(row))]
            row_lines.append(v + v.join(cells) + v)
        # bottom
        bottom = bl + b_j.join(h * (w + 2) for w in col_widths) + br

        if title:
            print(f"\n{title}")
        print(top)
        print(header)
        print(sep)
        for rl in row_lines:
            print(rl)
        print(bottom)

    # Nice console output for the user
    try:
        _render_table_unicode(table1, title="2. Experimental Trials Summary")
        _render_table_unicode(table2, title="Final Results & Comparison", float_fmt="{:.4f}")
    except Exception as e:
        print("\nCould not render pretty tables to console:", e)

if __name__ == "__main__":
    main()