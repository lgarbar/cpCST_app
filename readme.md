# cpCST

cpCST is a standalone Unix-compatible application designed for general use.

## Running the Application

### Using the Standalone App (Recommended)
The easiest way to use cpCST is via the compiled standalone executable. Simply run:

./cpCST.app

This version requires no additional setup and can be run directly on Unix-compatible systems.

### Running the Native Version
If you prefer to run cpCST natively, or need to test changes without recompiling:

1. Create a conda environment with the required packages:

conda env create -f environment.yml
conda activate cpCST_env

2. Run the application using:

python run_stim.py

## Modifying the App

All source materials and files used to compile the app are located in the `cache` folder.

To make changes to the application:

1. Edit the necessary files within the `cache` folder.
2. Recompile the app using the provided build script:

./build_app.sh

3. The newly compiled version of cpCST will appear in the `dist` folder.

## Folder Structure

- `cpCST.app` — The standalone Unix-compatible executable for general use.
- `cache/` — Source files and materials for compilation.
- `dist/` — Folder containing the output from the build process after running `build_app.sh`.
- `environment.yml` — Conda environment specification for running the native version.
- `run_stim.py` — Script to run the native version of cpCST.

## Notes

- For general use, running `cpCST.app` is recommended.
- Editing files directly in `cache` and recompiling is only necessary if you need to modify the application.
- Running the native version is mainly intended for development or testing purposes.