"""
Data loading and cleaning utilities for motion tracking analysis.
"""
import csv
import numpy as np
import os


def load_raw_data(file_path, px_to_cm):
    """
    Load raw motion tracking data from CSV file.
    
    Parameters:
    -----------
    file_path : str
        Path to the CSV file
    px_to_cm : float
        Conversion factor from pixels to centimeters
        
    Returns:
    --------
    x, y, t : numpy arrays
        Position (cm) and time (s) arrays
    """
    x, y, t = [], [], []
    
    with open(file_path, "r") as file:
        reader = csv.reader(file)
        next(reader)  # Skip header
        
        for row in reader:
            # Skip incomplete rows
            if len(row) < 5 or not row[1] or not row[3] or not row[4]:
                continue
            
            try:
                x.append(float(row[3]) * px_to_cm)
                y.append(float(row[4]) * px_to_cm)
                t.append(float(row[1]) / 1000)  # ms → s
            except (ValueError, IndexError):
                continue
    
    return np.array(x), np.array(y), np.array(t)


def clean_trial_data(input_path, output_path):
    """
    Clean trial data by removing rows with missing values.
    
    Parameters:
    -----------
    input_path : str
        Path to raw trial CSV
    output_path : str
        Path to save cleaned CSV
        
    Returns:
    --------
    int : Number of valid rows kept
    """
    required_columns = [
        "frame_no",
        "timestamp",
        "position_px_x-hotpink",
        "position_px_y-hotpink"
    ]
    
    with open(input_path, "r", newline="") as infile:
        reader = csv.DictReader(infile)
        header = reader.fieldnames
        
        filtered_rows = []
        for row in reader:
            if all(row.get(col) and row[col].strip() != "" for col in required_columns):
                filtered_rows.append(row)
    
    with open(output_path, "w", newline="") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=header)
        writer.writeheader()
        writer.writerows(filtered_rows)
    
    return len(filtered_rows)


def get_trial_files(folder_path, pattern="*.csv"):
    """
    Get list of trial files in a folder.
    
    Parameters:
    -----------
    folder_path : str
        Path to folder containing trial files
    pattern : str
        File pattern to match (default: "*.csv")
        
    Returns:
    --------
    list : Sorted list of file paths
    """
    import glob
    files = glob.glob(os.path.join(folder_path, pattern))
    return sorted(files)


def save_processed_data(file_path, time, x, y, vel_x, vel_y, acc_x, acc_y, g_values):
    """
    Save processed motion data to CSV.
    
    Parameters:
    -----------
    file_path : str
        Output file path
    time, x, y, vel_x, vel_y, acc_x, acc_y, g_values : numpy arrays
        Processed data arrays
    """
    # Align all arrays to shortest length
    min_len = min(len(time), len(x), len(y), len(vel_x), len(vel_y), 
                  len(acc_x), len(acc_y), len(g_values))
    
    with open(file_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Time (s)", "X Position (cm)", "Y Position (cm)",
            "X Velocity (cm/s)", "Y Velocity (cm/s)",
            "X Acceleration (cm/s²)", "Y Acceleration (cm/s²)",
            "Calculated g (cm/s²)"
        ])
        
        for i in range(min_len):
            writer.writerow([
                round(time[i], 4),
                round(x[i], 4),
                round(y[i], 4),
                round(vel_x[i], 4),
                round(vel_y[i], 4),
                round(acc_x[i], 4),
                round(acc_y[i], 4),
                round(g_values[i], 4)
            ])

