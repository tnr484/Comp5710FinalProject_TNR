import os
import sys
import logging
import pandas as pd
import numpy as np
import atexit

# --- 1. Logger Setup (Activity 4.b Requirement) ---
LOG_FILE = 'forensics_log.txt'
forensics_logger = logging.getLogger('MLForensics')
forensics_logger.setLevel(logging.DEBUG)

# File handler for forensics_log.txt
file_handler = logging.FileHandler(LOG_FILE, mode='w')
formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(name)s | %(funcName)s | %(message)s')
file_handler.setFormatter(formatter)

# Add handler only if it hasn't been added (prevents duplicate logs)
if not forensics_logger.handlers:
    forensics_logger.addHandler(file_handler)

# List to track created dummy files and dirs for cleanup
DUMMY_FILES_TO_CLEAN = []
DUMMY_DIRS_TO_CLEAN = ['./temp_repo_dir']

def cleanup_files():
    """Removes all created dummy files and directories on script exit."""
    # This runs automatically when the script exits, thanks to atexit.register
    for f in DUMMY_FILES_TO_CLEAN:
        if os.path.exists(f):
            try:
                os.remove(f)
            except OSError:
                pass
    for d in DUMMY_DIRS_TO_CLEAN:
        if os.path.exists(d):
            try:
                os.rmdir(d)
            except OSError:
                pass

# Register cleanup function to run on exit
atexit.register(cleanup_files)

# --- 2. Imports for Fuzzing and Forensics ---
try:
    from main import run_fuzzing
    from report import reportProp, reportDensity, Average  # L3 Trigger & F3 Target
    from frequency import reportProportion, getAllSLOC  # L4 Trigger & F2 Target
    from mining import cloneRepo, dumpContentIntoFile  # L2 Trigger & F4 Target
    from py_parser import getPythonParseObject  # L5 Trigger & F1 Target
    from lint_engine import getDataLoadCount  # F5 Target
    from dataset.stats import getBranch  # L1 Trigger
except ImportError as e:
    print(
        f"FATAL ERROR: Could not import required SQA component. Ensure all files are available.")
    print(f"Import Error: {e}")
    sys.exit(1)


# --- 3. Utility Function to Create Dummy Files (FIXED) ---
def create_dummy_csv_inputs(file_path):
    """
    FIXED: Creates the minimal CSV (with FILE_FULL_PATH) and dummy Python files
    required to avoid KeyErrors and FileNotFounds in L4.
    """
    global DUMMY_FILES_TO_CLEAN

    if not os.path.exists(file_path):
        # *** FIX: Added 'FILE_FULL_PATH' column required by frequency.py ***
        data = {
            'REPO_FULL_PATH': ['repo/path/1', 'repo/path/2', 'repo/path/1', 'repo/path/2'],
            'CATEGORY': ['DATA_LOAD_COUNT', 'MODEL_LOAD_COUNT', 'DATA_LOAD_COUNT', 'MODEL_LOAD_COUNT'],
            'PROP_VAL': [0.1, 0.5, 0.2, 0.6],
            'TOTAL_LOC': [1000, 2000, 1000, 2000],
            # These files must exist for getAllSLOC to work without FileNotFoundError
            'FILE_FULL_PATH': ['temp_file_1.py', 'temp_file_2.py', 'temp_file_1.py', 'temp_file_2.py']
        }
        df = pd.DataFrame(data)
        df.to_csv(file_path, index=False)
        DUMMY_FILES_TO_CLEAN.append(file_path)

        # Create the actual dummy Python files
        with open('temp_file_1.py', 'w') as f:
            f.write("a=1\nb=2")
        DUMMY_FILES_TO_CLEAN.append('temp_file_1.py')

        with open('temp_file_2.py', 'w') as f:
            f.write("c=3\nd=4\ne=5")
        DUMMY_FILES_TO_CLEAN.append('temp_file_2.py')

        print(f"Created dummy input file: {file_path} and associated dummy Python files.")


# --- 4. Forensics Execution (Calls L1-L5) ---
def run_forensics_triggers():
    print("\n[--- Starting Forensics Execution (Activity 4.b) ---]")

    # Create dummy files required for L3/L4 execution
    create_dummy_csv_inputs('PROPORTION_MODELZOO.csv')

    # L1: getBranch (Logs path decision)
    getBranch('/Users/some_repo/path/to/check')

    # L2: cloneRepo (Logs external subprocess call)
    cloneRepo('https://nonexistent/repo', './temp_repo_dir')

    # L3: reportProp (Logs report generation flow)
    reportProp('PROPORTION_MODELZOO.csv')

    # L4: reportProportion (Logs density calculation) - Should now pass!
    reportProportion('PROPORTION_MODELZOO.csv', 'FINAL_DENSITY_OUTPUT.csv')

    # L5: getPythonParseObject (Needs a path to a real, simple .py file)
    dummy_file = 'dummy_code.py'
    with open(dummy_file, 'w') as f: f.write("import os\nprint('hello')")
    DUMMY_FILES_TO_CLEAN.append(dummy_file)

    # Call the instrumented function (L5 trigger)
    getPythonParseObject(dummy_file)

    print("Forensics Execution Complete. Check forensics_log.txt for logs.")


# --- Main Execution Block ---
if __name__ == "__main__":
    # Run Fuzzing (Activity 4.a) - This calls the function defined in main.py
    run_fuzzing()

    # Run Forensics (Activity 4.b)
    run_forensics_triggers()

    print("\nPROCESS COMPLETE. Ready for CI submission.")