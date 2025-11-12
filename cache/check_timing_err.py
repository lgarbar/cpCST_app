import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import argparse


parser = argparse.ArgumentParser(description="Plot timing err")


parser.add_argument(
    "--filename", dest="filename", required=True, help="Path to CSV file."
)
parser.add_argument(
    "--save_plot",
    dest="save_plot",
    action="store_false",
    help="Save the plot as --filename.png.",
)
parser.set_defaults(save_plot=False)

parser.add_argument(
    "--show_frame_line",
    dest="show_frame_line",
    action="store_true",
    help="Draw line 1 framerate above 0 (eg. 16ms for 60Hz).",
)
parser.set_defaults(show_frame_line=False)

parser.add_argument(
    "--sample_rate",
    dest="sample_rate",
    required=False,
    help="Sample Rate (Hz).",
    type=float,
    default=60.0,
)

args = parser.parse_args()

df = pd.read_csv(args.filename)
df["time_err"] = df.flip_time - df.expected_time
df.time_err *= 1000

frame_duration = 1 / args.sample_rate
frame_duration *= 1000
frame_duration = np.round(frame_duration, 0)

# frame_duration = 16.6667

fig, ax = plt.subplots(1, 1, figsize=(12, 4))

ax.plot(df.flip_time, df.time_err)
ax.set_xlabel("Time(seconds)")
ax.set_ylabel("Timing Error (milliseconds).")
ax.set_title("cpCST Timing Error by Time")

if args.show_frame_line is True:
    if df.time_err.max() < frame_duration + 2:
        ax.set_ylim(0, frame_duration + 2)
    ax.plot([0, 10], [frame_duration, frame_duration], "-r")
    ax.text(10, frame_duration, f"One Frame Duration @{args.sample_rate}Hz")


if args.save_plot is True:
    base = args.filename.split(".")[0]
    ax.savefig(f"{base}.png", facecolor="w", dpi=150, bbox_inches="tight")

plt.show()
