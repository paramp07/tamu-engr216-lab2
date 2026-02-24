# Motion Analysis Application

An interactive Python application for analyzing motion tracking data to calculate gravitational acceleration.

## Features

### Analysis Methods
- **Quadratic Fit Method** (Recommended for bouncing objects)
  - Fits parabolic trajectory to each fall segment
  - Most accurate for inclined plane experiments
  - Provides uncertainty estimates from covariance

- **Linear Fit Method**
  - Fits linear model to velocity vs time
  - Good for constant acceleration scenarios

- **Gradient Method**
  - Numerical differentiation approach
  - Fast but more sensitive to noise

### Capabilities
- ✅ Interactive command-line interface
- ✅ Automatic fall detection and segmentation
- ✅ Customizable smoothing parameters
- ✅ Outlier removal options
- ✅ Multi-trial comparison
- ✅ Comprehensive visualization
- ✅ Markdown report generation
- ✅ CSV data export

## Directory Structure

```
app/
├── main.py              # Interactive application entry point
├── src/                 # Source code modules
│   ├── data_loader.py   # Data loading and cleaning
│   ├── physics_calc.py  # Physics calculations
│   ├── fall_detector.py # Fall detection algorithms
│   ├── stats_utils.py   # Statistical analysis
│   ├── analysis_methods.py  # Analysis methods
│   ├── plotting.py      # Visualization functions
│   └── report_generator.py  # Report generation
├── trials/              # Raw trial data (CSV files)
├── cleaned/             # Cleaned trial data
├── processed/           # Processed data with calculations
└── results/             # Analysis reports and plots
    └── plots/           # Generated plots
```

## Installation

### Requirements
- Python 3.7+
- NumPy
- SciPy
- Matplotlib

### Install Dependencies
```bash
pip install numpy scipy matplotlib
```

## Usage

### Quick Start

1. **Navigate to app directory:**
   ```bash
   cd app
   ```

2. **Run the application:**
   ```bash
   python main.py
   ```

3. **Follow the interactive prompts:**
   - Clean raw data (first time only)
   - Configure analysis parameters
   - Select output options
   - Analyze trials

### Workflow

#### 1. Clean Data
- Removes rows with missing values
- Validates required columns
- Saves to `cleaned/` folder

#### 2. Configure Analysis
- **Experimental Parameters:**
  - Incline angle (θ)
  - Pixel to cm conversion factor

- **Analysis Method:**
  - Quadratic fit (best for bouncing)
  - Linear fit
  - Gradient method

- **Smoothing:**
  - Savitzky-Golay window size
  - Polynomial order

- **Fall Analysis:**
  - Number of falls to analyze
  - Outlier removal threshold

#### 3. Configure Output
- **Plots:**
  - Position vs time
  - Velocity vs time
  - Acceleration vs time
  - Falling segments highlighted
  - g convergence plot
  - Multi-trial comparison

- **Reports:**
  - Markdown summary reports
  - Console output
  - CSV data export

#### 4. Analyze
- Single trial analysis
- Multi-trial batch processing
- Automatic comparison and aggregation

## Example Session

```
======================================================================
                   MOTION ANALYSIS APPLICATION
               Gravitational Acceleration Calculator
======================================================================

MAIN MENU
======================================================================

1. Clean raw trial data
2. Analyze single trial
3. Analyze all trials
4. Exit

Enter choice (1-4): 1

----------------------------------------------------------------------
DATA CLEANING
----------------------------------------------------------------------

Found 4 trial file(s)
Clean all trial files? (y/n): y
  trial1.csv: 245 valid rows → cleaned/cleaned_trial1.csv
  trial2.csv: 238 valid rows → cleaned/cleaned_trial2.csv
  trial3.csv: 251 valid rows → cleaned/cleaned_trial3.csv
  trial4.csv: 242 valid rows → cleaned/cleaned_trial4.csv

✓ All files cleaned and saved to 'cleaned/' folder

...

Enter choice (1-4): 3

----------------------------------------------------------------------
ANALYSIS CONFIGURATION
----------------------------------------------------------------------

--- Experimental Parameters ---
Incline angle (degrees) (default: 3.6): 
Pixel to CM conversion factor (default: 0.0967): 

--- Analysis Method ---
Select analysis method:
  1. Quadratic Fit (Best for bouncing)
  2. Linear Fit
  3. Gradient Method
Enter choice (1-3): 1

...
```

## Output Files

### Reports (`results/`)
- `{trial_name}_report.md` - Individual trial reports
- `multi_trial_summary.md` - Aggregate statistics

### Plots (`results/plots/`)
- `{trial_name}_position.png`
- `{trial_name}_velocity.png`
- `{trial_name}_acceleration.png`
- `{trial_name}_falls.png`
- `{trial_name}_convergence.png`
- `multi_trial_comparison.png`
- `multi_trial_barchart.png`

### Processed Data (`processed/`)
- `{trial_name}_processed.csv` - Full kinematic data

## Tips for Best Results

1. **Use Quadratic Fit Method** for bouncing ball experiments
2. **Analyze first 3 falls** before bounces degrade quality
3. **Enable outlier removal** with threshold ~20 m/s²
4. **Use odd window sizes** for Savitzky-Golay filter (5 or 7)
5. **Compare multiple trials** to identify systematic errors

## Troubleshooting

### "No CSV files found"
- Ensure trial data is in `trials/` folder
- Run "Clean raw trial data" first

### "Error: 'cleaned' folder not found"
- Run data cleaning (Option 1) before analysis

### Poor g values
- Check incline angle measurement
- Verify pixel-to-cm calibration
- Try different smoothing parameters
- Use only first few falls

## License

Educational use - ENGR2 Lab Project

## Author

Motion Analysis Team - Spring 2026

