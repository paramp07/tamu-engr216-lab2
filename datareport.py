# datareport.py
import os

def save_markdown_report(file_name, output_folder, avg_acc_y, stderr_acc_y,
                         a_fit, a_uncertainty, g_value, g_uncertainty, std_acc_y, processed_csv):
    """
    Save a markdown summary of the key results for one trial.
    """
    os.makedirs(output_folder, exist_ok=True)
    md_file = os.path.join(output_folder, f"{os.path.splitext(file_name)[0]}.md")

    with open(md_file, "w") as f:
        f.write(f"# Results for {file_name}\n\n")
        f.write(f"**Average Y Acceleration:** {avg_acc_y:.4f} ± {stderr_acc_y:.4f} cm/s²\n\n")
        if a_fit is not None:
            f.write(f"**Linear-fit Y-acceleration (slope of vel_y vs time):** {a_fit:.6f} ± {a_uncertainty:.6f} cm/s²\n\n")
        else:
            f.write("**Linear-fit Y-acceleration:** Not enough data\n\n")
        f.write(f"**Calculated g:** {g_value:.4f} ± {g_uncertainty:.4f} cm/s²\n\n")
        f.write(f"**Standard Deviation of Acceleration:** {std_acc_y:.4f} cm/s²\n\n")
        f.write(f"**Processed CSV:** `{processed_csv}`\n")

    print(f"Markdown summary saved to: {md_file}")
