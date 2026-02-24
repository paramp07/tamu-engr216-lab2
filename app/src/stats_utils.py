"""
Statistical analysis utilities.
"""
import numpy as np


def compute_stats(data):
    """
    Compute mean, standard deviation, and standard error.
    
    Parameters:
    -----------
    data : numpy array
        Data to analyze
        
    Returns:
    --------
    mean, std, stderr : floats
        Statistical measures
    """
    # Remove NaN values
    clean_data = data[~np.isnan(data)]
    
    if len(clean_data) == 0:
        return np.nan, np.nan, np.nan
    
    mean = np.mean(clean_data)
    std = np.std(clean_data, ddof=1) if len(clean_data) > 1 else 0.0
    stderr = std / np.sqrt(len(clean_data)) if len(clean_data) > 1 else 0.0
    
    return mean, std, stderr


def compute_rmse(measured, expected):
    """
    Compute root mean square error.
    
    Parameters:
    -----------
    measured : numpy array
        Measured values
    expected : float or numpy array
        Expected value(s)
        
    Returns:
    --------
    float : RMSE
    """
    clean_measured = measured[~np.isnan(measured)]
    if len(clean_measured) == 0:
        return np.nan
    
    return np.sqrt(np.mean((clean_measured - expected)**2))


def compute_percent_error(measured, expected):
    """
    Compute percent error.
    
    Parameters:
    -----------
    measured : float
        Measured value
    expected : float
        Expected value
        
    Returns:
    --------
    float : Percent error
    """
    if expected == 0:
        return np.nan
    return abs(measured - expected) / abs(expected) * 100


def compute_errors(measured, expected):
    """
    Compute absolute and percent errors.
    
    Parameters:
    -----------
    measured : numpy array
        Measured values
    expected : float or numpy array
        Expected value(s)
        
    Returns:
    --------
    abs_errors, percent_errors : numpy arrays
        Absolute and percent errors
    """
    abs_errors = np.abs(measured - expected)
    percent_errors = abs_errors / abs(expected) * 100
    
    return abs_errors, percent_errors


def aggregate_trial_results(results_list):
    """
    Aggregate results from multiple trials.
    
    Parameters:
    -----------
    results_list : list of dicts
        List of result dictionaries from individual trials
        
    Returns:
    --------
    dict : Aggregated statistics
    """
    if not results_list:
        return {}
    
    # Extract arrays
    g_values = np.array([r['g_mean'] for r in results_list if 'g_mean' in r])
    acc_values = np.array([r['acc_mean'] for r in results_list if 'acc_mean' in r])
    
    # Compute aggregate stats
    g_mean, g_std, g_stderr = compute_stats(g_values)
    acc_mean, acc_std, acc_stderr = compute_stats(acc_values)
    
    return {
        'num_trials': len(results_list),
        'g_mean': g_mean,
        'g_std': g_std,
        'g_stderr': g_stderr,
        'acc_mean': acc_mean,
        'acc_std': acc_std,
        'acc_stderr': acc_stderr,
        'individual_results': results_list
    }


def format_value_with_uncertainty(value, uncertainty, decimals=4):
    """
    Format a value with its uncertainty.
    
    Parameters:
    -----------
    value : float
        The value
    uncertainty : float
        The uncertainty
    decimals : int
        Number of decimal places
        
    Returns:
    --------
    str : Formatted string
    """
    if np.isnan(value) or np.isnan(uncertainty):
        return "N/A"
    
    format_str = f"{{:.{decimals}f}}"
    return f"{format_str.format(value)} ± {format_str.format(uncertainty)}"


def create_summary_dict(trial_name, time, position, velocity, acceleration, 
                       g_values, theta_deg, method_name):
    """
    Create a summary dictionary for a trial.
    
    Parameters:
    -----------
    trial_name : str
        Name of the trial
    time, position, velocity, acceleration, g_values : numpy arrays
        Processed data
    theta_deg : float
        Incline angle
    method_name : str
        Analysis method used
        
    Returns:
    --------
    dict : Summary statistics
    """
    acc_mean, acc_std, acc_stderr = compute_stats(acceleration)
    g_mean, g_std, g_stderr = compute_stats(g_values)
    
    # Convert to m/s² for comparison
    g_mean_ms2 = abs(g_mean) / 100 if not np.isnan(g_mean) else np.nan
    g_stderr_ms2 = g_stderr / 100 if not np.isnan(g_stderr) else np.nan
    
    percent_error = compute_percent_error(g_mean_ms2, 9.81)
    
    return {
        'trial_name': trial_name,
        'method': method_name,
        'theta_deg': theta_deg,
        'acc_mean': acc_mean,
        'acc_std': acc_std,
        'acc_stderr': acc_stderr,
        'g_mean': g_mean,
        'g_std': g_std,
        'g_stderr': g_stderr,
        'g_mean_ms2': g_mean_ms2,
        'g_stderr_ms2': g_stderr_ms2,
        'percent_error': percent_error,
        'num_points': len(acceleration)
    }

