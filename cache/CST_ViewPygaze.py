import platform
from psychopy import visual

class View:
    def __init__(self, win, **kwargs):
        self.instruction_str = "Keep the cursor at the center of the screen."
        self.instruction_display = visual.TextStim(
            win, text=self.instruction_str, units="norm", wrapWidth=1.25
        )

        if platform.system() == "Darwin":
            # Out-of-bounds rectangle using ShapeStim vertices
            self.out_of_bounds = visual.ShapeStim(
                win=win,
                vertices=[(-0.99, -0.99), (-0.99, 0.99), (0.99, 0.99), (0.99, -0.99)],
                fillColor=[0.8, -0.2, -0.2],
                lineWidth=2,
                lineColor=[-1, -1, -1],
                units="norm",
                closeShape=True
            )

            # Circle objects replaced with ShapeStim using vertices='circle'
            self.stim = visual.ShapeStim(
                win,
                vertices='circle',
                size=(0.05, 0.05),
                fillColor=[-0.25, -0.25, 0.75],
                lineColor=[-1, -1, -1],
                units="height",
            )

            self.outer_stim = visual.ShapeStim(
                win,
                vertices='circle',
                size=(0.1, 0.1),
                fillColor=[-0.4, -0.4, -0.75],
                lineColor=[-1, -1, -1],
                units="height",
            )

            self.fix = visual.ShapeStim(
                win,
                vertices='circle',
                size=(0.012, 0.012),
                fillColor=[-1, -0.25, -0.25],
                lineColor=[-1, -1, -1],
                pos=(0, 0),
                units="height",
            )

            # Left and right bounds using ShapeStim instead of Rect
            self.left_bounds = visual.ShapeStim(
                win=win,
                vertices=[(-0.8, -0.4), (-0.8, 0.4), (-0.7, 0.4), (-0.7, -0.4)],
                fillColor=[0, 0, 0],   # color doesn't matter, will be invisible
                lineColor=[0, 0, 0],   # invisible
                opacity=0.0,           # fully transparent
                units="norm",
                closeShape=True
            )

            self.right_bounds = visual.ShapeStim(
                win=win,
                vertices=[(0.7, -0.4), (0.7, 0.4), (0.8, 0.4), (0.8, -0.4)],
                fillColor=[0, 0, 0],
                lineColor=[0, 0, 0],
                opacity=0.0,
                units="norm",
                closeShape=True
            )
            self.time_display = visual.TextStim(
                win,
                text="Time:",
                font="Arial",
                height=0.05,       # equivalent to letterHeight
                color=[-1.0, -1.0, -1.0],
                pos=(-0.7, 0.9),
                units="norm",
                wrapWidth=1.0       # optional, controls text wrapping like TextBox2
            )

            self.lambda_display = visual.TextStim(
                win,
                text="Lambda:",
                font="Arial",
                height=0.05,
                color=[-1.0, -1.0, -1.0],
                pos=(0.7, 0.9),
                units="norm",
                wrapWidth=1.0
            )

        else:
            # Linux version using original Rect and Circle
            self.out_of_bounds = visual.Rect(
                win=win,
                width=2.0,
                height=2.0,
                pos=(0.0, 0.0),
                fillColor=[0.8, -0.2, -0.2],
                lineWidth=2,
                lineColor=[-1, -1, -1],
                units="norm",
            )

            self.stim = visual.Circle(
                win,
                fillColor=[-0.25, -0.25, 0.75],
                lineColor=[-1, -1, -1],
                units="height",
                radius=0.025,
            )

            self.outer_stim = visual.Circle(
                win,
                fillColor=[-0.4, -0.4, 0.75],
                lineColor=[-1, -1, -1],
                units="height",
                radius=0.05,
            )

            self.fix = visual.Circle(
                win,
                fillColor=[-1, -0.25, -0.25],
                lineColor=[-1, -1, -1],
                units="height",
                radius=0.006,
                pos=(0, 0),
            )

            self.left_bounds = visual.Rect(
                win=win,
                width=0.1,
                height=0.8,
                pos=(-0.75, 0.0),
                fillColor=[0.75, -0.25, -0.25],
                lineWidth=2,
                lineColor=[-0.75, -0.75, -0.75],
                units="norm",
            )

            self.right_bounds = visual.Rect(
                win=win,
                width=0.1,
                height=0.8,
                pos=(0.75, 0.0),
                fillColor=[0.75, -0.25, -0.25],
                lineWidth=2,
                lineColor=[-0.75, -0.75, -0.75],
                units="norm",
            )

            # Text elements (compatible with both platforms)
            self.time_display = visual.TextBox2(
                win,
                text="Time:",
                font="Arial",
                letterHeight=0.05,
                color=[-1.0, -1.0, -1.0],
                pos=(0, 0.9),
                units="norm",
            )

            self.lambda_display = visual.TextBox2(
                win,
                text="Lambda:",
                font="Arial",
                letterHeight=0.05,
                color=[-1.0, -1.0, -1.0],
                pos=(0.7, 0.9),
                units="norm",
            )

        self.score_display = visual.TextStim(
            win=win,
            text="Score:",
            color=[-1.0, -1.0, -1.0],
            colorSpace="rgb",
            pos=(0, 0.9),
            units="norm",
        )

        self.reset_label = visual.TextStim(
            win=win,
            text="Get Ready",
            color=[-1.0, -1.0, -1.0],
            colorSpace="rgb",
            pos=(0, 0),
            units="norm",
        )

        self.crash_label = visual.TextStim(
            win=win,
            text="Crash!",
            color=[1.0, 0.25, 0.25],
            colorSpace="rgb",
            pos=(0, 0),
            units="norm",
        )