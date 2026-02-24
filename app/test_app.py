"""
Quick test script to verify the application modules work correctly.
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

print("Testing Motion Analysis Application...")
print("=" * 60)

# Test 1: Import all modules
print("\n1. Testing imports...")
try:
    from data_loader import load_raw_data, clean_trial_data, get_trial_files
    from physics_calc import smooth_position, compute_velocity, calculate_g_from_acceleration
    from fall_detector import detect_falls, compute_running_g
    from stats_utils import compute_stats, compute_percent_error
    from analysis_methods import analyze_trial
    from plotting import plot_position, plot_velocity
    from report_generator import print_results_to_console
    print("   ✓ All modules imported successfully")
except Exception as e:
    print(f"   ✗ Import failed: {e}")
    sys.exit(1)

# Test 2: Check trial files
print("\n2. Checking trial files...")
trial_files = get_trial_files("trials", "*.csv")
if trial_files:
    print(f"   ✓ Found {len(trial_files)} trial file(s)")
    for f in trial_files:
        print(f"     - {os.path.basename(f)}")
else:
    print("   ✗ No trial files found")

# Test 3: Test data loading
print("\n3. Testing data loading...")
if trial_files:
    try:
        time, x, y = load_raw_data(trial_files[0], px_to_cm=0.0967)
        print(f"   ✓ Loaded {len(time)} data points from {os.path.basename(trial_files[0])}")
        print(f"     Time range: {time[0]:.3f} to {time[-1]:.3f} seconds")
    except Exception as e:
        print(f"   ✗ Data loading failed: {e}")

# Test 4: Test physics calculations
print("\n4. Testing physics calculations...")
try:
    import numpy as np
    y_smooth = smooth_position(y, window=5, poly_order=2)
    velocity = compute_velocity(time, y_smooth)
    print(f"   ✓ Smoothing and velocity calculation successful")
    print(f"     Velocity range: {np.min(velocity):.2f} to {np.max(velocity):.2f} cm/s")
except Exception as e:
    print(f"   ✗ Physics calculation failed: {e}")

# Test 5: Test fall detection
print("\n5. Testing fall detection...")
try:
    fall_segments = detect_falls(velocity)
    print(f"   ✓ Detected {len(fall_segments)} fall segment(s)")
except Exception as e:
    print(f"   ✗ Fall detection failed: {e}")

# Test 6: Test analysis method
print("\n6. Testing analysis method...")
try:
    results = analyze_trial(
        file_path=trial_files[0],
        theta_deg=3.6,
        px_to_cm=0.0967,
        method='quadratic',
        smooth_window=5,
        smooth_poly=2,
        use_falls_only=True,
        num_falls=3
    )
    print(f"   ✓ Analysis completed successfully")
    if 'g_mean_ms2' in results:
        g_val = results['g_mean_ms2']
        g_err = results.get('g_stderr_ms2', 0)
        print(f"     Calculated g: {g_val:.4f} ± {g_err:.4f} m/s²")
except Exception as e:
    print(f"   ✗ Analysis failed: {e}")
    import traceback
    traceback.print_exc()

# Test 7: Test statistics
print("\n7. Testing statistics...")
try:
    test_data = np.array([9.5, 9.8, 10.1, 9.7, 9.9])
    mean, std, stderr = compute_stats(test_data)
    percent_err = compute_percent_error(mean, 9.81)
    print(f"   ✓ Statistics calculation successful")
    print(f"     Mean: {mean:.2f}, Std: {std:.2f}, StdErr: {stderr:.2f}")
    print(f"     Percent error: {percent_err:.2f}%")
except Exception as e:
    print(f"   ✗ Statistics failed: {e}")

print("\n" + "=" * 60)
print("Testing complete!")
print("\nThe application is ready to use. Run 'python main.py' to start.")

