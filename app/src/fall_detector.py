"""
Fall detection and segmentation utilities.
"""
import numpy as np
from scipy.signal import argrelextrema


def detect_falls(velocity, min_length=5):
    """
    Detect falling segments from velocity data.
    
    Parameters:
    -----------
    velocity : numpy array
        Velocity data (negative = falling)
    min_length : int
        Minimum length of a fall segment
        
    Returns:
    --------
    list of tuples : List of (start_index, end_index) for each fall
    """
    falling_mask = velocity < 0
    fall_segments = []
    start = None
    
    for i in range(len(falling_mask)):
        if falling_mask[i] and start is None:
            start = i
        elif not falling_mask[i] and start is not None:
            if i - start >= min_length:  # Only keep falls longer than min_length
                fall_segments.append((start, i))
            start = None
    
    # Handle case where fall extends to end
    if start is not None and len(falling_mask) - start >= min_length:
        fall_segments.append((start, len(falling_mask)))
    
    return fall_segments


def extract_fall_data(time, position, velocity, fall_segments, num_falls=None):
    """
    Extract data from specific fall segments.
    
    Parameters:
    -----------
    time : numpy array
        Time data
    position : numpy array
        Position data
    velocity : numpy array
        Velocity data
    fall_segments : list of tuples
        List of (start, end) indices
    num_falls : int, optional
        Number of falls to use (default: all)
        
    Returns:
    --------
    t_fall, pos_fall, vel_fall : numpy arrays
        Concatenated data from selected falls
    """
    if num_falls is not None:
        segments_to_use = fall_segments[:num_falls]
    else:
        segments_to_use = fall_segments
    
    t_fall = []
    pos_fall = []
    vel_fall = []
    
    for start, end in segments_to_use:
        t_fall.extend(time[start:end])
        pos_fall.extend(position[start:end])
        vel_fall.extend(velocity[start:end])
    
    return np.array(t_fall), np.array(pos_fall), np.array(vel_fall)


def get_fall_segment(time, position, fall_segments, fall_index=0):
    """
    Get a single fall segment.
    
    Parameters:
    -----------
    time : numpy array
        Time data
    position : numpy array
        Position data
    fall_segments : list of tuples
        List of (start, end) indices
    fall_index : int
        Which fall to extract (0-indexed)
        
    Returns:
    --------
    t_segment, pos_segment : numpy arrays
        Time and position for the selected fall
    """
    if fall_index >= len(fall_segments):
        return np.array([]), np.array([])
    
    start, end = fall_segments[fall_index]
    return time[start:end], position[start:end]


def detect_bounces(position_smooth):
    """
    Detect bounce points (local minima) in position data.
    
    Parameters:
    -----------
    position_smooth : numpy array
        Smoothed position data
        
    Returns:
    --------
    numpy array : Indices of bounce points
    """
    min_indices = argrelextrema(position_smooth, np.less)[0]
    return min_indices


def compute_running_g(time, position, theta_deg, min_points=5):
    """
    Compute running estimate of g as more data is included.
    
    Parameters:
    -----------
    time : numpy array
        Time data for a single fall
    position : numpy array
        Position data for a single fall
    theta_deg : float
        Incline angle in degrees
    min_points : int
        Minimum points needed for fit
        
    Returns:
    --------
    t_running, g_running : numpy arrays
        Time points and corresponding g estimates
    """
    from physics_calc import quadratic_fit, calculate_g_from_acceleration
    
    theta_rad = np.deg2rad(theta_deg)
    g_running = []
    t_running = []
    
    for k in range(min_points, len(time)):
        t_sub = time[:k]
        pos_sub = position[:k]
        
        # Shift time for stability
        t_shifted = t_sub - t_sub[0]
        
        # Quadratic fit
        coeffs = np.polyfit(t_shifted, pos_sub, 2)
        a = 2 * coeffs[0]
        
        # Calculate g
        g_val = abs(a / np.sin(theta_rad))
        g_running.append(g_val)
        t_running.append(time[k])
    
    return np.array(t_running), np.array(g_running)


def remove_outliers(data, threshold):
    """
    Remove outliers from data by setting them to NaN.
    
    Parameters:
    -----------
    data : numpy array
        Data to filter
    threshold : float
        Maximum allowed value
        
    Returns:
    --------
    numpy array : Data with outliers replaced by NaN
    """
    return np.where(np.abs(data) > threshold, np.nan, data)

