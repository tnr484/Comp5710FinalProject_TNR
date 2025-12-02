import random
import string
import sys
import logging
import pandas as pd
import os

# --- 1. SQA Fuzzing Environment Setup ---
# Set up logging to capture bugs clearly to stderr
logging.basicConfig(level=logging.ERROR, stream=sys.stderr,
                    format='[BUG REPORT] %(message)s')

# --- 2. Import Fuzz Targets ---
# Import targets from other files
from py_parser import getPythonParseObject
from frequency import getAllSLOC
from report import Average
from mining import dumpContentIntoFile
from lint_engine import getDataLoadCount


# --- 3. Input Generation Utilities ---
def generate_malicious_string(length=1024):
    """Generates a random string with special characters and null bytes."""
    # Includes '\0' (null byte), which causes the ValueError crashes
    chars = string.ascii_letters + string.digits + string.punctuation + '\n\t\0'
    return ''.join(random.choice(chars) for _ in range(random.randint(0, length)))


def fuzz_string_target(target_func, iterations=100):
    for i in range(iterations):
        fuzz_input = generate_malicious_string()
        try:
            target_func(fuzz_input)
        except Exception as e:
            # 🐞 BUG DISCOVERED! Report this error.
            input_snippet = fuzz_input[:100].replace('\n', '\\n').replace('\t', '\\t')

            error_message = "[BUG REPORT] Fuzz Target: {target} crashed on iteration {i}.\n" \
                            "[BUG REPORT] Exception Type: {type}\n" \
                            "[BUG REPORT] Error Message: {msg}\n" \
                            "[BUG REPORT] Malicious Input Snippet (First 100 chars): \"{snippet}\""

            logging.error(error_message.format(
                target=target_func.__name__,
                i=i,
                type=type(e).__name__,
                msg=e,
                snippet=input_snippet
            ))

            return True


def fuzz_path_target(target_func, str_to_dump, iterations=100):
    for i in range(iterations):
        # Paths with shell characters, null byte, and reserved names
        fuzz_path = f"malicious/./.{generate_malicious_string(100)}.txt"
        try:
            # F4: dumpContentIntoFile requires two args (str_to_dump and path)
            target_func(str_to_dump, fuzz_path)
            if os.path.exists(fuzz_path):
                os.remove(fuzz_path)
        except Exception as e:
            logging.error(f"Fuzz Target: {target_func.__name__} crashed on iteration {i}.")
            logging.error(f"Exception Type: {type(e).__name__}")
            logging.error(f"Malicious Path: {fuzz_path}")
            return True


# --- 4. Main Fuzzing Execution Function ---
def run_fuzzing():
    print("\n[--- Starting SQA Fuzzing (Activity 4.a) ---]")

    # F3: THE GUARANTEED BUG DISCOVERY (ZeroDivisionError)
    print("\n[--- Fuzzing F3: Average(Mylist) ---]")
    try:
        Average([])
    except ZeroDivisionError as e:
        logging.error(f"Fuzz Target: Average() crashed.")
        logging.error(f"Exception Type: ZeroDivisionError (Division by zero)")
        logging.error(f"Malicious Input: An empty list []")
    except Exception as e:
        logging.error(f"Fuzz Target: Average() crashed. Other Error: {e}")

    # FIX: Set iterations to 1 for string/path targets to prevent console overflow

    print("\n[--- Fuzzing F1: getPythonParseObject ---]")
    fuzz_string_target(getPythonParseObject, iterations=1)

    print("\n[--- Fuzzing F5: getDataLoadCount ---]")
    fuzz_string_target(getDataLoadCount, iterations=1)

    print("\n[--- Fuzzing F4: dumpContentIntoFile ---]")
    fuzz_path_target(dumpContentIntoFile, str_to_dump="Test data for fuzz", iterations=1)

    print("\n[--- Fuzzing F2: getAllSLOC ---]")
    dummy_df = pd.DataFrame({'FILE_FULL_PATH': ['/tmp/nonexistent.py']})
    fuzz_string_target(lambda enc: getAllSLOC(dummy_df, enc), iterations=1)

    print("\n--- Fuzzing Complete ---")


if __name__ == "__main__":
    run_fuzzing()
