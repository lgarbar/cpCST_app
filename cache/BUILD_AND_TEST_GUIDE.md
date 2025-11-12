# Build and Test Guide for StimuliLauncher

## Summary of Fixes

Three critical issues have been fixed in this version:

1. **Directory Generation Issue**: Fixed missing `sys` and `os` imports in `CST_Utility_Functions.py` that prevented proper path calculation for frozen apps
2. **Working Directory Issue**: Updated `run_stim.py` to set the working directory to MoBI root before launching the task
3. **Window Closure Issue**: Improved `run_cst_task.py` window cleanup with better error handling and more attempts

## Files Modified

1. `CST_Utility_Functions.py`
   - Added `import os` and `import sys`
   - Added `get_resource_path()` function for resource location in frozen apps

2. `run_stim.py`
   - Enhanced `launch_cpCST()` to set working directory via `os.chdir(mobi_root)`
   - Improved path calculation for macOS app bundles
   - Updated directory creation in `MainMenu()` to match frozen app paths

3. `run_cst_task.py`
   - Improved window cleanup from 3 to 5 retry attempts
   - Better error handling during cleanup
   - More verbose logging for debugging

## Step 1: Clean Previous Build

```bash
cd /Users/danielgarcia-barnett/Desktop/MoBI/Stimuli
rm -rf build dist *.spec.bak
```

## Step 2: Build the App

```bash
./build_app.sh
```

The build process will:
- Use PyInstaller to create the frozen app
- Bundle all dependencies (PsychoPy, pygame, pygaze, etc.)
- Include all `.par` parameter files
- Create the macOS app bundle at `dist/StimuliLauncher.app`

**Expected output at the end:**
```
==========================================
Build complete!
==========================================

The app should be located at:
  dist/StimuliLauncher.app

To test the app, run:
  open dist/StimuliLauncher.app
```

## Step 3: Launch and Test the App

```bash
open dist/StimuliLauncher.app
```

### Test Scenario

1. **Launcher Window Opens**: You should see the GUI with ID, Visit, Run, and Task fields
2. **Enter Test Data**:
   - ID: `TEST`
   - Visit: `TEST`
   - Run: `1`
   - Task: `cpCST`
3. **Click Launch**: 
   - The launcher should show "Record start time in LSL Stream checklist" popup
   - After clicking OK, the GUI should close
   - The task should start automatically
4. **Run Task**:
   - Practice task should display instructions
   - Calibration task should run
   - CPT (main) task should run
5. **Task Completion**:
   - PsychoPy window should close gracefully
   - You should see "Task completed successfully" in the console
   - The launcher should reappear
6. **Verify Files Were Saved**:
   ```bash
   ls -lah /Users/danielgarcia-barnett/Desktop/MoBI/Output/sub-TEST/ses-TEST/raw/
   ```
   You should see:
   - `sub-TEST_ses-TEST_task-CPTCalibrate_run-1_events.csv`
   - `sub-TEST_ses-TEST_task-CPT_run-1_events.csv`
   - `calibration_lambdas.csv`

## Step 4: Verify Directory Creation

Check that the directory was created properly:

```bash
# Should show the Output directory with subdirectories
find /Users/danielgarcia-barnett/Desktop/MoBI/Output/sub-TEST -type f -name "*.csv" | head -10
```

Expected output:
```
/Users/danielgarcia-barnett/Desktop/MoBI/Output/sub-TEST/ses-TEST/raw/sub-TEST_ses-TEST_task-CPTCalibrate_run-1_events.csv
/Users/danielgarcia-barnett/Desktop/MoBI/Output/sub-TEST/ses-TEST/raw/calibration_lambdas.csv
/Users/danielgarcia-barnett/Desktop/MoBI/Output/sub-TEST/ses-TEST/raw/sub-TEST_ses-TEST_task-CPT_run-1_events.csv
```

## Troubleshooting

### App Won't Start
- Check the system console for errors: `log stream --level debug`
- Ensure all dependencies are installed in the build environment

### Directory Not Created
- The working directory may not be set correctly
- Check that `mobi_root` path calculation is correct
- Verify app bundle structure: `ls -la dist/StimuliLauncher.app/Contents/MacOS/`

### Files Not Saving
- Check file permissions on the Output directory
- Verify absolute paths are being used (not relative)
- Look for error messages in the console about file writes

### Window Won't Close
- The window cleanup code now has better error handling
- If still hanging, try forcing quit with `cmd+q` or `killall StimuliLauncher`
- Check console output for cleanup messages

## Running from Command Line (for debugging)

If you want to run from terminal to see console output:

```bash
/Users/danielgarcia-barnett/Desktop/MoBI/Stimuli/dist/StimuliLauncher.app/Contents/MacOS/StimuliLauncher
```

Or with verbose output:
```bash
# In the app bundle
cd /Users/danielgarcia-barnett/Desktop/MoBI/Stimuli/dist/StimuliLauncher.app/Contents/MacOS
./StimuliLauncher 2>&1 | tee launch.log
```

## Verifying the Fixes

The console output should now show:

1. **Path information**:
   ```
   Script directory: [path]
   MoBI root: [path]
   Output base: /Users/danielgarcia-barnett/Desktop/MoBI/Output
   ```

2. **File save confirmation**:
   ```
   Data saved successfully to: /Users/danielgarcia-barnett/Desktop/Output/sub-TEST/ses-TEST/raw/sub-TEST_ses-TEST_task-CPT_run-1_events.csv
   ```

3. **Window cleanup**:
   ```
   Closing windows and cleaning up resources...
   PsychoPy window closed (attempt 1)
   Cleanup complete. Exiting.
   ```

## Success Criteria

✓ All three issues are fixed when:
1. Output directory is created at `/Users/danielgarcia-barnett/Desktop/MoBI/Output/sub-*/ses-*/raw/`
2. CSV files are saved in that directory
3. PsychoPy window closes gracefully without hanging
4. Launcher window reappears after task completes
5. Task can be run multiple times without issues

---

## Next Steps

If everything works as expected:
1. Delete the test files: `rm -rf /Users/danielgarcia-barnett/Desktop/MoBI/Output/sub-TEST`
2. Run with real participant data
3. Monitor console output for any warnings or errors
