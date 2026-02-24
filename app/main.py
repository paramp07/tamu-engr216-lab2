"""
Interactive Motion Analysis Application
Analyzes motion tracking data to calculate gravitational acceleration.
"""
import os
import sys
import numpy as np

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.data_loader import load_raw_data, clean_trial_data, get_trial_files, save_processed_data
from src.analysis_methods import analyze_trial
from src.plotting import (plot_position, plot_velocity, plot_acceleration, 
                     plot_falls_highlighted, plot_g_convergence,
                     plot_multi_trial_comparison, plot_g_bar_chart)
from src.report_generator import generate_trial_report, generate_multi_trial_summary, print_results_to_console
from src.stats_utils import create_summary_dict
from src.fall_detector import detect_falls, compute_running_g


def print_banner():
    """Print application banner."""
    print("\n" + "="*70)
    print(" "*15 + "MOTION ANALYSIS APPLICATION")
    print(" "*10 + "Gravitational Acceleration Calculator")
    print("="*70 + "\n")


def get_yes_no(prompt):
    """Get yes/no input from user."""
    while True:
        response = input(prompt + " (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            return True
        elif response in ['n', 'no']:
            return False
        else:
            print("Please enter 'y' or 'n'")


def get_number(prompt, min_val=None, max_val=None, default=None):
    """Get numeric input from user."""
    while True:
        if default is not None:
            user_input = input(f"{prompt} (default: {default}): ").strip()
            if not user_input:
                return default
        else:
            user_input = input(f"{prompt}: ").strip()
        
        try:
            value = float(user_input)
            if min_val is not None and value < min_val:
                print(f"Value must be >= {min_val}")
                continue
            if max_val is not None and value > max_val:
                print(f"Value must be <= {max_val}")
                continue
            return value
        except ValueError:
            print("Please enter a valid number")


def get_choice(prompt, options):
    """Get choice from list of options."""
    print(f"\n{prompt}")
    for i, option in enumerate(options, 1):
        print(f"  {i}. {option}")
    
    while True:
        try:
            choice = int(input(f"Enter choice (1-{len(options)}): ").strip())
            if 1 <= choice <= len(options):
                return choice - 1
            else:
                print(f"Please enter a number between 1 and {len(options)}")
        except ValueError:
            print("Please enter a valid number")


def clean_data_interactive():
    """Interactive data cleaning."""
    print("\n" + "-"*70)
    print("DATA CLEANING")
    print("-"*70)
    
    trials_folder = "trials"
    cleaned_folder = "cleaned"
    
    if not os.path.exists(trials_folder):
        print(f"Error: '{trials_folder}' folder not found!")
        return
    
    trial_files = get_trial_files(trials_folder, "*.csv")
    
    if not trial_files:
        print(f"No CSV files found in '{trials_folder}' folder")
        return
    
    print(f"\nFound {len(trial_files)} trial file(s)")
    
    if get_yes_no("Clean all trial files?"):
        os.makedirs(cleaned_folder, exist_ok=True)
        
        for file_path in trial_files:
            file_name = os.path.basename(file_path)
            output_path = os.path.join(cleaned_folder, f"cleaned_{file_name}")
            
            num_rows = clean_trial_data(file_path, output_path)
            print(f"  {file_name}: {num_rows} valid rows → {output_path}")
        
        print(f"\n✓ All files cleaned and saved to '{cleaned_folder}/' folder")


def configure_analysis():
    """Get analysis configuration from user."""
    print("\n" + "-"*70)
    print("ANALYSIS CONFIGURATION")
    print("-"*70)
    
    config = {}
    
    # Experimental parameters
    print("\n--- Experimental Parameters ---")
    config['theta_deg'] = get_number("Incline angle (degrees)", min_val=0, max_val=90, default=3.6)
    config['px_to_cm'] = get_number("Pixel to CM conversion factor", min_val=0, default=0.0967)
    
    # Analysis method
    print("\n--- Analysis Method ---")
    methods = ["Quadratic Fit (Best for bouncing)", "Linear Fit", "Gradient Method"]
    method_idx = get_choice("Select analysis method:", methods)
    config['method'] = ['quadratic', 'linear', 'gradient'][method_idx]
    
    # Smoothing parameters
    print("\n--- Smoothing Parameters ---")
    config['smooth_window'] = int(get_number("Savitzky-Golay window size (odd number)", 
                                            min_val=3, default=5))
    if config['smooth_window'] % 2 == 0:
        config['smooth_window'] += 1
        print(f"  Adjusted to {config['smooth_window']} (must be odd)")
    
    config['smooth_poly'] = int(get_number("Savitzky-Golay polynomial order", 
                                          min_val=1, max_val=5, default=2))
    
    # Fall analysis
    if config['method'] != 'quadratic':
        config['use_falls_only'] = get_yes_no("\nAnalyze falling segments only?")
    else:
        config['use_falls_only'] = True
    
    if config['use_falls_only'] or config['method'] == 'quadratic':
        config['num_falls'] = int(get_number("Number of falls to analyze", 
                                            min_val=1, default=3))
    else:
        config['num_falls'] = None
    
    # Outlier removal
    config['remove_outliers'] = get_yes_no("\nRemove outliers?")
    if config['remove_outliers']:
        config['outlier_threshold'] = get_number("Outlier threshold (m/s²)", 
                                                min_val=0, default=20)
    
    return config


def configure_output():
    """Get output configuration from user."""
    print("\n" + "-"*70)
    print("OUTPUT CONFIGURATION")
    print("-"*70)

    config = {}

    # Plots
    print("\n--- Plotting Options ---")
    config['show_plots'] = get_yes_no("Display plots interactively?")
    config['save_plots'] = get_yes_no("Save plots to files?")

    if config['show_plots'] or config['save_plots']:
        print("\nSelect plots to generate:")
        config['plot_position'] = get_yes_no("  - Position vs Time?")
        config['plot_velocity'] = get_yes_no("  - Velocity vs Time?")
        config['plot_acceleration'] = get_yes_no("  - Acceleration vs Time?")
        config['plot_falls'] = get_yes_no("  - Falling segments highlighted?")
        config['plot_convergence'] = get_yes_no("  - g convergence plot?")
    else:
        config['plot_position'] = False
        config['plot_velocity'] = False
        config['plot_acceleration'] = False
        config['plot_falls'] = False
        config['plot_convergence'] = False

    # Reports
    print("\n--- Report Options ---")
    config['generate_report'] = get_yes_no("Generate markdown report?")
    config['print_console'] = get_yes_no("Print results to console?")

    # Data export
    print("\n--- Data Export ---")
    config['save_processed'] = get_yes_no("Save processed data to CSV?")

    return config


def analyze_single_trial(file_path, config, output_config):
    """Analyze a single trial."""
    trial_name = os.path.splitext(os.path.basename(file_path))[0]
    print(f"\n{'='*70}")
    print(f"Analyzing: {trial_name}")
    print(f"{'='*70}")

    # Run analysis
    results = analyze_trial(
        file_path=file_path,
        theta_deg=config['theta_deg'],
        px_to_cm=config['px_to_cm'],
        method=config['method'],
        smooth_window=config['smooth_window'],
        smooth_poly=config['smooth_poly'],
        use_falls_only=config.get('use_falls_only', True),
        num_falls=config.get('num_falls', 3)
    )

    # Add trial name to results
    results['trial_name'] = trial_name

    # Create summary
    if 'acceleration' in results and 'g_values' in results:
        summary = create_summary_dict(
            trial_name=trial_name,
            time=results.get('time', np.array([])),
            position=results.get('position', np.array([])),
            velocity=results.get('velocity', np.array([])),
            acceleration=results.get('acceleration', np.array([])),
            g_values=results.get('g_values', np.array([])),
            theta_deg=config['theta_deg'],
            method_name=results.get('method', 'Unknown')
        )
        results.update(summary)

    # Apply outlier removal if requested
    if config.get('remove_outliers', False) and 'g_values' in results:
        from fall_detector import remove_outliers
        threshold_cms2 = config['outlier_threshold'] * 100  # Convert m/s² to cm/s²
        results['g_values'] = remove_outliers(results['g_values'], threshold_cms2)

        # Recalculate stats
        from stats_utils import compute_stats
        g_mean, g_std, g_stderr = compute_stats(results['g_values'])
        results['g_mean'] = g_mean
        results['g_std'] = g_std
        results['g_stderr'] = g_stderr
        results['g_mean_ms2'] = abs(g_mean) / 100 if not np.isnan(g_mean) else np.nan
        results['g_stderr_ms2'] = g_stderr / 100 if not np.isnan(g_stderr) else np.nan

    # Print to console
    if output_config.get('print_console', True):
        print_results_to_console(results)

    # Generate plots
    if output_config.get('show_plots') or output_config.get('save_plots'):
        generate_plots(results, trial_name, output_config)

    # Generate report
    if output_config.get('generate_report', False):
        os.makedirs('results', exist_ok=True)
        report_path = os.path.join('results', f'{trial_name}_report.md')
        generate_trial_report(results, report_path, config['theta_deg'], config['px_to_cm'])

    # Save processed data
    if output_config.get('save_processed', False):
        save_processed_data_from_results(results, trial_name)

    return results


def generate_plots(results, trial_name, output_config):
    """Generate plots based on configuration."""
    save_plots = output_config.get('save_plots', False)

    if save_plots:
        os.makedirs('results/plots', exist_ok=True)

    # Position plot
    if output_config.get('plot_position', False) and 'time' in results and 'position' in results:
        save_path = f'results/plots/{trial_name}_position.png' if save_plots else None
        x_pos = results.get('x', np.zeros_like(results['position']))
        plot_position(results['time'], x_pos, results['position'],
                     title=f"{trial_name} - Position vs Time", save_path=save_path)

    # Velocity plot
    if output_config.get('plot_velocity', False) and 'velocity' in results:
        save_path = f'results/plots/{trial_name}_velocity.png' if save_plots else None
        vel_time = results.get('velocity_time', results.get('time', np.array([])))
        vel_x = np.zeros_like(results['velocity'])
        plot_velocity(vel_time, vel_x, results['velocity'],
                     title=f"{trial_name} - Velocity vs Time", save_path=save_path)

    # Acceleration plot
    if output_config.get('plot_acceleration', False) and 'acceleration' in results:
        save_path = f'results/plots/{trial_name}_acceleration.png' if save_plots else None
        acc_time = results.get('acceleration_time', results.get('time', np.array([])))
        avg_acc = results.get('acc_mean', None)
        plot_acceleration(acc_time, results['acceleration'], avg_acc,
                         title=f"{trial_name} - Acceleration vs Time", save_path=save_path)

    # Falls highlighted
    if output_config.get('plot_falls', False) and 'fall_segments' in results:
        save_path = f'results/plots/{trial_name}_falls.png' if save_plots else None
        velocity = results.get('velocity', np.array([]))
        plot_falls_highlighted(results['time'], results['position'], velocity,
                              results['fall_segments'],
                              num_falls_used=results.get('num_falls_analyzed'),
                              title=f"{trial_name} - Falling Segments",
                              save_path=save_path)

    # Convergence plot
    if output_config.get('plot_convergence', False) and results.get('method') == 'Quadratic Fit Method':
        if 'fall_segments' in results and len(results['fall_segments']) > 0:
            save_path = f'results/plots/{trial_name}_convergence.png' if save_plots else None

            # Compute running g for first fall
            from physics_calc import smooth_position
            start, end = results['fall_segments'][0]
            t_fall = results['time'][start:end]
            pos_fall = results['position'][start:end]

            t_running, g_running = compute_running_g(t_fall, pos_fall,
                                                     results.get('theta_deg', 3.6))

            plot_g_convergence(t_running, g_running / 100,  # Convert to m/s²
                             title=f"{trial_name} - g Convergence (First Fall)",
                             save_path=save_path)


def save_processed_data_from_results(results, trial_name):
    """Save processed data to CSV."""
    os.makedirs('processed', exist_ok=True)
    output_path = os.path.join('processed', f'{trial_name}_processed.csv')

    # Prepare arrays
    time = results.get('time', np.array([]))
    position = results.get('position', np.array([]))
    velocity = results.get('velocity', np.array([]))
    acceleration = results.get('acceleration', np.array([]))
    g_values = results.get('g_values', np.array([]))

    # Align lengths
    min_len = min(len(time), len(position), len(velocity), len(acceleration), len(g_values))

    if min_len > 0:
        save_processed_data(
            output_path,
            time[:min_len],
            np.zeros(min_len),  # x position (not used)
            position[:min_len],
            np.zeros(min_len),  # x velocity (not used)
            velocity[:min_len],
            np.zeros(min_len),  # x acceleration (not used)
            acceleration[:min_len],
            g_values[:min_len]
        )
        print(f"Processed data saved: {output_path}")


def analyze_multiple_trials(config, output_config):
    """Analyze multiple trials and compare results."""
    cleaned_folder = "cleaned"

    if not os.path.exists(cleaned_folder):
        print(f"\nError: '{cleaned_folder}' folder not found!")
        print("Please clean data first.")
        return

    trial_files = get_trial_files(cleaned_folder, "*.csv")

    if not trial_files:
        print(f"\nNo CSV files found in '{cleaned_folder}' folder")
        return

    print(f"\nFound {len(trial_files)} trial file(s)")
    for i, f in enumerate(trial_files, 1):
        print(f"  {i}. {os.path.basename(f)}")

    # Analyze each trial
    all_results = []
    for file_path in trial_files:
        results = analyze_single_trial(file_path, config, output_config)
        all_results.append(results)

    # Multi-trial comparison
    if len(all_results) > 1:
        print(f"\n{'='*70}")
        print("MULTI-TRIAL COMPARISON")
        print(f"{'='*70}\n")

        # Print summary table
        print(f"{'Trial':<20} {'Method':<20} {'g (m/s²)':<20} {'Error (%)':<10}")
        print("-" * 70)
        for result in all_results:
            trial_name = result.get('trial_name', 'Unknown')
            method = result.get('method', 'Unknown')
            g_val = result.get('g_mean_ms2', np.nan)
            g_err = result.get('g_stderr_ms2', np.nan)
            percent_err = result.get('percent_error', np.nan)

            if not np.isnan(g_val):
                print(f"{trial_name:<20} {method:<20} {g_val:.4f} ± {g_err:.4f}    {percent_err:.2f}%")
            else:
                print(f"{trial_name:<20} {method:<20} {'N/A':<20} {'N/A':<10}")

        # Aggregate statistics
        from stats_utils import compute_stats
        g_values = [r.get('g_mean_ms2', np.nan) for r in all_results]
        g_values = [v for v in g_values if not np.isnan(v)]

        if g_values:
            g_mean, g_std, g_stderr = compute_stats(np.array(g_values))
            print("\n" + "-" * 70)
            print(f"{'AGGREGATE':<20} {'':<20} {g_mean:.4f} ± {g_stderr:.4f}    {abs(g_mean - 9.81)/9.81*100:.2f}%")
            print("-" * 70)

        # Generate comparison plots
        if output_config.get('show_plots') or output_config.get('save_plots'):
            save_plots = output_config.get('save_plots', False)

            if save_plots:
                os.makedirs('results/plots', exist_ok=True)

            # Multi-trial comparison plot
            if get_yes_no("\nGenerate multi-trial comparison plot?"):
                save_path = 'results/plots/multi_trial_comparison.png' if save_plots else None
                plot_multi_trial_comparison(all_results, save_path=save_path)

            # Bar chart
            if get_yes_no("Generate bar chart comparison?"):
                save_path = 'results/plots/multi_trial_barchart.png' if save_plots else None
                plot_g_bar_chart(all_results, save_path=save_path)

        # Generate multi-trial summary report
        if output_config.get('generate_report', False):
            os.makedirs('results', exist_ok=True)
            summary_path = 'results/multi_trial_summary.md'
            generate_multi_trial_summary(all_results, summary_path,
                                        config['theta_deg'], config['px_to_cm'])


def main_menu():
    """Main application menu."""
    print_banner()

    while True:
        print("\n" + "="*70)
        print("MAIN MENU")
        print("="*70)
        print("\n1. Clean raw trial data")
        print("2. Analyze single trial")
        print("3. Analyze all trials")
        print("4. Exit")

        choice = input("\nEnter choice (1-4): ").strip()

        if choice == '1':
            clean_data_interactive()

        elif choice == '2':
            cleaned_folder = "cleaned"
            if not os.path.exists(cleaned_folder):
                print(f"\nError: '{cleaned_folder}' folder not found!")
                print("Please clean data first (Option 1).")
                continue

            trial_files = get_trial_files(cleaned_folder, "*.csv")
            if not trial_files:
                print(f"\nNo CSV files found in '{cleaned_folder}' folder")
                continue

            print(f"\nAvailable trials:")
            for i, f in enumerate(trial_files, 1):
                print(f"  {i}. {os.path.basename(f)}")

            try:
                idx = int(input(f"\nSelect trial (1-{len(trial_files)}): ").strip()) - 1
                if 0 <= idx < len(trial_files):
                    config = configure_analysis()
                    output_config = configure_output()
                    analyze_single_trial(trial_files[idx], config, output_config)
                else:
                    print("Invalid selection")
            except ValueError:
                print("Invalid input")

        elif choice == '3':
            config = configure_analysis()
            output_config = configure_output()
            analyze_multiple_trials(config, output_config)

        elif choice == '4':
            print("\nThank you for using Motion Analysis Application!")
            print("="*70 + "\n")
            break

        else:
            print("\nInvalid choice. Please enter 1-4.")


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\nApplication interrupted by user.")
        print("="*70 + "\n")
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()
        print("="*70 + "\n")


