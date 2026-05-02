import pandas as pd
import logging
import sys
from pathlib import Path

# Define the root directory (parent of 'code/')
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
INPUT_CSV = ROOT_DIR / "support_issues" / "support_issues.csv"
OUTPUT_CSV = ROOT_DIR / "output.csv"
LOG_FILE = ROOT_DIR / "log.txt"

def setup_logging():
    """
    Configures logging to write to ../log.txt.
    """
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, mode='w'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    logging.info("Logging initialized.")

def load_tickets():
    """
    Loads the input support issues CSV.
    If the specific file isn't found, it searches the root folder for any other CSV.
    """
    # First, check the standard path
    if INPUT_CSV.exists():
        df = pd.read_csv(INPUT_CSV)
        logging.info(f"Loaded {len(df)} tickets from {INPUT_CSV}")
        return df

    # If not found, let's search the ROOT directory for any CSV file
    logging.warning(f"Input file not found at {INPUT_CSV}. Searching root directory...")
    
    # Look for CSVs in root, but ignore 'output.csv'
    csv_candidates = list(ROOT_DIR.glob("*.csv"))
    csv_candidates = [f for f in csv_candidates if "output" not in f.name.lower()]

    if not csv_candidates:
        logging.error("No input CSV file found in the project directory!")
        raise FileNotFoundError("Please ensure you have downloaded the input CSV from HackerRank.")

    # Use the first CSV file found
    found_file = csv_candidates[0]
    logging.info(f"Auto-detected input file: {found_file}")
    
    df = pd.read_csv(found_file)
    logging.info(f"Loaded {len(df)} tickets from {found_file}")
    return df

def save_predictions(df):
    """
    Saves the processed dataframe to output.csv.
    """
    df.to_csv(OUTPUT_CSV, index=False)
    logging.info(f"Saved predictions to {OUTPUT_CSV}")

def get_data_files():
    """
    Returns a list of all text files in the data directories.
    """
    files = []
    if DATA_DIR.exists():
        for ext in ['*.txt', '*.md', '*.json']:
            files.extend(DATA_DIR.rglob(ext))
    logging.info(f"Found {len(files)} documentation files in data/")
    return files