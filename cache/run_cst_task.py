# Import dependencies at module level so they're available when imported
import os
import numpy as np
from psychopy import event
from CST_StateMachine import StateMachine
from CST_Utility_Functions import SerialConstants2, cst_parser, get_session_params
import multiprocessing

def get_resource_path(relative_path):
    """
    Get absolute path to resource, works for dev and for PyInstaller.
    When running as a frozen app, PyInstaller stores files in a temp folder
    and sets _MEIPASS. Otherwise, use the script directory.
    """
    import sys
    import os
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except AttributeError:
        # Running as a normal script
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

def main():
    args = cst_parser()
    ser_consts = SerialConstants2()

    # Initialize task with appropriate info
    # Use get_resource_path to find .par file when frozen
    par_file = get_resource_path("1D_CPT_static_accel.par")
    TPV = get_session_params(args.args(), task_init_path=par_file)
    # TPV["cal_task"].TASK_MODE = "CALIBRATE"

    practice_task = StateMachine()

    # Create a copy of state params for practice to avoid modifying the original
    import copy
    practice_state = copy.deepcopy(TPV["cpt_state"])
    practice_state.max_lambda = 0.05
    practice_state.lambda_val = 0.01
    
    # Create a copy of task params for practice that won't save data
    practice_task_params = copy.deepcopy(TPV["cpt_task"])
    practice_task_params.TASK_MODE = "PRACTICE"
    practice_task_params.OUTPUT_STEM = ""  # Empty output stem prevents saving
    
    practice_task.set_parameters(practice_task_params, practice_state, TPV["mobi_dict"])

    inst = []
    inst.append(
        """Next activity starting soon"""
    )

    inst.append(
        """In this task, you will be asked to control
    a circle on the screen using this 
    device."""
    )

    inst.append(
        """The circle will drift to the left or right.
    Your job will be to keep it at the center 
    of the screen by tilting the device in 
    the opposite direction."""
    )

    inst.append(
        """Before we start the task, we will  give you a 
    chance to practice."""
    )

    for k in range(len(inst)):
        practice_task.show_instructions(message_str=inst[k])


    _ = practice_task.run()

    inst = []
    inst.append(
        """This part of the task will start out just like the 
    practice session. But it will become harder to keep 
    the circle in the middle of the screen."""
    )
    inst.append(
        """You will eventually lose control and 'crash'. 
    This is OK. In this part of the task, we want 
    to see how long you can keep the circle on the screen."""
    )
    inst.append(
        """Just do your best, and keep the circle on the screen
    for as long as you can.
    """
    )

    for k in range(len(inst)):
        practice_task.show_instructions(message_str=inst[k])


    cst_task = StateMachine()
    # set parameters
    TPV["cal_task"].TASK_MODE = "CALIBRATE"
    TPV["cpt_state"].lambda_val = 0.1
    TPV["cpt_state"].lambda_intercept = 0.1

    cst_task.set_parameters(TPV["cal_task"], TPV["cal_state"], TPV["mobi_dict"])

    # cst_task.show_instructions(
    #     message_str="""Great! We will now continue on to the task."""
    # )

    # run the task, returning array of lambda_c
    lambda_c_values = cst_task.run()
    lambda_c_values = np.array(lambda_c_values)
    lambda_c_values.sort()

    mlv = lambda_c_values[-3:].mean()  # mean of the 3 best scores

    cpt_max_lambda = mlv * TPV["cpt_task"].CPT_PROP_OF_MAX

    TPV["cpt_task"].TASK_MODE = "CPT"
    TPV["cpt_state"].max_lambda = cpt_max_lambda  # set CPT max as % of lambda_c
    TPV["cpt_state"].current_score = 0  # carry score over from calibration
    TPV["cpt_state"].lambda_val = cpt_max_lambda * 0.5  # set init as 1/2 of CPT max

    cpt_task = StateMachine()
    cpt_task.set_parameters(TPV["cpt_task"], TPV["cpt_state"], TPV["mobi_dict"])

    inst = []
    inst.append(
        """This part of the task will be much easier.
    Try to keep the circles as close to
    the center of the screen as you can."""
    )

    for k in range(len(inst)):
        cpt_task.show_instructions(message_str=inst[k])

    cpt_lambda_c_vals = cpt_task.run()

    # If we are using the accelerometer, close it down nicely
    if TPV["cpt_task"].XY_INPUT_MODE == "ACCEL":
        if hasattr(cpt_task.view_model.cst_user_input, 'shutdown') and cpt_task.view_model.cst_user_input.shutdown is not None:
            try:
                cpt_task.view_model.cst_user_input.shutdown()
                print("Accelerometer shut down successfully")
            except Exception as e:
                print(f"Warning: Error shutting down accelerometer: {e}")
    
    # Force flush all output before cleanup
    import sys
    import time
    sys.stdout.flush()
    sys.stderr.flush()
    
    # Ensure all windows are closed and resources freed
    print("Closing windows and cleaning up resources...")
    for attempt in range(5):
        try:
            if hasattr(cpt_task, 'view_model') and cpt_task.view_model is not None:
                if hasattr(cpt_task.view_model, 'win') and cpt_task.view_model.win is not None:
                    try:
                        cpt_task.view_model.win.close()
                        print(f"PsychoPy window closed (attempt {attempt+1})")
                    except Exception as e:
                        print(f"Warning: Error closing window (attempt {attempt+1}): {e}")
            # Give it a moment to close
            time.sleep(0.2)
        except Exception as e:
            print(f"Warning: Error during cleanup attempt {attempt+1}: {e}")
    
    # Force flush all output
    sys.stdout.flush()
    sys.stderr.flush()
    
    # Final verification that files were saved
    print("Task completed successfully")
    print("Verifying output files...")
    if hasattr(cpt_task, 'task_params') and cpt_task.task_params.OUTPUT_STEM:
        expected_file = f"{cpt_task.task_params.OUTPUT_STEM}.csv"
        if os.path.exists(expected_file):
            file_size = os.path.getsize(expected_file)
            print(f"✓ Output file verified: {expected_file} ({file_size} bytes)")
        else:
            print(f"✗ WARNING: Output file not found: {expected_file}")
            print(f"  Current working directory: {os.getcwd()}")
            print(f"  Expected file path: {expected_file}")
            # Try to find if it was saved elsewhere
            if os.path.dirname(expected_file):
                parent_dir = os.path.dirname(expected_file)
                if os.path.exists(parent_dir):
                    print(f"  Parent directory exists: {parent_dir}")
                    print(f"  Files in parent directory: {os.listdir(parent_dir)}")
    
    sys.stdout.flush()
    sys.stderr.flush()
    
    # Final cleanup - close any remaining windows
    print("Performing final cleanup...")
    try:
        if hasattr(cpt_task, 'view_model') and hasattr(cpt_task.view_model, 'win'):
            if cpt_task.view_model.win is not None:
                try:
                    cpt_task.view_model.win.close()
                except:
                    pass
    except:
        pass
    
    # Attempt to quit PsychoPy gracefully
    try:
        from psychopy import core
        core.quit()
    except Exception as e:
        print(f"Warning: Error during PsychoPy core.quit(): {e}")
    
    sys.stdout.flush()
    sys.stderr.flush()
    
    print("Cleanup complete. Exiting.")
        
if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()

