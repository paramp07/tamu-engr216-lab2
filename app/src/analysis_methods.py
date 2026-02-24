"""
Analysis methods for calculating gravitational acceleration.
"""
import numpy as np
from physics_calc import (smooth_position, compute_velocity, compute_acceleration,
                           calculate_g_from_acceleration, quadratic_fit, linear_fit)
from fall_detector import detect_falls, extract_fall_data, get_fall_segment
from stats_utils import compute_stats


def gradient_method(x, y, time, theta_deg, px_to_cm, smooth_window=5, smooth_poly=2,
                   use_falls_only=False, num_falls=None):
    """
    Calculate g using gradient method (numerical derivatives).
    
    Parameters:
    -----------
    x, y, time : numpy arrays
        Position and time data
    theta_deg : float
        Incline angle in degrees
    px_to_cm : float
        Pixel to cm conversion
    smooth_window : int
        Savitzky-Golay window size
    smooth_poly : int
        Savitzky-Golay polynomial order
    use_falls_only : bool
        Whether to use only falling segments
    num_falls : int, optional
        Number of falls to use
        
    Returns:
    --------
    dict : Results including time, position, velocity, acceleration, g values
    """
    # Smooth position
    y_smooth = smooth_position(y, window=smooth_window, poly=smooth_poly)
    
    # Compute velocity and acceleration
    vel_y, t_vel = compute_velocity(y_smooth, time)
    acc_y, t_acc = compute_acceleration(vel_y, t_vel)
    
    # If using falls only, extract fall segments
    if use_falls_only:
        fall_segments = detect_falls(vel_y)
        if fall_segments:
            t_fall, _, vel_fall = extract_fall_data(t_vel, y_smooth[:-1], vel_y, 
                                                     fall_segments, num_falls)
            if len(t_fall) > 1:
                acc_y, t_acc = compute_acceleration(vel_fall, t_fall)
    
    # Calculate g
    g_values, _ = calculate_g_from_acceleration(acc_y, theta_deg)
    
    # Compute statistics
    acc_mean, acc_std, acc_stderr = compute_stats(acc_y)
    g_mean, g_std, g_stderr = compute_stats(g_values)
    
    return {
        'time': time,
        'position': y_smooth,
        'velocity': vel_y,
        'velocity_time': t_vel,
        'acceleration': acc_y,
        'acceleration_time': t_acc,
        'g_values': g_values,
        'g_time': t_acc,
        'acc_mean': acc_mean,
        'acc_std': acc_std,
        'acc_stderr': acc_stderr,
        'g_mean': g_mean,
        'g_std': g_std,
        'g_stderr': g_stderr,
        'method': 'Gradient Method'
    }


def linear_fit_method(x, y, time, theta_deg, px_to_cm, smooth_window=5, smooth_poly=2,
                     use_falls_only=False, num_falls=None):
    """
    Calculate g using linear fit to velocity vs time.
    
    Parameters:
    -----------
    x, y, time : numpy arrays
        Position and time data
    theta_deg : float
        Incline angle in degrees
    px_to_cm : float
        Pixel to cm conversion
    smooth_window : int
        Savitzky-Golay window size
    smooth_poly : int
        Savitzky-Golay polynomial order
    use_falls_only : bool
        Whether to use only falling segments
    num_falls : int, optional
        Number of falls to use
        
    Returns:
    --------
    dict : Results including fitted acceleration and g value
    """
    # Smooth position
    y_smooth = smooth_position(y, window=smooth_window, poly=smooth_poly)
    
    # Compute velocity
    vel_y, t_vel = compute_velocity(y_smooth, time)
    
    # If using falls only, extract fall segments
    if use_falls_only:
        fall_segments = detect_falls(vel_y)
        if fall_segments:
            t_fall, _, vel_fall = extract_fall_data(t_vel, y_smooth[:-1], vel_y, 
                                                     fall_segments, num_falls)
            if len(t_fall) > 1:
                t_vel = t_fall
                vel_y = vel_fall
    
    # Linear fit
    if len(t_vel) >= 2:
        coeffs, cov, acc_fit, acc_uncertainty = linear_fit(t_vel, vel_y)
    else:
        acc_fit = np.nan
        acc_uncertainty = np.nan
    
    # Calculate g
    g_value, g_uncertainty = calculate_g_from_acceleration(acc_fit, theta_deg, acc_uncertainty)
    
    # Create g array for consistency
    g_values = np.full_like(vel_y, g_value)
    acc_values = np.full_like(vel_y, acc_fit)
    
    return {
        'time': time,
        'position': y_smooth,
        'velocity': vel_y,
        'velocity_time': t_vel,
        'acceleration': acc_values,
        'acceleration_time': t_vel,
        'g_values': g_values,
        'g_time': t_vel,
        'acc_mean': acc_fit,
        'acc_std': 0.0,
        'acc_stderr': acc_uncertainty,
        'g_mean': g_value,
        'g_std': 0.0,
        'g_stderr': g_uncertainty,
        'method': 'Linear Fit Method'
    }


def quadratic_fit_method(x, y, time, theta_deg, px_to_cm, smooth_window=5, smooth_poly=2,
                        num_falls=3):
    """
    Calculate g using quadratic fit to position vs time for each fall.
    This is the most accurate method for bouncing ball data.

    Parameters:
    -----------
    x, y, time : numpy arrays
        Position and time data
    theta_deg : float
        Incline angle in degrees
    px_to_cm : float
        Pixel to cm conversion
    smooth_window : int
        Savitzky-Golay window size
    smooth_poly : int
        Savitzky-Golay polynomial order
    num_falls : int
        Number of falls to analyze

    Returns:
    --------
    dict : Results including g values from each fall
    """
    # Smooth position
    y_smooth = smooth_position(y, window=smooth_window, poly=smooth_poly)

    # Compute velocity for fall detection
    vel_y, _ = compute_velocity(y_smooth, time)

    # Detect falls
    fall_segments = detect_falls(vel_y)

    if not fall_segments:
        return {
            'time': time,
            'position': y_smooth,
            'g_values': np.array([]),
            'g_mean': np.nan,
            'g_std': np.nan,
            'g_stderr': np.nan,
            'method': 'Quadratic Fit Method',
            'fall_segments': []
        }

    # Analyze each fall
    g_values_per_fall = []
    g_uncertainties = []

    for i, (start, end) in enumerate(fall_segments[:num_falls]):
        t_segment = time[start:end]
        y_segment = y_smooth[start:end]

        if len(t_segment) < 5:  # Need at least 5 points for quadratic fit
            continue

        # Quadratic fit
        coeffs, cov, acc, acc_unc = quadratic_fit(t_segment, y_segment)

        # Calculate g
        g_val, g_unc = calculate_g_from_acceleration(acc, theta_deg, acc_unc)

        g_values_per_fall.append(abs(g_val))
        g_uncertainties.append(g_unc)

    # Compute statistics
    if g_values_per_fall:
        g_array = np.array(g_values_per_fall)
        g_mean, g_std, g_stderr = compute_stats(g_array)
    else:
        g_mean = g_std = g_stderr = np.nan
        g_array = np.array([])

    return {
        'time': time,
        'position': y_smooth,
        'velocity': vel_y,
        'g_values': g_array,
        'g_uncertainties': g_uncertainties,
        'g_mean': g_mean,
        'g_std': g_std,
        'g_stderr': g_stderr,
        'fall_segments': fall_segments[:num_falls],
        'num_falls_analyzed': len(g_values_per_fall),
        'method': 'Quadratic Fit Method'
    }


def analyze_trial(file_path, theta_deg, px_to_cm, method='quadratic',
                 smooth_window=5, smooth_poly=2, use_falls_only=True,
                 num_falls=3):
    """
    Analyze a single trial file.

    Parameters:
    -----------
    file_path : str
        Path to trial CSV file
    theta_deg : float
        Incline angle in degrees
    px_to_cm : float
        Pixel to cm conversion
    method : str
        Analysis method: 'quadratic', 'linear', or 'gradient'
    smooth_window : int
        Savitzky-Golay window size
    smooth_poly : int
        Savitzky-Golay polynomial order
    use_falls_only : bool
        Whether to use only falling segments (for gradient/linear methods)
    num_falls : int
        Number of falls to analyze

    Returns:
    --------
    dict : Analysis results
    """
    from data_loader import load_raw_data

    # Load data
    x, y, time = load_raw_data(file_path, px_to_cm)

    # Choose method
    if method == 'quadratic':
        results = quadratic_fit_method(x, y, time, theta_deg, px_to_cm,
                                      smooth_window, smooth_poly, num_falls)
    elif method == 'linear':
        results = linear_fit_method(x, y, time, theta_deg, px_to_cm,
                                   smooth_window, smooth_poly, use_falls_only, num_falls)
    elif method == 'gradient':
        results = gradient_method(x, y, time, theta_deg, px_to_cm,
                                 smooth_window, smooth_poly, use_falls_only, num_falls)
    else:
        raise ValueError(f"Unknown method: {method}")

    return results

