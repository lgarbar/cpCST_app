#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Jan 11 16:25:50 2022
@author: jcloud
"""

import PySimpleGUI as sg
import subprocess
import os
import sys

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

def is_frozen():
    """Check if running as a PyInstaller frozen app."""
    return hasattr(sys, '_MEIPASS')

tasks = ['cpCST', 'cpCSTLITE', 'tracksanity']

def create_layout(id_val='', visit_val='', run_val='', task_val=''):
    """Create a fresh layout for the GUI window."""
    return [
        [sg.Text('ID', font=('Verdana', 12)), sg.Input(id_val, key='id', font=('Verdana', 12))],
        [sg.Text('Visit', font=('Verdana', 12)), sg.Input(visit_val, key='visit', font=('Verdana', 12))],
        [sg.Text('Run', font=('Verdana', 12)), sg.Input(run_val, key='run', font=('Verdana', 12))],
        [sg.Combo(tasks, default_value=task_val, key='task', font=('Verdana', 12))],
        [sg.Button('Launch', font=('Verdana', 12)), sg.Button('Close', font=('Verdana', 12))]
    ]

def launch_cpCST(subid, visit, run, cstLITE=False):
    """
    Launch the PsychoPy task in a separate Python process and wait for it to finish.
    Works both as a normal script and as a frozen PyInstaller app.
    """
    # Build command arguments
    cmd_args = ["--subid", subid, "--visit", visit, "--run", run]
    if cstLITE:
        cmd_args += ["--num_cal_trials", "5", "--cpt_secs_dur", "300"]
    
    if is_frozen():
        # When frozen, we can't execute .py files with sys.executable (it's the frozen binary)
        # Since the GUI is already closed, we can directly import and call the function
        # All modules are bundled, so imports will work
        os.environ['RUN_CST_TASK_ONLY'] = '1'
        
        # Save original sys.argv
        original_argv = sys.argv.copy()
        
        # Set working directory to the MoBI root so relative paths resolve correctly
        # This is critical for frozen apps to find output directory
        if sys.platform == 'darwin':
            # macOS app bundle - executable is in Contents/MacOS/
            # We want the directory that contains the .app bundle
            executable_path = os.path.abspath(sys.executable)
            # Go up: MacOS -> Contents -> .app -> parent directory
            mobi_root = os.path.dirname(os.path.dirname(os.path.dirname(executable_path)))
        else:
            executable_path = os.path.abspath(sys.executable)
            mobi_root = os.path.dirname(executable_path)
        
        # Change working directory to MoBI root
        os.chdir(mobi_root)
        
        try:
            # Set up sys.argv for argparse
            sys.argv = ['run_cst_task.py'] + cmd_args
            
            # Import and run the task directly
            # All modules are bundled, so this should work
            import run_cst_task
            run_cst_task.main()
        finally:
            # Restore original sys.argv
            sys.argv = original_argv
    else:
        # Normal script mode - use subprocess
        python_exec = sys.executable
        task_script = os.path.join(os.path.dirname(__file__), "run_cst_task.py")
        cmd = [python_exec, task_script] + cmd_args

        # Blocking call — will wait until the task finishes
        env = os.environ.copy()
        env['RUN_CST_TASK_ONLY'] = '1'  # Set flag to prevent any GUI launch
        result = subprocess.run(cmd, check=False, env=env)
        
        # Print return code for debugging
        if result.returncode != 0:
            print(f"Warning: Task process exited with code {result.returncode}")


def MainMenu(ID='', Visit='', Run=''):
    # Create initial layout
    layout = create_layout(ID, Visit, Run)
    window = sg.Window('Stimuli Launcher - Main Menu', layout)

    while True:
        event, values = window.read()
        if event in (sg.WIN_CLOSED, 'Close'):
            break

        if event == 'Launch':
            # Validate inputs
            if not all(values[key] for key in ('id', 'visit', 'run', 'task')):
                sg.Popup('Please enter all values')
                continue

            try:
                run_int = int(values['run'])
            except ValueError:
                sg.Popup('Please enter an integer value for "Run"')
                continue

            # Ensure output directories exist
            # The real directory creation happens in CST_Utility_Functions.py,
            # but we create it here too as a precaution
            if is_frozen():
                # When frozen, use the directory where the app is located
                if sys.platform == 'darwin':
                    # macOS app bundle
                    executable_path = os.path.abspath(sys.executable)
                    mobi_root = os.path.dirname(os.path.dirname(os.path.dirname(executable_path)))
                else:
                    executable_path = os.path.abspath(sys.executable)
                    mobi_root = os.path.dirname(executable_path)
            else:
                script_dir = os.path.dirname(os.path.abspath(__file__))
                mobi_root = os.path.abspath(os.path.join(script_dir, ".."))
            
            output_base = os.path.join(mobi_root, "Output")
            task_output_dir = os.path.join(output_base, f'sub-{values["id"]}/ses-{values["visit"]}/raw/')
            os.makedirs(task_output_dir, exist_ok=True)

            sg.Popup('Record start time in LSL Stream checklist')

            # Save current values before closing window
            saved_id = values['id']
            saved_visit = values['visit']
            saved_run = values['run']
            saved_task = values['task']

            # Close the GUI window before launching the task to prevent conflicts
            window.close()

            # Launch the selected task (blocking)
            task_error = None
            try:
                if saved_task == 'cpCST':
                    launch_cpCST(saved_id, saved_visit, saved_run)
                elif saved_task == 'cpCSTLITE':
                    launch_cpCST(saved_id, saved_visit, saved_run, cstLITE=True)
                else:
                    task_error = f'Task "{saved_task}" is not implemented yet.'
            except Exception as e:
                import traceback
                error_details = traceback.format_exc()
                task_error = f'Error launching task: {str(e)}\n\nDetails:\n{error_details}'

            # Reopen the window after task completes (or if there was an error)
            # Create a fresh layout to avoid PySimpleGUI element reuse warning
            layout = create_layout(saved_id, saved_visit, saved_run, saved_task)
            window = sg.Window('Stimuli Launcher - Main Menu', layout)

            if task_error:
                sg.Popup(task_error)
            else:
                sg.Popup('Record stop time in MOBI checklist')

    window.close()


if __name__ == "__main__":
    # Only launch GUI if not running as a task subprocess
    if os.environ.get('RUN_CST_TASK_ONLY') != '1':
        import multiprocessing
        multiprocessing.freeze_support()
        MainMenu()