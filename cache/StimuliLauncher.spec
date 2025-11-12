# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for StimuliLauncher
This file configures how to bundle the application with all dependencies.
"""

import os
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules, collect_all

# ============================================================================
# Data files to include
# ============================================================================

datas = []

# Include all .par parameter files
par_files = [
    '1D_calib_static_mouse.par',
    '1D_CPT_static_accel.par',
    '1D_CSTCPT_Base.par'
]

for par_file in par_files:
    if os.path.exists(par_file):
        datas.append((par_file, '.'))

# Include all Python task files (they need to be accessible when frozen)
task_files = [
    'run_cst_task.py',
    'CST_StateMachine.py',
    'CST_Calculations.py',
    'CST_Data_Structures.py',
    'CST_DataIO_pygaze.py',
    'CST_Supports.py',
    'CST_Utility_Functions.py',
    'CST_ViewModelPygaze.py',
    'CST_ViewPygaze.py',
    'CST_Accelerometer_01.py',
]

for task_file in task_files:
    if os.path.exists(task_file):
        datas.append((task_file, '.'))

# ============================================================================
# Binary libraries (especially for macOS)
# ============================================================================

binaries = []

# Try to find libfreetype dynamically (works across different conda/env setups)
possible_freetype_paths = [
    '/opt/homebrew/lib/libfreetype.dylib',
    '/opt/homebrew/lib/libfreetype.6.dylib',
    '/usr/local/lib/libfreetype.dylib',
    '/usr/local/lib/libfreetype.6.dylib',
]

# Also try to find it in common conda/miniforge locations
if 'CONDA_PREFIX' in os.environ:
    conda_prefix = os.environ['CONDA_PREFIX']
    possible_freetype_paths.extend([
        os.path.join(conda_prefix, 'lib', 'libfreetype.dylib'),
        os.path.join(conda_prefix, 'lib', 'libfreetype.6.dylib'),
    ])

# Check for miniforge paths
miniforge_paths = [
    '/opt/homebrew/Caskroom/miniforge/base/envs/MoBI/lib/libfreetype.dylib',
    '/opt/homebrew/Caskroom/miniforge/base/envs/MoBI/lib/libfreetype.6.dylib',
]
possible_freetype_paths.extend(miniforge_paths)

for path in possible_freetype_paths:
    if os.path.exists(path):
        binaries.append((path, '.'))

# ============================================================================
# Hidden imports - modules that PyInstaller might miss
# ============================================================================

hiddenimports = [
    # Core dependencies
    'PySimpleGUI',
    'numpy',
    'pandas',
    'serial',
    
    # PsychoPy and related
    'psychopy',
    'psychopy.visual',
    'psychopy.event',
    'psychopy.core',
    'psychopy.hardware',
    'psychopy.data',
    'psychopy.parallel',
    'psychopy.hardware.joystick',
    
    # Pygame
    'pygame',
    'pygame.joystick',
    
    # PyGaze
    'pygaze',
    'pygaze.libscreen',
    'pygaze.libtime',
    'pygaze.libinput',
    'pygaze.liblog',
    'pygaze.display',
    'pygaze.screen',
    'pygaze.keyboard',
    'pygaze.mouse',
    'pygaze.joystick',
    'pygaze.eyetracker',
    'pygaze.time',
    'pygaze.sound',
    
    # Pyglet (used by PsychoPy)
    'pyglet',
    
    # CST task modules
    'CST_StateMachine',
    'CST_Calculations',
    'CST_Data_Structures',
    'CST_DataIO_pygaze',
    'CST_Supports',
    'CST_Utility_Functions',
    'CST_ViewModelPygaze',
    'CST_ViewPygaze',
    'CST_Accelerometer_01',
    
    # Standard library modules that might be needed
    'multiprocessing',
    'argparse',
    'json',
    'pathlib',
]

# Collect all submodules for major packages
hiddenimports += collect_submodules('psychopy')
hiddenimports += collect_submodules('pyglet')
hiddenimports += collect_submodules('pygaze', filter=lambda x: 'test' not in x and 'example' not in x)

# ============================================================================
# Collect data files from packages
# ============================================================================

# PsychoPy data files
psychopy_data = collect_data_files('psychopy')
datas += psychopy_data

# PyGaze data files (fonts, etc.)
pygaze_data = collect_data_files('pygaze')
datas += pygaze_data

# PySimpleGUI data files
try:
    pysimplegui_data = collect_data_files('PySimpleGUI')
    datas += pysimplegui_data
except:
    pass

# Pyglet data files
try:
    pyglet_data = collect_data_files('pyglet')
    datas += pyglet_data
except:
    pass

# ============================================================================
# Collect binaries from packages
# ============================================================================

# Collect all from pygame
pygame_all = collect_all('pygame')
datas += pygame_all[0]
binaries += pygame_all[1]
hiddenimports += pygame_all[2]

# Collect all from psychopy
psychopy_all = collect_all('psychopy')
datas += psychopy_all[0]
binaries += psychopy_all[1]
hiddenimports += psychopy_all[2]

# Collect all from pyglet
try:
    pyglet_all = collect_all('pyglet')
    datas += pyglet_all[0]
    binaries += pyglet_all[1]
    hiddenimports += pyglet_all[2]
except:
    pass

# ============================================================================
# Analysis - what to include in the bundle
# ============================================================================

a = Analysis(
    ['run_stim.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclude test modules to reduce size
        'test',
        'tests',
        'testing',
        'unittest',
        'pytest',
    ],
    noarchive=False,
    optimize=0,
)

# ============================================================================
# Create the PYZ archive
# ============================================================================

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

# ============================================================================
# Create the executable
# ============================================================================

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='StimuliLauncher',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # Compress with UPX if available
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window (GUI app)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

# ============================================================================
# Create the macOS app bundle
# ============================================================================

app = BUNDLE(
    exe,
    name='StimuliLauncher.app',
    icon=None,
    bundle_identifier='com.mobi.stimulilauncher',
)
