"""
Report generation utilities for creating markdown and text summaries.
"""
import os
from datetime import datetime
import numpy as np


def generate_trial_report(result_dict, output_path, theta_deg, px_to_cm):
    """
    Generate a markdown report for a single trial.
    
    Parameters:
    -----------
    result_dict : dict
        Analysis results dictionary
    output_path : str
        Path to save the markdown file
    theta_deg : float
        Incline angle
    px_to_cm : float
        Pixel to cm conversion
    """
    trial_name = result_dict.get('trial_name', 'Unknown Trial')
    method = result_dict.get('method', 'Unknown Method')
    
    # Extract values
    g_mean = result_dict.get('g_mean', np.nan)
    g_std = result_dict.get('g_std', np.nan)
    g_stderr = result_dict.get('g_stderr', np.nan)
    g_mean_ms2 = result_dict.get('g_mean_ms2', np.nan)
    g_stderr_ms2 = result_dict.get('g_stderr_ms2', np.nan)
    
    acc_mean = result_dict.get('acc_mean', np.nan)
    acc_std = result_dict.get('acc_std', np.nan)
    acc_stderr = result_dict.get('acc_stderr', np.nan)
    
    percent_error = result_dict.get('percent_error', np.nan)
    num_points = result_dict.get('num_points', 0)
    num_falls = result_dict.get('num_falls_analyzed', 0)
    
    # Create markdown content
    with open(output_path, 'w') as f:
        f.write(f"# Analysis Report: {trial_name}\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("---\n\n")
        
        f.write("## Experimental Parameters\n\n")
        f.write(f"- **Incline Angle (θ):** {theta_deg}°\n")
        f.write(f"- **Pixel to CM Conversion:** {px_to_cm}\n")
        f.write(f"- **Analysis Method:** {method}\n")
        if num_falls > 0:
            f.write(f"- **Number of Falls Analyzed:** {num_falls}\n")
        if num_points > 0:
            f.write(f"- **Data Points:** {num_points}\n")
        f.write("\n---\n\n")
        
        f.write("## Results\n\n")
        
        f.write("### Acceleration (Y-component)\n\n")
        if not np.isnan(acc_mean):
            f.write(f"- **Mean Acceleration:** {acc_mean:.4f} ± {acc_stderr:.4f} cm/s²\n")
            if not np.isnan(acc_std):
                f.write(f"- **Standard Deviation:** {acc_std:.4f} cm/s²\n")
        else:
            f.write("- **Mean Acceleration:** N/A\n")
        f.write("\n")
        
        f.write("### Gravitational Acceleration (g)\n\n")
        if not np.isnan(g_mean_ms2):
            f.write(f"- **Calculated g:** {g_mean_ms2:.4f} ± {g_stderr_ms2:.4f} m/s²\n")
            f.write(f"- **Expected g:** 9.81 m/s²\n")
            f.write(f"- **Percent Error:** {percent_error:.2f}%\n")
        else:
            f.write("- **Calculated g:** N/A\n")
        
        if not np.isnan(g_mean):
            f.write(f"\n*(Raw value: {g_mean:.4f} ± {g_stderr:.4f} cm/s²)*\n")
        
        f.write("\n---\n\n")
        
        f.write("## Interpretation\n\n")
        if not np.isnan(percent_error):
            if percent_error < 5:
                f.write("✅ **Excellent agreement** with expected value!\n")
            elif percent_error < 15:
                f.write("✓ **Good agreement** with expected value.\n")
            elif percent_error < 30:
                f.write("⚠️ **Moderate deviation** from expected value.\n")
            else:
                f.write("❌ **Significant deviation** from expected value. Consider:\n")
                f.write("- Checking calibration (pixel to cm conversion)\n")
                f.write("- Verifying incline angle measurement\n")
                f.write("- Reviewing data quality and noise levels\n")
        
        f.write("\n")
    
    print(f"Report saved: {output_path}")


def generate_multi_trial_summary(results_list, output_path, theta_deg, px_to_cm):
    """
    Generate a summary report for multiple trials.
    
    Parameters:
    -----------
    results_list : list of dicts
        List of analysis results
    output_path : str
        Path to save the markdown file
    theta_deg : float
        Incline angle
    px_to_cm : float
        Pixel to cm conversion
    """
    from stats_utils import compute_stats
    
    # Aggregate statistics
    g_values_ms2 = [r.get('g_mean_ms2', np.nan) for r in results_list]
    g_values_ms2 = [v for v in g_values_ms2 if not np.isnan(v)]
    
    if g_values_ms2:
        g_mean, g_std, g_stderr = compute_stats(np.array(g_values_ms2))
    else:
        g_mean = g_std = g_stderr = np.nan
    
    # Create markdown content
    with open(output_path, 'w') as f:
        f.write("# Multi-Trial Summary Report\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("---\n\n")
        
        f.write("## Experimental Parameters\n\n")
        f.write(f"- **Number of Trials:** {len(results_list)}\n")
        f.write(f"- **Incline Angle (θ):** {theta_deg}°\n")
        f.write(f"- **Pixel to CM Conversion:** {px_to_cm}\n")
        f.write("\n---\n\n")
        
        f.write("## Aggregate Results\n\n")
        if not np.isnan(g_mean):
            f.write(f"- **Mean g (all trials):** {g_mean:.4f} ± {g_stderr:.4f} m/s²\n")
            f.write(f"- **Standard Deviation:** {g_std:.4f} m/s²\n")
            f.write(f"- **Expected g:** 9.81 m/s²\n")
            
            percent_error = abs(g_mean - 9.81) / 9.81 * 100
            f.write(f"- **Percent Error:** {percent_error:.2f}%\n")
        else:
            f.write("- **Mean g:** N/A\n")
        
        f.write("\n---\n\n")
        f.write("## Individual Trial Results\n\n")
        f.write("| Trial | Method | g (m/s²) | Error (%) |\n")
        f.write("|-------|--------|----------|----------|\n")
        
        for result in results_list:
            trial_name = result.get('trial_name', 'Unknown')
            method = result.get('method', 'Unknown')
            g_val = result.get('g_mean_ms2', np.nan)
            g_err = result.get('g_stderr_ms2', np.nan)
            percent_err = result.get('percent_error', np.nan)
            
            if not np.isnan(g_val):
                f.write(f"| {trial_name} | {method} | {g_val:.4f} ± {g_err:.4f} | {percent_err:.2f}% |\n")
            else:
                f.write(f"| {trial_name} | {method} | N/A | N/A |\n")
        
        f.write("\n")
    
    print(f"Multi-trial summary saved: {output_path}")


def print_results_to_console(result_dict):
    """
    Print analysis results to console in a formatted way.
    
    Parameters:
    -----------
    result_dict : dict
        Analysis results dictionary
    """
    print("\n" + "="*60)
    print("ANALYSIS RESULTS")
    print("="*60)
    
    trial_name = result_dict.get('trial_name', 'Unknown Trial')
    method = result_dict.get('method', 'Unknown Method')
    
    print(f"\nTrial: {trial_name}")
    print(f"Method: {method}")
    
    print("\n" + "-"*60)
    print("ACCELERATION")
    print("-"*60)
    
    acc_mean = result_dict.get('acc_mean', np.nan)
    acc_stderr = result_dict.get('acc_stderr', np.nan)
    
    if not np.isnan(acc_mean):
        print(f"Mean Y-Acceleration: {acc_mean:.4f} ± {acc_stderr:.4f} cm/s²")
    else:
        print("Mean Y-Acceleration: N/A")
    
    print("\n" + "-"*60)
    print("GRAVITATIONAL ACCELERATION (g)")
    print("-"*60)
    
    g_mean_ms2 = result_dict.get('g_mean_ms2', np.nan)
    g_stderr_ms2 = result_dict.get('g_stderr_ms2', np.nan)
    percent_error = result_dict.get('percent_error', np.nan)
    
    if not np.isnan(g_mean_ms2):
        print(f"Calculated g: {g_mean_ms2:.4f} ± {g_stderr_ms2:.4f} m/s²")
        print(f"Expected g:   9.81 m/s²")
        print(f"Percent Error: {percent_error:.2f}%")
    else:
        print("Calculated g: N/A")
    
    print("\n" + "="*60 + "\n")

