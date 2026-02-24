"""
Physics calculations for motion analysis.
"""
import numpy as np
from scipy.signal import savgol_filter


def smooth_position(position, window=5, poly=2):
    """
    Smooth position data using Savitzky-Golay filter.
    
    Parameters:
    -----------
    position : numpy array
        Position data
    window : int
        Window length (must be odd)
    poly : int
        Polynomial order
        
    Returns:
    --------
    numpy array : Smoothed position
    """
    if len(position) < window:
        return position
    return savgol_filter(position, window_length=window, polyorder=poly)


def compute_velocity(position, time):
    """
    Compute velocity from position and time.
    
    Parameters:
    -----------
    position : numpy array
        Position data
    time : numpy array
        Time data
        
    Returns:
    --------
    velocity, time_mid : numpy arrays
        Velocity and corresponding time points
    """
    vel = np.gradient(position, time)
    return vel, time


def compute_velocity_diff(position, time):
    """
    Compute velocity using finite differences.
    
    Parameters:
    -----------
    position : numpy array
        Position data
    time : numpy array
        Time data
        
    Returns:
    --------
    velocity, time_mid : numpy arrays
        Velocity and corresponding midpoint times
    """
    vel = np.diff(position) / np.diff(time)
    time_mid = (time[:-1] + time[1:]) / 2
    return vel, time_mid


def compute_acceleration(velocity, time):
    """
    Compute acceleration from velocity and time.
    
    Parameters:
    -----------
    velocity : numpy array
        Velocity data
    time : numpy array
        Time data
        
    Returns:
    --------
    acceleration, time_mid : numpy arrays
        Acceleration and corresponding time points
    """
    acc = np.gradient(velocity, time)
    return acc, time


def compute_acceleration_diff(velocity, time):
    """
    Compute acceleration using finite differences.
    
    Parameters:
    -----------
    velocity : numpy array
        Velocity data
    time : numpy array
        Time data
        
    Returns:
    --------
    acceleration, time_mid : numpy arrays
        Acceleration and corresponding midpoint times
    """
    acc = np.diff(velocity) / np.diff(time)
    time_mid = (time[:-1] + time[1:]) / 2
    return acc, time_mid


def calculate_g_from_acceleration(acceleration, theta_deg, acc_uncertainty=None):
    """
    Calculate gravitational acceleration from measured acceleration.
    
    Parameters:
    -----------
    acceleration : float or numpy array
        Measured acceleration (cm/s²)
    theta_deg : float
        Incline angle in degrees
    acc_uncertainty : float or numpy array, optional
        Uncertainty in acceleration
        
    Returns:
    --------
    g, g_uncertainty : float or numpy array
        Calculated g and its uncertainty (cm/s²)
    """
    theta_rad = np.deg2rad(theta_deg)
    g = acceleration / np.sin(theta_rad)
    
    if acc_uncertainty is not None:
        g_uncertainty = acc_uncertainty / np.sin(theta_rad)
        return g, g_uncertainty
    
    return g, None


def quadratic_fit(time, position):
    """
    Fit quadratic polynomial to position-time data.
    
    Parameters:
    -----------
    time : numpy array
        Time data
    position : numpy array
        Position data
        
    Returns:
    --------
    coeffs, cov, acceleration, acc_uncertainty : tuple
        Polynomial coefficients, covariance matrix, acceleration, and uncertainty
    """
    # Shift time for numerical stability
    t_shifted = time - time[0]
    
    # Quadratic fit with covariance
    coeffs, cov = np.polyfit(t_shifted, position, 2, cov=True)
    
    # Extract acceleration: y = a*t² + b*t + c → a_y = 2*a
    acceleration = 2 * coeffs[0]
    acc_uncertainty = 2 * np.sqrt(cov[0, 0])
    
    return coeffs, cov, acceleration, acc_uncertainty


def linear_fit(time, velocity):
    """
    Fit linear polynomial to velocity-time data.
    
    Parameters:
    -----------
    time : numpy array
        Time data
    velocity : numpy array
        Velocity data
        
    Returns:
    --------
    coeffs, cov, acceleration, acc_uncertainty : tuple
        Polynomial coefficients, covariance matrix, acceleration, and uncertainty
    """
    coeffs, cov = np.polyfit(time, velocity, 1, cov=True)
    
    # Slope is acceleration
    acceleration = coeffs[0]
    acc_uncertainty = np.sqrt(cov[0, 0])
    
    return coeffs, cov, acceleration, acc_uncertainty

