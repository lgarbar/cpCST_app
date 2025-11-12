# Frozen App Build Fixes

## Issues Addressed

This document summarizes the fixes applied to resolve three issues with the frozen PyInstaller app:

1. **Directory not being generated** - Output files weren't being saved because the path calculation was incorrect for frozen apps
2. **Files not being saved** - Working directory issues prevented proper file output
3. **Window not closing gracefully** - PsychoPy windows were not closing properly on exit

## Root Causes

1. **Missing imports in `CST_Utility_Functions.py`**: The functions `sys` and `os` weren't imported at the module level, causing the frozen app path detection to fail
2. **Missing `get_resource_path()` function**: The code was calling this function but it wasn't defined in the module
3. **Working directory not set**: The frozen app wasn't changing to the correct working directory before running the task
4. **Incomplete window cleanup**: The cleanup code didn't properly close PsychoPy windows

## Changes Made

### 1. `CST_Utility_Functions.py`

**Added imports:**
```python
import os
import sys
```

**Added `get_resource_path()` function:**
```python
def get_resource_path(relative_path):
    """
    Get absolute path to resource, works for dev and for PyInstaller.
    When running as a frozen app, PyInstaller stores files in a temp folder
    and sets _MEIPASS. Otherwise, use the script directory.
    """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except AttributeError:
        # Running as a normal script
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)
```

This allows the module to properly locate resources when running as a frozen app.

### 2. `run_stim.py`

**Enhanced `launch_cpCST()` function:**
- Now explicitly sets the working directory to the MoBI root when running as a frozen app
- On macOS, it correctly calculates the path from the app bundle structure
- This ensures that all relative paths and file saves work correctly

**Key improvements:**
- Sets `os.chdir(mobi_root)` before importing and running the task
- Uses proper macOS app bundle path calculation: `executable -> Contents -> MacOS -> (up to .app) -> parent`

### 3. `run_cst_task.py`

**Improved window cleanup:**
- Increased retry attempts from 3 to 5 for window closure
- Added more verbose logging to track cleanup progress
- Improved error handling during cleanup operations
- Added delays between attempts to allow resources to be freed

## Testing the Fix

To rebuild and test the app:

```bash
cd /Users/danielgarcia-barnett/Desktop/MoBI/Stimuli
./build_app.sh
```

Then run the app:
```bash
open dist/StimuliLauncher.app
```

## Expected Behavior After Fix

1. ✓ Output directories are created correctly under `Output/sub-{id}/ses-{visit}/raw/`
2. ✓ Data files are saved with the correct absolute paths
3. ✓ PsychoPy windows close gracefully on task completion
4. ✓ The app returns control to the launcher window after task completes
5. ✓ No frozen process hangs or resource leaks

## Notes

- The fixes maintain backward compatibility with running the app directly via `python run_stim.py`
- All task logic, instructions, and behavior remain unchanged
- The changes only affect the app initialization, working directory management, and cleanup
