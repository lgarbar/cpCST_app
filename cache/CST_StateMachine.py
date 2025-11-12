from datetime import datetime
from sys import platform
import os
import numpy as np
import pandas as pd
from psychopy import core
from CST_Calculations import CST_Model
from CST_ViewModelPygaze import ViewModel
from CST_DataIO_pygaze import MoBI_Devices
import platform


class StateMachine(object):
    """
    This class drives the task by updating timestamps
    in the state_params and advancing the CST_Model on a
    set of fixed time points to prevent timing drift.
    The CST_Model updates the state_params. Then the
    statemachine tells the ViewModel to update. The
    viewmodel has its own logic for what to do with the
    updated state_params, and implements them in its own
    View, which we can make to be just about anything.
    IO is through the abstracted CST_DataIO
    class. Maybe a bit much, but I wanted to make it as
    flexible as possible.
    """

    def __init__(self, **kwargs):
        self.view_model = ViewModel()
        self.cst_model = CST_Model()
        self.exp_timer = core.Clock()
        self.mobi_dev = None
        self.lambda_c_vals = []

        self.log_data = []
        self.logged_values = [
            "expected_time",
            "flip_time",
            "stim_pos",
            "user_pos",
            "crash_count",
            "lambda_val",
            "change_rate_x",
            "did_crash",
            "lambda_slope",
        ]
        self.logged_units = [
            "seconds",
            "seconds",
            "arbitrary_distance",
            "arbitrary_distance",
            "integer_count",
            "units_per_second",
            "units_per_second",
            "binary_state",
            "units_per_second",
        ]

        self.params_are_set = False

    def set_parameters(self, task_params, state_params, mobi_dict):
        self.task_params = task_params
        self.state_params = state_params
        self.view_model.set_parameters(self.task_params, self.state_params)
        self.cst_model.set_parameters(self.task_params, self.state_params)
        ## MoBI LSL
        # Update mobi_dict with runtime info
        mobi_dict["display"] = self.view_model.disp
        mobi_dict["num_channels"] = len(
            self.logged_values
        )  # create a slot for each logged value

        mobi_dict["channel_info"] = dict(zip(self.logged_values, self.logged_units))

        self.mobi_dev = MoBI_Devices(mobi_dict)

        self.state_params.crash_count = 0

        self.params_are_set = True

    def show_instructions(self, message_str=None):
        self.view_model.show_instructions(message_str=message_str)

    def update_log(self):
        vals = self.state_params.get_these_values(self.logged_values)
        self.state_params.did_crash = False
        self.log_data.append(vals)

    def write_log(self):
        # Skip saving if OUTPUT_STEM is empty (practice mode) or TASK_MODE is PRACTICE
        if not self.task_params.OUTPUT_STEM or self.task_params.TASK_MODE == "PRACTICE":
            print("Skipping data save for practice phase")
            return
        
        # Use the OUTPUT_STEM directly - it's already set correctly in get_session_params
        # OUTPUT_STEM already contains the correct task name (CPTCalibrate or CPT)
        outname = f"{self.task_params.OUTPUT_STEM}.csv"
        
        # Ensure the directory exists
        outdir = os.path.dirname(outname)
        if outdir and not os.path.exists(outdir):
            try:
                os.makedirs(outdir, exist_ok=True)
                print(f"Created output directory: {outdir}")
            except Exception as e:
                print(f"Error creating directory {outdir}: {e}")
                raise
        
        # Check if we have data to save
        if not self.log_data:
            print(f"Warning: No data to save for {outname}")
            return
        
        df = pd.DataFrame(columns=self.logged_values, data=self.log_data)
        now = datetime.now()  # current date and time
        date_time = now.strftime("%m/%d/%Y,%H:%M:%S")
        df["datetime_ended"] = date_time
        
        try:
            # OUTPUT_STEM is already an absolute path from get_session_params
            # Use it directly - don't call os.path.abspath() as it might resolve relative to wrong directory in frozen app
            abs_outname = outname
            
            # Debug: Print current working directory and target path
            import sys
            cwd = os.getcwd()
            print(f"Current working directory: {cwd}")
            print(f"Attempting to save data to: {abs_outname}")
            print(f"OUTPUT_STEM was: {self.task_params.OUTPUT_STEM}")
            sys.stdout.flush()
            
            # Ensure parent directory exists
            parent_dir = os.path.dirname(abs_outname)
            if parent_dir and not os.path.exists(parent_dir):
                print(f"Creating parent directory: {parent_dir}")
                os.makedirs(parent_dir, exist_ok=True)
                sys.stdout.flush()
            
            # Write with explicit flushing to ensure data is saved
            # Use a file handle to ensure proper flushing
            with open(abs_outname, 'w', newline='') as f:
                df.to_csv(f, index=False)
                f.flush()
                os.fsync(f.fileno())  # Force OS to write to disk
            
            # Force flush the file system buffers
            sys.stdout.flush()
            
            # Verify the file was actually written - check immediately and after a brief delay
            import time
            time.sleep(0.1)  # Brief delay to ensure file system has written
            
            if os.path.exists(abs_outname) and os.path.getsize(abs_outname) > 0:
                file_size = os.path.getsize(abs_outname)
                print(f"Data saved successfully to: {abs_outname} ({file_size} bytes)")
                sys.stdout.flush()
            else:
                print(f"ERROR: File {abs_outname} was not created or is empty!")
                print(f"Parent directory exists: {os.path.exists(parent_dir)}")
                print(f"Parent directory is: {parent_dir}")
                sys.stdout.flush()
        except Exception as e:
            print(f"Error saving data to {outname}: {e}")
            import traceback
            traceback.print_exc()
            import sys
            sys.stdout.flush()
            raise

    def write_out_lambdas(self):
        now = datetime.now()  # current date and time
        date_time = now.strftime("%m/%d/%Y,%H:%M:%S")
        lambda_c_vals = np.array(self.lambda_c_vals)
        lambda_c_str = ",".join(lambda_c_vals.astype(str))
        params = self.task_params.OUTPUT_STEM.split("_")[2:]
        params_str = ",".join(params)
        save_str = f"{self.task_params.subid},{params_str},{date_time},{lambda_c_str}\n"
        
        # Use absolute path for calibration_lambdas.csv
        # Place it in the same directory as the output files
        output_dir = os.path.dirname(self.task_params.OUTPUT_STEM)
        if not output_dir:
            # If OUTPUT_STEM is just a filename, use current directory
            output_dir = os.getcwd()
        
        # Ensure directory exists
        if not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir, exist_ok=True)
            except Exception as e:
                print(f"Error creating directory {output_dir}: {e}")
                raise
        
        lambda_file = os.path.join(output_dir, "calibration_lambdas.csv")
        abs_lambda_file = os.path.abspath(lambda_file)
        
        try:
            with open(abs_lambda_file, "a") as f:
                f.writelines(save_str)
                f.flush()  # Force flush to ensure data is written
                os.fsync(f.fileno())  # Force OS to write to disk
            # Verify the file was actually written
            if os.path.exists(abs_lambda_file):
                print(f"Calibration lambdas saved to: {abs_lambda_file}")
                import sys
                sys.stdout.flush()
            else:
                print(f"Warning: File {abs_lambda_file} was not created!")
                import sys
                sys.stdout.flush()
        except Exception as e:
            print(f"Error saving calibration lambdas to {abs_lambda_file}: {e}")
            import traceback
            traceback.print_exc()
            import sys
            sys.stdout.flush()
            raise

    def mobi_send_started(self):
        self.mobi_dev.slt.pushToStreamLabel(f"Onset {self.task_params.TASK_MODE}")
        self.mobi_dev.eeg.setData(255)
        self.mobi_dev.eyetracker.log(f"Onset {self.task_params.TASK_MODE}")
        self.mobi_dev.eyetracker.status_msg(f"Running:{self.task_params.TASK_MODE}")

    def mobi_send_crashed(self, at_time, vals):
        self.mobi_dev.slt.pushToStreamLabel(f"Crashed {vals}")
        self.mobi_dev.eeg.setData(128)
        self.mobi_dev.lsl_outlet.push_sample(vals)
        self.mobi_dev.eyetracker.log(f"Crashed:{at_time}")
        self.mobi_dev.eyetracker.status_msg(f"Crashed:{at_time}")

    def close_window(self):
        """Close the PsychoPy window to allow graceful exit."""
        try:
            # Try multiple ways to close the window
            window_closed = False
            
            if hasattr(self.view_model, 'win') and self.view_model.win is not None:
                try:
                    self.view_model.win.close()
                    window_closed = True
                    print("PsychoPy window closed (via win)")
                    import sys
                    sys.stdout.flush()
                except Exception as e:
                    print(f"Error closing via win: {e}")
            
            if hasattr(self.view_model, 'disp'):
                if hasattr(self.view_model.disp, 'win') and self.view_model.disp.win is not None:
                    try:
                        if not window_closed:
                            self.view_model.disp.win.close()
                            window_closed = True
                            print("PsychoPy window closed (via disp.win)")
                            import sys
                            sys.stdout.flush()
                    except Exception as e:
                        print(f"Error closing via disp.win: {e}")
                
                # Also try closing via pygaze display if it exists
                if hasattr(self.view_model.disp, 'close'):
                    try:
                        if not window_closed:
                            self.view_model.disp.close()
                            window_closed = True
                            print("PsychoPy display closed (via disp.close)")
                            import sys
                            sys.stdout.flush()
                    except Exception as e:
                        print(f"Error closing via disp.close: {e}")
            
            # Force garbage collection to ensure window is released
            import gc
            gc.collect()
            
            if not window_closed:
                print("Warning: Could not close window using any method")
                import sys
                sys.stdout.flush()
        except Exception as e:
            print(f"Warning: Error closing window: {e}")
            import traceback
            traceback.print_exc()
            import sys
            sys.stdout.flush()
    
    def mobi_close_devices(self):
        self.mobi_dev.slt.pushToStreamLabel(f"TaskEnded {self.task_params.TASK_MODE}")
        self.mobi_dev.eeg.setData(255)
        self.mobi_dev.eyetracker.log(f"TaskEnded {self.task_params.TASK_MODE}")
        self.mobi_dev.eyetracker.status_msg(f"Closing:{self.task_params.TASK_MODE}")
        self.mobi_dev.eyetracker.stop_recording()
        self.mobi_dev.eyetracker.close()
        self.mobi_dev.eeg.__del__()

    def mobi_update_vals(self, vals):
        self.mobi_dev.lsl_outlet.push_sample(vals)
        self.mobi_dev.eeg.setData(0)

    def run(self):
        if self.params_are_set is True:
            self.state_params.stop_run = False
            self.state_params.current_score = 0
            trial_num = 0

            #self.show_instructions("Before we begin, we will calibrate the eyetracker")

            #self.mobi_dev.eyetracker.calibrate()
            #self.show_instructions("Great Job!")

            #self.mobi_dev.eyetracker.start_recording()

            # use window flip in view_model to synch
            # onset timing to VBL
            self.view_model.initialize_stim()
            self.exp_timer.reset()
            self.mobi_send_started()
            for t in self.task_params.ONSETS:
                self.state_params.current_trial = trial_num
                (
                    self.state_params.user_pos,
                    _,
                ) = self.view_model.cst_user_input.get_xy_position()

                if self.state_params.stim_to_center_dist > self.task_params.MAX_BOUNDS:
                    self.state_params.is_OOB = True
                    ## MoBI Devices
                    # pulling list of values from params object and sending to mobi_send_crashed
                    self.mobi_send_crashed(
                        at_time=self.state_params.flip_time,
                        vals=self.state_params.get_these_values(self.logged_values),
                    )
                    self.lambda_c_vals.append(self.state_params.lambda_val)
                    scale_val = self.task_params.SCALE_VALS[
                        self.state_params.crash_count
                    ]
                    self.state_params.lambda_intercept -= (
                        scale_val * self.state_params.lambda_val
                    )

                    self.state_params.lambda_slope *= 0.95
                    self.state_params.crash_count += 1

                else:
                    ## MoBI Devices
                    # pulling list of values from params object and sending to mobi_update
                    self.mobi_update_vals(
                        self.state_params.get_these_values(self.logged_values)
                    )
                if np.logical_and(
                    self.state_params.crash_count >= self.task_params.NUM_TEST_TRIALS,
                    self.task_params.TASK_MODE == "CALIBRATE",
                ):
                    self.state_params.stop_run = True

                self.state_params.expected_time = t
                flip_time = self.view_model.update_and_flip_at(
                    self.exp_timer, t - 0.005
                )
                self.state_params.flip_time = flip_time

                self.update_log()
                self.cst_model.update_model()

                if self.state_params.flip_time >= self.task_params.MAX_SECONDS:
                    self.state_params.stop_run = True

                if self.state_params.stop_run is True:
                    # Only save data if NOT in practice mode
                    if self.task_params.TASK_MODE != "PRACTICE":
                        self.update_log()
                        self.write_log()
                        self.mobi_close_devices()
                        if self.task_params.TASK_MODE == "CALIBRATE":
                            self.write_out_lambdas()
                    else:
                        # Practice mode - just clear log data, don't save
                        self.log_data = []
                        self.mobi_close_devices()
                    
                    # Only close window and show "Great Job" if this is the final phase (CPT)
                    # For practice and calibration, keep window open for next phase
                    if self.task_params.TASK_MODE == "CPT":
                        self.view_model.show_instructions("Great Job!")
                        # Close the PsychoPy window only at the very end
                        self.close_window()
                    elif self.task_params.TASK_MODE == "PRACTICE":
                        # Practice phase - just show completion message, keep window open
                        self.view_model.show_instructions("Practice complete!")
                    
                    return self.lambda_c_vals
                trial_num += 1
        else:
            raise ValueError(
                "\nERROR:\nTask and state parameters must be set before running\n"
            )
            print("exited for loop in run")
            # Only write log if not in practice mode
            if self.task_params.TASK_MODE != "PRACTICE":
                self.write_log()
            return self.lambda_c_vals
