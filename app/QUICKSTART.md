# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Navigate to App Directory
```bash
cd app
```

### Step 2: Run the Application
```bash
python main.py
```

### Step 3: Follow the Menu

#### First Time Setup
1. Select **Option 1** - Clean raw trial data
2. Confirm to clean all files

#### Analyze Trials
1. Select **Option 3** - Analyze all trials
2. Configure analysis:
   - Incline angle: `3.6` (default)
   - Pixel to CM: `0.0967` (default)
   - Method: **Quadratic Fit** (Option 1)
   - Window size: `5` (default)
   - Polynomial order: `2` (default)
   - Number of falls: `3` (default)
   - Remove outliers: `y`
   - Outlier threshold: `20` (default)

3. Configure output:
   - Display plots: `y` (to see results)
   - Save plots: `y` (to keep files)
   - Select all plot types: `y` to each
   - Generate report: `y`
   - Print console: `y`
   - Save processed: `y`

4. Wait for analysis to complete
5. View comparison plots when prompted

## 📊 What You'll Get

### Console Output
- Real-time analysis progress
- Statistical results for each trial
- Multi-trial comparison table
- Aggregate statistics

### Files Created

#### `cleaned/` folder
- `cleaned_trial1.csv`
- `cleaned_trial2.csv`
- `cleaned_trial3.csv`
- `cleaned_trial4.csv`

#### `processed/` folder
- `cleaned_trial1_processed.csv`
- `cleaned_trial2_processed.csv`
- `cleaned_trial3_processed.csv`
- `cleaned_trial4_processed.csv`

#### `results/` folder
- `cleaned_trial1_report.md`
- `cleaned_trial2_report.md`
- `cleaned_trial3_report.md`
- `cleaned_trial4_report.md`
- `multi_trial_summary.md`

#### `results/plots/` folder
- Individual trial plots (position, velocity, acceleration, falls, convergence)
- `multi_trial_comparison.png`
- `multi_trial_barchart.png`

## 💡 Tips

### For Best Results
- ✅ Use **Quadratic Fit** method for bouncing ball data
- ✅ Analyze **first 3 falls** only
- ✅ Enable **outlier removal**
- ✅ Keep default smoothing parameters (5, 2)

### Common Issues

**"No CSV files found"**
→ Make sure you're in the `app/` directory

**"cleaned folder not found"**
→ Run Option 1 (Clean data) first

**Plots not showing**
→ Make sure matplotlib backend is configured
→ Try saving plots instead of displaying

## 🎯 Example Results

After running the analysis, you should see output like:

```
============================================================
ANALYSIS RESULTS
============================================================

Trial: cleaned_trial1
Method: Quadratic Fit Method

------------------------------------------------------------
ACCELERATION
------------------------------------------------------------
Mean Y-Acceleration: 3.4324 ± 0.5583 cm/s²

------------------------------------------------------------
GRAVITATIONAL ACCELERATION (g)
------------------------------------------------------------
Calculated g: 8.7234 ± 1.2456 m/s²
Expected g:   9.81 m/s²
Percent Error: 11.08%

============================================================
```

## 📖 Next Steps

1. Review individual trial reports in `results/`
2. Check multi-trial summary for aggregate statistics
3. Examine plots in `results/plots/`
4. Analyze processed data in `processed/` folder

## 🔧 Advanced Usage

### Analyze Single Trial
- Select **Option 2** from main menu
- Choose specific trial to analyze
- Useful for detailed investigation

### Custom Parameters
- Adjust incline angle if different from 3.6°
- Modify pixel-to-cm conversion for different calibration
- Try different analysis methods to compare
- Experiment with smoothing parameters

### Batch Processing
- Place all trial CSVs in `trials/` folder
- Run Option 1 to clean all at once
- Run Option 3 to analyze all trials
- Get automatic comparison and aggregation

## ❓ Need Help?

See full documentation in `README.md`

